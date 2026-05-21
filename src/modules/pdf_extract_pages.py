"""Extract specific pages from a single PDF."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.pdf_utils import (
    parse_page_selection,
    is_valid_pdf,
    extract_pages_from_pdf,
    get_pdf_page_count,
)
from utils.ui_helpers import print_banner

logger = setup_logger()


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("PDF PAGE EXTRACTION TOOL")
        opts["pdf_file"] = get_path_input("Select PDF file", is_folder=False)
        if not opts["pdf_file"]:
            return None
        valid, err = is_valid_pdf(opts["pdf_file"])
        if not valid:
            print(err)
            return None
        total = get_pdf_page_count(opts["pdf_file"])
        print(f"PDF has {total} page(s). Examples: 1,3-5,8")
        opts["pages"] = input("Pages to extract: ").strip()
        opts["selected_pages"] = parse_page_selection(opts["pages"], total)
        if not opts["selected_pages"]:
            print("No valid pages.")
            return None
        opts["output_name"] = input("Output name: ").strip() or f"{opts['pdf_file'].stem}_extracted"
    return opts


def execute(options, dry_run=False):
    pdf_file = Path(options["pdf_file"])
    pages = options.get("selected_pages") or parse_page_selection(
        options["pages"], get_pdf_page_count(pdf_file)
    )
    output_name = options.get("output_name", f"{pdf_file.stem}_extracted")
    output_path = pdf_file.parent / f"{output_name}.pdf"

    if dry_run:
        return {"dry_run": True, "pages": pages, "output": str(output_path)}

    ok, msg, count = extract_pages_from_pdf(pdf_file, output_path, pages)
    if ok:
        print(f"✅ Extracted {count} page(s) → {output_path}")
        return {"success": True, "output": str(output_path), "pages": count}
    return {"error": msg}


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
