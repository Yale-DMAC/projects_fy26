"""Shared checks for the Yale Custom ContainerList layout used by Excel-to-DSC."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

# One-based column numbers. Keep these in the order required by the stylesheet.
FIELDS = {
    5: "date_expression",
    6: "year_begin", 7: "month_begin", 8: "day_begin",
    9: "year_end", 10: "month_end", 11: "day_end",
    12: "bulk_year_begin", 13: "bulk_month_begin", 14: "bulk_day_begin",
    15: "bulk_year_end", 16: "bulk_month_end", 17: "bulk_day_end",
    18: "instance_type", 19: "container_1_type", 20: "container_profile",
    21: "barcode", 23: "container_2_type", 25: "container_3_type",
    27: "extent_number", 28: "extent_value", 29: "generic_extent",
    53: "component_id", 56: "system_id",
}


def letters(column):
    result = ""
    while column > 0:
        column, remainder = divmod(column - 1, 26)
        result = chr(65 + remainder) + result
    return result


class Report:
    def __init__(self, show_values=False):
        self.show_values = show_values
        self.findings = []
        self.counts = Counter()
        self.sheets = []

    def flag(self, issue, severity, **details):
        self.findings.append({"issue": issue, "severity": severity, **details})
        self.counts[issue] += 1

    def sheet(self, name):
        # Other sheet names can themselves contain collection information.
        label = name if self.show_values or name == "ContainerList" else f"Sheet {len(self.sheets)+1}"
        self.sheets.append(label)
        return label

    def row(self, sheet, number, values):
        """Values are indexed by the actual spreadsheet column, including gaps."""
        data = sheet == "ContainerList" and number > 1
        if data and not str(values.get(1, "")).strip() and str(values.get(4, "")).strip():
            context = {"title": values[4]} if self.show_values else {}
            self.flag("missing_level", "review", sheet=sheet, cell=f"A{number}",
                      title_cell=f"D{number}", **context)

        for column, value in values.items():
            if not isinstance(value, str) or not value:
                continue
            details = {"sheet": sheet, "cell": f"{letters(column)}{number}"}
            if self.show_values:
                details["value"] = value
            date_field = data and 6 <= column <= 17
            if date_field:
                details["field"] = FIELDS[column]
            if "\u00a0" in value:
                details["occurrences"] = value.count("\u00a0")
                details["whitespace_only"] = not value.strip()
                if date_field:
                    self.flag("date_nbsp", "error", **details)
                else:
                    self.flag("other_nbsp", "review", **details)
            elif date_field and value.strip():
                if re.fullmatch(r"[+-]?[0-9]+", value.strip()):
                    self.flag("numeric_text", "review", **details)
                else:
                    self.flag("date_text", "review", **details)

    def result(self):
        if "ContainerList" not in self.sheets:
            self.flag("missing_container_list", "error")
        return {"sheets": self.sheets, "counts": dict(self.counts), "findings": self.findings}


def run(scan, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", type=Path)
    parser.add_argument("--show-values", action="store_true",
                        help="Include private sheet names and flagged values in the JSON.")
    args = parser.parse_args()
    print(json.dumps(scan(args.input, args.show_values), indent=2, ensure_ascii=True))
