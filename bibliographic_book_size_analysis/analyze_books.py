"""Screen MARCXML records for unusually small or large book heights."""

import argparse
import csv
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from book_analyzer.categorizer import categorize_record
from book_analyzer.normalizer import convert_to_base_unit
from book_analyzer.parser import parse_dimension_field

FACTORS = {"mm": 1, "cm": 10, "inches": 25.4, "feet": 304.8}
FIELDS = ("record_number", "mms_id", "raw_value", "height_cm", "height_inches",
          "category", "parsing_notes")
RECORD_TAGS = {"record", "{http://www.loc.gov/MARC21/slim}record"}


def settings(small_inches=3, large_inches=24):
    """Use the same conversion for cutoffs and recorded measurements."""
    small = convert_to_base_unit(small_inches, "inches", "cm", FACTORS)
    large = convert_to_base_unit(large_inches, "inches", "cm", FACTORS)
    if small is None or large is None or small >= large:
        raise ValueError("Choose positive, finite inch cutoffs with small < large.")
    return {
        "analysis": {"absolute_thresholds": {
            "enabled": True, "very_small": small, "very_large": large,
        }},
        "marc_settings": {
            "dimension_pair_logic": {"height_position": "first"},
            "dimension_range_logic": {"value_to_use": "max"},
            "max_dimension_cm": 1000,
        },
    }


def distinct_values(record, selector):
    values = ((node.text or "").strip() for node in record.iterfind(selector))
    return list(dict.fromkeys(value for value in values if value))


def classify(record, number, config):
    """Keep one row per record and route ambiguous or missing fields to review."""
    identifiers = distinct_values(record, "{*}controlfield[@tag='001']")
    dimensions = distinct_values(record, "{*}datafield[@tag='300']/{*}subfield[@code='c']")
    issues = []
    if len(identifiers) != 1:
        issues.append("multiple_001" if identifiers else "missing_001")
    if len(dimensions) != 1:
        issues.append("multiple_300_c" if dimensions else "missing_300_c")

    cm = inches = None
    if issues:
        note = ", ".join(issues)
    else:
        value, unit, note = parse_dimension_field(dimensions[0], config)
        if value is not None:
            cm = convert_to_base_unit(value, unit, "cm", FACTORS)
            inches = convert_to_base_unit(cm, "cm", "inches", FACTORS)
            if inches is None:
                cm, note = None, "conversion_failed"
    return {
        "record_number": number,
        "mms_id": " | ".join(identifiers),
        "raw_value": " | ".join(dimensions),
        "height_cm": "" if cm is None else f"{cm:.2f}",
        "height_inches": "" if inches is None else f"{inches:.2f}",
        "category": categorize_record(cm, config),
        "parsing_notes": note,
    }


def analyze(source, destination, config):
    """Stream records to a new CSV. Remove incomplete output on an input error."""
    counts = Counter()
    with Path(source).open("rb") as xml, Path(destination).open(
        "x", encoding="utf-8", newline=""
    ) as output:
        try:
            writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            number = 0
            for _, record in ET.iterparse(xml, events=("end",)):
                if record.tag in RECORD_TAGS:
                    number += 1
                    row = classify(record, number, config)
                    writer.writerow(row)
                    counts[row["category"]] += 1
                    record.clear()
            if not number:
                raise ValueError("No MARC records found. Check the XML and namespace.")
            output.flush()
        except (Exception, KeyboardInterrupt):
            output.close()
            Path(destination).unlink(missing_ok=True)
            raise
    return counts


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="local MARCXML file")
    cli.add_argument("destination", type=Path, help="new UTF-8 CSV file")
    cli.add_argument("--small-inches", type=float, default=3, help="strictly below (default 3)")
    cli.add_argument("--large-inches", type=float, default=24, help="strictly above (default 24)")
    args = cli.parse_args()
    try:
        counts = analyze(args.source, args.destination, settings(args.small_inches, args.large_inches))
    except (OSError, ET.ParseError, ValueError) as error:
        cli.error(str(error))
    print(f"{sum(counts.values())} records")
    for category in ("very_small", "very_large", "normal", "unparseable"):
        print(f"{category} = {counts[category]}")


if __name__ == "__main__":
    main()
