#!/usr/bin/env python3
"""NGO Automation Toolkit — CustomTkinter GUI."""

import sys
import threading
from pathlib import Path

import customtkinter as ctk

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import setup_logger
from utils.config_loader import load_config, save_config, list_workflows
from utils.tool_registry import TOOL_REGISTRY, list_by_category
from utils.job_runner import run_tool
from utils.workflow_runner import run_workflow
from utils.ui_helpers import open_path_in_explorer, set_language
from gui.widgets.tool_form import ToolForm

logger = setup_logger()


class ToolkitApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("NGO Automation Toolkit")
        self.geometry("960x640")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.config = load_config()
        set_language(self.config.get("language", "en"))
        self._current_tool_key = None
        self._last_output = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main()

    def _build_sidebar(self):
        side = ctk.CTkFrame(self, width=220, corner_radius=0)
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_rowconfigure(10, weight=1)

        ctk.CTkLabel(side, text="NGO Toolkit", font=ctk.CTkFont(size=18, weight="bold")).pack(
            pady=(16, 8), padx=12
        )

        lang_row = ctk.CTkFrame(side, fg_color="transparent")
        lang_row.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(lang_row, text="Language:").pack(side="left")
        self.lang_var = ctk.StringVar(value=self.config.get("language", "en"))
        ctk.CTkOptionMenu(
            lang_row, values=["en", "ar"], variable=self.lang_var, command=self._on_lang_change, width=70
        ).pack(side="right")

        self.tool_buttons = []
        for category, tools in list_by_category().items():
            ctk.CTkLabel(side, text=category, font=ctk.CTkFont(weight="bold")).pack(
                anchor="w", padx=12, pady=(12, 4)
            )
            for key, meta in tools:
                btn = ctk.CTkButton(
                    side,
                    text=meta["title"],
                    anchor="w",
                    fg_color="transparent",
                    text_color=("gray10", "gray90"),
                    hover_color=("gray70", "gray30"),
                    command=lambda k=key: self._select_tool(k),
                )
                btn.pack(fill="x", padx=8, pady=2)
                self.tool_buttons.append((key, btn))

        ctk.CTkLabel(side, text="Workflows", font=ctk.CTkFont(weight="bold")).pack(
            anchor="w", padx=12, pady=(12, 4)
        )
        for wf in list_workflows():
            ctk.CTkButton(
                side, text=wf.replace("_", " ").title(), command=lambda w=wf: self._run_workflow(w)
            ).pack(fill="x", padx=8, pady=2)

    def _build_main(self):
        self.main = ctk.CTkFrame(self)
        self.main.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_rowconfigure(3, weight=0)
        self.main.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            self.main, text="Select a tool from the sidebar", font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.grid(row=0, column=0, sticky="w", padx=8, pady=8)

        self.form_container = ctk.CTkFrame(self.main, fg_color="transparent")
        self.form_container.grid(row=1, column=0, sticky="nsew")
        self.form_container.grid_rowconfigure(0, weight=1)
        self.form_container.grid_columnconfigure(0, weight=1)

        self.form_frame = None

        btn_row = ctk.CTkFrame(self.main, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="ew", padx=8, pady=8)

        ctk.CTkButton(btn_row, text="Preview (dry-run)", command=self._dry_run).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="Run", command=self._run, fg_color="green").pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="Open output folder", command=self._open_output).pack(side="left", padx=4)

        self.progress = ctk.CTkProgressBar(self.main, mode="indeterminate")
        self.progress.grid(row=3, column=0, sticky="ew", padx=8, pady=4)
        self.progress.grid_remove()

        ctk.CTkLabel(self.main, text="Log", anchor="w").grid(row=4, column=0, sticky="w", padx=8)
        self.log_box = ctk.CTkTextbox(self.main, height=140)
        self.log_box.grid(row=5, column=0, sticky="nsew", padx=8, pady=(0, 8))

    def _log(self, msg: str):
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")

    def _on_lang_change(self, lang: str):
        set_language(lang)
        self.config["language"] = lang
        save_config(self.config)

    def _select_tool(self, key: str):
        self._current_tool_key = key
        meta = TOOL_REGISTRY[key]
        self.title_label.configure(text=meta["title"])

        if self.form_frame:
            self.form_frame.destroy()

        defaults = self.config.get("defaults", {})
        self.form_frame = ToolForm(self.form_container, meta, defaults=defaults)
        self.form_frame.grid(row=0, column=0, sticky="nsew")
        self._log(f"Selected: {meta['title']}")

    def _collect_options(self) -> dict | None:
        if not self._current_tool_key or not self.form_frame:
            self._log("Select a tool first.")
            return None
        if TOOL_REGISTRY[self._current_tool_key].get("cli_only"):
            self._log("Use CLI for this tool.")
            return None
        opts = self.form_frame.get_values()
        meta = TOOL_REGISTRY[self._current_tool_key]
        for field in meta.get("fields", []):
            if field.get("required") and not opts.get(field["name"]):
                self._log(f"Missing: {field['label']}")
                return None
        if "column_index" in opts:
            try:
                opts["column_index"] = int(opts["column_index"]) - 1
            except ValueError:
                self._log("Column must be a number.")
                return None
        for num_key in ("pages_per_file", "rotation", "min_pages", "start_row", "batch_size", "threshold"):
            if num_key in opts and opts[num_key]:
                try:
                    opts[num_key] = int(opts[num_key])
                except ValueError:
                    pass
        if "batch_size" in opts and opts.get("batch_size") == 0:
            opts["batch_size"] = 999999
        if "pdf_file" in opts:
            opts["pdf_file"] = Path(opts["pdf_file"])
        for folder_key in ("folder", "input_folder", "output_folder", "excel_file", "files_folder"):
            if folder_key in opts and opts[folder_key]:
                opts[folder_key] = Path(opts[folder_key])
        if "pages" in opts and "selected_pages" not in opts:
            from utils.pdf_utils import parse_page_selection, get_pdf_page_count
            pdf = opts.get("pdf_file") or sorted(opts.get("input_folder", Path(".")).glob("*.pdf"))[0]
            max_p = get_pdf_page_count(pdf)
            opts["selected_pages"] = parse_page_selection(opts["pages"], max_p)
        return opts

    def _run_async(self, fn):
        self.progress.grid()
        self.progress.start()

        def worker():
            try:
                result = fn()
                self.after(0, lambda: self._on_done(result))
            except Exception as e:
                self.after(0, lambda: self._on_done({"error": str(e)}))

        threading.Thread(target=worker, daemon=True).start()

    def _on_done(self, result: dict):
        self.progress.stop()
        self.progress.grid_remove()
        if result.get("error"):
            self._log(f"❌ {result['error']}")
        elif result.get("cancelled"):
            self._log("Cancelled.")
        else:
            self._log(f"✅ Done: {result}")
            if result.get("output"):
                self._last_output = result["output"]
        logger.info(f"GUI run result: {result}")

    def _dry_run(self):
        opts = self._collect_options()
        if not opts:
            return
        key = self._current_tool_key
        self._run_async(lambda: run_tool(key, opts, dry_run=True))

    def _run(self):
        opts = self._collect_options()
        if not opts:
            return
        key = self._current_tool_key
        self._run_async(lambda: run_tool(key, opts, dry_run=False))

    def _run_workflow(self, name: str):
        self._run_async(lambda: run_workflow(name, dry_run=False))

    def _open_output(self):
        if self._last_output:
            open_path_in_explorer(self._last_output)
        else:
            self._log("No output path yet. Run a tool first.")


def main():
    logger.info("GUI started")
    app = ToolkitApp()
    app.mainloop()


if __name__ == "__main__":
    main()
