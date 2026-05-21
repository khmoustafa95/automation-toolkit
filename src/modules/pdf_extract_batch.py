"""Batch PDF Page Extraction — same pages from many PDFs."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.pdf_utils import parse_page_selection, extract_pages_from_pdf, get_pdf_page_count
from utils.file_utils import validate_folder_not_empty
from utils.ui_helpers import confirm, print_banner, print_summary

logger = setup_logger()


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("BATCH PAGE EXTRACTION TOOL")
        opts["input_folder"] = get_path_input("Select input folder (PDFs)", is_folder=True)
        if not opts["input_folder"]:
            return None
        has_files, _, err = validate_folder_not_empty(opts["input_folder"], "*.pdf")
        if not has_files:
            print(err)
            return None
        opts["output_folder"] = get_path_input("Select output folder", is_folder=True)
        if not opts["output_folder"]:
            return None
        sample = sorted(opts["input_folder"].glob("*.pdf"))[0]
        max_pages = get_pdf_page_count(sample)
        print(f"PDFs have up to {max_pages} page(s). Format: 1,3-5,8")
        opts["pages"] = input("Pages to extract: ").strip()
        opts["selected_pages"] = parse_page_selection(opts["pages"], max_pages)
        if not opts["selected_pages"]:
            print("No valid pages.")
            return None
        if not confirm(f"Extract {len(opts['selected_pages'])} page(s) from all PDFs?"):
            return None
    return opts


def execute(options, dry_run=False):
    input_folder = Path(options["input_folder"])
    output_folder = Path(options["output_folder"])
    selected_pages = options.get("selected_pages") or parse_page_selection(
        options["pages"], get_pdf_page_count(sorted(input_folder.glob("*.pdf"))[0])
    )
    output_folder.mkdir(parents=True, exist_ok=True)

    stats = {"processed": 0, "skipped": 0, "failed": 0}
    pdf_files = sorted(input_folder.glob("*.pdf"))

    if dry_run:
        return {"dry_run": True, "files": len(pdf_files), "pages": selected_pages}

    for pdf_file in pdf_files:
        out_file = output_folder / pdf_file.name
        ok, _, count = extract_pages_from_pdf(pdf_file, out_file, selected_pages)
        if ok and count > 0:
            stats["processed"] += 1
        elif ok:
            stats["skipped"] += 1
        else:
            stats["failed"] += 1

    print_summary(stats)
    logger.info(f"Batch extract: {stats}")
    return stats


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
