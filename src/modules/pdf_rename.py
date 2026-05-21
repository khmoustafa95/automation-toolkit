"""PDF batch renaming with sequential numbering."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.ui_helpers import confirm, print_banner, print_summary

logger = setup_logger()


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("PDF BATCH RENAMING TOOL")
        opts["folder"] = get_path_input("Select folder with PDFs", is_folder=True)
        if not opts["folder"]:
            return None
        opts["prefix"] = input("Prefix [renamed]: ").strip() or "renamed"
        if not confirm(f"Rename PDFs as {opts['prefix']}_001.pdf, ...?"):
            return None
    return opts


def execute(options, dry_run=False):
    folder = Path(options["folder"])
    prefix = options.get("prefix", "renamed")
    pdf_files = list(folder.glob("*.pdf"))

    if not pdf_files:
        return {"error": "No PDF files found"}

    plan = []
    for idx, pdf in enumerate(pdf_files, 1):
        new_name = f"{prefix}_{idx:03d}.pdf"
        new_path = pdf.parent / new_name
        counter = 1
        while new_path.exists() and new_path != pdf:
            new_name = f"{prefix}_{idx:03d}_v{counter}.pdf"
            new_path = pdf.parent / new_name
            counter += 1
        plan.append((pdf, new_path))

    if dry_run:
        return {"dry_run": True, "planned": [(a.name, b.name) for a, b in plan]}

    stats = {"success": 0, "failed": 0}
    for pdf, new_path in plan:
        try:
            pdf.rename(new_path)
            stats["success"] += 1
        except Exception as e:
            stats["failed"] += 1
            logger.error(f"Rename failed {pdf.name}: {e}")

    print_summary(stats)
    logger.info(f"PDF rename: {stats}")
    return stats


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
