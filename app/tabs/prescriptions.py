# app/tabs/prescriptions.py
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from app.base import CrudTab
from services.prescriptions import PrescriptionService
from services.patients import PatientService
from services.doctors import DoctorService

class PrescriptionsTab(CrudTab):
    columns = ["id","patient","doctor","date","diagnosis","medication","dosage","instructions"]
    headings= ["ID","Patient","Doctor","Date","Diagnosis","Medication","Dosage","Instructions"]

    def query_all(self): return PrescriptionService.list()

    def insert_row(self, _v_unused):
        # modal to pick patient & doctor + fields
        dlg = tk.Toplevel(self); dlg.title("Add Prescription"); dlg.transient(self.winfo_toplevel()); dlg.grab_set()
        frm = ttk.Frame(dlg, padding=10); frm.pack(fill=tk.BOTH, expand=True)

        pats = PatientService.list()
        docs = DoctorService.list()

        def row(lab): r=ttk.Frame(frm); r.pack(fill=tk.X, pady=3); ttk.Label(r, text=lab, width=14).pack(side=tk.LEFT); return r

        r=row("Patient"); v_pat=tk.StringVar()
        ttk.Combobox(r, textvariable=v_pat, state="readonly",
                     values=[f"{p[0]} - {p[1]}" for p in pats]).pack(side=tk.LEFT, fill=tk.X, expand=True)
        r=row("Doctor"); v_doc=tk.StringVar()
        ttk.Combobox(r, textvariable=v_doc, state="readonly",
                     values=[f"{d[0]} - {d[2]}" for d in docs]).pack(side=tk.LEFT, fill=tk.X, expand=True)
        fields={}
        for lab in ("Diagnosis","Medication","Dosage","Instructions"):
            r=row(lab); ent=ttk.Entry(r); ent.pack(side=tk.LEFT, fill=tk.X, expand=True); fields[lab.lower()]=ent

        btns=ttk.Frame(frm); btns.pack(fill=tk.X, pady=(8,0))
        def ok():
            if not v_pat.get() or not v_doc.get(): messagebox.showerror("Missing","Select patient & doctor."); return
            pid = int(v_pat.get().split(" - ",1)[0]); did = int(v_doc.get().split(" - ",1)[0])
            PrescriptionService.add(pid, did,
                                    fields["diagnosis"].get().strip(),
                                    fields["medication"].get().strip(),
                                    fields["dosage"].get().strip(),
                                    fields["instructions"].get().strip())
            dlg.destroy(); self.refresh()
        ttk.Button(btns, text="Cancel", command=dlg.destroy).pack(side=tk.RIGHT)
        ttk.Button(btns, text="Add", command=ok).pack(side=tk.RIGHT, padx=6)
        dlg.wait_window()

    def update_row(self, rid, v):
        PrescriptionService.update(int(rid), v["diagnosis"], v["medication"], v["dosage"], v["instructions"])

    def delete_row(self, rid): PrescriptionService.delete(int(rid))
