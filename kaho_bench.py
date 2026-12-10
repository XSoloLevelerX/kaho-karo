"""Kaho-Bench: 150 held-out Indic tool-calling requests on service families never seen in training
(health, agriculture, education). Colloquial romanized and code-mixed text, the way people type on phones.

Provenance (say this in the README): items drafted by Claude (an LLM) in a colloquial style and to be
spot-checked by Amartya; NOT collected from real users and NOT machine-translated from the training data.
None of the 13 functions below appear in gen_data.py.

Writes BFCL layout so eval.py scores it with the official checker:
  data/kaho_bench/BFCL_v2_live_{simple,multiple,parallel,parallel_multiple,irrelevance}.json
  data/kaho_bench/possible_answer/BFCL_v2_live_{...}.json
Every item carries `today` (2026-12-14, a Monday) and `lang`.

  python kaho_bench.py          # build + self-check
"""
import json, random
from collections import Counter
from pathlib import Path

OUT = Path(__file__).parent / "data" / "kaho_bench"
TODAY = "2026-12-14"  # Monday. kal=12-15, parso=12-16, Fri=12-18, agle Somvar=12-21


def fn(name, desc, props, required):
    return {"name": name, "description": desc, "parameters": {"type": "dict", "required": required, "properties": props}}


S = lambda d, **kw: {"type": "string", "description": d, **kw}
I = lambda d, **kw: {"type": "integer", "description": d, **kw}
DATE = S("Date, YYYY-MM-DD")

FUNCS = {f["name"]: f for f in [
    fn("book_doctor_appointment", "Book an OPD appointment at a hospital.",
       {"hospital": S("Hospital name in English"), "department": S("Department", enum=["general", "cardiology", "orthopaedics", "gynaecology", "paediatrics", "dermatology", "ent", "eye"]),
        "date": DATE, "patient_name": S("Patient name", default="")}, ["hospital", "department", "date"]),
    fn("order_medicine", "Order medicine from a pharmacy for home delivery.",
       {"medicine": S("Medicine name in English"), "quantity": I("Number of strips or bottles"), "pincode": S("6-digit delivery PIN code")}, ["medicine", "quantity", "pincode"]),
    fn("call_ambulance", "Call an ambulance (108) to an address.",
       {"pickup": S("Pickup address or landmark"), "emergency_type": S("Emergency type", enum=["accident", "pregnancy", "heart", "breathing", "other"])}, ["pickup", "emergency_type"]),
    fn("find_blood_bank", "Find blood banks with stock of a blood group in a city.",
       {"city": S("City name in English"), "blood_group": S("Blood group", enum=["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"])}, ["city", "blood_group"]),
    fn("ayushman_card_status", "Check Ayushman Bharat (PM-JAY) card status.", {"beneficiary_id": S("PM-JAY beneficiary ID")}, ["beneficiary_id"]),
    fn("vaccination_slots", "Find free vaccination slots near a PIN code.",
       {"pincode": S("6-digit PIN code"), "vaccine": S("Vaccine", enum=["polio", "measles", "hpv", "covid", "tetanus", "hepatitis_b"]), "date": DATE}, ["pincode", "vaccine", "date"]),
    fn("mandi_price", "Get the wholesale mandi price of a crop.",
       {"commodity": S("Crop name in English"), "market": S("Mandi or city name in English"), "date": S("YYYY-MM-DD", default="")}, ["commodity", "market"]),
    fn("pm_kisan_status", "Check PM-Kisan instalment status.", {"registration_number": S("PM-Kisan registration number")}, ["registration_number"]),
    fn("soil_health_card", "Get the soil health card report for a farmer.", {"farmer_id": S("Farmer ID"), "state": S("State name in English")}, ["farmer_id", "state"]),
    fn("crop_insurance_claim", "File a crop insurance (PMFBY) claim.",
       {"policy_number": S("PMFBY policy number"), "crop": S("Crop name in English"), "loss_reason": S("Reason", enum=["flood", "drought", "hailstorm", "pest", "unseasonal_rain"])},
       ["policy_number", "crop", "loss_reason"]),
    fn("book_tractor", "Rent a tractor through the custom hiring centre.",
       {"village": S("Village name"), "hours": I("Number of hours"), "date": DATE}, ["village", "hours", "date"]),
    fn("exam_result", "Get a board exam result.",
       {"board": S("Board", enum=["CBSE", "BSEB", "UPMSP", "MSBSHSE", "WBBSE", "TNDGE"]), "class_level": I("Class", enum=[10, 12]), "roll_number": S("Roll number")},
       ["board", "class_level", "roll_number"]),
    fn("scholarship_status", "Check a state scholarship application.", {"application_id": S("Application ID"), "state": S("State name in English")}, ["application_id", "state"]),
]}

