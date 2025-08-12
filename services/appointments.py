# services/appointments.py
from __future__ import annotations
from typing import List, Tuple
from . import get_db, oid

class AppointmentService:
    @staticmethod
    def ensure_table():
        # For Mongo, we ensure indexes via initialize_db(); nothing else needed here.
        pass

    @staticmethod
    def list() -> List[Tuple]:
        db = get_db()
        pipeline = [
            {"$lookup":{"from":"patients","localField":"patient_id","foreignField":"_id","as":"patient"}},
            {"$lookup":{"from":"doctors","localField":"doctor_id","foreignField":"_id","as":"doctor"}},
            {"$unwind":"$patient"},
            {"$unwind":"$doctor"},
            {"$sort":{"date":-1,"time":-1}},
            {"$project":{"_id":1,"patient_name":"$patient.name","doctor_name":"$doctor.name",
                         "date":1,"time":1,"reason":1,"status":1}}
        ]
        rows=[]
        for r in db.appointments.aggregate(pipeline):
            rows.append((
                str(r["_id"]),
                r.get("patient_name",""),
                r.get("doctor_name",""),
                r.get("date",""),
                r.get("time",""),
                r.get("reason",""),
                r.get("status",""),
            ))
        return rows

    @staticmethod
    def add(patient_id: str, doctor_id: str, date_str: str, time_str: str, reason: str, status: str="Scheduled") -> str:
        res = get_db().appointments.insert_one({
            "patient_id": oid(patient_id),
            "doctor_id": oid(doctor_id),
            "date": date_str,
            "time": time_str,
            "reason": reason,
            "status": status
        })
        return str(res.inserted_id)

    @staticmethod
    def update(app_id: str, patient_id: str, doctor_id: str, date_str: str, time_str: str, reason: str, status: str) -> None:
        get_db().appointments.update_one({"_id": oid(app_id)}, {"$set":{
            "patient_id": oid(patient_id),
            "doctor_id": oid(doctor_id),
            "date": date_str,
            "time": time_str,
            "reason": reason,
            "status": status
        }})

    @staticmethod
    def delete(app_id: str) -> None:
        get_db().appointments.delete_one({"_id": oid(app_id)})
