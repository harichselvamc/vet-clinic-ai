# app/base.py
from __future__ import annotations
import csv, tkinter as tk
from tkinter import ttk, filedialog, messagebox

class CrudTab(ttk.Frame):
    columns: list[str] = []
    headings: list[str] = []
    idcol: str = "id"

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)
        self._sort_col = None
        self._sort_desc = False
        self._build_toolbar()
        self._build_table()
        self._build_form()
        self._build_buttons()
        self.refresh()

    # ---- UI
    def _build_toolbar(self):
        bar = ttk.Frame(self); bar.pack(fill=tk.X, pady=(0,8))
        ttk.Label(bar, text="Search").pack(side=tk.LEFT)
        self._filter = tk.StringVar()
        ent = ttk.Entry(bar, textvariable=self._filter)
        ent.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        ent.bind("<KeyRelease>", lambda _e: self.refresh())
        ttk.Button(bar, text="Clear", command=self._clear_filter).pack(side=tk.LEFT)
        ttk.Button(bar, text="Export CSV", command=self.export_csv).pack(side=tk.LEFT, padx=6)

    def _build_table(self):
        top = ttk.Frame(self); top.pack(fill=tk.BOTH, expand=True)
        self.tree = ttk.Treeview(top, columns=self.columns, show="headings", selectmode="browse")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,6))
        for col, head in zip(self.columns, self.headings, strict=False):
            self.tree.heading(col, text=head, anchor=tk.W, command=lambda c=col: self._on_sort(c))
            self.tree.column(col, width=140, anchor=tk.W, stretch=True)
        vsb = ttk.Scrollbar(top, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set); vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _build_form(self):
        self.form = ttk.Labelframe(self, text="Details", padding=10)
        self.form.pack(fill=tk.X, pady=(10,6))
        self.inputs: dict[str, tk.Entry] = {}
        for col, head in zip(self.columns, self.headings, strict=False):
            if col == self.idcol: continue
            row = ttk.Frame(self.form); row.pack(fill=tk.X, pady=3)
            ttk.Label(row, text=head, width=18).pack(side=tk.LEFT)
            ent = ttk.Entry(row); ent.pack(side=tk.LEFT, fill=tk.X, expand=True)
            self.inputs[col] = ent

    def _build_buttons(self):
        bar = ttk.Frame(self); bar.pack(fill=tk.X, pady=(6,0))
        ttk.Button(bar, text="Add", command=self.on_add).pack(side=tk.LEFT)
        ttk.Button(bar, text="Update", command=self.on_update).pack(side=tk.LEFT, padx=6)
        ttk.Button(bar, text="Delete", command=self.on_delete).pack(side=tk.LEFT)
        ttk.Button(bar, text="Refresh", command=self.refresh).pack(side=tk.RIGHT)

    # ---- hooks
    def query_all(self) -> list[tuple]: raise NotImplementedError
    def insert_row(self, values: dict[str,str]) -> None: raise NotImplementedError
    def update_row(self, row_id: int, values: dict[str,str]) -> None: raise NotImplementedError
    def delete_row(self, row_id: int) -> None: raise NotImplementedError

    # ---- logic
    def _clear_filter(self): self._filter.set(""); self.refresh()
    def _on_select(self, _evt=None):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        for col, val in zip(self.columns, vals, strict=False):
            if col == self.idcol: continue
            ent = self.inputs.get(col); 
            if ent is not None:
                ent.delete(0, tk.END); ent.insert(0, str(val))
    def _get_selected_id(self):
        sel = self.tree.selection()
        return None if not sel else self.tree.item(sel[0])["values"][0]
    def _get_form_values(self):
        return {k: e.get().strip() for k, e in self.inputs.items()}
    def _on_sort(self, col: str):
        if self._sort_col == col: self._sort_desc = not self._sort_desc
        else: self._sort_col, self._sort_desc = col, False
        self.refresh()
    def _apply_filter_sort(self, rows: list[tuple]) -> list[tuple]:
        q = self._filter.get().strip().lower()
        if q: rows = [r for r in rows if any(q in str(v).lower() for v in r)]
        if self._sort_col:
            idx = self.columns.index(self._sort_col)
            rows.sort(key=lambda r: str(r[idx]).lower(), reverse=self._sort_desc)
        return rows
    def refresh(self):
        for iid in self.tree.get_children(): self.tree.delete(iid)
        rows = self._apply_filter_sort(self.query_all())
        for i, row in enumerate(rows):
            tag = "odd" if i % 2 else "even"
            self.tree.insert("", "end", values=row, tags=(tag,))
        # zebra
        dark = isinstance(self.winfo_toplevel(), tk.Tk) and getattr(self.winfo_toplevel(), "dark", False)
        self.tree.tag_configure("even", background="#23262a" if dark else "#ffffff")
        self.tree.tag_configure("odd", background="#1f2226" if dark else "#f6f7fb")
        for e in self.inputs.values(): e.delete(0, tk.END)

    # ---- actions
    def on_add(self):
        try: self.insert_row(self._get_form_values()); self.refresh()
        except Exception as e: messagebox.showerror("Add failed", str(e))
    def on_update(self):
        rid = self._get_selected_id()
        if rid is None: messagebox.showinfo("Select a row", "Please select a row to update."); return
        try: self.update_row(rid, self._get_form_values()); self.refresh()
        except Exception as e: messagebox.showerror("Update failed", str(e))
    def on_delete(self):
        rid = self._get_selected_id()
        if rid is None: messagebox.showinfo("Select a row", "Please select a row to delete."); return
        if not messagebox.askyesno("Confirm", f"Delete record #{rid}?"): return
        try: self.delete_row(rid); self.refresh()
        except Exception as e: messagebox.showerror("Delete failed", str(e))

    # ---- export
    def export_csv(self):
        rows = [self.tree.item(i)["values"] for i in self.tree.get_children()]
        if not rows: messagebox.showinfo("Export", "Nothing to export."); return
        f = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if not f: return
        with open(f, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(self.headings)
            for r in rows: w.writerow(r)
        messagebox.showinfo("Export", f"Saved to {f}")
