"""Audit three local metadata extracts without printing record-level information."""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

# In each tuple the first field identifies one row. Keep identifiers as strings.
REQUIRED = {
    "bibliographic": ("bib_id", "call_number", "finding_aid_urls"),
    "resources": ("resource_uri", "call_number", "ead_location", "ead_id"),
    "accessions": ("uri", "related_resource_uris"),
}
OPTIONAL = {
    "bibliographic": (
        "mms_id", "title", "creators", "dates_008", "dates_transcribed",
        "publication_place", "legacy_260_place", "place_of_publication_or_legacy_imprint",
        "languages", "standard_subjects", "special_collections_subjects",
    ),
    "resources": (
        "title", "creators", "dates_expression", "dates_begin", "dates_end",
        "languages", "subjects", "extent",
    ),
    "accessions": (
        "accession_number", "title", "accession_date", "acquisition_type",
        "subjects", "extents", "agent_names",
    ),
}

# Compare the full, case-sensitive Handle path. Accept only bare resolver URLs.
HANDLE = re.compile(r"(?ai:https?://hdl\.handle\.net)(/[\w.~-]+(?:/[^/?#\\\s]+)+)")


def read_csv(path, required):
    """Read a rectangular UTF-8 CSV. Never echo filenames or cell values in errors."""
    try:
        with Path(path).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            header = [name.strip() for name in next(reader, [])]
            if not header or "" in header or len(header) != len(set(header)):
                raise ValueError("Expected a header with unique, nonblank column names.")
            missing = [key for key in required if key not in header]
            if missing:
                raise ValueError("Missing required columns " + ", ".join(missing) + ".")
            rows = []
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"Wrong number of columns at line {reader.line_num}.")
                rows.append(dict(zip(header, row)))
            return rows
    except (OSError, UnicodeError, csv.Error):
        raise ValueError("Unable to read a valid UTF-8 CSV file.") from None


def _index(table, rows):
    """Require exactly one row per record before counting or matching pairs."""
    required = REQUIRED[table]
    records = {}
    for number, row in enumerate(rows, 1):
        if any(key not in row for key in required):
            raise ValueError(f"Missing required fields in {table} row {number}.")
        key = row[required[0]].strip()
        if not key or key in records:
            raise ValueError(f"Empty or repeated {required[0]} in {table} row {number}.")
        records[key] = row
    if not records:
        raise ValueError(f"Expected at least one row in {table}.")
    return records


def _values(text):
    return {part.strip() for part in re.split(r"[|⟐]", text) if part.strip()}


def _coverage(table, rows):
    """Count records with values. Omit optional columns absent from the input."""
    columns = {key for row in rows for key in row}
    counts = {
        key: sum(bool(_values(row.get(key, ""))) for row in rows)
        for key in REQUIRED[table] + OPTIONAL[table] if key in columns
    }
    if table == "resources" and {"dates_expression", "dates_begin"} & columns:
        counts["expression_or_begin"] = sum(
            bool(_values(row.get("dates_expression", "")) or _values(row.get("dates_begin", "")))
            for row in rows
        )
    return counts


def _call_number(row):
    return row["call_number"].strip().casefold()


def _call_numbers(bibs, resources):
    bib_counts = Counter(_call_number(row) for row in bibs.values())
    res_counts = Counter(_call_number(row) for row in resources.values())
    shared = (bib_counts.keys() & res_counts.keys()) - {""}
    # Compute candidate counts without materializing a many-to-many join.
    pairs = [bib_counts[key] * res_counts[key] for key in shared]
    return {
        "shared_keys": len(shared),
        "ambiguous_keys": sum(n > 1 for n in pairs),
        "candidate_pairs": sum(pairs),
        "ambiguous_pairs": sum(n for n in pairs if n > 1),
    }


def _finding_aids(bibs, resources):
    references = defaultdict(set)
    locations = defaultdict(set)
    missing_locations = defaultdict(set)
    for key, row in bibs.items():
        for url in _values(row["finding_aid_urls"]):
            match = HANDLE.fullmatch(url)
            if match:
                references[match[1]].add(key)
    for key, row in resources.items():
        url = row["ead_location"].strip()
        match = HANDLE.fullmatch(url)
        if match:
            locations[match[1]].add(key)
        elif not url and row["ead_id"].strip():
            missing_locations[row["ead_id"].strip()].add(key)

    def compare(left, right):
        # A resource has one location. Count each pair without expanding the join.
        pairs = agreements = ambiguous = 0
        for key in left.keys() & right.keys():
            bib_calls = Counter(_call_number(bibs[i]) for i in left[key])
            count = len(left[key]) * len(right[key])
            pairs += count
            if count > 1:
                ambiguous += 1
            for i in right[key]:
                call = _call_number(resources[i])
                if call:
                    agreements += bib_calls[call]
        return pairs, agreements, ambiguous

    # The final segment alone supplies weaker evidence. Count it separately.
    suffixes = defaultdict(set)
    for path in references.keys() - locations.keys():
        suffixes[path.rsplit("/", 1)[-1]].update(references[path])
    matches, agreements, ambiguous = compare(references, locations)
    candidates, candidate_agreements, _ = compare(suffixes, missing_locations)
    return {
        "bib_handle_references": sum(map(len, references.values())),
        "resource_handle_locations": sum(map(len, locations.values())),
        "matched_pairs": matches,
        "matching_call_number_pairs": agreements,
        "ambiguous_handle_keys": ambiguous,
        "ead_id_candidate_pairs": candidates,
        "ead_id_candidates_agreeing_on_call_number": candidate_agreements,
    }


