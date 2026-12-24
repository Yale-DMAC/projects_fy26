"""Convert physical dimensions. Keep precision until a display value is requested."""

import logging
from decimal import Decimal, DecimalException
from math import isfinite
from typing import Dict, Optional

_LOG = logging.getLogger(__name__)

# Keys are the names returned by the parser. Factors may use any of the aliases.
UNIT_ALIASES = {
    "cm": ("cm", "centimeter", "centimeters", "centimetre", "centimetres"),
    "mm": ("mm", "millimeter", "millimeters", "millimetre", "millimetres"),
    "inches": ("inches", "inch", "in", '"', "″"),
    "feet": ("feet", "foot", "ft", "'", "′"),
}
_CANONICAL = {alias: unit for unit, aliases in UNIT_ALIASES.items() for alias in aliases}


def canonical_unit(unit: str) -> str:
    """Resolve known aliases while allowing additional configured units."""
    key = unit.strip().lower().rstrip(".")
    return _CANONICAL.get(key, key)


def _factor(unit: str, factors: Dict[str, float]) -> Decimal:
    key = canonical_unit(unit)
    for alias in UNIT_ALIASES.get(key, (key,)):
        if alias in factors:
            return Decimal(str(factors[alias]))
    raise ValueError(f"No conversion factor for {unit!r}")


def convert_to_base_unit(
    value: float, source_unit: str, base_unit: str, factors_in_mm: Dict[str, float]
) -> Optional[float]:
    """Return a positive measurement in base units, or None for an invalid input."""
    if value is None or not isinstance(source_unit, str) or not isinstance(base_unit, str):
        return None
    try:
        measurement = Decimal(str(value))
        source = _factor(source_unit, factors_in_mm)
        target = _factor(base_unit, factors_in_mm)
        if any(not n.is_finite() or n <= 0 for n in (measurement, source, target)):
            raise ValueError("Measurements and factors must be finite and positive")
        # Decimal factors preserve identities such as 24 inches == 60.96 cm.
        result = float(measurement * source / target)
        if not isfinite(result) or result <= 0:
            raise ValueError("Conversion outside the supported numeric range")
        return result
    except (DecimalException, ValueError, TypeError, OverflowError) as error:
        _LOG.debug("Invalid measurement or conversion factor: %s", error)
        return None


def convert_from_base_unit(
    value_in_base: float, base_unit: str, output_unit: str, factors_in_mm: Dict[str, float]
) -> Optional[float]:
    """Convert a base measurement to an output unit without display rounding."""
    return convert_to_base_unit(value_in_base, base_unit, output_unit, factors_in_mm)


def add_output_units(
    value_in_base: Optional[float], base_unit: str, output_units: list,
    factors_in_mm: Dict[str, float],
) -> Dict[str, Optional[float]]:
    """Prepare additional display columns after classification. Preserve the base value."""
    result = {}
    for unit in output_units:
        if unit == base_unit:
            result[unit] = value_in_base
        else:
            value = convert_from_base_unit(value_in_base, base_unit, unit, factors_in_mm)
            result[unit] = None if value is None else round(value, 2)
    return result
