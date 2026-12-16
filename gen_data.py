"""Build the English seed rows for Kaho-Karo.

Each row = one request to an Indian service + the canonical call list in BFCL prompt-mode syntax.
Values in the completion are canonical (English place names, ISO dates, plain integers for rupees),
so after Expand translates the `query` column the model must learn to map "पुणे"/"kal"/"2 lakh" back.

Mix (defaults): ~73% single call, ~7% parallel (two calls), ~20% no call
(half general chit-chat, half "hard negative": a real service request whose function is not offered).
About 25% of rows rename the offered functions (camelCase or a namespace) so the model reads the docs
instead of memorising our names. Each row has its own "today" so relative dates can't be memorised.

HELD OUT for Kaho-Bench (never generated here): health (hospital, pharmacy, ambulance) and
agriculture (mandi prices, PM-Kisan, soil health card) service families.

Columns written:
  row_id, service, query (EN, the only column Expand should translate), functions (JSON tool docs),
  completion (target), today (anchor date for relative dates), values (JSON list of canonical values to audit)

  python gen_data.py --rows 6000 --out data/seed_6k.csv
"""
import argparse, csv, json, random
from collections import Counter
from datetime import date, timedelta

CITIES = ["Pune", "Gaya", "Patna", "Lucknow", "Jaipur", "Bhopal", "Indore", "Nagpur", "Varanasi", "Kolkata",
          "Chennai", "Hyderabad", "Bengaluru", "Ahmedabad", "Surat", "Kanpur", "Ranchi", "Guwahati", "Kochi", "Delhi",
          "Mumbai", "Amritsar", "Dehradun", "Raipur", "Bhubaneswar", "Madurai", "Vijayawada", "Mysuru", "Agra", "Muzaffarpur"]
STATES = ["Bihar", "Uttar Pradesh", "Madhya Pradesh", "Rajasthan", "Maharashtra", "West Bengal", "Odisha",
          "Jharkhand", "Tamil Nadu", "Karnataka", "Gujarat", "Punjab"]
NAMES = ["Sunita Devi", "Ramesh Kumar", "Priya Sharma", "Anil Yadav", "Meena Kumari", "Suresh Patel", "Kavita Singh",
         "Mohammed Irfan", "Lakshmi Iyer", "Arjun Reddy", "Pooja Gupta", "Rajesh Verma", "Fatima Begum", "Gurpreet Kaur",
         "Sanjay Mishra", "Anjali Das", "Vikram Chauhan", "Rekha Tiwari", "Abdul Rahman", "Deepa Nair"]
RELATIONS = [("mummy", "Mummy"), ("my brother", "Bhaiya"), ("my sister", "Didi"), ("papa", "Papa"), ("my wife", "Wife")]
IFSC = ["SBIN0001234", "PUNB0456700", "HDFC0002345", "BARB0GAYAXX", "ICIC0006789", "UBIN0531111", "CNRB0002468"]
# (canonical integer, English phrasings) - lakh/crore and digits both appear so Expand keeps both styles
MONEY = [(500, ["500 rupees", "Rs 500", "₹500"]), (1200, ["1,200 rupees", "Rs 1200", "twelve hundred rupees"]),
         (2500, ["2,500 rupees", "₹2,500"]), (7500, ["7,500 rupees", "Rs 7500"]), (15000, ["15 thousand rupees", "₹15,000"]),
         (50000, ["50 thousand rupees", "Rs 50,000"]), (100000, ["1 lakh rupees", "one lakh rupees", "₹1,00,000"]),
         (250000, ["2.5 lakh rupees", "two and a half lakh rupees", "₹2,50,000"]), (1500000, ["15 lakh rupees", "₹15,00,000"]),
         (2000000, ["20 lakh rupees"]), (10000000, ["1 crore rupees", "one crore rupees"])]
SMALL_MONEY = [(199, "199 rupees"), (239, "Rs 239"), (299, "299 rupees"), (349, "₹349"), (719, "719 rupees"),
               (840, "840 rupees"), (1260, "1,260 rupees"), (2310, "Rs 2310"), (450, "450 rupees")]
TIMES = [("06:30", "6:30 in the morning"), ("07:00", "7 am"), ("09:30", "9:30 in the morning"), ("11:00", "11 am"),
         ("14:00", "2 in the afternoon"), ("16:30", "4:30 pm"), ("18:00", "6 in the evening"), ("20:15", "8:15 pm"),
         ("21:00", "9 at night"), ("22:30", "10:30 at night")]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
STATIONS = {"Delhi": "New Delhi", "Mumbai": "Mumbai CSMT", "Kolkata": "Howrah", "Chennai": "Chennai Central"}


def fn(name, desc, props, required):
    return {"name": name, "description": desc, "parameters": {"type": "dict", "required": required, "properties": props}}


S = lambda d, **kw: {"type": "string", "description": d, **kw}
I = lambda d, **kw: {"type": "integer", "description": d, **kw}
F = lambda d, **kw: {"type": "float", "description": d, **kw}
DATE = S("Date, YYYY-MM-DD")

