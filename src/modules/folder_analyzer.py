"""Folder statistics analyzer."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.ui_helpers import print_banner

logger = setup_logger()


def analyze_folder(folder_path):
    folder_path = Path(folder_path)
    if not folder_path.is_dir():
        return {"error": "Not a folder"}

    subfolders = [f for f in folder_path.iterdir() if f.is_dir()]
    if not subfolders:
        return {"error": "No subfolders found"}

    total_files = 0
    details = []
    for sub in sorted(subfolders):
        files = [f for f in sub.iterdir() if f.is_file()]
        count = len(files)
        total_files += count
        details.append({"name": sub.name, "files": count})
        print(f"  📂 {sub.name}: {count} file(s)")

    summary = {
        "subfolders": len(subfolders),
        "total_files": total_files,
        "details": details,
    }
    print(f"\nTotal: {summary['subfolders']} subfolders, {summary['total_files']} files")
    logger.info(f"Analyzed {folder_path}: {summary}")
    return summary


def get_options(interactive=True):
    if interactive:
        print_banner("FOLDER STATISTICS ANALYZER")
        folder = get_path_input("Select folder to analyze", is_folder=True)
        if not folder:
            return None
        return {"folder": folder}
    return {}


def execute(options, dry_run=False):
    if dry_run:
        return {"dry_run": True, "folder": str(options.get("folder"))}
    return analyze_folder(options["folder"])


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
