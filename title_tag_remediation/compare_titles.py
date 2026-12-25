"""Compare component titles and hierarchy in two local EAD3 exports."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import Optional
import re
import xml.etree.ElementTree as ET


EAD = "{http://ead3.archivists.org/schema/}"
COMPONENT = re.compile(r"c(?:[0-9]{2})?")


@dataclass
class Component:
    parent: Optional[str]
    level: str
    titles: tuple
    tags: int

    def tokens(self):
        # Keep title boundaries, case, word boundaries and punctuation.
        return [re.findall(r"\w+|[^\w\s]", title) for title in self.titles]


def read_export(path, key):
    root = ET.parse(path).getroot()
    if root.tag != EAD + "ead":
        raise ValueError(f"{path} is not a namespaced EAD3 document")
    record = (root.findtext(f"{EAD}control/{EAD}recordid") or "").strip()
    rows = {}

    def visit(node, parent):
        if node.tag.startswith(EAD) and COMPONENT.fullmatch(node.tag[len(EAD):]):
            identifier = (node.get(key) or "").strip()
            if not identifier or identifier in rows:
                raise ValueError(f"{path} has a missing or duplicate @{key} ({identifier!r})")
            units = node.findall(f"{EAD}did/{EAD}unittitle")
            rows[identifier] = Component(
                parent,
                node.get("level", ""),
                tuple("".join(unit.itertext()) for unit in units),
                sum(1 for unit in units for _ in unit.iter(EAD + "title")),
            )
            parent = identifier
        for child in node:
            visit(child, parent)

    visit(root, None)
    if not rows:
        raise ValueError(f"{path} contains no EAD3 components")
    outside = sum(1 for _ in root.iter(EAD + "title")) - sum(c.tags for c in rows.values())
    return record, rows, outside


def sibling_groups(rows, stable):
    # Compare the relative order only of siblings present under the same parent.
    groups = defaultdict(list)
    for identifier, row in rows.items():
        if identifier in stable:
            groups[row.parent].append(identifier)
    return groups


def compare(before, after, details=False):
    record, old, old_outside = before
    other, new, new_outside = after
    if record and other and record != other:
        raise ValueError(f"Different record IDs ({record!r} and {other!r})")
    common = old.keys() & new.keys()
    if not common:
        raise ValueError("No shared component identifiers. Check the exports and --key.")

    removed = {k for k in common if old[k].tags and not new[k].tags}
    changed = {k for k in common if old[k].tokens() != new[k].tokens()}
    moved = {k for k in common if old[k].parent != new[k].parent}
    first = sibling_groups(old, common - moved)
    second = sibling_groups(new, common - moved)
    reordered = {p for p in first if first[p] != second[p]}

    print("Before -> after")
    print(f"Components: {len(old)} -> {len(new)}")
    for label, count in [
        ("Components with tagged titles", lambda c: bool(c.tags)),
        ("Inline title elements", lambda c: c.tags),
    ]:
        print(f"{label}: {sum(map(count, old.values()))} -> {sum(map(count, new.values()))}")
    print(f"Title elements outside component unit titles: {old_outside} -> {new_outside}")
    print(f"Matched components: {len(common)}")
    print(f"Lost all inline title tags: {len(removed)}")
    files = sum(old[k].level == new[k].level == "file" for k in removed)
    print(f"  File level in both exports: {files}")
    print(f"  With changed wording or punctuation: {len(removed & changed)}")
    print(f"  With a different parent: {len(removed & moved)}")

    def report(label, keys):
        print(f"{label}: {len(keys)}")
        if details:
            for k in sorted(keys, key=lambda k: k or ""):
                print(" ", k or "(top level)")

    report("Only before", old.keys() - new.keys())
    report("Only after", new.keys() - old.keys())
    report("Wording or punctuation changes across matches", changed)
    report("Different parents across matches", moved)
    report("Groups with reordered siblings", reordered)
    if details:
        report("Components that lost all inline title tags", removed)
        report("Components still containing or gaining tags", {k for k in new if new[k].tags})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--key", choices=("id", "altrender"), default="id",
                        help="stable component attribute shared by both exports (default: id)")
    parser.add_argument("--details", action="store_true", help="list identifiers by finding")
    args = parser.parse_args()
    try:
        compare(read_export(args.before, args.key), read_export(args.after, args.key), args.details)
    except (OSError, ET.ParseError, ValueError, LookupError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
