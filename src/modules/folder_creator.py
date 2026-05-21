#!/usr/bin/env python3
"""Create folders from unique Excel column values."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.excel_utils import validate_excel_file, read_excel_safe, safe_get_value
from utils.ui_helpers import confirm, print_banner, print_summary

logger = setup_logger()


def sanitize_folder_name(name):
    name_str = safe_get_value(name)
    if not name_str or name_str.lower() == "nan":
        return None
    for char in '<>:"/\\|?*':
        name_str = name_str.replace(char, "_")
    return name_str.strip()


def create_folders_process(df, output_path, col_idx):
    output_path = Path(output_path)
    stats = {"success": 0, "exists": 0, "errors": 0}
    unique_names = df.iloc[:, col_idx].dropna().unique()

    for name in unique_names:
        clean_name = sanitize_folder_name(name)
        if not clean_name:
            continue
        try:
            folder_path = output_path / clean_name
            if folder_path.exists():
                stats["exists"] += 1
            else:
                folder_path.mkdir(parents=True, exist_ok=True)
                stats["success"] += 1
        except Exception as e:
            stats["errors"] += 1
            logger.error(f"Folder error {clean_name}: {e}")
    return stats


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("SMART FOLDER CREATOR")
        opts["excel_file"] = get_path_input("Select Excel file", is_folder=False)
        if not opts["excel_file"]:
            return None
        ok, err = validate_excel_file(opts["excel_file"])
        if not ok:
            print(err)
            return None
        df, err = read_excel_safe(opts["excel_file"])
        if df is None:
            print(err)
            return None
        print("\nColumns:")
        for i, col in enumerate(df.columns, 1):
            print(f"  [{i}] {col}")
        try:
            col_num = int(input("Column number: ").strip())
            opts["column_index"] = col_num - 1
            opts["_df"] = df
        except ValueError:
            return None
        opts["output_folder"] = get_path_input("Output folder", is_folder=True)
        if not opts["output_folder"]:
            return None
        if not confirm("Create folders?"):
            return None
    return opts


def execute(options, dry_run=False):
    df = options.get("_df")
    if df is None:
        df, err = read_excel_safe(options["excel_file"])
        if df is None:
            return {"error": err}

    col_idx = int(options.get("column_index", 0))
    if dry_run:
        count = len(df.iloc[:, col_idx].dropna().unique())
        return {"dry_run": True, "folders": count}

    stats = create_folders_process(df, options["output_folder"], col_idx)
    print_summary(stats)
    return stats


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