FUNCS = {f["name"]: f for f in [
    # travel
    fn("train_search", "Search trains between two stations on a date.",
       {"source": S("Source city in English"), "destination": S("Destination city in English"), "date": DATE,
        "travel_class": S("Class", enum=["SL", "3A", "2A", "1A"], default="SL")}, ["source", "destination", "date"]),
    fn("pnr_status", "Get the status of a train booking by its 10-digit PNR.", {"pnr": S("10-digit PNR number")}, ["pnr"]),
    fn("train_running_status", "Live running status of a train.", {"train_number": S("5-digit train number"), "date": DATE}, ["train_number", "date"]),
    fn("bus_search", "Search intercity buses.", {"source": S("Source city in English"), "destination": S("Destination city in English"), "date": DATE,
       "seat_type": S("Seat type", enum=["seater", "sleeper"], default="seater")}, ["source", "destination", "date"]),
    fn("flight_search", "Search one-way flights.", {"source": S("Source city in English"), "destination": S("Destination city in English"), "date": DATE,
       "passengers": I("Number of passengers", default=1)}, ["source", "destination", "date"]),
    fn("cab_book", "Book a cab.", {"pickup": S("Pickup place"), "drop": S("Drop place"),
       "ride_type": S("Ride type", enum=["auto", "bike", "mini", "sedan"], default="mini")}, ["pickup", "drop"]),
    fn("metro_card_recharge", "Recharge a metro smart card.", {"card_number": S("Metro card number"), "amount": I("Amount in rupees")}, ["card_number", "amount"]),
    fn("fastag_recharge", "Recharge the FASTag of a vehicle.", {"vehicle_number": S("Vehicle registration number, e.g. BR01AB1234"), "amount": I("Amount in rupees")}, ["vehicle_number", "amount"]),
    # payments and banking
    fn("upi_send", "Send money over UPI.", {"payee": S("Payee name or UPI ID"), "amount": I("Amount in rupees, plain integer"), "note": S("Optional note", default="")}, ["payee", "amount"]),
    fn("upi_request", "Request money from someone over UPI.", {"payer": S("Name or UPI ID of the person who should pay"), "amount": I("Amount in rupees"), "note": S("Optional note", default="")}, ["payer", "amount"]),
    fn("bank_transfer", "Transfer money to a bank account via NEFT/IMPS.", {"account_number": S("Beneficiary account number"), "ifsc": S("11-character IFSC code"), "amount": I("Amount in rupees")}, ["account_number", "ifsc", "amount"]),
    fn("check_balance", "Check the balance of one of the user's bank accounts.", {"account_type": S("Account type", enum=["savings", "current", "salary"], default="savings")}, []),
    fn("mini_statement", "Show the last few transactions.", {"count": I("Number of transactions", default=5)}, []),
    fn("credit_card_bill_pay", "Pay a credit card bill.", {"card_last4": S("Last 4 digits of the card"), "amount": I("Amount in rupees")}, ["card_last4", "amount"]),
    fn("block_card", "Block a lost or stolen debit or credit card.", {"card_last4": S("Last 4 digits of the card"), "card_type": S("Card type", enum=["debit", "credit"])}, ["card_last4", "card_type"]),
    # bills and recharges
    fn("electricity_bill_pay", "Pay an electricity bill.", {"consumer_number": S("Consumer number on the bill"), "board": S("Electricity board code, e.g. SBPDCL, MSEDCL"), "amount": I("Amount in rupees")}, ["consumer_number", "board", "amount"]),
    fn("water_bill_pay", "Pay a municipal water bill.", {"connection_id": S("Water connection ID"), "city": S("City name in English"), "amount": I("Amount in rupees")}, ["connection_id", "city", "amount"]),
    fn("mobile_recharge", "Recharge a prepaid mobile number.", {"mobile": S("10-digit mobile number"), "amount": I("Recharge amount in rupees")}, ["mobile", "amount"]),
    fn("dth_recharge", "Recharge a DTH connection.", {"subscriber_id": S("DTH subscriber ID"), "operator": S("Operator", enum=["Tata Play", "Airtel DTH", "Dish TV", "Sun Direct"]), "amount": I("Amount in rupees")}, ["subscriber_id", "operator", "amount"]),
    fn("gas_cylinder_book", "Book an LPG refill.", {"consumer_id": S("LPG consumer ID"), "provider": S("Provider", enum=["Indane", "HP Gas", "Bharat Gas"])}, ["consumer_id", "provider"]),
    fn("broadband_bill_pay", "Pay a broadband bill.", {"account_id": S("Broadband account ID"), "provider": S("Provider", enum=["JioFiber", "Airtel Xstream", "BSNL"]), "amount": I("Amount in rupees")}, ["account_id", "provider", "amount"]),
    # government services
    fn("ration_card_status", "Check ration card status and monthly entitlement.", {"ration_card_number": S("Ration card number"), "state": S("State name in English")}, ["ration_card_number", "state"]),
    fn("digilocker_fetch", "Fetch a document from DigiLocker.", {"document": S("Document type", enum=["aadhaar", "pan", "driving_licence", "class_10_marksheet", "class_12_marksheet", "vehicle_rc"])}, ["document"]),
    fn("pan_aadhaar_link_status", "Check whether a PAN is linked to Aadhaar.", {"pan": S("10-character PAN")}, ["pan"]),
    fn("epf_balance", "Get the EPF balance for a UAN.", {"uan": S("12-digit Universal Account Number")}, ["uan"]),
    fn("vehicle_challan_check", "Check pending traffic challans for a vehicle.", {"vehicle_number": S("Vehicle registration number")}, ["vehicle_number"]),
    fn("passport_appointment", "Find passport seva kendra appointment slots.", {"city": S("City name in English"), "date": DATE}, ["city", "date"]),
    fn("property_tax_pay", "Pay municipal property tax.", {"property_id": S("Property ID"), "city": S("City name in English"), "amount": I("Amount in rupees")}, ["property_id", "city", "amount"]),
    fn("pension_status", "Check the status of an old-age or widow pension.", {"beneficiary_id": S("Pension beneficiary ID"), "state": S("State name in English")}, ["beneficiary_id", "state"]),
    # everyday utilities
    fn("weather_forecast", "Weather forecast for a city on a date.", {"city": S("City name in English"), "date": DATE}, ["city", "date"]),
    fn("pincode_lookup", "Find the post office and district for a 6-digit PIN code.", {"pincode": S("6-digit PIN code")}, ["pincode"]),
    fn("set_reminder", "Set a reminder.", {"text": S("What to remind, in English"), "date": DATE, "time": S("24-hour HH:MM")}, ["text", "date", "time"]),
    fn("set_alarm", "Set an alarm.", {"time": S("24-hour HH:MM"), "label": S("Alarm label in English", default="")}, ["time"]),
    fn("send_sms", "Send an SMS.", {"mobile": S("10-digit mobile number"), "message": S("Message text in English")}, ["mobile", "message"]),
    fn("call_contact", "Call a saved contact.", {"contact_name": S("Name as saved in contacts")}, ["contact_name"]),
    # money calculators and markets
    fn("loan_emi", "Calculate the monthly EMI of a loan.", {"principal": I("Loan amount in rupees"), "annual_rate": F("Annual interest rate in percent"), "months": I("Tenure in months")}, ["principal", "annual_rate", "months"]),
    fn("fd_maturity", "Calculate fixed deposit maturity amount.", {"principal": I("Deposit in rupees"), "annual_rate": F("Annual interest rate in percent"), "years": I("Tenure in years")}, ["principal", "annual_rate", "years"]),
    fn("sip_calculator", "Estimate the future value of a monthly SIP.", {"monthly_amount": I("Monthly SIP in rupees"), "expected_return": F("Expected annual return in percent"), "years": I("Years")}, ["monthly_amount", "expected_return", "years"]),
    fn("gold_price", "Today's gold price in a city.", {"city": S("City name in English"), "karat": I("Purity in karat", enum=[22, 24], default=22)}, ["city"]),
    fn("stock_quote", "Latest NSE price for a stock.", {"symbol": S("NSE ticker symbol, e.g. RELIANCE")}, ["symbol"]),
    # shopping
    fn("food_order", "Order food from a restaurant.", {"restaurant": S("Restaurant name"), "item": S("Dish name in English"), "quantity": I("Quantity", default=1)}, ["restaurant", "item"]),
    fn("grocery_order", "Order groceries for home delivery.", {"item": S("Item name in English"), "quantity_kg": F("Quantity in kilograms")}, ["item", "quantity_kg"]),
    fn("track_order", "Track an online order.", {"order_id": S("Order ID")}, ["order_id"]),
]}