# (lang, query, [(function, {param: [acceptable values]})])  -- unlisted optional params get ["", default]
CALLS = [
    # --- health: book_doctor_appointment
    ("hi-Latn", "AIIMS Patna me kal ke liye haddi wale doctor ka appointment book kar do", [("book_doctor_appointment", {"hospital": ["AIIMS Patna", "AIIMS"], "department": ["orthopaedics"], "date": ["2026-12-15"]})]),
    ("hi-Latn", "mummy ke liye PMCH me aankh ka checkup chahiye parso, naam Sunita Devi", [("book_doctor_appointment", {"hospital": ["PMCH", "Patna Medical College Hospital"], "department": ["eye"], "date": ["2026-12-16"], "patient_name": ["Sunita Devi"]})]),
    ("hi-Deva", "सफदरजंग अस्पताल में बच्चे के डॉक्टर का appointment चाहिए शुक्रवार को", [("book_doctor_appointment", {"hospital": ["Safdarjung Hospital", "Safdarjung"], "department": ["paediatrics"], "date": ["2026-12-18"]})]),
    ("hi-Latn", "bhai KGMU Lucknow me dil ke doctor ko dikhana hai agle Somvar", [("book_doctor_appointment", {"hospital": ["KGMU", "KGMU Lucknow", "King George's Medical University"], "department": ["cardiology"], "date": ["2026-12-21"]})]),
    ("hi-Deva", "मेरी wife के लिए gynae OPD book करो कल, Lady Hardinge Hospital", [("book_doctor_appointment", {"hospital": ["Lady Hardinge Hospital", "Lady Hardinge Medical College", "Lady Hardinge"], "department": ["gynaecology"], "date": ["2026-12-15"]})]),
    ("hi-Latn", "skin pe allergy ho gayi hai, SMS hospital Jaipur me aaj ka slot dekh lo", [("book_doctor_appointment", {"hospital": ["SMS Hospital", "SMS Hospital Jaipur", "Sawai Man Singh Hospital"], "department": ["dermatology"], "date": ["2026-12-14"]})]),
    ("hi-Latn", "kaan me dard hai, Apollo Chennai me ENT ka appointment 18 tareek ko", [("book_doctor_appointment", {"hospital": ["Apollo Chennai", "Apollo Hospital", "Apollo Hospitals Chennai", "Apollo"], "department": ["ent"], "date": ["2026-12-18"]})]),
    ("mr-Latn", "Sassoon hospital madhe udya general OPD chi appointment ghya, nav Ramesh Patil", [("book_doctor_appointment", {"hospital": ["Sassoon Hospital", "Sassoon"], "department": ["general"], "date": ["2026-12-15"], "patient_name": ["Ramesh Patil"]})]),
    ("bn-Latn", "SSKM e kal shishu daktar er appointment chai", [("book_doctor_appointment", {"hospital": ["SSKM", "SSKM Hospital"], "department": ["paediatrics"], "date": ["2026-12-15"]})]),
    ("ta-Latn", "Rajiv Gandhi Government Hospital la naalaikku heart doctor appointment venum", [("book_doctor_appointment", {"hospital": ["Rajiv Gandhi Government General Hospital", "Rajiv Gandhi Government Hospital", "RGGGH"], "department": ["cardiology"], "date": ["2026-12-15"]})]),
    ("hi-Deva", "पापा के घुटने का इलाज, IGIMS पटना, 25 दिसंबर को ortho में नाम लिखवा दो", [("book_doctor_appointment", {"hospital": ["IGIMS", "IGIMS Patna"], "department": ["orthopaedics"], "date": ["2026-12-25"]})]),
    ("hi-Latn", "Medanta me general physician ka appointment chahiye sunday ko, patient Anil Yadav", [("book_doctor_appointment", {"hospital": ["Medanta", "Medanta Gurugram", "Medanta The Medicity"], "department": ["general"], "date": ["2026-12-20"], "patient_name": ["Anil Yadav"]})]),
    # --- order_medicine
    ("hi-Latn", "Dolo 650 ki 2 patti mangwa do, pincode 823001", [("order_medicine", {"medicine": ["Dolo 650", "Dolo"], "quantity": [2], "pincode": ["823001"]})]),
    ("hi-Deva", "मम्मी की BP वाली दवा Telma 40, 3 पत्ते भेज दो 800020 पर", [("order_medicine", {"medicine": ["Telma 40", "Telma"], "quantity": [3], "pincode": ["800020"]})]),
    ("hi-Latn", "ek bottle Benadryl cough syrup order karo, PIN 226010", [("order_medicine", {"medicine": ["Benadryl", "Benadryl cough syrup"], "quantity": [1], "pincode": ["226010"]})]),
    ("hi-Latn", "paracetamol ki 5 strip chahiye ghar pe, 411038", [("order_medicine", {"medicine": ["paracetamol"], "quantity": [5], "pincode": ["411038"]})]),
    ("hi-Deva", "शुगर की दवा metformin 500 के चार strip मंगाओ, पिन 302017", [("order_medicine", {"medicine": ["metformin 500", "metformin"], "quantity": [4], "pincode": ["302017"]})]),
    ("mr-Deva", "Crocin च्या 2 स्ट्रिप मागवा, पिनकोड 411001", [("order_medicine", {"medicine": ["Crocin"], "quantity": [2], "pincode": ["411001"]})]),
    ("bn-Beng", "Pan 40 এর ৩টা স্ট্রিপ পাঠাও, পিন 700019", [("order_medicine", {"medicine": ["Pan 40", "Pan"], "quantity": [3], "pincode": ["700019"]})]),
    ("hi-Latn", "Shelcal ki do patti aur bhej do na 834002 pe", [("order_medicine", {"medicine": ["Shelcal"], "quantity": [2], "pincode": ["834002"]})]),
    ("ta-Latn", "Azithromycin 500 oru strip order pannunga, pincode 600040", [("order_medicine", {"medicine": ["Azithromycin 500", "Azithromycin"], "quantity": [1], "pincode": ["600040"]})]),
    ("hi-Latn", "ORS ke 10 packet chahiye, bachhe ko loose motion hai, pin 110092", [("order_medicine", {"medicine": ["ORS"], "quantity": [10], "pincode": ["110092"]})]),
    # --- call_ambulance
    ("hi-Latn", "jaldi ambulance bhejo, Gandhi Maidan ke paas accident hua hai", [("call_ambulance", {"pickup": ["Gandhi Maidan"], "emergency_type": ["accident"]})]),
    ("hi-Deva", "बहू को labour pain शुरू हो गया है, ambulance भेजो, गांव रामपुर, थाना बेलागंज", [("call_ambulance", {"pickup": ["Rampur, Belaganj", "Rampur", "Rampur Belaganj", "village Rampur, thana Belaganj"], "emergency_type": ["pregnancy"]})]),
    ("hi-Latn", "papa ko seene me dard ho raha hai, ambulance chahiye, flat 302 Shanti Apartment Boring Road", [("call_ambulance", {"pickup": ["Flat 302, Shanti Apartment, Boring Road", "302 Shanti Apartment Boring Road", "Shanti Apartment, Boring Road"], "emergency_type": ["heart"]})]),
    ("hi-Latn", "dadi ko saans nahi aa rahi, 108 bulao, Sector 15 Noida market ke peeche", [("call_ambulance", {"pickup": ["Sector 15 Noida", "Sector 15 Noida market", "behind Sector 15 market, Noida", "Sector 15, Noida"], "emergency_type": ["breathing"]})]),
    ("mr-Latn", "Swargate chowk la accident zala, ambulance pathva", [("call_ambulance", {"pickup": ["Swargate chowk", "Swargate"], "emergency_type": ["accident"]})]),
    ("bn-Latn", "Gariahat more e ekta accident hoyeche, ambulance pathao taratari", [("call_ambulance", {"pickup": ["Gariahat more", "Gariahat"], "emergency_type": ["accident"]})]),
    ("hi-Deva", "बाबूजी बेहोश हो गए हैं, एम्बुलेंस भेजिए, हनुमान मंदिर के सामने, कंकड़बाग", [("call_ambulance", {"pickup": ["Hanuman Mandir, Kankarbagh", "opposite Hanuman Mandir, Kankarbagh", "Kankarbagh", "Hanuman Mandir Kankarbagh"], "emergency_type": ["other"]})]),
    # --- find_blood_bank
    ("hi-Latn", "Gaya me B positive blood kahan milega", [("find_blood_bank", {"city": ["Gaya"], "blood_group": ["B+"]})]),
    ("hi-Deva", "पटना में O negative खून चाहिए urgent", [("find_blood_bank", {"city": ["Patna"], "blood_group": ["O-"]})]),
    ("hi-Latn", "AB+ blood bank dhundo Varanasi me", [("find_blood_bank", {"city": ["Varanasi", "Banaras"], "blood_group": ["AB+"]})]),
    ("bn-Latn", "Kolkata te A negative rokto kothay pabo", [("find_blood_bank", {"city": ["Kolkata"], "blood_group": ["A-"]})]),
    ("ta-Latn", "Madurai la O positive blood bank enga irukku", [("find_blood_bank", {"city": ["Madurai"], "blood_group": ["O+"]})]),
    ("mr-Deva", "नागपूरमध्ये बी निगेटिव्ह रक्त कुठे मिळेल", [("find_blood_bank", {"city": ["Nagpur"], "blood_group": ["B-"]})]),
    # --- ayushman_card_status
    ("hi-Latn", "mera ayushman card bana ki nahi? ID PMJAY4471829305", [("ayushman_card_status", {"beneficiary_id": ["PMJAY4471829305"]})]),
    ("hi-Deva", "आयुष्मान कार्ड का status बताओ, beneficiary id 91X7K2M4Q", [("ayushman_card_status", {"beneficiary_id": ["91X7K2M4Q"]})]),
    ("hi-Latn", "golden card ka kya hua check karo, id BR10293847", [("ayushman_card_status", {"beneficiary_id": ["BR10293847"]})]),
    # --- vaccination_slots
    ("hi-Latn", "baby ka polio drop kal kahan lagega, pincode 824231", [("vaccination_slots", {"pincode": ["824231"], "vaccine": ["polio"], "date": ["2026-12-15"]})]),
    ("hi-Deva", "बेटी को HPV का टीका लगवाना है शनिवार को, पिन 110025", [("vaccination_slots", {"pincode": ["110025"], "vaccine": ["hpv"], "date": ["2026-12-19"]})]),
    ("hi-Latn", "chot lag gayi hai, tetanus ka injection aaj kahan milega 226001 ke paas", [("vaccination_slots", {"pincode": ["226001"], "vaccine": ["tetanus"], "date": ["2026-12-14"]})]),
    ("mr-Latn", "mulala measles chi lass parva kuthe milel, pin 411030", [("vaccination_slots", {"pincode": ["411030"], "vaccine": ["measles"], "date": ["2026-12-16"]})]),
    ("hi-Latn", "hepatitis B ka teeka agle Monday, pin 800001", [("vaccination_slots", {"pincode": ["800001"], "vaccine": ["hepatitis_b"], "date": ["2026-12-21"]})]),
    # --- agriculture: mandi_price
    ("hi-Latn", "aaj Azadpur mandi me pyaaz ka kya bhav hai", [("mandi_price", {"commodity": ["onion"], "market": ["Azadpur", "Azadpur Mandi", "Delhi"], "date": ["2026-12-14", ""]})]),
    ("hi-Deva", "गया मंडी में धान का रेट क्या चल रहा है", [("mandi_price", {"commodity": ["paddy", "rice"], "market": ["Gaya", "Gaya Mandi"]})]),
    ("hi-Latn", "Lasalgaon me kanda kitne me bik raha hai", [("mandi_price", {"commodity": ["onion"], "market": ["Lasalgaon"]})]),
    ("hi-Latn", "gehu ka bhav batao Khanna mandi ka", [("mandi_price", {"commodity": ["wheat"], "market": ["Khanna", "Khanna Mandi"]})]),
    ("mr-Latn", "Pune market yard madhe tomato cha bhav kay aahe", [("mandi_price", {"commodity": ["tomato"], "market": ["Pune", "Pune Market Yard", "Market Yard Pune"]})]),
    ("hi-Deva", "इंदौर मंडी में सोयाबीन का भाव कल का बताओ", [("mandi_price", {"commodity": ["soybean", "soyabean"], "market": ["Indore", "Indore Mandi"], "date": ["2026-12-13", "2026-12-15"]})]),
    ("bn-Latn", "Siliguri bazare aloo r dam koto", [("mandi_price", {"commodity": ["potato"], "market": ["Siliguri"]})]),
    ("hi-Latn", "Unjha me jeera ka rate kya hai aaj", [("mandi_price", {"commodity": ["cumin"], "market": ["Unjha"], "date": ["2026-12-14", ""]})]),
    ("hi-Latn", "Muzaffarpur me litchi... nahi nahi, makka ka bhav batao", [("mandi_price", {"commodity": ["maize", "corn"], "market": ["Muzaffarpur"]})]),
    ("ta-Latn", "Koyambedu la vengayam vilai enna", [("mandi_price", {"commodity": ["onion"], "market": ["Koyambedu", "Chennai"]})]),
    ("hi-Deva", "कोटा मंडी में सरसों का दाम", [("mandi_price", {"commodity": ["mustard"], "market": ["Kota", "Kota Mandi"]})]),
    # --- pm_kisan_status
    ("hi-Latn", "PM kisan ki kist aayi ki nahi? registration BR192837465", [("pm_kisan_status", {"registration_number": ["BR192837465"]})]),
    ("hi-Deva", "किसान सम्मान निधि का पैसा कब आएगा, रजिस्ट्रेशन नंबर UP5544332211", [("pm_kisan_status", {"registration_number": ["UP5544332211"]})]),
    ("mr-Latn", "PM kisan cha hafta jama zala ka, nondani kramank MH7766554433", [("pm_kisan_status", {"registration_number": ["MH7766554433"]})]),
    ("hi-Latn", "2000 wala paisa check karo, reg no. RJ1029384756", [("pm_kisan_status", {"registration_number": ["RJ1029384756"]})]),
    ("bn-Latn", "PM Kisan er taka eseche ki? registration WB3344556677", [("pm_kisan_status", {"registration_number": ["WB3344556677"]})]),
    # --- soil_health_card
    ("hi-Latn", "mitti ki jaanch ki report chahiye, kisan ID 4410029, Bihar", [("soil_health_card", {"farmer_id": ["4410029"], "state": ["Bihar"]})]),
    ("hi-Deva", "सॉइल हेल्थ कार्ड दिखाओ, फार्मर आईडी MP88123, मध्य प्रदेश", [("soil_health_card", {"farmer_id": ["MP88123"], "state": ["Madhya Pradesh"]})]),
    ("mr-Deva", "माझं मृदा आरोग्य पत्रिका दाखवा, शेतकरी आयडी 552211, महाराष्ट्र", [("soil_health_card", {"farmer_id": ["552211"], "state": ["Maharashtra"]})]),
    ("hi-Latn", "Punjab, kisan id PB77001 - khet ki mitti ka card nikalo", [("soil_health_card", {"farmer_id": ["PB77001"], "state": ["Punjab"]})]),
    # --- crop_insurance_claim
    ("hi-Latn", "baadh me dhaan ki fasal doob gayi, claim daalo, policy 0412998877", [("crop_insurance_claim", {"policy_number": ["0412998877"], "crop": ["paddy", "rice"], "loss_reason": ["flood"]})]),
    ("hi-Deva", "ओले गिरने से गेहूं खराब हो गया, बीमा क्लेम करो पॉलिसी नंबर PMFBY22334455", [("crop_insurance_claim", {"policy_number": ["PMFBY22334455"], "crop": ["wheat"], "loss_reason": ["hailstorm"]})]),
    ("hi-Latn", "sukha pad gaya, makka ki fasal gayi, policy no 7788990011 pe claim", [("crop_insurance_claim", {"policy_number": ["7788990011"], "crop": ["maize", "corn"], "loss_reason": ["drought"]})]),
    ("mr-Latn", "kapsavar keed padli, vima claim kara, policy 5566778899", [("crop_insurance_claim", {"policy_number": ["5566778899"], "crop": ["cotton"], "loss_reason": ["pest"]})]),
    ("hi-Latn", "bemausam barish se aloo kharab, claim file karo policy 3344221100", [("crop_insurance_claim", {"policy_number": ["3344221100"], "crop": ["potato"], "loss_reason": ["unseasonal_rain"]})]),
    ("bn-Latn", "bonyay dhan nosto hoye geche, policy 9988776655 e claim koro", [("crop_insurance_claim", {"policy_number": ["9988776655"], "crop": ["paddy", "rice"], "loss_reason": ["flood"]})]),
    # --- book_tractor
    ("hi-Latn", "kal 4 ghante ke liye tractor chahiye, gaon Belaganj", [("book_tractor", {"village": ["Belaganj"], "hours": [4], "date": ["2026-12-15"]})]),
    ("hi-Deva", "परसों 6 घंटे का ट्रैक्टर बुक करो, गांव सिमरी", [("book_tractor", {"village": ["Simri"], "hours": [6], "date": ["2026-12-16"]})]),
    ("hi-Latn", "Friday ko do ghante tractor bhejna Rampur Khurd me", [("book_tractor", {"village": ["Rampur Khurd"], "hours": [2], "date": ["2026-12-18"]})]),
    ("mr-Latn", "udya 3 tas tractor pahije, gaav Shirur", [("book_tractor", {"village": ["Shirur"], "hours": [3], "date": ["2026-12-15"]})]),
    ("hi-Latn", "agle somvar subah se 8 ghante tractor, village Dhanauti", [("book_tractor", {"village": ["Dhanauti"], "hours": [8], "date": ["2026-12-21"]})]),
    # --- education: exam_result
    ("hi-Latn", "bihar board 10th ka result dikhao, roll number 2310456", [("exam_result", {"board": ["BSEB"], "class_level": [10], "roll_number": ["2310456"]})]),
    ("hi-Deva", "CBSE बारहवीं का रिजल्ट, रोल नंबर 14598732", [("exam_result", {"board": ["CBSE"], "class_level": [12], "roll_number": ["14598732"]})]),
    ("hi-Latn", "UP board inter ka result batao roll no 1928374", [("exam_result", {"board": ["UPMSP"], "class_level": [12], "roll_number": ["1928374"]})]),
    ("mr-Latn", "dahavi cha nikal bagha, Maharashtra board, seat number M123456", [("exam_result", {"board": ["MSBSHSE"], "class_level": [10], "roll_number": ["M123456"]})]),
    ("bn-Latn", "madhyamik er result dekhao, roll 0123 4567", [("exam_result", {"board": ["WBBSE"], "class_level": [10], "roll_number": ["01234567", "0123 4567"]})]),
    ("ta-Latn", "plus two result paakanum, Tamil Nadu board, register number 2611220033", [("exam_result", {"board": ["TNDGE"], "class_level": [12], "roll_number": ["2611220033"]})]),
    ("hi-Latn", "bhai ka matric result check karo BSEB roll 4455667", [("exam_result", {"board": ["BSEB"], "class_level": [10], "roll_number": ["4455667"]})]),
    # --- scholarship_status
    ("hi-Latn", "post matric scholarship ka paisa kab aayega, application BR2025PM0091, Bihar", [("scholarship_status", {"application_id": ["BR2025PM0091"], "state": ["Bihar"]})]),
    ("hi-Deva", "मेरी छात्रवृत्ति का स्टेटस, आवेदन संख्या UPS7788123, उत्तर प्रदेश", [("scholarship_status", {"application_id": ["UPS7788123"], "state": ["Uttar Pradesh"]})]),
    ("bn-Latn", "Kanyashree r taka eseche ki, application WB-KS-55621, West Bengal", [("scholarship_status", {"application_id": ["WB-KS-55621", "WBKS55621"], "state": ["West Bengal"]})]),
    ("mr-Latn", "MahaDBT scholarship status sanga, arj kramank MH24SC9087", [("scholarship_status", {"application_id": ["MH24SC9087"], "state": ["Maharashtra"]})]),
    # --- more code-mixed, mixed-script, lakh-free numbers and filler words
    ("hi-Latn", "yaar ek kaam karo, Rajendra Nagar wale Nalanda Medical College me kal skin specialist ka time le lo", [("book_doctor_appointment", {"hospital": ["Nalanda Medical College", "Nalanda Medical College Hospital", "NMCH"], "department": ["dermatology"], "date": ["2026-12-15"]})]),
    ("hi-Deva", "Gaya में A+ blood की ज़रूरत है, blood bank बताओ", [("find_blood_bank", {"city": ["Gaya"], "blood_group": ["A+"]})]),
    ("hi-Latn", "pin 845401 pe Allegra 120 ki 1 strip", [("order_medicine", {"medicine": ["Allegra 120", "Allegra"], "quantity": [1], "pincode": ["845401"]})]),
    ("hi-Latn", "Samastipur mandi me haldi ka rate?", [("mandi_price", {"commodity": ["turmeric"], "market": ["Samastipur"]})]),
    ("hi-Deva", "रोहतास के गांव डेहरी में कल तीन घंटे ट्रैक्टर", [("book_tractor", {"village": ["Dehri"], "hours": [3], "date": ["2026-12-15"]})]),
    ("hi-Latn", "beta 12th CBSE roll 22113344 - result aaya kya", [("exam_result", {"board": ["CBSE"], "class_level": [12], "roll_number": ["22113344"]})]),
    ("hi-Latn", "mere gaon Sherghati me covid ka teeka 23 December ko milega kya, pin 824211", [("vaccination_slots", {"pincode": ["824211"], "vaccine": ["covid"], "date": ["2026-12-23"]})]),
    ("hi-Latn", "highway pe truck palat gaya, NH 19 Dobhi more, ambulance bhejo", [("call_ambulance", {"pickup": ["NH 19 Dobhi more", "Dobhi more", "NH 19, Dobhi", "Dobhi"], "emergency_type": ["accident"]})]),
    ("hi-Deva", "AIIMS दिल्ली cardiology, 1 जनवरी, patient का नाम मोहम्मद इरफ़ान", [("book_doctor_appointment", {"hospital": ["AIIMS Delhi", "AIIMS", "AIIMS New Delhi"], "department": ["cardiology"], "date": ["2027-01-01"], "patient_name": ["Mohammed Irfan", "Mohammad Irfan"]})]),
    ("hi-Latn", "ayushman card status - id PMJAY0098123476 - jaldi batao", [("ayushman_card_status", {"beneficiary_id": ["PMJAY0098123476"]})]),
    ("hi-Latn", "UP board highschool result, roll 3344556", [("exam_result", {"board": ["UPMSP"], "class_level": [10], "roll_number": ["3344556"]})]),
    ("hi-Deva", "राजस्थान की scholarship का status देखो, application RJS20251188", [("scholarship_status", {"application_id": ["RJS20251188"], "state": ["Rajasthan"]})]),
    ("hi-Latn", "hailstorm me sarson ki fasal barbaad, policy PMFBY99001122 se claim", [("crop_insurance_claim", {"policy_number": ["PMFBY99001122"], "crop": ["mustard"], "loss_reason": ["hailstorm"]})]),
    ("bn-Beng", "আগামী সোমবার ৫ ঘণ্টার জন্য ট্রাক্টর চাই, গ্রাম Sonarpur", [("book_tractor", {"village": ["Sonarpur"], "hours": [5], "date": ["2026-12-21"]})]),
    ("hi-Latn", "Kanpur me AB negative blood mil jayega kya", [("find_blood_bank", {"city": ["Kanpur"], "blood_group": ["AB-"]})]),
]

