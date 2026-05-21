"""Arabic name similarity detection using fuzzy matching."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from rapidfuzz import fuzz, process, utils

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.excel_utils import validate_excel_file, read_excel_safe
from utils.ui_helpers import confirm, print_banner, print_summary

logger = setup_logger()


def clean_arabic(text):
    if not isinstance(text, str):
        return ""
    text = text.strip()
    for k, v in {"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي", "عبد ": "عبد"}.items():
        text = text.replace(k, v)
    return utils.default_process(text)


def get_options(interactive=True):
    opts = {}
    if interactive:
        print_banner("Arabic Name Similarity Checker")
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
            opts["column_index"] = int(input("Name column (1-based): ").strip()) - 1
        except ValueError:
            return None
        opts["start_row"] = int(input(f"Start row (0-{len(df)-1}) [0]: ").strip() or "0")
        use_batch = input("Use batches? (y/n) [n]: ").strip().lower()
        opts["batch_size"] = len(df)
        if use_batch in ("y", "yes", "نعم"):
            opts["batch_size"] = int(input("Batch size [1000]: ").strip() or "1000")
        opts["threshold"] = int(input("Similarity % [90]: ").strip() or "90")
        opts["_df"] = df
        if not confirm("Run similarity check?"):
            return None
    return opts


def execute(options, dry_run=False):
    df = options.get("_df")
    if df is None:
        df, err = read_excel_safe(options["excel_file"])
        if df is None:
            return {"error": err}

    col_idx = int(options["column_index"])
    name_col = df.columns[col_idx]
    start_row = int(options.get("start_row", 0))
    batch_size = int(options.get("batch_size", len(df)))
    if batch_size <= 0:
        batch_size = len(df)
    threshold = int(options.get("threshold", 90))
    file_path = Path(options["excel_file"])

    df = df.copy()
    df["cleaned"] = df[name_col].apply(clean_arabic)
    all_names = df["cleaned"].tolist()
    original_names = df[name_col].tolist()

    if dry_run:
        return {"dry_run": True, "rows": len(df), "threshold": threshold}

    reports = 0
    current = start_row
    while current < len(df):
        end = min(current + batch_size, len(df))
        results = []
        for i in range(current, end):
            current_name = all_names[i]
            if not current_name:
                continue
            matches = process.extract(
                current_name,
                all_names,
                scorer=fuzz.token_sort_ratio,
                score_cutoff=threshold,
                limit=10,
            )
            for _match_name, score, index in matches:
                if index != i:
                    results.append({
                        "السطر الأصلي": i + 2,
                        "الاسم الأول": original_names[i],
                        "السطر المشابه": index + 2,
                        "الاسم المشابه": original_names[index],
                        "نسبة التشابه": f"{score:.1f}%",
                    })

        if results:
            out_name = f"تقرير_تشابه_من_{current}_الى_{end}.xlsx"
            out_path = file_path.parent / out_name
            pd.DataFrame(results).to_excel(out_path, index=False)
            print(f"✅ Report: {out_path}")
            reports += 1
            logger.info(f"Saved report: {out_path}")

        current = end
        if current < len(df) and not confirm("Next batch?"):
            break

    print_summary({"Reports saved": reports})
    return {"reports": reports}


def run():
    opts = get_options()
    if opts:
        execute(opts)


if __name__ == "__main__":
    run()
