"""Review selected ArchivesSpace resource notes offline. No connection required.

The CLI prints aggregate counts. Optional CSVs contain identifiers and complete
note text. Keep those files private when using real records. A matching note
can describe several things. A cue is a reason to read it, never an edit.
"""

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import re
import sys

FIELDS = ("accessrestrict", "altformavail", "userestrict")
MICRO = re.compile(r"micro", re.I)
TOKEN = re.compile(r"\bmicro\w*", re.I)
HM = re.compile(r"\bpatrons\s+must\s+use\s+hm\b", re.I)
CUES = {
    "must_use": re.compile(r"\bmust\s+use\b", re.I),
    "service": re.compile(
        r"\b(?:scan(?:s|ned|ning)?|purchas(?:e[ds]?|ing)|at cost|for sale|"
        r"order (?:no|number)|reproductions?)\b", re.I
    ),
    "availability": re.compile(
        r"\b(?:available|availability|(?:may|can) be (?:consulted|requested))\b", re.I
    ),
    "negation": re.compile(
        r"\b(?:not|never|cannot|unavailable|no longer|no micro\w*)\b|n['’]t\b", re.I
    ),
}
GROUPS = {
    "microfilm": {"microfilm", "microfilms", "microfilmed", "microfilming"},
    "malformed": {"microfilmfrom"},
    "microfiche": {"microfiche", "microfiches"},
    "microcassette": {"microcassette", "microcassettes"},
    "microscope": {"microscope", "microscopes"},
}


def classify(terms):
    """Keep distinct categories separate from the full list of surface forms."""
    remaining = set(terms)
    groups = set()
    for category, forms in GROUPS.items():
        if remaining & forms:
            groups.add(category)
            remaining -= forms
    if "microfilm" in groups:
        remaining -= {"microform", "microforms"}
    if remaining or not groups:
        groups.add("other")
    return next(iter(groups)) if len(groups) == 1 else "mixed"


def _note_text(note):
    """Join text in source order. Fail visibly on unsupported structured notes."""
    subnotes = note.get("subnotes", [])
    if not isinstance(subnotes, list):
        raise ValueError("Expected an array of subnotes.")
    parts = []
    for item in [note, *subnotes]:
        if not isinstance(item, dict) or ("content" not in item and item is not note):
            raise ValueError("Unsupported subnote. Inspect its structure before counting.")
        content = item.get("content", [])
        if isinstance(content, str):
            parts.append(content)
        elif isinstance(content, list) and all(isinstance(s, str) for s in content):
            parts.extend(content)
        else:
            raise ValueError("Expected note content to be text or an array of strings.")
    return " ".join(parts)


def _rows(uri, notes):
    fields = set()
    matches, hm = [], []
    if not isinstance(notes, list):
        raise ValueError("Expected an array of notes.")
    for number, note in enumerate(notes, 1):
        if not isinstance(note, dict):
            raise ValueError("Expected a note object.")
        field = note.get("type")
        if field not in FIELDS:
            continue
        fields.add(field)
        text = _note_text(note)
        broad = MICRO.search(text)
        if not broad and not HM.search(text):
            continue
        terms = TOKEN.findall(text.lower())
        row = dict(uri=uri, note_index=number, field=field, text=text, terms=terms,
                   category=classify(terms) if broad else "hm_only")
        row.update({key: bool(pattern.search(text)) for key, pattern in CUES.items()})
        (matches if broad else hm).append(row)
    return fields, matches, hm


