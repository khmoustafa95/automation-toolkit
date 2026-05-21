"""Smoke tests for config loader."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from utils.config_loader import load_config, DEFAULT_CONFIG


def test_load_config_has_defaults():
    cfg = load_config()
    assert "language" in cfg
    assert "defaults" in cfg
    assert cfg["defaults"]["pdf_rename_prefix"] == DEFAULT_CONFIG["defaults"]["pdf_rename_prefix"]
