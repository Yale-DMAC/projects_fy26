import pytest

from analyze_books import FACTORS
from book_analyzer.normalizer import convert_from_base_unit, convert_to_base_unit


@pytest.mark.parametrize("value, unit, cm", [
    (65, "mm", 6.5), (3, "inches", 7.62), (2, "ft", 60.96), (76.19, "mm", 7.619),
])
def test_unit_conversion(value, unit, cm):
    assert convert_to_base_unit(value, unit, "cm", FACTORS) == cm
    assert convert_from_base_unit(cm, "cm", unit, FACTORS) == value


def test_unknown_unit_does_not_become_centimeters():
    assert convert_to_base_unit(1, "volume", "cm", FACTORS) is None
