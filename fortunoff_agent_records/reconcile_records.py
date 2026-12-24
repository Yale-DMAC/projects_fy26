"""Compare reviewed expectations with saved archival, catalog and discovery evidence."""

import argparse
from pathlib import Path
import sys

from verify_references import fields, load, mapping, require, text


def validate_values(record, where):
    fields(record, ("archival_title", "alma_100", "alma_245", "alma_544"), where)
    for field in ("archival_title", "alma_100", "alma_245"):
        require(text(record[field]), f"{where} needs a nonempty {field}")
    notes = record["alma_544"]
    require(isinstance(notes, list) and all(map(text, notes)), f"{where} needs a list of 544s")


def reconcile(plan, evidence):
    """Report differences by opaque record key and field, without printing names."""
    mapping(plan, "plan")
    mapping(evidence, "evidence")
    require(plan, "empty plan")
    results = []
    for key in sorted(plan.keys() | evidence.keys()):
        if key not in plan:
            results.append(f"REVIEW {key} unexpected record")
            continue
        row = plan[key]
        fields(row, ("identity_confirmed", "use_approved", "expected"), key)
        decisions = ("identity_confirmed", "use_approved")
        require(all(type(row[k]) is bool for k in decisions), f"{key} needs Boolean decisions")
        expected = row["expected"]
        validate_values(expected, key)
        held = not all(row[k] for k in decisions)
        if held:
            results.append(f"HOLD {key} confirm identity and permission before any change")
        if key not in evidence:
            results.append(f"REVIEW {key} missing record")
            continue
        observed = evidence[key]
        fields(observed, ("saved", "search_title"), key)
        saved = observed["saved"]
        validate_values(saved, key)
        search = observed["search_title"]
        require(search is None or text(search), f"{key} invalid search title")
        differences = [field for field in expected if expected[field] != saved[field]]
        for field in differences:
            results.append(f"REVIEW {key} {field} differs from plan")
        # Discovery is compared with the saved catalog title, even on a held record.
        if search is None:
            results.append(f"PENDING {key} search not checked")
        elif search.split() != saved["alma_245"].split():
            results.append(f"REVIEW {key} search differs from saved 245")
        elif not differences and not held:
            results.append(f"PASS {key} saved fields and search agree")
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args(argv)
    try:
        lines = reconcile(load(args.plan), load(args.evidence))
    except (ValueError, OSError) as error:
        print(f"Cannot compare input: {error}", file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    return int(any(not line.startswith("PASS ") for line in lines))


if __name__ == "__main__":
    sys.exit(main())
