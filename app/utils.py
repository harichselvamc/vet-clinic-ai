# app/utils.py
from __future__ import annotations
import io, threading, tkinter as tk
from tkinter import messagebox

def in_thread(fn, on_error=None):
    def run():
        try: fn()
        except BaseException as e:
            if on_error: on_error(e)
    threading.Thread(target=run, daemon=True).start()

def confirm(title: str, msg: str) -> bool:
    return messagebox.askyesno(title, msg)

class GuiStream(io.TextIOBase):
    def __init__(self, widget: tk.Text) -> None:
        self.widget = widget
    def write(self, s: str) -> int:
        if s:
            self.widget.after(0, self._append, s)
            return len(s)
        return 0
    def flush(self) -> None: ...
    def _append(self, s: str) -> None:
        self.widget.configure(state="normal")
        self.widget.insert("end", s)
        self.widget.see("end")
        self.widget.configure(state="disabled")
