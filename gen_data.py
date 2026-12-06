"""Build the English seed rows for Kaho-Karo (pilot: 200 rows).

Each row = one request to an Indian service + the canonical call list in BFCL prompt-mode syntax.
Values in the completion are canonical (English place names, ISO dates, plain integers for rupees),
so after Expand translates the `query` column the model must learn to map "पुणे"/"kal"/"2 lakh" back.

Columns written:
  row_id, service, query (EN, the only column Expand should translate), functions (JSON tool docs),
  completion (target), today (anchor date used for relative dates), values (JSON list of canonical values to audit)

  python gen_data.py --rows 200 --out data/seed_pilot.csv
"""
import argparse, csv, json, random
from datetime import date, timedelta

TODAY = date(2026, 12, 7)
CITIES = ["Pune", "Gaya", "Patna", "Lucknow", "Jaipur", "Bhopal", "Indore", "Nagpur", "Varanasi", "Kolkata",
          "Chennai", "Hyderabad", "Bengaluru", "Ahmedabad", "Surat", "Kanpur", "Ranchi", "Guwahati", "Kochi", "Delhi"]
NAMES = ["Sunita Devi", "Ramesh Kumar", "Priya Sharma", "Anil Yadav", "Meena Kumari", "Suresh Patel", "Kavita Singh",
         "Mohammed Irfan", "Lakshmi Iyer", "Arjun Reddy"]
BANKS_IFSC = ["SBIN0001234", "PUNB0456700", "HDFC0002345", "BARB0GAYAXX", "ICIC0006789"]
MONEY = [(500, "500 rupees"), (1200, "1,200 rupees"), (2500, "2,500 rupees"), (15000, "15 thousand rupees"),
         (50000, "50 thousand rupees"), (100000, "1 lakh rupees"), (250000, "2.5 lakh rupees"), (1500000, "15 lakh rupees")]
DAYS = [(0, "today"), (1, "tomorrow"), (2, "day after tomorrow"), (7, "next week same day")]


def fn(name, desc, props, required):
    return {"name": name, "description": desc,
            "parameters": {"type": "dict", "required": required, "properties": props}}


S = lambda d, **kw: {"type": "string", "description": d, **kw}
I = lambda d: {"type": "integer", "description": d}

