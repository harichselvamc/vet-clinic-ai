# services/patients.py
from __future__ import annotations
from typing import List, Tuple
from . import get_db, oid

class PatientService:
    @staticmethod
    def list() -> List[Tuple]:
        db = get_db()
        rows=[]
        for p in db.patients.find({}, {"name":1,"species":1,"breed":1,"owner_name":1,"owner_contact":1}):
            rows.append((str(p["_id"]), p.get("name",""), p.get("species",""), p.get("breed",""),
                         p.get("owner_name",""), p.get("owner_contact","")))
        return rows

    @staticmethod
    def add(name: str, species: str, breed: str, owner_name: str, owner_contact: str) -> str:
        res = get_db().patients.insert_one({
            "name":name,"species":species,"breed":breed,
            "owner_name":owner_name,"owner_contact":owner_contact
        })
        return str(res.inserted_id)

    @staticmethod
    def update(pid: str, name: str, species: str, breed: str, owner_name: str, owner_contact: str) -> None:
        get_db().patients.update_one({"_id": oid(pid)}, {"$set":{
            "name":name,"species":species,"breed":breed,
            "owner_name":owner_name,"owner_contact":owner_contact
        }})

    @staticmethod
    def delete(pid: str) -> None:
        get_db().patients.delete_one({"_id": oid(pid)})
