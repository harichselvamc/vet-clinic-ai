# seed/insert_dummy_data.py
from __future__ import annotations
import random
from datetime import date, timedelta
from bson import ObjectId
from db.init_db import get_db

TAMIL_FIRST = ["Arun","Karthik","Praveen","Vignesh","Hari","Suresh","Naveen","Aravind","Bala","Sridhar",
               "Priya","Divya","Kavya","Nandhini","Anitha","Lakshmi","Meena","Janani","Harini","Aishwarya"]
TAMIL_LAST  = ["Subramanian","Krishnan","Narayanan","Raman","Sundaram","Venkatesan","Selvaraj","Chandrasekar","Rajaraman","Sivakumar"]

ANIMALS = {
    "Dog": {"breeds":["Indian Pariah","Labrador","German Shepherd","Beagle","Spitz"],
            "names":["Raja","Kutty","Mani","Chinna","Pattu","Lakshmi","Appu","Balu"]},
    "Cat": {"breeds":["Indian Cat","Persian","Siamese","Maine Coon"],
            "names":["Muthu","Poochi","Chitti","Malli","Rani","Ponnu","Kili"]},
}
DIAGNOSES = [
    ("Dermatitis","Cefpodoxime 100mg","1 tablet daily for 10 days"),
    ("Otitis externa","Amoxicillin 250mg","1 capsule twice daily for 7 days"),
    ("Arthritis","Carprofen 75mg","1 tablet daily with food"),
    ("Gastroenteritis","Metronidazole 250mg","1 tablet twice daily for 5 days"),
    ("Kennel cough","Doxycycline 100mg","1 capsule daily for 10 days"),
    ("Urinary tract infection","Enrofloxacin 50mg","1 tablet twice daily for 7 days"),
]
INVENTORY = [
    ("Amoxicillin 250mg","Antibiotic capsules",18.50),
    ("Cefpodoxime 100mg","Antibiotic tablets",32.00),
    ("Doxycycline 100mg","Antibiotic capsules",28.00),
    ("Metronidazole 250mg","Antiprotozoal tablets",14.75),
    ("Carprofen 75mg","NSAID pain relief tablets",45.00),
]

def insert_dummy_data(n_doctors=10, n_patients=50, n_presc=120) -> None:
    random.seed(7)
    db = get_db()
    today = date.today()

    # Doctors
    docs=[]
    for _ in range(n_doctors):
        f,l = random.choice(TAMIL_FIRST), random.choice(TAMIL_LAST)
        docs.append({"vcn": f"TNVCN{random.randint(100000,999999)}",
                     "name": f"Dr. {f} {l}",
                     "phone": f"+91-9{random.randint(500000000,999999999)}",
                     "email": f"dr.{f.lower()}.{l.lower()}@vetclinic.in",
                     "graduated_year": random.randint(1990, 2022)})
    db.doctors.insert_many(docs)
    doctor_ids = [d["_id"] for d in db.doctors.find({}, {"_id":1})]

    # Patients
    pats=[]
    for _ in range(n_patients):
        species = random.choice(list(ANIMALS.keys()))
        pats.append({"name":random.choice(ANIMALS[species]["names"]),
                     "species":species,
                     "breed":random.choice(ANIMALS[species]["breeds"]),
                     "owner_name": f"{random.choice(TAMIL_FIRST)} {random.choice(TAMIL_LAST)}",
                     "owner_contact": f"+91-9{random.randint(500000000,999999999)}"})
    db.patients.insert_many(pats)
    patient_ids = [p["_id"] for p in db.patients.find({}, {"_id":1})]

    # Inventory batches
    inv=[]
    for name, desc, price in INVENTORY:
        for _ in range(random.randint(3,6)):
            inv.append({"item_name":name,"description":desc,
                        "quantity": random.randint(10,50),
                        "unit_price": float(price),
                        "expiry_date": (today + timedelta(days=random.randint(60,720))).isoformat()})
    db.inventory.insert_many(inv)

    # Prescriptions
    rxs=[]
    for _ in range(n_presc):
        diag, med, dose = random.choice(DIAGNOSES)
        rxs.append({
            "patient_id": random.choice(patient_ids),
            "doctor_id": random.choice(doctor_ids),
            "date": (today - timedelta(days=random.randint(0,360))).isoformat(),
            "diagnosis": diag,
            "medication": med,
            "dosage": dose,
            "instructions": random.choice(["Give with food","Complete full course","Monitor for side effects","Hydrate well","Follow-up in 7 days"])
        })
    db.prescriptions.insert_many(rxs)
    rx_ids = [r["_id"] for r in db.prescriptions.find({}, {"_id":1})]

    # Billing
    bills=[]
    for rx in rx_ids:
        total = round(random.uniform(300, 2500), 2)
        paid = round(total * random.uniform(0.6, 1.0), 2)
        bills.append({"prescription_id": rx, "total_amount": float(total),
                      "paid_amount": float(paid),
                      "billing_date": (today - timedelta(days=random.randint(0,360))).isoformat()})
    db.billing.insert_many(bills)

    # Appointments
    appts=[]
    for _ in range(12):
        appts.append({
            "patient_id": random.choice(patient_ids),
            "doctor_id": random.choice(doctor_ids),
            "date": (today + timedelta(days=random.choice([0,1]))).isoformat(),
            "time": f"{random.choice([9,10,11,14,15,16,17]):02d}:{random.choice([0,15,30,45]):02d}",
            "reason": random.choice(["Examination","Vaccination","Dental","Suture removal","Blood Test","Follow-up"]),
            "status": random.choice(["Scheduled","Scheduled","Completed"]),
        })
    db.appointments.insert_many(appts)
    print("✅ Seeded MongoDB with Tamil-context data.")