def call(name, **args):
    inner = ", ".join(f"{k}={v!r}" for k, v in args.items())
    return f"{name}({inner})"


class Ctx:
    """Per-row random helpers; `today` varies by row."""

    def __init__(self, r: random.Random):
        self.r = r
        self.today = date(2026, 1, 1) + timedelta(days=r.randrange(0, 600))

    def digits(self, n):
        return "".join(self.r.choice("0123456789") for _ in range(n))

    def day(self):
        """(ISO date, English phrase) relative to today, or an absolute date."""
        r, t = self.r, self.today
        kind = r.random()
        if kind < 0.45:
            off, txt = r.choice([(0, "today"), (1, "tomorrow"), (2, "day after tomorrow"), (3, "in three days"), (7, "a week from today")])
            return (t + timedelta(days=off)).isoformat(), txt
        if kind < 0.7:
            wd = r.randrange(7)
            off = (wd - t.weekday()) % 7 or 7
            return (t + timedelta(days=off)).isoformat(), f"next {WEEKDAYS[wd]}" if off == 7 else r.choice([f"this {WEEKDAYS[wd]}", f"on {WEEKDAYS[wd]}"])
        off = r.randrange(4, 60)
        dd = t + timedelta(days=off)
        return dd.isoformat(), r.choice([f"on {dd.day} {MONTHS[dd.month - 1]}", f"on {MONTHS[dd.month - 1]} {dd.day}"])

    def money(self):
        amt, txts = self.r.choice(MONEY)
        return amt, self.r.choice(txts)

    def vehicle(self):
        st = self.r.choice(["BR", "UP", "MH", "DL", "RJ", "MP", "KA", "TN", "WB", "PB"])
        return f"{st}{self.r.randint(1, 40):02d}{self.r.choice('ABCDEFGHJKMNPRSTUVWXYZ')}{self.r.choice('ABCDEFGHJKMNPRSTUVWXYZ')}{self.digits(4)}"


