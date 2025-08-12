# services/inventory.py
from __future__ import annotations
from typing import List, Tuple
from . import get_db, oid

class InventoryService:
    @staticmethod
    def list() -> List[Tuple]:
        db = get_db()
        rows=[]
        for i in db.inventory.find({}, {"item_name":1,"description":1,"quantity":1,"unit_price":1,"expiry_date":1}):
            rows.append((str(i["_id"]), i.get("item_name",""), i.get("description",""),
                         i.get("quantity",0), i.get("unit_price",0.0), i.get("expiry_date","")))
        return rows

    @staticmethod
    def add(item_name: str, description: str, quantity: int, unit_price: float, expiry_date: str) -> str:
        res = get_db().inventory.insert_one({
            "item_name":item_name,"description":description,
            "quantity":int(quantity),"unit_price":float(unit_price),
            "expiry_date":expiry_date
        })
        return str(res.inserted_id)

    @staticmethod
    def update(iid: str, item_name: str, description: str, quantity: int, unit_price: float, expiry_date: str) -> None:
        get_db().inventory.update_one({"_id": oid(iid)}, {"$set":{
            "item_name":item_name,"description":description,
            "quantity":int(quantity),"unit_price":float(unit_price),
            "expiry_date":expiry_date
        }})

    @staticmethod
    def delete(iid: str) -> None:
        get_db().inventory.delete_one({"_id": oid(iid)})
