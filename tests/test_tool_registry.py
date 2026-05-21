"""Smoke tests for tool registry."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from utils.tool_registry import TOOL_REGISTRY, list_by_category


def test_registry_has_eleven_tools():
    assert len(TOOL_REGISTRY) == 11


def test_categories():
    cats = list_by_category()
    assert "PDF" in cats
    assert len(cats["PDF"]) == 6
