# app/tabs/patients.py
from __future__ import annotations
from app.base import CrudTab
from services.patients import PatientService

class PatientsTab(CrudTab):
    columns = ["id","name","species","breed","owner_name","owner_contact"]
    headings= ["ID","Name","Species","Breed","Owner Name","Owner Contact"]

    def query_all(self): return PatientService.list()
    def insert_row(self, v): PatientService.add(v["name"], v["species"], v["breed"], v["owner_name"], v["owner_contact"])
    def update_row(self, rid, v): PatientService.update(int(rid), v["name"], v["species"], v["breed"], v["owner_name"], v["owner_contact"])
    def delete_row(self, rid): PatientService.delete(int(rid))
