"""Path input with browse button."""

import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path


class PathField(ctk.CTkFrame):
    def __init__(self, master, label: str, is_folder: bool = True, filetypes=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.is_folder = is_folder
        self.filetypes = filetypes or [("All", "*.*")]

        ctk.CTkLabel(self, text=label, anchor="w").pack(fill="x", padx=4, pady=(4, 0))
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=4, pady=4)

        self.entry = ctk.CTkEntry(row, placeholder_text="Click Browse or paste path")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(row, text="Browse", width=80, command=self._browse).pack(side="right")

    def _browse(self):
        if self.is_folder:
            path = filedialog.askdirectory()
        else:
            path = filedialog.askopenfilename(filetypes=self.filetypes)
        if path:
            self.entry.delete(0, "end")
            self.entry.insert(0, path)

    def get(self) -> str:
        return self.entry.get().strip().strip('"')

    def set(self, value: str):
        self.entry.delete(0, "end")
        if value:
            self.entry.insert(0, value)