PARALLEL = [
    ("hi-Latn", "Gaya aur Patna dono jagah O+ blood bank dikhao", [("find_blood_bank", {"city": ["Gaya"], "blood_group": ["O+"]}), ("find_blood_bank", {"city": ["Patna"], "blood_group": ["O+"]})]),
    ("hi-Deva", "प्याज़ और आलू दोनों का भाव बताओ आज़ादपुर मंडी का", [("mandi_price", {"commodity": ["onion"], "market": ["Azadpur", "Azadpur Mandi", "Delhi"]}), ("mandi_price", {"commodity": ["potato"], "market": ["Azadpur", "Azadpur Mandi", "Delhi"]})]),
    ("hi-Latn", "Dolo 650 ki 2 strip aur ORS ke 5 packet, pin 823001", [("order_medicine", {"medicine": ["Dolo 650", "Dolo"], "quantity": [2], "pincode": ["823001"]}), ("order_medicine", {"medicine": ["ORS"], "quantity": [5], "pincode": ["823001"]})]),
    ("hi-Latn", "PM kisan BR192837465 check karo aur soil card bhi dikhao kisan id 4410029 Bihar", [("pm_kisan_status", {"registration_number": ["BR192837465"]}), ("soil_health_card", {"farmer_id": ["4410029"], "state": ["Bihar"]})]),
    ("mr-Latn", "Lasalgaon ani Pune donhi kade kanda bhav sanga", [("mandi_price", {"commodity": ["onion"], "market": ["Lasalgaon"]}), ("mandi_price", {"commodity": ["onion"], "market": ["Pune", "Pune Market Yard"]})]),
    ("hi-Latn", "dono bachon ka result - BSEB 10th roll 2310456 aur 2310457", [("exam_result", {"board": ["BSEB"], "class_level": [10], "roll_number": ["2310456"]}), ("exam_result", {"board": ["BSEB"], "class_level": [10], "roll_number": ["2310457"]})]),
    ("hi-Deva", "कल 4 घंटे ट्रैक्टर बेलागंज में और परसों 2 घंटे सिमरी में", [("book_tractor", {"village": ["Belaganj"], "hours": [4], "date": ["2026-12-15"]}), ("book_tractor", {"village": ["Simri"], "hours": [2], "date": ["2026-12-16"]})]),
    ("bn-Latn", "Kolkata te B+ ar AB- dutor e blood bank dekhao", [("find_blood_bank", {"city": ["Kolkata"], "blood_group": ["B+"]}), ("find_blood_bank", {"city": ["Kolkata"], "blood_group": ["AB-"]})]),
    ("hi-Latn", "PMCH me kal eye aur ENT dono ka appointment le lo", [("book_doctor_appointment", {"hospital": ["PMCH", "Patna Medical College Hospital"], "department": ["eye"], "date": ["2026-12-15"]}), ("book_doctor_appointment", {"hospital": ["PMCH", "Patna Medical College Hospital"], "department": ["ent"], "date": ["2026-12-15"]})]),
    ("hi-Latn", "pin 800001 pe polio aur measles dono ka slot kal ka", [("vaccination_slots", {"pincode": ["800001"], "vaccine": ["polio"], "date": ["2026-12-15"]}), ("vaccination_slots", {"pincode": ["800001"], "vaccine": ["measles"], "date": ["2026-12-15"]})]),
]

