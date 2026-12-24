"""Test common transcriptions and expressions that need a reader."""

import pytest

from book_analyzer.parser import parse_dimension_field


@pytest.mark.parametrize("raw, value, unit, note", [
    ("19-1/2 cm.", 19.5, "cm", "single_value"),
    ("2 3/4 in.", 2.75, "inches", "single_value"),
    ("7,5 cm", 7.5, "cm", "single_value"),
    ("18 cm. (8vo.)", 18, "cm", "single_value"),
    ("19 cm. 4⁰.", 19, "cm", "single_value"),
    ("9 x 75 cm.", 9, "cm", "pair_first"),
    ("72 × 41 × 4 cm.", 72, "cm", "triple_first"),
    ("17 cm x 9 cm", 17, "cm", "pair_first"),
    ("155 x 80 (110 x 65) mm", 155, "mm", "pair_first"),
    ("62 × 45 folded to 31 × 22 cm", 62, "cm", "pair_first"),
    ("56–64 cm", 64, "cm", "range_max"),
    ("6-8 cm.", 8, "cm", "range_max"),
])
def test_primary_dimension(raw, value, unit, note):
    assert parse_dimension_field(raw, {}) == (value, unit, note)


@pytest.mark.parametrize("raw", [
    "", "folio", "l7 cm.", "0 cm", "-6 cm", "3/0 in", "70", "300 pages",
    "6 cm in box 14 cm", "5 cm × 12 mm", "1,920 cm", "1920 cm.", "2 mmm",
])
def test_review_instead_of_guessing(raw):
    assert parse_dimension_field(raw, {})[:2] == (None, None)