FUNCS = {
    "train_search": fn("train_search", "Search trains between two stations on a date.",
                       {"source": S("Source city in English"), "destination": S("Destination city in English"),
                        "date": S("Journey date, YYYY-MM-DD"), "travel_class": S("Class", enum=["SL", "3A", "2A", "1A"], default="SL")},
                       ["source", "destination", "date"]),
    "pnr_status": fn("pnr_status", "Get the status of a train booking by its 10-digit PNR.", {"pnr": S("10-digit PNR number")}, ["pnr"]),
    "upi_send": fn("upi_send", "Send money over UPI.",
                   {"payee": S("Payee name or UPI ID"), "amount": I("Amount in rupees, plain integer"), "note": S("Optional note", default="")},
                   ["payee", "amount"]),
    "bank_transfer": fn("bank_transfer", "Transfer money to a bank account via NEFT/IMPS.",
                        {"account_number": S("Beneficiary account number"), "ifsc": S("11-character IFSC code"), "amount": I("Amount in rupees")},
                        ["account_number", "ifsc", "amount"]),
    "weather_forecast": fn("weather_forecast", "Weather forecast for a city on a date.",
                           {"city": S("City name in English"), "date": S("YYYY-MM-DD")}, ["city", "date"]),
    "electricity_bill_pay": fn("electricity_bill_pay", "Pay an electricity bill.",
                               {"consumer_number": S("Consumer number on the bill"), "board": S("Electricity board code, e.g. SBPDCL, MSEDCL"), "amount": I("Amount in rupees")},
                               ["consumer_number", "board", "amount"]),
    "mobile_recharge": fn("mobile_recharge", "Recharge a prepaid mobile number.",
                          {"mobile": S("10-digit mobile number"), "amount": I("Recharge amount in rupees")}, ["mobile", "amount"]),
    "ration_card_status": fn("ration_card_status", "Check ration card status and monthly entitlement.",
                             {"ration_card_number": S("Ration card number"), "state": S("State name in English")}, ["ration_card_number", "state"]),
    "digilocker_fetch": fn("digilocker_fetch", "Fetch a document from DigiLocker.",
                           {"document": S("Document type", enum=["aadhaar", "pan", "driving_licence", "class_10_marksheet", "vehicle_rc"])}, ["document"]),
    "cab_book": fn("cab_book", "Book a cab.",
                   {"pickup": S("Pickup place"), "drop": S("Drop place"), "ride_type": S("Ride type", enum=["auto", "mini", "sedan"], default="mini")},
                   ["pickup", "drop"]),
    "pincode_lookup": fn("pincode_lookup", "Find the post office and district for a 6-digit PIN code.", {"pincode": S("6-digit PIN code")}, ["pincode"]),
    "set_reminder": fn("set_reminder", "Set a reminder.",
                       {"text": S("What to remind, in English"), "date": S("YYYY-MM-DD"), "time": S("24-hour HH:MM")}, ["text", "date", "time"]),
    "gas_cylinder_book": fn("gas_cylinder_book", "Book an LPG refill.",
                            {"consumer_id": S("LPG consumer ID"), "provider": S("Provider", enum=["Indane", "HP Gas", "Bharat Gas"])}, ["consumer_id", "provider"]),
    "loan_emi": fn("loan_emi", "Calculate the monthly EMI of a loan.",
                   {"principal": I("Loan amount in rupees"), "annual_rate": {"type": "float", "description": "Annual interest rate in percent"}, "months": I("Tenure in months")},
                   ["principal", "annual_rate", "months"]),
}
TIMES = [("07:00", "7 in the morning"), ("09:30", "9:30 in the morning"), ("14:00", "2 in the afternoon"),
         ("18:00", "6 in the evening"), ("21:00", "9 at night")]


def call(name, **args):
    inner = ", ".join(f"{k}={v!r}" for k, v in args.items())
    return f"[{name}({inner})]"


def d(offset):
    return (TODAY + timedelta(days=offset)).isoformat()


