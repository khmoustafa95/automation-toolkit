"""Shared UI helpers for CLI and GUI."""

import os
import subprocess
import sys
from pathlib import Path

STRINGS = {
    "en": {
        "yes": "y",
        "confirm": "Proceed? (y/n): ",
        "cancelled": "Operation cancelled.",
        "summary": "Summary",
    },
    "ar": {
        "yes": "نعم",
        "confirm": "متابعة؟ (نعم/لا): ",
        "cancelled": "تم الإلغاء.",
        "summary": "ملخص",
    },
}

_lang = "en"


def set_language(lang: str):
    global _lang
    if lang in STRINGS:
        _lang = lang


def t(key: str) -> str:
    return STRINGS.get(_lang, STRINGS["en"]).get(key, key)


def confirm(message: str | None = None) -> bool:
    msg = message or t("confirm")
    ans = input(msg).strip().lower()
    return ans in ("y", "yes", "نعم", "ن")


def print_banner(title: str):
    print(f"\n{'=' * 50}\n{title}\n{'=' * 50}\n")


def print_summary(stats: dict):
    print(f"\n{'=' * 50}")
    print(f"🎉 {t('summary')}:")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print(f"{'=' * 50}\n")


def open_path_in_explorer(path):
    """Open folder or file parent in system file manager (Windows)."""
    p = Path(path)
    target = p if p.is_dir() else p.parent
    if not target.exists():
        return False
    try:
        if os.name == "nt":
            os.startfile(str(target))
        elif sys.platform == "darwin":
            subprocess.run(["open", str(target)], check=False)
        else:
            subprocess.run(["xdg-open", str(target)], check=False)
        return True
    except Exception:
        return False
