"""PDF Splitting — split PDFs into chunks by page count."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.pdf_utils import split_pdfs_in_folder
from utils.ui_helpers import confirm, print_banner, print_summary

logger = setup_logger()


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("PDF SPLITTING TOOL")
        opts["input_folder"] = get_path_input("Select input folder (PDFs)", is_folder=True)
        if not opts["input_folder"]:
            return None
        opts["output_folder"] = get_path_input("Select output folder", is_folder=True)
        if not opts["output_folder"]:
            return None
        try:
            opts["pages_per_file"] = int(input("Pages per file: ").strip())
        except ValueError:
            print("Invalid number.")
            return None
        opts["naming_pattern"] = input("Pattern [split_{number}_{part}]: ").strip() or "split_{number}_{part}"
        if not confirm("Proceed with split?"):
            return None
    return opts


def execute(options, dry_run=False):
    input_folder = Path(options["input_folder"])
    output_folder = Path(options["output_folder"])
    pages_per_file = int(options["pages_per_file"])
    naming_pattern = options.get("naming_pattern", "split_{number}_{part}")

    if pages_per_file <= 0:
        return {"error": "pages_per_file must be > 0"}

    pdf_count = len(list(input_folder.glob("*.pdf")))
    if pdf_count == 0:
        return {"error": "No PDF files found"}

    if dry_run:
        return {"dry_run": True, "files": pdf_count, "pages_per_file": pages_per_file}

    stats = split_pdfs_in_folder(input_folder, output_folder, pages_per_file, naming_pattern)
    print_summary({"Processed files": stats["processed"], "Splits created": stats["splits"], "Failed": stats["failed"]})
    logger.info(f"PDF split: {stats}")
    return stats


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