def analyze(resources):
    """Return the summary, one candidate per resource, and separate note rows.

    Pass a single resource dictionary or an iterable. All record-level results
    and the summary's raw term histogram are intended for local use.
    """
    if isinstance(resources, dict):
        resources = [resources]
    seen = set()
    with_target = with_all = 0
    candidates, notes, hm_only = [], [], []
    for resource in resources:
        if not isinstance(resource, dict) or resource.get("jsonmodel_type", "resource") != "resource":
            raise ValueError("Expected ArchivesSpace resource objects.")
        uri = resource.get("uri")
        if not isinstance(uri, str) or not uri.strip() or uri.strip() in seen:
            raise ValueError("Every resource needs a distinct, nonblank URI.")
        uri = uri.strip()
        seen.add(uri)
        fields, matched, hm = _rows(uri, resource.get("notes", []))
        with_target += bool(fields)
        with_all += len(fields) == len(FIELDS)
        if not matched:
            hm_only.extend(hm)
            continue
        notes.extend(matched)
        terms = [term for row in matched for term in row["terms"]]
        candidate = dict(uri=uri, category=classify(terms), terms=terms,
                         fields=sorted({row["field"] for row in matched}),
                         matching_notes=len(matched))
        candidate.update({k: any(row[k] for row in matched) for k in CUES})
        candidates.append(candidate)

    tokens = Counter(t for row in notes for t in row["terms"])
    flags = Counter(f for record in candidates for f in record["fields"])
    summary = {
        "resources": len(seen), "with_target_fields": with_target, "with_all_fields": with_all,
        "matching_resources": len(candidates), "matching_notes": len(notes),
        "field_flags": sum(flags.values()), "occurrences": sum(tokens.values()),
        "distinct_terms": len(tokens), "terms": dict(sorted(tokens.items())),
        "fields": {field: flags[field] for field in FIELDS},
        "categories": dict(sorted(Counter(r["category"] for r in candidates).items())),
        "cues": {key: sum(r[key] for r in candidates) for key in CUES},
        "hm_only_resources": len({r["uri"] for r in hm_only}),
    }
    return dict(summary=summary, candidates=candidates, notes=notes, hm_only=hm_only)


def _csv_text(value):
    # Avoid spreadsheet formulas without changing the source text in memory.
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


def write_notes(path, rows):
    """Create a new CSV for private review. Never update an existing file."""
    fields = ["uri", "note_index", "field", "category", "terms", *CUES, "text"]
    with open(path, "x", encoding="utf-8-sig", newline="", opener=_private) as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "uri": _csv_text(row["uri"]), "text": _csv_text(row["text"]),
                             "terms": " | ".join(row["terms"])})


def _private(path, flags):
    return os.open(path, flags, 0o600)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Local resource JSON object or array.")
    parser.add_argument("--json", action="store_true", help="Print aggregate counts in JSON.")
    parser.add_argument("--notes", type=Path, help="New private CSV with matching notes.")
    parser.add_argument("--hm-only", type=Path, help="New private CSV of HM phrases outside the match set.")
    args = parser.parse_args(argv)
    try:
        with args.input.open(encoding="utf-8-sig") as stream:
            resources = json.load(stream)
        if not isinstance(resources, (list, dict)):
            raise ValueError("Expected an object or array.")
        result = analyze(resources)
    except (OSError, ValueError, RecursionError):
        parser.error("Check the UTF-8 JSON, unique resource URIs and text note structure.")

    outputs = [(p, result[k]) for p, k in ((args.notes, "notes"), (args.hm_only, "hm_only")) if p]
    try:
        if len({p.resolve() for p, _ in outputs}) != len(outputs) or any(p.exists() for p, _ in outputs):
            parser.error("Choose distinct, unused output paths.")
        for path, rows in outputs:
            write_notes(path, rows)
    except (OSError, UnicodeError, csv.Error):
        parser.error("Could not write the review CSV. Check output paths and permissions.")
    if outputs:
        print("Review CSVs contain record identifiers and note text. Keep them private.", file=sys.stderr)

    # Even an unusual matching word could contain private text.
    summary = {k: v for k, v in result["summary"].items() if k != "terms"}
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        for key, value in summary.items():
            label = key.replace("_", " ").capitalize()
            if isinstance(value, dict):
                print(f"\n{label}")
                for name, count in value.items():
                    print(f"  {name:<24} {count:>6,}")
            else:
                print(f"{label:<26} {value:>6,}")


if __name__ == "__main__":
    main()
