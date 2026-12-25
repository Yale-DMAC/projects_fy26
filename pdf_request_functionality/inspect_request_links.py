"""Count Aeon link annotations in one local PDF without opening their destinations."""

import argparse
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
import os
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs, urlsplit

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit("Install pypdf in the Python environment used to run this script.")


# This is the routing profile used for this investigation. Other forms may differ.
FIELDS = ("Action", "Form", "Value", "Site", "DocumentType", "SystemID")
AEON = re.compile(r"(?<![a-z0-9])aeon(?![a-z0-9])", re.IGNORECASE)


def link_uris(reader):
    """Yield embedded URI actions only. Skip internal jumps and other annotations."""
    for page in reader.pages:
        for ref in page.annotations or []:
            annotation = ref.get_object()
            if annotation.get("/Subtype") != "/Link" or "/A" not in annotation:
                continue
            action = annotation["/A"]
            if action.get("/S") == "/URI":
                yield action["/URI"] if "/URI" in action else None


def inspect_pdf(stream):
    reader = PdfReader(stream)
    urls = Counter()
    missing = Counter()
    profiles = set()
    malformed = incomplete = repeated_keys = 0

    for uri in link_uris(reader):
        if not isinstance(uri, str) or not uri.strip():
            malformed += 1
            continue
        try:
            target = urlsplit(uri)
            host = target.hostname
        except ValueError:
            malformed += 1
            continue
        if target.scheme not in ("http", "https"):
            continue
        if not host:
            malformed += 1
            continue
        if not (AEON.search(host) or AEON.search(target.path)):
            continue

        urls[uri] += 1
        params = parse_qs(target.query, keep_blank_values=True)
        absent = [key for key in FIELDS if not any(v.strip() for v in params.get(key, []))]
        duplicate = any(len(params.get(key, [])) > 1 for key in FIELDS)
        missing.update(absent)
        if absent:
            incomplete += 1
        if duplicate:
            repeated_keys += 1
        if not absent and not duplicate:
            profiles.add(tuple(params[key][0] for key in FIELDS))

    # Only fixed labels and counts leave the inspection function.
    return {
        "PDF pages": len(reader.pages),
        "Aeon link annotations": sum(urls.values()),
        "Distinct Aeon URLs": len(urls),
        "URLs used by multiple annotations": sum(n > 1 for n in urls.values()),
        "Annotations missing a routing field or value": incomplete,
        **{f"  Missing or blank {key}": missing[key] for key in FIELDS},
        "Annotations with repeated routing keys": repeated_keys,
        "Distinct complete routing profiles": len(profiles),
        "Unreadable or malformed URI actions detected (all links)": malformed,
    }


class PrivateParser(argparse.ArgumentParser):
    def error(self, message):
        # Avoid echoing filenames or other input on invalid command lines.
        self.exit(2, "Expected one PDF path. See --help for usage.\n")


def main():
    parser = PrivateParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="path to a local PDF")
    args = parser.parse_args()
    try:
        # Parser diagnostics and exceptions can quote sensitive data from a PDF.
        with args.pdf.open("rb") as stream, open(os.devnull, "w") as sink:
            with redirect_stderr(sink), redirect_stdout(sink):
                counts = inspect_pdf(stream)
    except Exception:
        print("Inspection failed. Check file access, PDF integrity and encryption.", file=sys.stderr)
        return 1
    for label, value in counts.items():
        print(f"{label}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