def pick(r, *templates):
    return r.choice(templates)


def make(k, c: Ctx):
    """Return (query, [call strings], [canonical values]) for service k."""
    r = c.r
    c1, c2 = r.sample(CITIES, 2)
    if k == "train_search":
        cls, cls_txt = r.choice([("SL", "sleeper"), ("3A", "3AC"), ("2A", "2AC"), ("1A", "first AC")])
        dt, dtxt = c.day()
        q = pick(r, f"Find {cls_txt} trains from {c1} to {c2} {dtxt}.", f"Are there any {cls_txt} seats from {c1} to {c2} {dtxt}?",
                 f"I need to go from {c1} to {c2} {dtxt}, show me {cls_txt} trains.", f"Show {cls_txt} trains {c1} to {c2} for {dtxt}.")
        return q, [call(k, source=c1, destination=c2, date=dt, travel_class=cls)], [c1, c2, dt, cls]
    if k == "pnr_status":
        p = c.digits(10)
        q = pick(r, f"What is the status of my PNR {p}?", f"Check PNR {p}, is my ticket confirmed?", f"Is PNR {p} still waiting list?")
        return q, [call(k, pnr=p)], [p]
    if k == "train_running_status":
        tn = str(r.randint(12001, 22999))
        dt, dtxt = c.day() if r.random() < 0.4 else (c.today.isoformat(), "today")
        q = pick(r, f"Where is train {tn} running {dtxt}?", f"Is train number {tn} late {dtxt}?", f"Live status of {tn} for {dtxt}.")
        return q, [call(k, train_number=tn, date=dt)], [tn, dt]
    if k == "bus_search":
        dt, dtxt = c.day()
        st = r.choice(["seater", "sleeper"])
        q = pick(r, f"Find a {st} bus from {c1} to {c2} {dtxt}.", f"Any {st} buses {c1} to {c2} {dtxt}?")
        return q, [call(k, source=c1, destination=c2, date=dt, seat_type=st)], [c1, c2, dt, st]
    if k == "flight_search":
        dt, dtxt = c.day()
        n = r.choice([1, 2, 3, 4])
        who = {1: "me", 2: "two people", 3: "three of us", 4: "a family of four"}[n]
        q = pick(r, f"Search flights from {c1} to {c2} {dtxt} for {who}.", f"Cheapest flight {c1} to {c2} {dtxt}, {who}.")
        return q, [call(k, source=c1, destination=c2, date=dt, passengers=n)], [c1, c2, dt, n]
    if k == "cab_book":
        rt = r.choice(["auto", "bike", "mini", "sedan"])
        a, b = r.choice([(f"{c1} railway station", f"{c1} airport"), (f"{c1} bus stand", f"{c1} railway station"),
                         (f"{c1} airport", f"{c1} city centre"), (f"{c1} railway station", f"{c1} district hospital")])
        q = pick(r, f"Book a {rt} from {a} to {b}.", f"Get me a {rt} ride from {a} to {b}.", f"I need a {rt} to {b}, pickup from {a}.")
        return q, [call(k, pickup=a, drop=b, ride_type=rt)], [a, b, rt]
    if k == "metro_card_recharge":
        cn, (amt, atxt) = c.digits(12), r.choice([(100, "100 rupees"), (200, "Rs 200"), (500, "500 rupees")])
        q = pick(r, f"Recharge my metro card {cn} with {atxt}.", f"Add {atxt} to metro card {cn}.")
        return q, [call(k, card_number=cn, amount=amt)], [cn, amt]
    if k == "fastag_recharge":
        v, (amt, atxt) = c.vehicle(), r.choice([(500, "500 rupees"), (1000, "1,000 rupees"), (2000, "Rs 2000")])
        q = pick(r, f"Recharge FASTag for {v} with {atxt}.", f"Put {atxt} in the FASTag of my car {v}.")
        return q, [call(k, vehicle_number=v, amount=amt)], [v, amt]
    if k == "upi_send":
        amt, atxt = c.money()
        rel, name = r.choice([(n, n) for n in NAMES] + RELATIONS)
        note = r.choice(["rent", "school fees", "groceries", "medicine", "loan repayment", "electricity"])
        q = pick(r, f"Send {atxt} to {rel} on UPI for {note}.", f"Pay {rel} {atxt} for {note} via UPI.", f"UPI {atxt} to {rel}, note {note}.")
        return q, [call(k, payee=name, amount=amt, note=note)], [name, amt, note]
    if k == "upi_request":
        amt, atxt = c.money()
        name, note = r.choice(NAMES), r.choice(["dinner", "rent share", "trip", "tuition"])
        q = pick(r, f"Ask {name} to pay me {atxt} for {note} on UPI.", f"Send a UPI request of {atxt} to {name} for the {note}.")
        return q, [call(k, payer=name, amount=amt, note=note)], [name, amt, note]
    if k == "bank_transfer":
        amt, atxt = c.money()
        acc, ifsc = c.digits(r.choice([11, 12, 14])), r.choice(IFSC)
        q = pick(r, f"Transfer {atxt} to account {acc}, IFSC {ifsc}.", f"Send {atxt} by NEFT to account number {acc} with IFSC {ifsc}.",
                 f"IMPS {atxt} to {acc}, IFSC code {ifsc}.")
        return q, [call(k, account_number=acc, ifsc=ifsc, amount=amt)], [acc, ifsc, amt]
    if k == "check_balance":
        t = r.choice(["savings", "current", "salary"])
        q = pick(r, f"How much money is in my {t} account?", f"Check my {t} account balance.", f"What's the balance in my {t} account?")
        return q, [call(k, account_type=t)], [t]
    if k == "mini_statement":
        n = r.choice([3, 5, 10])
        q = pick(r, f"Show my last {n} transactions.", f"Give me a mini statement of the last {n} transactions.")
        return q, [call(k, count=n)], [n]
    if k == "credit_card_bill_pay":
        l4, (amt, atxt) = c.digits(4), c.money()
        q = pick(r, f"Pay {atxt} towards my credit card ending {l4}.", f"Pay the credit card bill for card {l4}, {atxt}.")
        return q, [call(k, card_last4=l4, amount=amt)], [l4, amt]
    if k == "block_card":
        l4, t = c.digits(4), r.choice(["debit", "credit"])
        q = pick(r, f"I lost my {t} card ending {l4}, block it now.", f"Block {t} card {l4}, it was stolen.")
        return q, [call(k, card_last4=l4, card_type=t)], [l4, t]
    if k == "electricity_bill_pay":
        cn, board = c.digits(9), r.choice(["SBPDCL", "NBPDCL", "MSEDCL", "UPPCL", "BESCOM", "TNEB"])
        amt, atxt = r.choice(SMALL_MONEY)
        q = pick(r, f"Pay my {board} electricity bill of {atxt}, consumer number {cn}.", f"Electricity bill {atxt}, {board}, consumer no {cn}, please pay.")
        return q, [call(k, consumer_number=cn, board=board, amount=amt)], [cn, board, amt]
    if k == "water_bill_pay":
        cid, (amt, atxt) = "W" + c.digits(8), r.choice(SMALL_MONEY)
        q = pick(r, f"Pay the {c1} water bill of {atxt} for connection {cid}.", f"Water bill for connection {cid} in {c1}, pay {atxt}.")
        return q, [call(k, connection_id=cid, city=c1, amount=amt)], [cid, c1, amt]
    if k == "mobile_recharge":
        m, (amt, atxt) = r.choice("6789") + c.digits(9), r.choice(SMALL_MONEY[:5])
        q = pick(r, f"Recharge {m} with {atxt}.", f"Do a {atxt} recharge on {m}.", f"Put {atxt} on mobile number {m}.")
        return q, [call(k, mobile=m, amount=amt)], [m, amt]
    if k == "dth_recharge":
        sid, op = c.digits(10), r.choice(["Tata Play", "Airtel DTH", "Dish TV", "Sun Direct"])
        amt, atxt = r.choice(SMALL_MONEY)
        q = pick(r, f"Recharge my {op} connection {sid} with {atxt}.", f"{op} recharge {atxt}, subscriber ID {sid}.")
        return q, [call(k, subscriber_id=sid, operator=op, amount=amt)], [sid, op, amt]
    if k == "gas_cylinder_book":
        cid, prov = c.digits(8), r.choice(["Indane", "HP Gas", "Bharat Gas"])
        q = pick(r, f"Book a {prov} cylinder, consumer ID {cid}.", f"Gas is finished, book {prov} refill for {cid}.", f"Order an LPG refill from {prov}, my ID is {cid}.")
        return q, [call(k, consumer_id=cid, provider=prov)], [cid, prov]
    if k == "broadband_bill_pay":
        aid, prov = c.digits(10), r.choice(["JioFiber", "Airtel Xstream", "BSNL"])
        amt, atxt = r.choice(SMALL_MONEY)
        q = pick(r, f"Pay my {prov} broadband bill of {atxt}, account {aid}.", f"Wifi bill {atxt} for {prov} account {aid}, pay it.")
        return q, [call(k, account_id=aid, provider=prov, amount=amt)], [aid, prov, amt]
    if k == "ration_card_status":
        st = r.choice(STATES)
        rc = st[:2].upper() + c.digits(10)
        q = pick(r, f"How much ration will I get this month on card {rc}? I live in {st}.", f"Check ration card {rc} status in {st}.")
        return q, [call(k, ration_card_number=rc, state=st)], [rc, st]
    if k == "digilocker_fetch":
        doc, txt = r.choice([("pan", "PAN card"), ("aadhaar", "Aadhaar"), ("driving_licence", "driving licence"),
                             ("class_10_marksheet", "class 10 marksheet"), ("class_12_marksheet", "12th marksheet"), ("vehicle_rc", "bike RC")])
        q = pick(r, f"Get my {txt} from DigiLocker.", f"Download my {txt} from DigiLocker.", f"I need my {txt}, fetch it.")
        return q, [call(k, document=doc)], [doc]
    if k == "pan_aadhaar_link_status":
        pan = "".join(r.choice("ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(3)) + "P" + r.choice("ABCDEFGHKLMNPRSTVY") + c.digits(4) + r.choice("ABCDEFGHJKLMNPQRSTUVWXYZ")
        q = pick(r, f"Is my PAN {pan} linked with Aadhaar?", f"Check PAN-Aadhaar link status for {pan}.")
        return q, [call(k, pan=pan)], [pan]
    if k == "epf_balance":
        uan = "10" + c.digits(10)
        q = pick(r, f"What is my PF balance? UAN {uan}.", f"Check EPF balance for UAN {uan}.")
        return q, [call(k, uan=uan)], [uan]
    if k == "vehicle_challan_check":
        v = c.vehicle()
        q = pick(r, f"Any traffic challan on {v}?", f"Check pending challans for vehicle {v}.")
        return q, [call(k, vehicle_number=v)], [v]
    if k == "passport_appointment":
        dt, dtxt = c.day()
        q = pick(r, f"Find a passport appointment in {c1} {dtxt}.", f"Are passport slots open in {c1} {dtxt}?")
        return q, [call(k, city=c1, date=dt)], [c1, dt]
    if k == "property_tax_pay":
        pid, (amt, atxt) = f"PT{c.digits(7)}", c.money()
        q = pick(r, f"Pay {atxt} property tax in {c1} for property {pid}.", f"House tax for {pid} in {c1}, pay {atxt}.")
        return q, [call(k, property_id=pid, city=c1, amount=amt)], [pid, c1, amt]
    if k == "pension_status":
        st, bid = r.choice(STATES), c.digits(9)
        q = pick(r, f"Has my mother's pension come? Beneficiary ID {bid}, {st}.", f"Check old age pension status for {bid} in {st}.")
        return q, [call(k, beneficiary_id=bid, state=st)], [bid, st]
    if k == "weather_forecast":
        dt, dtxt = c.day()
        q = pick(r, f"Will it rain in {c1} {dtxt}?", f"What's the weather in {c1} {dtxt}?", f"How hot will {c1} be {dtxt}?", f"{c1} weather for {dtxt}.")
        return q, [call(k, city=c1, date=dt)], [c1, dt]
    if k == "pincode_lookup":
        pin = r.choice(["823001", "800001", "411001", "226001", "302001", "462001", "834001", "781001", "682001", "110001"])
        q = pick(r, f"Which post office has PIN code {pin}?", f"Which district is pincode {pin}?")
        return q, [call(k, pincode=pin)], [pin]
    if k == "set_reminder":
        dt, dtxt = c.day()
        t, ttxt = r.choice(TIMES)
        what = r.choice(["pay the milk bill", "call the gas agency", "take medicine", "collect the parcel", "pay school fees", "renew the bike insurance"])
        q = pick(r, f"Remind me {dtxt} at {ttxt} to {what}.", f"Set a reminder to {what} {dtxt} at {ttxt}.")
        return q, [call(k, text=what, date=dt, time=t)], [what, dt, t]
    if k == "set_alarm":
        t, ttxt = r.choice(TIMES)
        label = r.choice(["", "office", "gym", "train"])
        q = f"Set an alarm for {ttxt}." if not label else pick(r, f"Set an alarm for {ttxt} for {label}.", f"Wake me at {ttxt}, label it {label}.")
        return q, [call(k, time=t, label=label) if label else call(k, time=t)], [t] + ([label] if label else [])
    if k == "send_sms":
        m = r.choice("6789") + c.digits(9)
        msg = r.choice(["I will reach by 8", "Call me when you are free", "The meeting is cancelled", "Please send the documents"])
        q = pick(r, f"Send an SMS to {m} saying {msg}.", f"Text {m}: {msg}.")
        return q, [call(k, mobile=m, message=msg)], [m, msg]
    if k == "call_contact":
        rel, name = r.choice([(n, n) for n in NAMES[:8]] + RELATIONS)
        q = pick(r, f"Call {rel}.", f"Phone {rel} please.", f"Make a call to {rel}.")
        return q, [call(k, contact_name=name)], [name]
    if k == "loan_emi":
        amt, atxt = c.money()
        rate, months = r.choice([8.5, 9.25, 10.0, 12.0, 14.5]), r.choice([12, 24, 36, 60, 120, 240])
        mt = f"{months // 12} years" if months % 12 == 0 and months > 12 and r.random() < 0.6 else f"{months} months"
        q = pick(r, f"What will be the EMI on a loan of {atxt} at {rate} percent for {mt}?", f"EMI for {atxt} loan, {rate}% interest, {mt}?")
        return q, [call(k, principal=amt, annual_rate=rate, months=months)], [amt, rate, months]
    if k == "fd_maturity":
        amt, atxt = c.money()
        rate, yrs = r.choice([6.5, 7.0, 7.25, 7.5]), r.choice([1, 2, 3, 5])
        q = pick(r, f"If I put {atxt} in an FD at {rate}% for {yrs} years, how much will I get?", f"FD maturity for {atxt}, {rate} percent, {yrs} years.")
        return q, [call(k, principal=amt, annual_rate=rate, years=yrs)], [amt, rate, yrs]
    if k == "sip_calculator":
        amt, atxt = r.choice([(500, "500 rupees"), (2000, "2,000 rupees"), (5000, "5 thousand rupees"), (10000, "10,000 rupees")])
        ret, yrs = r.choice([10.0, 12.0, 15.0]), r.choice([5, 10, 15, 20])
        q = pick(r, f"If I do a SIP of {atxt} a month for {yrs} years at {ret}% return, what will I have?", f"SIP {atxt} monthly, {yrs} years, {ret} percent, final value?")
        return q, [call(k, monthly_amount=amt, expected_return=ret, years=yrs)], [amt, ret, yrs]
    if k == "gold_price":
        kt = r.choice([22, 24])
        q = pick(r, f"What is the {kt} carat gold rate in {c1} today?", f"Gold price in {c1}, {kt} karat.")
        return q, [call(k, city=c1, karat=kt)], [c1, kt]
    if k == "stock_quote":
        sym, nm = r.choice([("RELIANCE", "Reliance"), ("TCS", "TCS"), ("INFY", "Infosys"), ("SBIN", "SBI"), ("TATAMOTORS", "Tata Motors"), ("ITC", "ITC")])
        q = pick(r, f"What is the share price of {nm}?", f"How is {nm} stock doing right now?")
        return q, [call(k, symbol=sym)], [sym]
    if k == "food_order":
        rest = r.choice(["Haldiram's", "Bikanervala", "Saravana Bhavan", "Paradise Biryani", "Domino's", "a nearby dhaba"])
        item, n = r.choice(["paneer butter masala", "masala dosa", "chicken biryani", "chole bhature", "veg thali", "pizza"]), r.choice([1, 2, 3])
        q = pick(r, f"Order {n} {item} from {rest}.", f"Get me {n} plates of {item} from {rest}.")
        return q, [call(k, restaurant=rest, item=item, quantity=n)], [rest, item, n]
    if k == "grocery_order":
        item, kg, kgtxt = *r.choice([("rice", 5.0, "5 kg"), ("atta", 10.0, "10 kilo"), ("sugar", 2.0, "2 kg"), ("onions", 1.0, "1 kg"), ("toor dal", 0.5, "half a kilo"), ("potatoes", 3.0, "3 kilos")]),
        q = pick(r, f"Order {kgtxt} of {item}.", f"I need {kgtxt} {item} delivered home.")
        return q, [call(k, item=item, quantity_kg=kg)], [item, kg]
    if k == "track_order":
        oid = r.choice(["OD", "AMZ", "FK"]) + c.digits(10)
        q = pick(r, f"Where is my order {oid}?", f"Track order {oid}, when will it come?")
        return q, [call(k, order_id=oid)], [oid]
    raise KeyError(k)


IRRELEVANT = ["Tell me a joke about cricket.", "Who wrote the national anthem of India?", "What is 15 percent of 240?",
              "Explain what GST is in simple words.", "How do I make masala chai?", "Who won the 2011 cricket world cup?",
              "What is the capital of Odisha?", "Write a short birthday wish for my sister.", "Why is the sky blue?",
              "How many days are there in a leap year?", "What does UPI stand for?", "Suggest a name for my new puppy.",
              "What is the difference between a lakh and a crore?", "Tell me a story about a clever crow.",
              "How do I improve my handwriting?", "What should I cook for dinner tonight?", "Is it healthy to drink warm water in the morning?",
              "Thanks, that was helpful.", "Good morning!", "Who is the current chief justice of India?",
              "How far is the moon from the earth?", "Explain photosynthesis to a class 6 student.", "What is the meaning of 'jugaad'?",
              "Can you recommend a good Hindi movie?", "How do I tie a saree?", "What's 12 times 17?"]
REFUSAL = "I cannot do this with the available functions."
FOODS = ["litti chokha", "poha", "dhokla", "idli", "rajma chawal", "biryani", "momos", "vada pav", "sambar", "kheer"]
FESTIVALS = ["Diwali", "Holi", "Chhath", "Eid", "Pongal", "Onam", "Durga Puja", "Lohri", "Baisakhi", "Christmas"]
CHITCHAT_T = ["What is {city} famous for?", "What is the capital of {state}?", "How do I make {food} at home?",
              "Why do people celebrate {fest}?", "Tell me a fun fact about {city}.", "Which language is spoken most in {state}?",
              "Is {food} healthy for breakfast?", "Write a two-line wish for {fest}.", "What is the history of {city}?",
              "Which is bigger, {city} or {city2}?", "Give me tips to study for my class {n} exams.", "What is {n} times {m}?"]


def chitchat(r):
    if r.random() < 0.3:
        return r.choice(IRRELEVANT)
    c1, c2 = r.sample(CITIES, 2)
    return r.choice(CHITCHAT_T).format(city=c1, city2=c2, state=r.choice(STATES), food=r.choice(FOODS),
                                       fest=r.choice(FESTIVALS), n=r.randint(6, 12), m=r.randint(11, 29))


def rename(name, r):
    """Surface-form variant of a function name, so the model reads the docs instead of memorising names."""
    style = r.randrange(3)
    if style == 0:
        p = name.split("_")
        return p[0] + "".join(w.title() for w in p[1:])
    if style == 1:
        return r.choice(["india_services", "bharat_api", "citizen", "pay", "utils"]) + "." + name
    return r.choice(["get_", "do_", "run_"]) + name if not name.startswith(("get_", "set_")) else name + "_v2"


def build(n, seed=0, irrelevance_frac=0.20, parallel_frac=0.07, rename_frac=0.25, max_repeat=3):
    r = random.Random(seed)
    rows, seen, qcount = [], set(), Counter()
    names = list(FUNCS)
    while len(rows) < n:
        c = Ctx(r)
        u = r.random()
        if u < irrelevance_frac / 2:  # general chit-chat
            svc, q, calls, vals = "irrelevance", chitchat(r), [], []
            tools = r.sample(names, r.choice([1, 2, 3]))
        elif u < irrelevance_frac:  # hard negative: a real request, but its function is not offered
            k = r.choice(names)
            q, _, _ = make(k, c)
            svc, calls, vals = "irrelevance_hard", [], []
            tools = r.sample([x for x in names if x != k], r.choice([1, 2, 3]))
        elif u < irrelevance_frac + parallel_frac:  # two calls in one request
            k1, k2 = r.sample(names, 2) if r.random() < 0.5 else [r.choice(names)] * 2
            q1, c1, v1 = make(k1, c)
            q2, c2, v2 = make(k2, c)
            if c1 == c2:
                continue
            q = q1.rstrip(".?!") + r.choice([", and also ", ". Also, ", " and "]) + q2[0].lower() + q2[1:]
            svc, calls, vals = "parallel", c1 + c2, v1 + v2
            tools = sorted({k1, k2} | set(r.sample(names, r.choice([0, 1, 2]))))
        else:
            k = r.choice(names)
            q, calls, vals = make(k, c)
            svc = k
            tools = [k] + r.sample([x for x in names if x != k], r.choice([0, 1, 2, 3]))
        r.shuffle(tools)
        key = (q, tuple(sorted(tools)))
        if key in seen or qcount[q] >= max_repeat:  # cap repeats of the same English query
            continue
        seen.add(key)
        qcount[q] += 1
        docs = [json.loads(json.dumps(FUNCS[t])) for t in tools]
        if r.random() < rename_frac:
            mapping = {t: rename(t, r) for t in tools}
            for d_ in docs:
                d_["name"] = mapping[d_["name"]]
            calls = [mapping[cl.split("(")[0]] + cl[cl.index("("):] for cl in calls]
        comp = "[" + ", ".join(calls) + "]" if calls else REFUSAL
        rows.append({"row_id": f"seed_{len(rows):05d}", "service": svc, "query": q,
                     "functions": json.dumps(docs, ensure_ascii=False), "completion": comp,
                     "today": c.today.isoformat(), "values": json.dumps(vals, ensure_ascii=False)})
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=200)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="data/seed_pilot.csv")
    p.add_argument("--irrelevance-frac", type=float, default=0.20, help="nominal; repeat caps push the realised share lower")
    p.add_argument("--parallel-frac", type=float, default=0.07)
    a = p.parse_args()
    rows = build(a.rows, a.seed, irrelevance_frac=a.irrelevance_frac, parallel_frac=a.parallel_frac)
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cnt = Counter(x["service"] for x in rows)
    print(len(rows), "rows ->", a.out, "| functions:", len(FUNCS), "| unique queries:", len({x["query"] for x in rows}))
    print({k: cnt[k] for k in ("irrelevance", "irrelevance_hard", "parallel")}, "| single-call services:", len(cnt) - 3)
