# app/tabs/appointments.py
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from app.base import CrudTab
from services.appointments import AppointmentService
from services.patients import PatientService
from services.doctors import DoctorService

class AppointmentsTab(CrudTab):
    columns = ["id","patient","doctor","date","time","reason","status"]
    headings= ["ID","Patient","Doctor","Date","Time","Reason","Status"]

    def __init__(self, master: tk.Misc) -> None:
        AppointmentService.ensure_table()
        super().__init__(master)

    def query_all(self):
        return AppointmentService.list()

    # ---------- Helpers ----------
    @staticmethod
    def _parse_id(selection: str, value_list: list[str]) -> int:
        """
        Extract numeric ID from combobox selection.
        Accepts '123 - Name' or just 'Name' and resolves from the values list.
        """
        s = (selection or "").strip()
        if not s:
            raise ValueError("Empty selection")
        if " - " in s:
            left = s.split(" - ", 1)[0].strip()
            return int(left)
        for v in value_list:
            if v.endswith(f" - {s}"):
                return int(v.split(" - ", 1)[0])
        raise ValueError(f"Could not resolve selection '{s}' to an ID")

    # ---------- Dialog ----------
    def _dialog(self, title: str, initial: dict|None=None):
        dlg = tk.Toplevel(self); dlg.title(title); dlg.transient(self.winfo_toplevel()); dlg.grab_set()
        frm = ttk.Frame(dlg, padding=10); frm.pack(fill=tk.BOTH, expand=True)

        pats, docs = PatientService.list(), DoctorService.list()
        pat_vals = [f"{p[0]} - {p[1]}" for p in pats]
        doc_vals = [f"{d[0]} - {d[2]}" for d in docs]

        def row(l): 
            r=ttk.Frame(frm); r.pack(fill=tk.X, pady=3)
            ttk.Label(r, text=l, width=16).pack(side=tk.LEFT)
            return r

        r=row("Patient"); v_pat=tk.StringVar()
        cb_pat = ttk.Combobox(r, textvariable=v_pat, state="readonly", values=pat_vals)
        cb_pat.pack(side=tk.LEFT, fill=tk.X, expand=True)

        r=row("Doctor"); v_doc=tk.StringVar()
        cb_doc = ttk.Combobox(r, textvariable=v_doc, state="readonly", values=doc_vals)
        cb_doc.pack(side=tk.LEFT, fill=tk.X, expand=True)

        r=row("Date (YYYY-MM-DD)"); e_date=ttk.Entry(r); e_date.pack(side=tk.LEFT, fill=tk.X, expand=True)
        r=row("Time (HH:MM)"); e_time=ttk.Entry(r); e_time.pack(side=tk.LEFT, fill=tk.X, expand=True)
        r=row("Reason"); e_reason=ttk.Entry(r); e_reason.pack(side=tk.LEFT, fill=tk.X, expand=True)
        r=row("Status"); v_status=tk.StringVar(value="Scheduled")
        ttk.Combobox(r, textvariable=v_status, state="readonly",
                     values=["Scheduled","Completed","Cancelled"]).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Pre-fill for edit
        if initial:
            pat_want = initial.get("patient", "")
            doc_want = initial.get("doctor", "")
            pat_id = initial.get("patient_id")
            doc_id = initial.get("doctor_id")

            match = next((v for v in pat_vals if (pat_id and v.startswith(f"{pat_id} - ")) or (not pat_id and v.endswith(f" - {pat_want}"))), None)
            if match: v_pat.set(match)
            match = next((v for v in doc_vals if (doc_id and v.startswith(f"{doc_id} - ")) or (not doc_id and v.endswith(f" - {doc_want}"))), None)
            if match: v_doc.set(match)

            if initial.get("date"): e_date.insert(0, initial["date"])
            if initial.get("time"): e_time.insert(0, initial["time"])
            if initial.get("reason"): e_reason.insert(0, initial["reason"])
            if initial.get("status"): v_status.set(initial["status"])

        res={"ok":False,"values":None}
        btns=ttk.Frame(frm); btns.pack(fill=tk.X, pady=(8,0))

        def ok():
            try:
                pid = self._parse_id(v_pat.get(), pat_vals)
                did = self._parse_id(v_doc.get(), doc_vals)
            except Exception:
                messagebox.showerror("Invalid", "Bad patient/doctor selection."); return
            res["ok"]=True
            # IMPORTANT: use keys matching AppointmentService signatures (date_str/time_str)
            res["values"]=dict(
                patient_id=pid,
                doctor_id=did,
                date_str=e_date.get().strip(),
                time_str=e_time.get().strip(),
                reason=e_reason.get().strip(),
                status=v_status.get().strip(),
            )
            dlg.destroy()

        ttk.Button(btns, text="Cancel", command=dlg.destroy).pack(side=tk.RIGHT)
        ttk.Button(btns, text="OK", command=ok).pack(side=tk.RIGHT, padx=6)
        dlg.wait_window()
        return res["ok"], res["values"]

    # ---------- CRUD ----------
    def insert_row(self, _):
        ok, data = self._dialog("Add Appointment")
        if ok:
            # matches: add(patient_id, doctor_id, date_str, time_str, reason, status)
            AppointmentService.add(**data)

    def update_row(self, rid, _v):
        sel = self.tree.selection()
        if not sel:
            return
        cur = self.tree.item(sel[0])["values"]
        # cur order: id, patient_name, doctor_name, date, time, reason, status
        init = dict(
            patient=cur[1],
            doctor=cur[2],
            date=cur[3],
            time=cur[4],
            reason=cur[5],
            status=cur[6],
        )
        ok, data = self._dialog("Edit Appointment", init)
        if ok:
            # matches: update(app_id, patient_id, doctor_id, date_str, time_str, reason, status)
            AppointmentService.update(int(rid), **data)

    def delete_row(self, rid):
        AppointmentService.delete(int(rid))
