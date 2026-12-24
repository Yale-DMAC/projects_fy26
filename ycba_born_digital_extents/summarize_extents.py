"""Summarize resource-level ArchivesSpace extent statements from a local JSON file."""

import argparse
import csv
import json
import re
from collections import defaultdict
from decimal import Decimal, localcontext
from pathlib import Path

DIGITAL = ("gigabytes", "megabytes")
PHYSICAL = ("linear_feet", "photographs", "collection")
UNITS = ("linear_feet", *DIGITAL, "photographs", "collection")
FIELDS = ("resource_id", "identifier", "title", *UNITS, "status", "flags", "statements")
DESCRIPTION = ("number", "extent_type", "portion", "container_summary", "physical_details", "dimensions")
NUMBER = re.compile(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")


def load_resources(path):
    """Accept one resource or an array. Keep decimal tokens exact."""
    with Path(path).open(encoding="utf-8-sig") as stream:
        data = json.load(stream, parse_float=str)
    records = data if isinstance(data, list) else [data]
    if not records:
        raise ValueError("The input array contains no resources.")
    for index, resource in enumerate(records, 1):
        if (not isinstance(resource, dict)
                or resource.get("jsonmodel_type", "resource") != "resource"
                or not any(k in resource for k in ("uri", "id", "id_0", "title", "extents"))):
            raise ValueError(f"Expected a resource object at position {index}.")
    return records


def _text(value):
    return "" if value is None else str(value).strip()


def _note_content(node):
    """Inspect descriptive text only. Do not copy full notes into output."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for member in node:
            yield from _note_content(member)
    elif isinstance(node, dict):
        for key in ("content", "subnotes"):
            yield from _note_content(node.get(key))


def _amount(unit, rows, flags):
    values = []
    for extent in rows:
        text = _text(extent.get("number"))
        if not text:
            flags.append("missing_number:" + unit)
        elif not NUMBER.fullmatch(text):
            flags.append("invalid_number:" + unit)
        else:
            number = Decimal(text)
            if unit in {"photographs", "collection"} and number != number.to_integral_value():
                flags.append("fractional_count:" + unit)
                continue
            values.append(number)
            if not number:
                flags.append("zero:" + unit)
    if len(values) != len(rows):
        return ""
    if len(rows) > 1:
        # An aggregate and its parts may describe the same material.
        keys = {(value, *(_text(row.get(k)) for k in DESCRIPTION[2:]))
                for row, value in zip(rows, values)}
        if len(keys) != len(rows):
            flags.append("possible_duplicate:" + unit)
            return ""
        if any(_text(row.get("portion")) != "part" for row in rows):
            flags.append("overlapping_portions:" + unit)
            return ""
    with localcontext() as ctx:
        # Allow both long integer and fractional parts without rounding the sum.
        ctx.prec = 2 * max(len(str(row["number"])) for row in rows) + len(str(len(rows))) + 2
        return format(sum(values), "f")


def summarize(resource):
    """Return one CSV-ready row. A storage measurement cannot establish origin."""
    identifier = ".".join(part for part in
                          (_text(resource.get(f"id_{i}")) for i in range(4)) if part)
    row = {
        "resource_id": _text(resource.get("uri")) or _text(resource.get("id")) or identifier,
        "identifier": identifier,
        "title": _text(resource.get("title")),
        **dict.fromkeys(UNITS, ""),
    }
    flags = []
    if not row["resource_id"]:
        flags.append("missing_identifier")
    extents = resource.get("extents")
    if extents is None or extents == []:
        flags.append("no_extents")
        extents = []
    if not isinstance(extents, list) or any(not isinstance(e, dict) for e in extents):
        raise ValueError("The extents field must be an array of objects.")

    grouped = defaultdict(list)
    statements = []
    for extent in extents:
        statements.append({k: extent[k] for k in DESCRIPTION if k in extent})
        unit = _text(extent.get("extent_type"))
        if unit in UNITS:
            grouped[unit].append(extent)
        else:
            flags.append("unknown_unit:" + unit if unit else "missing_unit")
    for unit, items in grouped.items():
        row[unit] = _amount(unit, items, flags)

    digital = any(Decimal(row[k] or "0") > 0 for k in DIGITAL)
    physical = any(Decimal(row[k] or "0") > 0 for k in PHYSICAL)
    if any(not flag.startswith("zero:") for flag in flags) or not (digital or physical):
        status = "review"
    elif digital and physical:
        status = "digital_and_physical"
    elif digital:
        status = "digital_only"
    else:
        status = "physical_only"

    # Text clues invite review. They never supply numbers or override a unit.
    notes = list(_note_content(resource.get("notes")))
    notes.extend(_text(e.get(k)) for e in extents for k in DESCRIPTION[3:])
    text = " ".join(notes).casefold()
    if re.search(r"\bdigiti[sz](?:ed|ation|ing)\b", text):
        flags.append("mentions_digitization")
    if not digital and re.search(r"\bborn[\s‐‑–-]+digital\b", text):
        flags.append("born_digital_mentioned_without_size")
    if not digital and re.search(r"\b(?:cd[- ]?roms?|dvds?|floppy disks?|usb drives?)\b", text):
        flags.append("media_mentioned_without_size")

    row.update(status=status, flags="|".join(dict.fromkeys(flags)),
               statements=json.dumps(statements, ensure_ascii=False, separators=(",", ":")))
    return row


def write_summary(source, destination):
    """Validate every input row before creating a new output file."""
    rows = [summarize(record) for record in load_resources(source)]
    seen = set()
    for n, row in enumerate(rows, 1):
        key = row["resource_id"]
        if key and key in seen:
            raise ValueError(f"Duplicate resource ID at position {n}.")
        seen.add(key)
    with Path(destination).open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="ArchivesSpace resource JSON file")
    parser.add_argument("destination", type=Path, help="new CSV file")
    args = parser.parse_args()
    try:
        rows = write_summary(args.source, args.destination)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    noun = "resource" if len(rows) == 1 else "resources"
    print(f"{len(rows)} {noun}, {sum(bool(row['flags']) for row in rows)} flagged for review")


if __name__ == "__main__":
    main()
