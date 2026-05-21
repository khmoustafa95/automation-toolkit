"""Smoke tests for pdf_utils."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from utils.pdf_utils import parse_page_selection


def test_parse_page_selection_range():
    pages = parse_page_selection("1-3,5", max_pages=10)
    assert pages == [1, 2, 3, 5]


def test_parse_page_selection_single():
    pages = parse_page_selection("2", max_pages=5)
    assert pages == [2]


def test_parse_page_selection_out_of_range():
    pages = parse_page_selection("99", max_pages=5)
    assert pages == []
