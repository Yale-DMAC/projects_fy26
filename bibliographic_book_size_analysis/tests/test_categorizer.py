import pytest

from analyze_books import settings
from book_analyzer.categorizer import categorize_record


@pytest.mark.parametrize("cm, expected", [
    (7.6, "very_small"), (7.619, "very_small"), (7.62, "normal"), (60.96, "normal"),
    (60.961, "very_large"), (61, "very_large"), (None, "unparseable"),
])
def test_strict_thresholds_before_rounding(cm, expected):
    assert categorize_record(cm, settings()) == expected


@pytest.mark.parametrize("lower, upper", [(0, 2), (4, 4), (7, 3), (3, float("inf"))])
def test_bad_thresholds(lower, upper):
    with pytest.raises(ValueError):
        settings(lower, upper)
