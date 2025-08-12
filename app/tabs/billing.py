# app/tabs/billing.py
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from app.base import CrudTab
from services.billing import BillingService
from services.prescriptions import PrescriptionService

class BillingTab(CrudTab):
    columns = ["id","prescription_id","patient","total_amount","paid_amount","billing_date"]
    headings= ["ID","Prescription ID","Patient","Total (₹)","Paid (₹)","Billing Date"]

    def query_all(self): return BillingService.list()

    def insert_row(self, _):
        dlg = tk.Toplevel(self); dlg.title("Generate Bill"); dlg.transient(self.winfo_toplevel()); dlg.grab_set()
        frm = ttk.Frame(dlg, padding=10); frm.pack(fill=tk.BOTH, expand=True)
        presc = PrescriptionService.list()
        def row(l): r=ttk.Frame(frm); r.pack(fill=tk.X, pady=3); ttk.Label(r, text=l, width=14).pack(side=tk.LEFT); return r
        r=row("Prescription"); v=tk.StringVar()
        ttk.Combobox(r, textvariable=v, state="readonly",
                     values=[f"{p[0]} - {p[1]} - {p[5]} ({p[3]})" for p in presc]).pack(side=tk.LEFT, fill=tk.X, expand=True)
        r=row("Total (₹)"); e_total=ttk.Entry(r); e_total.pack(side=tk.LEFT, fill=tk.X, expand=True)
        r=row("Paid (₹)"); e_paid=ttk.Entry(r); e_paid.pack(side=tk.LEFT, fill=tk.X, expand=True)
        btns=ttk.Frame(frm); btns.pack(fill=tk.X, pady=(8,0))
        def ok():
            if not v.get(): messagebox.showerror("Missing","Choose a prescription."); return
            try:
                pid=int(v.get().split(" - ",1)[0]); total=float(e_total.get().strip()); paid=float(e_paid.get().strip())
            except ValueError: messagebox.showerror("Invalid","Amounts must be numbers."); return
            BillingService.add(pid, total, paid); dlg.destroy(); self.refresh()
        ttk.Button(btns, text="Cancel", command=dlg.destroy).pack(side=tk.RIGHT)
        ttk.Button(btns, text="Create", command=ok).pack(side=tk.RIGHT, padx=6)
        dlg.wait_window()

    def update_row(self, rid, v):
        try: paid=float(v["paid_amount"])
        except ValueError: raise ValueError("Paid amount must be a number.")
        BillingService.update_paid(int(rid), paid)

    def delete_row(self, rid): BillingService.delete(int(rid))
