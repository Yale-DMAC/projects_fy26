"""Compare archival objects with a tape inventory and write a local review CSV.

Each object retains its own identifiers and barcode. The proposed columns are
suggestions for review. Nothing in this script connects to ArchivesSpace.
"""

import argparse
from collections import Counter, defaultdict
import csv
import os
import re


OBJECT = ("ao_id", "series", "box_id", "box_barcode", "tape_id", "title", "date", "item_barcode")
INVENTORY = ("row_id", "series", "tape_id", "description", "date")
REVIEW = OBJECT + (
    "candidate_rows", "selected_row", "status", "reason", "proposed_title",
    "proposed_date", "barcode_status", "duplicate_box_tape",
)


def tape_key(value):
    """Ignore spacing after the project prefix but keep year and tape digits apart."""
    text = " ".join(value.casefold().split())
    return re.sub(r"^([a-z]+) (?=\d)", r"\1", text)


def _date(value):
    text = value.strip()
    if text.casefold() in {"undated", "missing", "unknown", "n.d.", "n.d", "nd"}:
        return ""
    return text


def _validate(rows, fields):
    identity = fields[0]
    seen = set()
    for number, row in enumerate(rows, 1):
        if not all(isinstance(row.get(key), str) for key in fields):
            raise ValueError(f"Missing or invalid fields in {identity} data row {number}.")
        key = row[identity].strip()
        if not key or key in seen:
            raise ValueError(f"Missing or repeated {identity} in data row {number}.")
        seen.add(key)


def _select(obj, candidates):
    """Find a provisional match. A missing date never breaks a tie."""
    if not obj["tape_id"].strip():
        return None, "Missing tape identifier"
    if not candidates:
        return None, "No matching tape identifier"
    series = obj["series"].strip().casefold()
    if not series:
        return None, "Missing series"
    same_series = [r for r in candidates if r["series"].strip().casefold() == series]
    if not same_series:
        return None, "No candidate in the same series"

    date = _date(obj["date"])
    if len(same_series) == 1:
        candidate = same_series[0]
        source_date = _date(candidate["date"])
        if date and source_date and date != source_date:
            return None, "Conflicting dates"
        return candidate, "Unique tape identifier within series"
    if date:
        exact = [r for r in same_series if _date(r["date"]) == date]
        if len(exact) == 1:
            return exact[0], "Date distinguishes candidates in the same series"
    return None, "Multiple candidates in the same series"


def review(objects, inventory):
    """Return one review row per object, in input order. All inputs are text."""
    _validate(objects, OBJECT)
    _validate(inventory, INVENTORY)
    by_tape = defaultdict(list)
    for row in inventory:
        key = tape_key(row["tape_id"])
        if key:
            by_tape[key].append(row)

    # Resolve competing claims together so the first object never wins by order.
    pending = []
    claims = Counter()
    locations = Counter()
    for obj in objects:
        tape = tape_key(obj["tape_id"])
        location = (obj["box_id"].strip(), tape)
        if all(location):
            locations[location] += 1
        candidates = by_tape.get(tape, [])
        selected, reason = _select(obj, candidates)
        if selected:
            claims[selected["row_id"]] += 1
        pending.append((obj, location, candidates, selected, reason))

    result = []
    for obj, location, candidates, selected, reason in pending:
        if selected and claims[selected["row_id"]] > 1:
            selected, reason = None, "Multiple objects claim the same inventory row"
        title = date = ""
        if selected:
            description = selected["description"].strip()
            current = tape_key(obj["title"])
            usable = description.casefold() not in {"", "missing", "i"}
            if usable and current in ("", location[1]) and tape_key(description) != location[1]:
                title = description
            if not obj["date"].strip():
                date = _date(selected["date"])

        out = {key: obj[key] for key in OBJECT}
        out.update(
            candidate_rows=" | ".join(r["row_id"] for r in candidates),
            selected_row=selected["row_id"] if selected else "",
            status="supported" if selected else "held",
            reason=reason,
            proposed_title=title,
            proposed_date=date,
            barcode_status="recorded" if obj["item_barcode"].strip() else "missing",
            duplicate_box_tape="yes" if locations[location] > 1 else "no",
        )
        result.append(out)
    return result


def read_rows(path, fields):
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = [s.strip() for s in next(reader, [])]
        if not header or "" in header or len(set(header)) != len(header):
            raise ValueError("Expected unique, nonblank column names.")
        missing = [key for key in fields if key not in header]
        if missing:
            raise ValueError("Missing columns " + ", ".join(missing) + ".")
        rows = []
        for values in reader:
            if len(values) != len(header):
                raise ValueError(f"Incorrect column count on line {reader.line_num}.")
            rows.append(dict(zip(header, values)))
        return rows


def _cell(text):
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def write_review(path, rows):
    """Create a new file. Keep formula-like values literal in spreadsheet software."""
    with open(path, "x", encoding="utf-8-sig", newline="",
              opener=lambda name, flags: os.open(name, flags, 0o600)) as output:
        writer = csv.DictWriter(output, fieldnames=REVIEW)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: _cell(v) for k, v in row.items()})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objects", help="Archival object CSV")
    parser.add_argument("inventory", help="Tape inventory CSV")
    parser.add_argument("output", help="New review CSV")
    args = parser.parse_args(argv)
    try:
        rows = review(read_rows(args.objects, OBJECT), read_rows(args.inventory, INVENTORY))
        write_review(args.output, rows)
    except FileExistsError:
        parser.error("Choose an unused output filename.")
    except (csv.Error, UnicodeError):
        parser.error("Check that both inputs are valid UTF-8 CSV files.")
    except OSError:
        parser.error("Check the input and output paths and permissions.")
    except ValueError as exc:
        parser.error(str(exc))
    supported = sum(r["status"] == "supported" for r in rows)
    missing = sum(r["barcode_status"] == "missing" for r in rows)
    print(f"{len(rows)} objects, {supported} supported matches, {len(rows) - supported} held.")
    print(f"{missing} objects without an item barcode.")


if __name__ == "__main__":
    main()