def make(r: random.Random):
    """Return (service, query, completion, values, extra_tool_names)."""
    k = r.choice(list(FUNCS))
    c1, c2 = r.sample(CITIES, 2)
    off, off_txt = r.choice(DAYS)
    amt, amt_txt = r.choice(MONEY)
    name = r.choice(NAMES)
    digits = lambda n: "".join(r.choice("0123456789") for _ in range(n))
    if k == "train_search":
        cls = r.choice(["SL", "3A", "2A"])
        cls_txt = {"SL": "sleeper", "3A": "3AC", "2A": "2AC"}[cls]
        return k, f"Find {cls_txt} trains from {c1} to {c2} {off_txt}.", call(k, source=c1, destination=c2, date=d(off), travel_class=cls), [c1, c2, d(off), cls]
    if k == "pnr_status":
        p = digits(10)
        return k, f"What is the status of my PNR {p}?", call(k, pnr=p), [p]
    if k == "upi_send":
        return k, f"Send {amt_txt} to {name} on UPI for rent.", call(k, payee=name, amount=amt, note="rent"), [name, amt, "rent"]
    if k == "bank_transfer":
        acc, ifsc = digits(11), r.choice(BANKS_IFSC)
        return k, f"Transfer {amt_txt} to account {acc}, IFSC {ifsc}.", call(k, account_number=acc, ifsc=ifsc, amount=amt), [acc, ifsc, amt]
    if k == "weather_forecast":
        return k, f"Will it rain in {c1} {off_txt}?", call(k, city=c1, date=d(off)), [c1, d(off)]
    if k == "electricity_bill_pay":
        cn, board = digits(9), r.choice(["SBPDCL", "MSEDCL", "UPPCL"])
        a = r.choice([840, 1260, 2310])
        return k, f"Pay my {board} electricity bill of {a} rupees, consumer number {cn}.", call(k, consumer_number=cn, board=board, amount=a), [cn, board, a]
    if k == "mobile_recharge":
        m, a = "9" + digits(9), r.choice([199, 299, 719])
        return k, f"Recharge {m} with {a} rupees.", call(k, mobile=m, amount=a), [m, a]
    if k == "ration_card_status":
        rc, st = "BR" + digits(10), r.choice(["Bihar", "Uttar Pradesh", "Madhya Pradesh"])
        return k, f"How much ration will I get this month on card {rc}? I live in {st}.", call(k, ration_card_number=rc, state=st), [rc, st]
    if k == "digilocker_fetch":
        doc, txt = r.choice([("pan", "PAN card"), ("aadhaar", "Aadhaar"), ("class_10_marksheet", "class 10 marksheet"), ("vehicle_rc", "bike RC")])
        return k, f"Get my {txt} from DigiLocker.", call(k, document=doc), [doc]
    if k == "cab_book":
        rt = r.choice(["auto", "sedan"])
        return k, f"Book an {rt} from {c1} railway station to {c1} airport.", call(k, pickup=f"{c1} railway station", drop=f"{c1} airport", ride_type=rt), [f"{c1} railway station", f"{c1} airport", rt]
    if k == "pincode_lookup":
        pin = r.choice(["823001", "800001", "411001", "226001", "302001"])
        return k, f"Which post office has PIN code {pin}?", call(k, pincode=pin), [pin]
    if k == "set_reminder":
        t, t_txt = r.choice(TIMES)
        what = r.choice(["pay the milk bill", "call the gas agency", "take medicine", "collect the parcel"])
        return k, f"Remind me {off_txt} at {t_txt} to {what}.", call(k, text=what, date=d(off), time=t), [what, d(off), t]
    if k == "gas_cylinder_book":
        cid, prov = digits(8), r.choice(["Indane", "HP Gas", "Bharat Gas"])
        return k, f"Book a {prov} cylinder, consumer ID {cid}.", call(k, consumer_id=cid, provider=prov), [cid, prov]
    if k == "loan_emi":
        rate, months = r.choice([8.5, 10.0, 12.0]), r.choice([12, 24, 60])
        return k, f"What will be the EMI on a loan of {amt_txt} at {rate} percent for {months} months?", call(k, principal=amt, annual_rate=rate, months=months), [amt, rate, months]


IRRELEVANT = ["Tell me a joke about cricket.", "Who wrote the national anthem of India?", "What is 15 percent of 240?",
              "Explain what GST is in simple words.", "Translate 'thank you' into Tamil.", "How do I make masala chai?"]
REFUSAL = "I cannot do this with the available functions."


def build(n, seed=0, irrelevance_frac=0.10):
    r = random.Random(seed)
    rows, seen = [], set()
    while len(rows) < n:
        irr = r.random() < irrelevance_frac
        if irr:
            q = r.choice(IRRELEVANT)
            tools = r.sample(list(FUNCS), 3)
            comp, vals, svc = REFUSAL, [], "irrelevance"
        else:
            svc, q, comp, vals = make(r)
            distractors = r.sample([f for f in FUNCS if f != svc], r.choice([0, 1, 2, 3]))
            tools = [svc] + distractors
            r.shuffle(tools)
        if (q, tuple(sorted(tools))) in seen:
            continue
        seen.add((q, tuple(sorted(tools))))
        rows.append({"row_id": f"seed_{len(rows):05d}", "service": svc, "query": q,
                     "functions": json.dumps([FUNCS[t] for t in tools], ensure_ascii=False),
                     "completion": comp, "today": TODAY.isoformat(), "values": json.dumps(vals, ensure_ascii=False)})
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=200)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="data/seed_pilot.csv")
    a = p.parse_args()
    rows = build(a.rows, a.seed)
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), "rows ->", a.out)
    print(Counter(x["service"] for x in rows).most_common())
