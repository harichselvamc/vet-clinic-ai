# db/init_db.py
from __future__ import annotations
import os
from pymongo import MongoClient, ASCENDING, TEXT

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
MONGO_DB  = os.environ.get("MONGO_DB", "vet_clinic")

_client: MongoClient | None = None

def get_db():
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URL)
    return _client[MONGO_DB]

def initialize_db() -> None:
    """Create collections, validators, and indexes (idempotent)."""
    db = get_db()

    # Doctors
    db.create_collection("doctors", validator={
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["vcn", "name"],
            "properties": {
                "vcn": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "phone": {"bsonType": ["string","null"]},
                "email": {"bsonType": ["string","null"]},
                "graduated_year": {"bsonType": ["int","null"]},
            }
        }
    }) if "doctors" not in db.list_collection_names() else None
    db.doctors.create_index([("vcn", ASCENDING)], unique=True)
    db.doctors.create_index([("name", TEXT)])

    # Patients
    db.create_collection("patients", validator={
        "$jsonSchema": {"bsonType":"object","required":["name"],
                        "properties":{
                            "name":{"bsonType":"string"},
                            "species":{"bsonType":["string","null"]},
                            "breed":{"bsonType":["string","null"]},
                            "owner_name":{"bsonType":["string","null"]},
                            "owner_contact":{"bsonType":["string","null"]},
                        }}
    }) if "patients" not in db.list_collection_names() else None
    db.patients.create_index([("name", TEXT)])

    # Inventory
    db.create_collection("inventory", validator={
        "$jsonSchema": {"bsonType":"object","required":["item_name","quantity","unit_price"],
                        "properties":{
                            "item_name":{"bsonType":"string"},
                            "description":{"bsonType":["string","null"]},
                            "quantity":{"bsonType":"int"},
                            "unit_price":{"bsonType":"double"},
                            "expiry_date":{"bsonType":["string","null"]},
                        }}
    }) if "inventory" not in db.list_collection_names() else None
    db.inventory.create_index([("item_name", TEXT)])
    db.inventory.create_index([("expiry_date", ASCENDING)])

    # Prescriptions
    db.create_collection("prescriptions", validator={
        "$jsonSchema":{"bsonType":"object","required":["patient_id","doctor_id","date"],
                       "properties":{
                           "patient_id":{"bsonType":"objectId"},
                           "doctor_id":{"bsonType":"objectId"},
                           "date":{"bsonType":"string"},
                           "diagnosis":{"bsonType":["string","null"]},
                           "medication":{"bsonType":["string","null"]},
                           "dosage":{"bsonType":["string","null"]},
                           "instructions":{"bsonType":["string","null"]},
                       }}
    }) if "prescriptions" not in db.list_collection_names() else None
    db.prescriptions.create_index([("date", ASCENDING)])
    db.prescriptions.create_index([("medication", TEXT)])

    # Billing
    db.create_collection("billing", validator={
        "$jsonSchema":{"bsonType":"object","required":["prescription_id","total_amount","paid_amount","billing_date"],
                       "properties":{
                           "prescription_id":{"bsonType":"objectId"},
                           "total_amount":{"bsonType":"double"},
                           "paid_amount":{"bsonType":"double"},
                           "billing_date":{"bsonType":"string"},
                       }}
    }) if "billing" not in db.list_collection_names() else None
    db.billing.create_index([("billing_date", ASCENDING)])

    # Appointments
    db.create_collection("appointments", validator={
        "$jsonSchema":{"bsonType":"object","required":["patient_id","doctor_id","date","time","status"],
                       "properties":{
                           "patient_id":{"bsonType":"objectId"},
                           "doctor_id":{"bsonType":"objectId"},
                           "date":{"bsonType":"string"},
                           "time":{"bsonType":"string"},
                           "reason":{"bsonType":["string","null"]},
                           "status":{"enum":["Scheduled","Completed","Cancelled"]},
                       }}
    }) if "appointments" not in db.list_collection_names() else None
    db.appointments.create_index([("date", ASCENDING), ("time", ASCENDING)])
    db.appointments.create_index([("patient_id", ASCENDING)])
    db.appointments.create_index([("doctor_id", ASCENDING)])

    print("✅ MongoDB ready.")
