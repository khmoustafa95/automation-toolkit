#!/usr/bin/env python3
"""Merge multiple PDFs in a folder into one document."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from pypdf import PdfWriter

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.pdf_utils import is_valid_pdf
from utils.ui_helpers import confirm, print_banner

logger = setup_logger()


def combine_pdfs_in_folder(folder_path, output_name):
    folder = Path(folder_path)
    pdf_files = sorted([f for f in folder.glob("*.pdf") if f.name != f"{output_name}.pdf"])

    if len(pdf_files) < 2:
        return False, "Need at least 2 PDF files to combine."

    try:
        merger = PdfWriter()
        for pdf in pdf_files:
            is_valid, _ = is_valid_pdf(pdf)
            if is_valid:
                merger.append(pdf)
            else:
                logger.warning(f"Skipping corrupt: {pdf.name}")

        output_path = folder / f"{output_name}.pdf"
        with open(output_path, "wb") as f:
            merger.write(f)
        merger.close()
        return True, output_path
    except Exception as e:
        logger.error(f"PDF merge error: {e}")
        return False, str(e)


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("PDF COMBINING TOOL")
        opts["folder"] = get_path_input("Select folder containing PDFs", is_folder=True)
        if not opts["folder"]:
            return None
        opts["output_name"] = input("Output filename [combined]: ").strip() or "combined"
        out = opts["folder"] / f"{opts['output_name']}.pdf"
        if out.exists() and not confirm(f"Overwrite {out.name}?"):
            return None
    return opts


def execute(options, dry_run=False):
    folder = Path(options["folder"])
    output_name = options.get("output_name", "combined")
    pdf_count = len(list(folder.glob("*.pdf")))

    if dry_run:
        return {"dry_run": True, "files": pdf_count, "output": f"{output_name}.pdf"}

    success, result = combine_pdfs_in_folder(folder, output_name)
    if success:
        print(f"\n✅ Combined: {result}")
        return {"success": True, "output": str(result)}
    return {"error": result}


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
