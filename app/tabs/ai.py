# app/tabs/ai.py
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from analytics.assistant import generate_soap, make_tamil_discharge, SOAP
from services.patients import PatientService
from services.doctors import DoctorService
from services.prescriptions import PrescriptionService


class AITab(ttk.Frame):
    """AI Assistant: paste owner narrative -> SOAP +  discharge -> save as Rx."""

    def __init__(self, master: tk.Misc, log_stream) -> None:
        super().__init__(master, padding=12)
        self.log_stream = log_stream
        self._build_ui()

    # ---------- UI ----------
    def _build_ui(self):
        # Header
        ttk.Label(self, text="AI Assistant – SOAP & Discharge", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        # Selectors + Generate
        top = ttk.Frame(self); top.pack(fill=tk.X, pady=(8,6))
        ttk.Label(top, text="Patient", width=12).pack(side=tk.LEFT)
        self.var_patient = tk.StringVar()
        self.cb_patient = ttk.Combobox(top, textvariable=self.var_patient, state="readonly", width=40)
        self.cb_patient.pack(side=tk.LEFT, padx=(0,10))

        ttk.Label(top, text="Doctor", width=10).pack(side=tk.LEFT)
        self.var_doctor = tk.StringVar()
        self.cb_doctor = ttk.Combobox(top, textvariable=self.var_doctor, state="readonly", width=40)
        self.cb_doctor.pack(side=tk.LEFT, padx=(0,10))

        ttk.Button(top, text="Refresh Lists", command=self._load_lists).pack(side=tk.LEFT)
        ttk.Button(top, text="Generate SOAP", command=self.on_generate).pack(side=tk.LEFT, padx=8)

        # Owner Narrative
        in_frame = ttk.Labelframe(self, text="Owner Narrative (paste free text; e.g., 'Dog scratching ear, temp 102F, weight 12 kg')")
        in_frame.pack(fill=tk.BOTH, expand=True, pady=(6,6))
        self.txt_owner = tk.Text(in_frame, height=6, wrap="word")
        self.txt_owner.pack(fill=tk.BOTH, expand=True)

        # Output: SOAP + Tamil
        split = ttk.Frame(self); split.pack(fill=tk.BOTH, expand=True)
        left = ttk.Frame(split); left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,6))
        right = ttk.Frame(split); right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # SOAP fields
        self._soap_fields = {}
        for lab in ("Subjective", "Objective", "Assessment", "Plan"):
            box = ttk.Labelframe(left, text=lab)
            box.pack(fill=tk.BOTH, expand=True, pady=4)
            t = tk.Text(box, height=4, wrap="word")
            t.pack(fill=tk.BOTH, expand=True)
            self._soap_fields[lab.lower()] = t

        # Tags & Reasons (explainability)
        explain = ttk.Labelframe(left, text="Why this suggestion?")
        explain.pack(fill=tk.BOTH, expand=False, pady=(4,0))
        self.lbl_tags = ttk.Label(explain, text="Tags: —")
        self.lbl_tags.pack(anchor="w")
        self.txt_reasons = tk.Text(explain, height=3, wrap="word")
        self.txt_reasons.pack(fill=tk.BOTH, expand=True)

        # Tamil discharge
        tamil_box = ttk.Labelframe(right, text="Discharge Note")
        tamil_box.pack(fill=tk.BOTH, expand=True)
        self.txt_tamil = tk.Text(tamil_box, height=16, wrap="word")
        self.txt_tamil.pack(fill=tk.BOTH, expand=True)

        # Prescription preview/edit
        rx = ttk.Labelframe(self, text="Prescription (editable before saving)")
        rx.pack(fill=tk.X, pady=(6,0))
        self.ent_diag = self._rx_row(rx, "Diagnosis")
        self.ent_med  = self._rx_row(rx, "Medication")
        self.ent_dose = self._rx_row(rx, "Dosage")
        self.ent_inst = self._rx_row(rx, "Instructions")

        # Actions
        bar = ttk.Frame(self); bar.pack(fill=tk.X, pady=(8,0))
        ttk.Button(bar, text="Clear", command=self._clear_all).pack(side=tk.LEFT)
        ttk.Button(bar, text="Save as Prescription", command=self.on_save).pack(side=tk.RIGHT)

        # Load lists initially
        self._load_lists()

    def _rx_row(self, parent, label: str) -> ttk.Entry:
        row = ttk.Frame(parent); row.pack(fill=tk.X, pady=3)
        ttk.Label(row, text=label, width=12).pack(side=tk.LEFT)
        ent = ttk.Entry(row)
        ent.pack(side=tk.LEFT, fill=tk.X, expand=True)
        return ent

    # ---------- Data ----------
    def _load_lists(self):
        pats = PatientService.list()
        docs = DoctorService.list()
        self.cb_patient["values"] = [f"{p[0]} - {p[1]}" for p in pats]
        self.cb_doctor["values"] = [f"{d[0]} - {d[2]}" for d in docs]
        if pats and not self.var_patient.get():
            self.var_patient.set(f"{pats[0][0]} - {pats[0][1]}")
        if docs and not self.var_doctor.get():
            self.var_doctor.set(f"{docs[0][0]} - {docs[0][2]}")

    # ---------- Actions ----------
    def on_generate(self):
        text = self.txt_owner.get("1.0", "end").strip()
        if not text:
            messagebox.showinfo("Input needed", "Please paste the owner's narrative first.")
            return
        soap = generate_soap(text)
        self._fill_outputs(soap)

        # Patient name for discharge title
        pet_name = ""
        sel = self.var_patient.get()
        if sel:
            try:
                pet_name = sel.split(" - ", 1)[1]
            except Exception:
                pass
        self.txt_tamil.delete("1.0", "end")
        self.txt_tamil.insert("1.0", make_tamil_discharge(pet_name, soap))

        # Fill Rx fields
        self.ent_diag.delete(0, "end"); self.ent_diag.insert(0, soap.diagnosis)
        self.ent_med.delete(0, "end");  self.ent_med.insert(0, soap.medication)
        self.ent_dose.delete(0, "end"); self.ent_dose.insert(0, soap.dosage)
        self.ent_inst.delete(0, "end"); self.ent_inst.insert(0, soap.instructions)

        self._log("AI: Generated SOAP and discharge.\n")

    def on_save(self):
        if not self.var_patient.get() or not self.var_doctor.get():
            messagebox.showerror("Missing", "Please select a patient and a doctor.")
            return
        try:
            patient_id = int(self.var_patient.get().split(" - ", 1)[0])
            doctor_id  = int(self.var_doctor.get().split(" - ", 1)[0])
        except ValueError:
            messagebox.showerror("Invalid", "Bad patient/doctor selection.")
            return

        diagnosis = self.ent_diag.get().strip()
        medication = self.ent_med.get().strip()
        dosage = self.ent_dose.get().strip()
        instructions = self.ent_inst.get().strip()

        if not diagnosis:
            messagebox.showerror("Missing", "Diagnosis is required to save a prescription.")
            return

        rx_id = PrescriptionService.add(
            patient_id, doctor_id, diagnosis, medication, dosage, instructions, when=date.today().isoformat()
        )
        self._log(f"Saved prescription #{rx_id} for patient {patient_id}.\n")
        messagebox.showinfo("Saved", f"Prescription #{rx_id} saved.")

    def _fill_outputs(self, soap: SOAP):
        self._soap_fields["subjective"].delete("1.0", "end")
        self._soap_fields["subjective"].insert("1.0", soap.subjective)
        self._soap_fields["objective"].delete("1.0", "end")
        self._soap_fields["objective"].insert("1.0", soap.objective)
        self._soap_fields["assessment"].delete("1.0", "end")
        self._soap_fields["assessment"].insert("1.0", soap.assessment)
        self._soap_fields["plan"].delete("1.0", "end")
        self._soap_fields["plan"].insert("1.0", soap.plan)

        self.lbl_tags.config(text="Tags: " + (", ".join(soap.tags) if soap.tags else "—"))
        self.txt_reasons.delete("1.0", "end")
        if soap.reasons:
            self.txt_reasons.insert("1.0", "\n".join(f"• {r}" for r in soap.reasons))

    def _clear_all(self):
        self.txt_owner.delete("1.0", "end")
        for t in self._soap_fields.values():
            t.delete("1.0", "end")
        self.txt_tamil.delete("1.0", "end")
        for ent in (self.ent_diag, self.ent_med, self.ent_dose, self.ent_inst):
            ent.delete(0, "end")

    # ---------- Logging ----------
    def _log(self, s: str):
        try:
            self.log_stream.write(s)
        except Exception:
            pass