# no call expected. (lang, query, needed_function or None). needed_function is withheld from the tool list.
NO_CALL = [
    ("hi-Latn", "bukhar me kya khana chahiye?", None), ("hi-Deva", "धान की खेती कब शुरू करनी चाहिए?", None),
    ("hi-Latn", "PM kisan yojana kya hai simple me samjhao", None), ("hi-Latn", "thanks bhai, bahut help hui", None),
    ("hi-Deva", "डेंगू के लक्षण क्या होते हैं?", None), ("hi-Latn", "CBSE aur state board me kya fark hai", None),
    ("mr-Latn", "kandyache bhav ka padtat?", None), ("bn-Latn", "tumi ke? tomar naam ki?", None),
    ("ta-Latn", "kaaychal ku enna saapidanum?", None), ("hi-Latn", "gehu me kaun sa khad daalna chahiye", None),
    ("hi-Deva", "आयुष्मान कार्ड से कितने लाख तक का इलाज फ्री है?", None), ("hi-Latn", "bachhon ko kaunse teeke lagte hain list do", None),
    ("hi-Latn", "good night", None), ("hi-Deva", "मुझे एक कविता सुनाओ बारिश पर", None),
    ("hi-Latn", "scholarship ke liye kaunse documents lagte hain", None), ("bn-Latn", "dhan chash e koto jol lage?", None),
    ("hi-Latn", "BP normal kitna hona chahiye", None), ("mr-Deva", "दहावीनंतर कोणता कोर्स चांगला?", None),
    ("hi-Latn", "mausam kaisa rahega is hafte kheti ke liye?", None), ("hi-Latn", "ambulance ka number kya hota hai India me", None),
    # hard negatives: a real request whose function is not offered
    ("hi-Latn", "AIIMS Patna me kal ortho ka appointment book karo", "book_doctor_appointment"),
    ("hi-Deva", "Dolo 650 की 2 पत्ती मंगाओ 823001 पर", "order_medicine"),
    ("hi-Latn", "Gandhi Maidan ke paas accident, ambulance bhejo", "call_ambulance"),
    ("hi-Latn", "Gaya me B+ blood bank dikhao", "find_blood_bank"),
    ("hi-Latn", "ayushman card status PMJAY4471829305", "ayushman_card_status"),
    ("hi-Deva", "कल पोलियो का टीका कहाँ लगेगा, पिन 824231", "vaccination_slots"),
    ("hi-Latn", "Azadpur me pyaaz ka bhav", "mandi_price"),
    ("mr-Latn", "PM kisan hafta check kara MH7766554433", "pm_kisan_status"),
    ("hi-Latn", "soil health card dikhao kisan id 4410029 Bihar", "soil_health_card"),
    ("hi-Latn", "baadh se dhaan doob gaya, policy 0412998877 claim karo", "crop_insurance_claim"),
    ("hi-Deva", "कल 4 घंटे ट्रैक्टर बेलागंज में", "book_tractor"),
    ("hi-Latn", "BSEB 10th result roll 2310456", "exam_result"),
    ("bn-Latn", "Kanyashree status WB-KS-55621", "scholarship_status"),
    ("hi-Latn", "papa ko heart attack jaisa lag raha hai, 108 bhejo Boring Road", "call_ambulance"),
    ("hi-Latn", "Unjha me jeera ka rate batao", "mandi_price"),
    ("ta-Latn", "Madurai la O+ blood venum", "find_blood_bank"),
    ("hi-Deva", "CBSE 12वीं रिजल्ट रोल 14598732", "exam_result"),
    ("hi-Latn", "Telma 40 ki 3 strip bhejo 800020", "order_medicine"),
    ("mr-Latn", "udya Sassoon madhe OPD appointment ghya", "book_doctor_appointment"),
    ("hi-Latn", "sukhe se makka gaya, claim karo policy 7788990011", "crop_insurance_claim"),
]


