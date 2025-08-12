# services/billing.py
from __future__ import annotations
from typing import List, Tuple
from . import get_db, oid

class BillingService:
    @staticmethod
    def list() -> List[Tuple]:
        db = get_db()
        pipeline = [
            {"$lookup":{"from":"prescriptions","localField":"prescription_id","foreignField":"_id","as":"rx"}},
            {"$unwind":"$rx"},
            {"$lookup":{"from":"patients","localField":"rx.patient_id","foreignField":"_id","as":"patient"}},
            {"$unwind":"$patient"},
            {"$sort":{"_id":-1}},
            {"$project":{
                "_id":1,
                "prescription_id":"$prescription_id",
                "patient_name":"$patient.name",
                "total_amount":1,"paid_amount":1,"billing_date":1
            }},
        ]
        rows=[]
        for r in db.billing.aggregate(pipeline):
            rows.append((
                str(r["_id"]),
                str(r["prescription_id"]),
                r.get("patient_name",""),
                float(r.get("total_amount",0.0)),
                float(r.get("paid_amount",0.0)),
                r.get("billing_date",""),
            ))
        return rows

    @staticmethod
    def add(prescription_id: str, total_amount: float, paid_amount: float, when: str) -> str:
        res = get_db().billing.insert_one({
            "prescription_id": oid(prescription_id),
            "total_amount": float(total_amount),
            "paid_amount": float(paid_amount),
            "billing_date": when,
        })
        return str(res.inserted_id)

    @staticmethod
    def update_paid(bill_id: str, paid_amount: float) -> None:
        get_db().billing.update_one({"_id": oid(bill_id)}, {"$set":{"paid_amount": float(paid_amount)}})

    @staticmethod
    def delete(bill_id: str) -> None:
        get_db().billing.delete_one({"_id": oid(bill_id)})
