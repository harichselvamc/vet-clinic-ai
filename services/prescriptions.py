# services/prescriptions.py
from __future__ import annotations
from typing import List, Tuple
from bson import ObjectId
from . import get_db, oid

class PrescriptionService:
    @staticmethod
    def list() -> List[Tuple]:
        db = get_db()
        pipeline = [
            {"$lookup":{"from":"patients","localField":"patient_id","foreignField":"_id","as":"patient"}},
            {"$lookup":{"from":"doctors","localField":"doctor_id","foreignField":"_id","as":"doctor"}},
            {"$unwind":"$patient"},
            {"$unwind":"$doctor"},
            {"$sort":{"_id":-1}},
            {"$project":{
                "_id":1,
                "patient_name":"$patient.name",
                "doctor_name":"$doctor.name",
                "date":1,"diagnosis":1,"medication":1,"dosage":1,"instructions":1
            }},
        ]
        rows=[]
        for r in db.prescriptions.aggregate(pipeline):
            rows.append((
                str(r["_id"]),
                r.get("patient_name",""),
                r.get("doctor_name",""),
                r.get("date",""),
                r.get("diagnosis",""),
                r.get("medication",""),
                r.get("dosage",""),
                r.get("instructions",""),
            ))
        return rows

    @staticmethod
    def add(patient_id: str, doctor_id: str, diagnosis: str, medication: str, dosage: str, instructions: str, when: str) -> str:
        res = get_db().prescriptions.insert_one({
            "patient_id": oid(patient_id),
            "doctor_id": oid(doctor_id),
            "date": when,
            "diagnosis": diagnosis,
            "medication": medication,
            "dosage": dosage,
            "instructions": instructions,
        })
        return str(res.inserted_id)

    @staticmethod
    def update(pid: str, diagnosis: str, medication: str, dosage: str, instructions: str) -> None:
        get_db().prescriptions.update_one({"_id": oid(pid)}, {"$set":{
            "diagnosis":diagnosis,"medication":medication,"dosage":dosage,"instructions":instructions
        }})

    @staticmethod
    def delete(pid: str) -> None:
        get_db().prescriptions.delete_one({"_id": oid(pid)})