def complete(fname, spec):
    """Fill unlisted optional params with ["", default] (BFCL convention: "" = may be omitted)."""
    props, req = FUNCS[fname]["parameters"]["properties"], FUNCS[fname]["parameters"]["required"]
    out = {}
    for p, d in props.items():
        if p in spec:
            out[p] = spec[p]
        elif p in req:
            raise ValueError(f"{fname}: required {p} missing")
        else:
            out[p] = ["", d.get("default", "")] if d.get("default", "") != "" else [""]
    return {fname: out}


def build():
    r = random.Random(7)
    names = list(FUNCS)
    items, answers = {}, {}

    def add(cat, lang, q, tools, gt):
        n = sum(len(v) for v in items.values())
        iid = f"kaho_{cat}_{n:03d}"
        items.setdefault(cat, []).append({"id": iid, "lang": lang, "today": TODAY,
                                          "question": [[{"role": "user", "content": q}]],
                                          "function": [FUNCS[t] for t in tools]})
        if gt is not None:
            answers.setdefault(cat, []).append({"id": iid, "ground_truth": gt})

    for lang, q, calls in CALLS:
        need = [c[0] for c in calls]
        extra = r.sample([x for x in names if x not in need], r.choice([0, 1, 2, 3]))
        tools = need + extra
        r.shuffle(tools)
        add("multiple" if extra else "simple", lang, q, tools, [complete(f, s) for f, s in calls])
    for lang, q, calls in PARALLEL:
        need = sorted({c[0] for c in calls})
        extra = r.sample([x for x in names if x not in need], r.choice([0, 1, 2]))
        tools = need + extra
        r.shuffle(tools)
        add("parallel_multiple" if extra or len(need) > 1 else "parallel", lang, q, tools, [complete(f, s) for f, s in calls])
    for lang, q, needed in NO_CALL:
        tools = r.sample([x for x in names if x != needed], r.choice([1, 2, 3]))
        add("irrelevance", lang, q, tools, None)

    (OUT / "possible_answer").mkdir(parents=True, exist_ok=True)
    for cat, its in items.items():
        with open(OUT / f"BFCL_v2_live_{cat}.json", "w") as f:
            f.writelines(json.dumps(i, ensure_ascii=False) + "\n" for i in its)
        if cat in answers:
            with open(OUT / "possible_answer" / f"BFCL_v2_live_{cat}.json", "w") as f:
                f.writelines(json.dumps(a, ensure_ascii=False) + "\n" for a in answers[cat])
    total = sum(len(v) for v in items.values())
    print(f"{total} items ->", OUT)
    print({c: len(v) for c, v in items.items()})
    print("langs:", dict(Counter(i["lang"] for v in items.values() for i in v)))
    return items, answers


def self_check(items, answers):
    """Feed each ground truth's first acceptable values back through the official checker: must all pass."""
    from bfcl_eval.constants.enums import Language
    from bfcl_eval.eval_checker.ast_eval.ast_checker import ast_checker
    bad = 0
    for cat, ans in answers.items():
        by = {i["id"]: i for i in items[cat]}
        for a in ans:
            model_out = [{f: {p: v[0] for p, v in args.items() if v[0] != ""}} for call in a["ground_truth"] for f, args in call.items()]
            res = ast_checker(by[a["id"]]["function"], model_out, a["ground_truth"], Language.PYTHON, cat, "meta-llama_Llama-3.2-3B-Instruct-FC")
            if not res["valid"]:
                bad += 1
                print("SELF-CHECK FAIL", a["id"], res.get("error"))
    print("self-check:", "all ground truths pass" if not bad else f"{bad} failures")
    return bad


if __name__ == "__main__":
    import gen_data
    overlap = set(FUNCS) & set(gen_data.FUNCS)
    assert not overlap, f"held-out functions leak into training: {overlap}"
    items, answers = build()
    assert sum(len(v) for v in items.values()) == 150
    raise SystemExit(self_check(items, answers))
