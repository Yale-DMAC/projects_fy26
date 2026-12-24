"""Extract a height from a single MARC 300$c value, or flag it for review."""

import re
from math import isfinite
from typing import Any, Dict, Optional, Tuple

from .normalizer import UNIT_ALIASES, canonical_unit

_UNIT = "(?:" + "|".join(re.escape(a) for group in UNIT_ALIASES.values() for a in group) + ")"
# Prefer a mixed fraction over a range. A comma followed by three digits
# could be a thousands separator, so leave that case for review.
_NUMBER = r"(?:\d+(?:\s+|\s*-\s*)\d+/\d+|\d+/\d+|\d+(?:\.\d+|,\d{1,2})?)"
_CM_PER_UNIT = {"mm": 0.1, "cm": 1, "inches": 2.54, "feet": 30.48}


def _axis(index: int) -> str:
    return rf"(?P<n{index}>{_NUMBER})(?:\s*(?P<u{index}>{_UNIT})\.?)?"


# Match the whole expression. Searching for just the last number before a
# unit turns corrupt strings and the depths of boxes into apparent heights.
_EXPRESSION = re.compile(
    _axis(1) + r"(?:\s*(?P<join>[x×–—-]|to)\s*" + _axis(2)
    + r"(?:\s*[x×]\s*" + _axis(3) + r")?)?",
    re.IGNORECASE,
)
_FOLDED = re.compile(r"[\s,;]+fold(?:ed|\.)\s+to\s+", re.IGNORECASE)
# Bibliographic formats can be plain or parenthesized. Include variant
# degree marks, superscript zero and the combining ring in forms like 4.̊.
_FORMAT = r"(?:fol(?:io)?|\d{1,3}\s*\.?\s*(?:to|vo|mo|o|[°º⁰ᵒ\u030a]))\.?"
_TRAILING_NOTE = re.compile(
    rf"(?:\s*\(\s*(?:{_FORMAT}|{_NUMBER}\s*{_UNIT}\.?)\s*\)|[\s,;]+{_FORMAT})$",
    re.IGNORECASE,
)
# Some records put the inner dimensions before a shared final unit.
_INNER_PAIR = re.compile(
    rf"\s*\(\s*{_NUMBER}\s*[x×]\s*{_NUMBER}\s*\)\s*(?={_UNIT}\.?$)",
    re.IGNORECASE,
)


def _number(token: str) -> float:
    if "/" not in token:
        return float(token.replace(",", "."))
    parts = re.split(r"[\s-]+", token)
    whole = int(parts[0]) if len(parts) == 2 else 0
    numerator, denominator = map(int, parts[-1].split("/"))
    if not 0 < numerator < denominator:
        raise ValueError("Invalid fractional measurement")
    return whole + numerator / denominator


def _dimensions(text: str):
    match = _EXPRESSION.fullmatch(text.strip())
    if not match:
        return None
    is_range = match["join"] and match["join"].lower() not in ("x", "×")
    if is_range and match["n3"]:
        return None
    axes = [i for i in (1, 2, 3) if match[f"n{i}"]]
    units = [canonical_unit(match[f"u{i}"]) if match[f"u{i}"] else None for i in axes]
    # A final shared unit or repeated identical units are safe to interpret.
    if any(u and u != units[-1] for u in units):
        return None
    values = [_number(match[f"n{i}"]) for i in axes]
    if any(not isfinite(n) or n <= 0 for n in values):
        raise ValueError("Invalid dimension")
    return values, units[-1], is_range


def parse_dimension_field(
    raw_value: str, config: Dict[str, Any]
) -> Tuple[Optional[float], Optional[str], str]:
    """Return (height, canonical unit, note), with a missing height for review.

    The first dimension and the maximum of a range are the defaults. A folded
    measurement can supply the shared unit but never replaces the primary size.
    The 1,000 cm review limit is a configurable screening rule for books.
    Set marc_settings.max_dimension_cm to None to disable it.
    """
    if not isinstance(raw_value, str) or not raw_value:
        return None, None, "empty_or_invalid"
    text = raw_value.strip()
    if not text:
        return None, None, "empty_after_strip"

    text = _TRAILING_NOTE.sub("", text.rstrip(" .;,+"))
    text = _INNER_PAIR.sub(" ", text)
    parts = _FOLDED.split(text)
    try:
        primary = _dimensions(parts[0])
        if not primary:
            return None, None, "unparseable"
        values, unit, is_range = primary
        if len(parts) > 1:
            folded = _dimensions(parts[1])
            if len(parts) != 2 or not folded:
                return None, None, "unparseable"
            unit = unit or folded[1]
    except (ValueError, OverflowError):
        return None, None, "invalid_measurement"

    if not unit:
        return None, None, "unparseable"
    settings = config.get("marc_settings", {})
    limit = settings.get("max_dimension_cm", 1000)
    if limit is not None and max(values) * _CM_PER_UNIT[unit] > limit:
        return None, None, "implausible_measurement"

    if len(values) == 1:
        return values[0], unit, "single_value"
    if is_range:
        policy = settings.get("dimension_range_logic", {}).get("value_to_use", "max")
        options = {"min": min(values), "max": max(values), "average": sum(values) / 2}
        kind = "range"
    else:
        policy = settings.get("dimension_pair_logic", {}).get("height_position", "first")
        options = {
            "first": values[0], "second": values[1], "min": min(values), "max": max(values),
        }
        kind = "pair" if len(values) == 2 else "triple"
    if policy not in options:
        raise ValueError(f"Unknown {kind} selection policy: {policy!r}")
    return options[policy], unit, f"{kind}_{policy}"
