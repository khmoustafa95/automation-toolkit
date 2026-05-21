"""PDF Rotation — rotate pages in PDF files."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.pdf_utils import rotate_pdf_pages, get_pdf_page_count
from utils.ui_helpers import confirm, print_banner, print_summary

logger = setup_logger()


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("PDF ROTATION TOOL")
        opts["input_folder"] = get_path_input("Select input folder (PDFs)", is_folder=True)
        if not opts["input_folder"]:
            return None
        opts["output_folder"] = get_path_input("Select output folder", is_folder=True)
        if not opts["output_folder"]:
            return None
        try:
            opts["rotation"] = int(input("Rotation degrees (90, 180, 270): ").strip())
        except ValueError:
            print("Invalid number.")
            return None
        if opts["rotation"] not in (90, 180, 270):
            print("Rotation must be 90, 180, or 270.")
            return None
        min_in = input("Minimum pages required [8]: ").strip()
        opts["min_pages"] = int(min_in) if min_in else 8
        if not confirm("Proceed with rotation?"):
            return None
    return opts


def execute(options, dry_run=False):
    input_folder = Path(options["input_folder"])
    output_folder = Path(options["output_folder"])
    rotation = int(options["rotation"])
    min_pages = int(options.get("min_pages", 8))
    output_folder.mkdir(parents=True, exist_ok=True)

    stats = {"processed": 0, "skipped": 0, "failed": 0}
    pdf_files = list(input_folder.glob("*.pdf"))

    if dry_run:
        return {"dry_run": True, "files": len(pdf_files), "rotation": rotation}

    for pdf_file in pdf_files:
        num_pages = get_pdf_page_count(pdf_file)
        if num_pages < min_pages:
            stats["skipped"] += 1
            continue
        out_file = output_folder / f"rotated_{pdf_file.name}"
        ok, msg, _ = rotate_pdf_pages(pdf_file, out_file, rotation)
        if ok:
            stats["processed"] += 1
        else:
            stats["failed"] += 1
            logger.error(f"Rotate failed {pdf_file.name}: {msg}")

    print_summary(stats)
    logger.info(f"PDF rotate: {stats}")
    return stats


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
