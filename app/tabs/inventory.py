# app/tabs/inventory.py
from __future__ import annotations
from app.base import CrudTab
from services.inventory import InventoryService

class InventoryTab(CrudTab):
    columns = ["id","item_name","description","quantity","unit_price","expiry_date"]
    headings= ["ID","Item Name","Description","Quantity","Unit Price","Expiry Date"]

    def query_all(self): return InventoryService.list()

    def insert_row(self, v):
        try: InventoryService.add(v["item_name"], v["description"], int(v["quantity"]), float(v["unit_price"]), v["expiry_date"])
        except ValueError: raise ValueError("Quantity must be int and Unit Price a number.")

    def update_row(self, rid, v):
        try: InventoryService.update(int(rid), v["item_name"], v["description"], int(v["quantity"]), float(v["unit_price"]), v["expiry_date"])
        except ValueError: raise ValueError("Quantity must be int and Unit Price a number.")

    def delete_row(self, rid): InventoryService.delete(int(rid))
