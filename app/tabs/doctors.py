# app/tabs/doctors.py
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from app.base import CrudTab
from services.doctors import DoctorService

class DoctorsTab(CrudTab):
    columns = ["id","vcn","name","phone","email","graduated_year"]
    headings= ["ID","VCN","Name","Phone","Email","Graduated Year"]

    def query_all(self): return DoctorService.list()

    def insert_row(self, v):
        try:
            DoctorService.add(v["vcn"], v["name"], v["phone"], v["email"], int(v["graduated_year"]))
        except ValueError:
            raise ValueError("Graduated Year must be an integer.")

    def update_row(self, rid, v):
        try:
            DoctorService.update(int(rid), v["vcn"], v["name"], v["phone"], v["email"], int(v["graduated_year"]))
        except ValueError:
            raise ValueError("Graduated Year must be an integer.")

    def delete_row(self, rid): DoctorService.delete(int(rid))
