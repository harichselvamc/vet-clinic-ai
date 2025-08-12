# app/theme.py
from __future__ import annotations
import tkinter as tk
from tkinter import ttk
import tkinter.font as tkfont

class ThemeManager:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.style = ttk.Style(root)
        try: self.style.theme_use("clam")
        except tk.TclError: pass

        try:
            self.default_font = tkfont.nametofont("TkDefaultFont")
            self.text_font = tkfont.nametofont("TkTextFont")
            self.fixed_font = tkfont.nametofont("TkFixedFont")
        except tk.TclError:
            self.default_font = tkfont.Font(name="TkDefaultFont", family="Segoe UI", size=10)
            self.text_font = tkfont.Font(name="TkTextFont", family="Segoe UI", size=10)
            self.fixed_font = tkfont.Font(name="TkFixedFont", family="Consolas", size=10)

        self.default_font.configure(family="Segoe UI", size=10)
        self.text_font.configure(family="Segoe UI", size=10)
        self.fixed_font.configure(family="Consolas", size=10)

        self.dark = False
        self.apply(False)

    def apply(self, dark: bool) -> None:
        self.dark = dark
        if dark:
            bg, fg, sub = "#1e1f22", "#e6e6e6", "#26282c"
            muted, border, sel, tree_sel = "#a9b1bb", "#3a3d43", "#2f3136", "#3a65a0"
        else:
            bg, fg, sub = "#f7f7fb", "#222", "#ffffff"
            muted, border, sel, tree_sel = "#616975", "#d9dbe1", "#eef2ff", "#cfe0ff"

        s = self.style
        self.root.configure(bg=bg)
        s.configure(".", background=bg, foreground=fg)
        s.configure("TNotebook", background=bg, borderwidth=0, tabmargins=[8,4,8,0])
        s.configure("TNotebook.Tab", padding=(14,8), background=sub, foreground=fg, font=("Segoe UI", 10))
        s.map("TNotebook.Tab", background=[("selected", sel)], foreground=[("selected", fg)])
        s.configure("TFrame", background=bg)
        s.configure("TLabelframe", background=bg, relief="solid")
        s.configure("TLabelframe.Label", background=bg, foreground=muted)
        s.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 10))
        s.configure("TButton", padding=(10,7), relief="flat", background=sub, foreground=fg, font=("Segoe UI", 10))
        s.configure("Treeview", background=sub, fieldbackground=sub, foreground=fg, rowheight=26,
                    borderwidth=1, font=("Segoe UI", 10))
        s.configure("Treeview.Heading", background=sub, foreground=muted, font=("Segoe UI", 10, "bold"))

    def style_text(self, text: tk.Text):
        if self.dark:
            text.configure(bg="#0f1113", fg="#e6e6e6", insertbackground="#e6e6e6")
        else:
            text.configure(bg="#ffffff", fg="#1f2328", insertbackground="#1f2328")