def _accession_links(accessions, resources):
    counts = dict.fromkeys((
        "all_in_extract", "some_in_extract", "none_in_extract", "no_references",
        "multiple_references", "references_in_extract", "references_outside_extract",
    ), 0)
    for row in accessions.values():
        refs = _values(row["related_resource_uris"])
        inside = sum(ref in resources for ref in refs)
        counts["references_in_extract"] += inside
        counts["references_outside_extract"] += len(refs) - inside
        if len(refs) > 1:
            counts["multiple_references"] += 1
        if not refs:
            counts["no_references"] += 1
        elif not inside:
            counts["none_in_extract"] += 1
        elif inside == len(refs):
            counts["all_in_extract"] += 1
        else:
            counts["some_in_extract"] += 1
    return counts


def analyze(bibliographic, resources, accessions):
    """Accept iterables of string-valued row dictionaries and return aggregate counts."""
    bibs = _index("bibliographic", bibliographic)
    resources = _index("resources", resources)
    accessions = _index("accessions", accessions)
    tables = {"bibliographic": bibs, "resources": resources, "accessions": accessions}
    return {
        "records": {table: len(data) for table, data in tables.items()},
        "coverage": {table: _coverage(table, data.values()) for table, data in tables.items()},
        "finding_aids": _finding_aids(bibs, resources),
        "call_numbers": _call_numbers(bibs, resources),
        "accession_links": _accession_links(accessions, resources),
    }


def audit(bib_path, resource_path, accession_path):
    """Read three local CSVs in bibliographic, resource, accession order."""
    inputs = []
    for table, path in zip(REQUIRED, (bib_path, resource_path, accession_path)):
        try:
            inputs.append(read_csv(path, REQUIRED[table]))
        except ValueError as error:
            raise ValueError(f"{table.capitalize()} input. {error}") from None
    return analyze(*inputs)


def format_report(report):
    """Keep source column names visible so a reader can check field coverage."""
    lines = ["Field coverage (records with a value / records in the extract)"]
    for table, count in report["records"].items():
        lines.append(f"\n{table.capitalize()}")
        for field, filled in report["coverage"][table].items():
            lines.append(f"  {field:<40} {filled}/{count}")

    aids = report["finding_aids"]
    calls = report["call_numbers"]
    links = report["accession_links"]
    lines.extend([
        "",
        "Finding aids",
        f"  Bibliographic Handle references         {aids['bib_handle_references']}",
        f"  Resources with Handle locations         {aids['resource_handle_locations']}",
        f"  Pairs sharing a Handle                  {aids['matched_pairs']}",
        f"    Pairs also sharing a call number      {aids['matching_call_number_pairs']}",
        f"  Handles shared by multiple pairs        {aids['ambiguous_handle_keys']}",
        f"  EAD ID candidates without a location    {aids['ead_id_candidate_pairs']}",
        f"    Pairs also sharing a call number      {aids['ead_id_candidates_agreeing_on_call_number']}",
        "",
        "Call numbers",
        f"  Shared call numbers                     {calls['shared_keys']}",
        f"    Shared by multiple pairs              {calls['ambiguous_keys']}",
        f"  Candidate pairs                         {calls['candidate_pairs']}",
        f"    Pairs under ambiguous call numbers    {calls['ambiguous_pairs']}",
        "",
        "Accessions by resource reference coverage",
        f"  All references in the extract           {links['all_in_extract']}",
        f"  Some references in the extract          {links['some_in_extract']}",
        f"  No references in the extract            {links['none_in_extract']}",
        f"  No references recorded                  {links['no_references']}",
        "",
        "Resource references",
        f"  Accessions with multiple references     {links['multiple_references']}",
        f"  References in the extract               {links['references_in_extract']}",
        f"  References outside the extract          {links['references_outside_extract']}",
    ])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bibliographic")
    parser.add_argument("resources")
    parser.add_argument("accessions")
    parser.add_argument("--json", action="store_true", help="Print aggregate counts as JSON.")
    args = parser.parse_args(argv)
    try:
        report = audit(args.bibliographic, args.resources, args.accessions)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2) if args.json else format_report(report))


if __name__ == "__main__":
    main()
