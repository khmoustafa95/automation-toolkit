"""Dynamic form from tool registry fields."""

import customtkinter as ctk
from gui.widgets.path_field import PathField


class ToolForm(ctk.CTkScrollableFrame):
    def __init__(self, master, tool_meta: dict, defaults: dict | None = None, **kwargs):
        super().__init__(master, **kwargs)
        self.fields = {}
        self.tool_meta = tool_meta
        defaults = defaults or {}

        desc = tool_meta.get("description", "")
        ctk.CTkLabel(
            self, text=desc, wraplength=400, justify="left", font=ctk.CTkFont(size=13)
        ).pack(fill="x", padx=8, pady=8)

        if tool_meta.get("cli_only"):
            ctk.CTkLabel(
                self,
                text="This tool uses step-by-step prompts. Open the CLI menu (option 7 or 10).",
                text_color="orange",
                wraplength=400,
            ).pack(fill="x", padx=8, pady=8)
            return

        for field in tool_meta.get("fields", []):
            name = field["name"]
            ftype = field["type"]
            label = field.get("label", name)
            default = defaults.get(name, field.get("default", ""))

            if ftype == "folder":
                w = PathField(self, label, is_folder=True)
            elif ftype == "file":
                w = PathField(
                    self,
                    label,
                    is_folder=False,
                    filetypes=field.get("filetypes", [("All", "*.*")]),
                )
            elif ftype == "choice":
                w = ctk.CTkFrame(self, fg_color="transparent")
                ctk.CTkLabel(w, text=label, anchor="w").pack(fill="x", padx=4)
                var = ctk.StringVar(value=str(default or field["choices"][0]))
                menu = ctk.CTkOptionMenu(w, variable=var, values=field["choices"])
                menu.pack(fill="x", padx=4, pady=4)
                w.get = lambda v=var: v.get()
                w.set = lambda val, v=var: v.set(str(val))
            else:
                w = ctk.CTkFrame(self, fg_color="transparent")
                ctk.CTkLabel(w, text=label, anchor="w").pack(fill="x", padx=4)
                entry = ctk.CTkEntry(w)
                entry.pack(fill="x", padx=4, pady=4)
                if default:
                    entry.insert(0, str(default))
                w.get = entry.get
                w.set = entry.insert

            w.pack(fill="x", pady=4)
            self.fields[name] = w

    def get_values(self) -> dict:
        values = {}
        for name, widget in self.fields.items():
            if hasattr(widget, "get"):
                values[name] = widget.get()
        return values
