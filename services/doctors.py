# services/doctors.py
from __future__ import annotations
from typing import List, Tuple
from . import get_db, oid

class DoctorService:
    @staticmethod
    def list() -> List[Tuple]:
        db = get_db()
        rows = []
        for d in db.doctors.find({}, {"vcn":1,"name":1,"phone":1,"email":1,"graduated_year":1}):
            rows.append((
                str(d["_id"]),
                d.get("vcn",""),
                d.get("name",""),
                d.get("phone",""),
                d.get("email",""),
                d.get("graduated_year",""),
            ))
        return rows

    @staticmethod
    def add(vcn: str, name: str, phone: str, email: str, graduated_year: int) -> str:
        db = get_db()
        res = db.doctors.insert_one({"vcn":vcn,"name":name,"phone":phone,"email":email,"graduated_year":int(graduated_year)})
        return str(res.inserted_id)

    @staticmethod
    def update(doc_id: str, vcn: str, name: str, phone: str, email: str, graduated_year: int) -> None:
        db = get_db()
        db.doctors.update_one({"_id": oid(doc_id)}, {"$set":{
            "vcn":vcn,"name":name,"phone":phone,"email":email,"graduated_year":int(graduated_year)
        }})

    @staticmethod
    def delete(doc_id: str) -> None:
        get_db().doctors.delete_one({"_id": oid(doc_id)})
