"""Classify normalized heights and summarize review results."""

from collections import Counter
from math import isfinite
from statistics import mean, median
from typing import Any, Dict, List, Optional


def _valid_height(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and isfinite(value)
        and value > 0
    )


def categorize_record(height: Optional[float], config: Dict[str, Any]) -> str:
    """Compare an unrounded height in base units against exclusive cutoffs."""
    if not _valid_height(height):
        return "unparseable"

    thresholds = config.get("analysis", {}).get("absolute_thresholds", {})
    if not thresholds.get("enabled", False):
        return "normal"

    small = thresholds.get("very_small", 0)
    large = thresholds.get("very_large", float("inf"))
    if small > large:
        raise ValueError("very_small must not exceed very_large")
    if height < small:
        return "very_small"
    if height > large:
        return "very_large"
    return "normal"


def apply_relative_thresholds(heights: List[float], config: Dict[str, Any]) -> Dict[str, float]:
    """Calculate linearly interpolated percentiles independently of classification."""
    settings = config.get("analysis", {}).get("relative_thresholds", {})
    bottom = settings.get("bottom_percentile", 1.0)
    top = settings.get("top_percentile", 99.0)
    if not 0 <= bottom <= top <= 100:
        raise ValueError("Percentiles must be ordered and in the range 0–100")
    values = sorted(h for h in heights if _valid_height(h))
    if not values:
        raise ValueError("Percentiles require at least one valid height")

    def percentile(p):
        index = (len(values) - 1) * p / 100
        lower = int(index)
        if index == lower:
            return values[lower]
        return values[lower] + (index - lower) * (values[lower + 1] - values[lower])

    return {"very_small": percentile(bottom), "very_large": percentile(top)}


def perform_quality_control(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Summarize category counts and valid numeric heights from normalized records."""
    heights = [r["height"] for r in data if _valid_height(r.get("height"))]
    stats = {
        "total_records": len(data),
        "category_counts": dict(Counter(r.get("category", "unknown") for r in data)),
        "parseable_count": len(heights),
        "unparseable_count": len(data) - len(heights),
    }
    if heights:
        stats.update(
            mean_height=round(mean(heights), 2),
            median_height=round(median(heights), 2),
            min_height=min(heights),
            max_height=max(heights),
        )
    return stats
