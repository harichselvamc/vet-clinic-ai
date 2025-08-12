# app/app.py
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from app.theme import ThemeManager
from app.utils import GuiStream, in_thread
from db.init_db import initialize_db
from seed.insert_dummy_data import insert_dummy_data

from app.tabs.doctors import DoctorsTab
from app.tabs.patients import PatientsTab
from app.tabs.inventory import InventoryTab
from app.tabs.prescriptions import PrescriptionsTab
from app.tabs.billing import BillingTab
from app.tabs.appointments import AppointmentsTab
from app.tabs.ai import AITab  # AI Assistant tab (SOAP + discharge + save Rx)


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("🐾 Veterinary Clinic Management AI")
        self.geometry("1200x760")
        self.minsize(1000, 640)

        self.theme = ThemeManager(self)

        # Initialize Mongo (idempotent) so first run is smooth
        try:
            initialize_db()
        except Exception as e:
            messagebox.showerror("Database error", f"Could not initialize MongoDB:\n{e}")

        self._build_menu()
        self._build_layout()
        self._bind_shortcuts()

    # ---------------- Menu ----------------
    def _build_menu(self):
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        dbmenu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label="Database", menu=dbmenu)
        dbmenu.add_command(label="Initialize (Mongo)", command=self.on_init_db)
        dbmenu.add_command(label="Insert Dummy Data", command=self.on_seed)

        viewmenu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label="View", menu=viewmenu)
        viewmenu.add_checkbutton(label="Dark Mode", command=self.toggle_dark)

        helpmenu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label="Help", menu=helpmenu)
        helpmenu.add_command(
            label="About",
            command=lambda: messagebox.showinfo(
                "About",
                "Veterinary Clinic Management AI\n"
                "Tkinter UI, MongoDB backend.\n"
                "For workflow assistance only – not a medical device."
            )
        )

    # ---------------- Layout ----------------
    def _build_layout(self):
        container = ttk.Frame(self, padding=10)
        container.pack(fill=tk.BOTH, expand=True)

        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # --- Create Log tab FIRST so we have self.log_stream for AI tab ---
        log_tab = ttk.Frame(self.notebook, padding=8)
        self.log_text = tk.Text(log_tab, height=12, wrap="word", state="disabled", relief="flat")
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.theme.style_text(self.log_text)
        self.log_stream = GuiStream(self.log_text)

        # --- Core CRUD tabs ---
        self.tab_doctors = DoctorsTab(self.notebook)
        self.tab_patients = PatientsTab(self.notebook)
        self.tab_inventory = InventoryTab(self.notebook)
        self.tab_prescriptions = PrescriptionsTab(self.notebook)
        self.tab_billing = BillingTab(self.notebook)
        self.tab_appointments = AppointmentsTab(self.notebook)

        # --- AI tab (needs self.log_stream) ---
        self.tab_ai = AITab(self.notebook, self.log_stream)

        # --- Add tabs to notebook (order of appearance) ---
        self.notebook.add(self.tab_doctors, text="Doctors")
        self.notebook.add(self.tab_patients, text="Patients")
        self.notebook.add(self.tab_inventory, text="Inventory")
        self.notebook.add(self.tab_prescriptions, text="Prescriptions")
        self.notebook.add(self.tab_billing, text="Billing")
        self.notebook.add(self.tab_appointments, text="Appointments")
        self.notebook.add(self.tab_ai, text="AI Assistant")
        self.notebook.add(log_tab, text="Log")

        # Footer quick actions
        footer = ttk.Frame(container)
        footer.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(footer, text="Initialize (Mongo)", command=self.on_init_db).pack(side=tk.LEFT)
        ttk.Button(footer, text="Insert Dummy Data", command=self.on_seed).pack(side=tk.LEFT, padx=6)

    # ---------------- Shortcuts ----------------
    def _bind_shortcuts(self):
        self.bind("<Control-f>", lambda e: self._focus_search())
        self.bind("<F5>", lambda e: self._refresh_all())

    def _focus_search(self):
        """Focus the first Entry in the active tab's toolbar (usually the Search box)."""
        try:
            tab = self.notebook.nametowidget(self.notebook.select())
        except Exception:
            return

        # Depth-first search for the first Entry widget
        def _find_entry(widget):
            for child in widget.winfo_children():
                # Prefer Ttk Entry widgets
                if isinstance(child, tk.Entry) or child.winfo_class() == "TEntry":
                    return child
                found = _find_entry(child)
                if found:
                    return found
            return None

        entry = _find_entry(tab)
        if entry is not None:
            entry.focus_set()
            try:
                entry.select_range(0, tk.END)
            except Exception:
                pass
        else:
            tab.focus_set()

    # ---------------- Theme ----------------
    def toggle_dark(self):
        self.theme.apply(not self.theme.dark)
        self.theme.style_text(self.log_text)
        self._refresh_all()

    # ---------------- DB actions ----------------
    def on_init_db(self):
        def task():
            self._log("--- Initializing MongoDB (collections, indexes) ---\n")
            initialize_db()
            self._log("Done.\n")
            self._refresh_all()
        in_thread(task)

    def on_seed(self):
        def task():
            self._log("--- Inserting Dummy Data ---\n")
            insert_dummy_data()
            self._log("Done.\n")
            self._refresh_all()
        in_thread(task)

    # ---------------- Helpers ----------------
    def _refresh_all(self):
        for tab in (
            self.tab_doctors,
            self.tab_patients,
            self.tab_inventory,
            self.tab_prescriptions,
            self.tab_billing,
            self.tab_appointments,
            self.tab_ai,
        ):
            try:
                if hasattr(tab, "refresh"):
                    tab.refresh()
            except Exception as e:
                # Keep UI resilient; log and continue
                self._log(f"[refresh] {tab.__class__.__name__}: {e}\n")

    def _log(self, s: str):
        try:
            self.log_stream.write(s)
        except Exception:
            pass
