"""Compare two small oral history snapshots against an independently reviewed plan."""

import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def fields(obj, keys, where):
    require(isinstance(obj, dict) and obj.keys() == set(keys),
            f"{where} must contain exactly {', '.join(keys)}")


def label(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]+", value)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def mapping(obj, where):
    require(isinstance(obj, dict) and all(map(label, obj)), f"invalid {where} map")


def validate(snapshot):
    fields(snapshot, ("agents", "resources"), "snapshot")
    agents, resources = snapshot["agents"], snapshot["resources"]
    mapping(agents, "agent")
    mapping(resources, "resource")
    require(all(map(text, agents.values())), "expected nonempty agent headings")
    for rid, record in resources.items():
        fields(record, ("text", "links"), rid)
        mapping(record["text"], f"{rid} text")
        require(all(isinstance(v, str) for v in record["text"].values()),
                f"{rid} expects string fields")
        require(isinstance(record["links"], list), f"{rid} expects a list of links")
        for link in record["links"]:
            fields(link, ("agent", "role", "relator"), f"{rid} link")
            require(label(link["agent"]) and text(link["role"])
                    and isinstance(link["relator"], str), f"{rid} invalid link")


def links(record):
    # A person can have multiple roles. Reordering is harmless, losing a role is not.
    return Counter((link["agent"], link["role"], link["relator"])
                   for link in record["links"])


def expected_snapshot(before, plan):
    fields(plan, ("merge", "edits"), "plan")
    edits, merge = plan["edits"], plan["merge"]
    require(isinstance(edits, list) and (edits or merge is not None),
            "provide an edits list and at least one planned change")
    expected = deepcopy(before)
    agents, records = expected["agents"], expected["resources"]
    for rid, record in records.items():
        require(all(link["agent"] in agents for link in record["links"]),
                f"{rid} has an unresolved link before the change")

    if merge is not None:
        fields(merge, ("retire", "keep"), "merge")
        old, new = merge["retire"], merge["keep"]
        require(label(old) and label(new) and old != new and old in agents and new in agents,
                "merge requires two distinct existing agents")
        del agents[old]
        for record in records.values():
            for link in record["links"]:
                if link["agent"] == old:
                    link["agent"] = new

    seen = set()
    for edit in edits:
        fields(edit, ("resource", "field", "old", "new"), "edit")
        rid, field = edit["resource"], edit["field"]
        old, new = edit["old"], edit["new"]
        require(label(rid) and rid in records and label(field)
                and field in records[rid]["text"], "unknown edit location")
        require(text(old) and text(new) and old != new, f"{rid}.{field} invalid change")
        require((rid, field) not in seen, f"{rid}.{field} repeated edit")
        seen.add((rid, field))
        values = records[rid]["text"]
        value = values[field]
        require(value.find(old) >= 0 and value.find(old) == value.rfind(old),
                f"{rid}.{field} needs exactly one source match")
        values[field] = value.replace(old, new, 1)
    return expected


def compare(before, after, plan):
    """Return discrepancies without printing headings, note text or link values."""
    validate(before)
    validate(after)
    expected = expected_snapshot(before, plan)
    issues = []
    for key in ("agents", "resources"):
        wanted, found = expected[key], after[key]
        for ident in sorted(wanted.keys() - found.keys()):
            issues.append(f"{key}.{ident} missing")
        for ident in sorted(found.keys() - wanted.keys()):
            issues.append(f"{key}.{ident} unexpected")

    for aid in sorted(expected["agents"].keys() & after["agents"].keys()):
        if expected["agents"][aid] != after["agents"][aid]:
            issues.append(f"agents.{aid} heading changed")
    wanted, found = expected["resources"], after["resources"]
    for rid in sorted(wanted.keys() & found.keys()):
        record = found[rid]
        if links(record) != links(wanted[rid]):
            issues.append(f"{rid}.links differ from expected relationships")
        if any(link["agent"] not in after["agents"] for link in record["links"]):
            issues.append(f"{rid}.links reference a missing agent")
        target, actual = wanted[rid]["text"], record["text"]
        original = before["resources"][rid]["text"]
        for field in sorted(target.keys() | actual.keys()):
            if field not in target:
                reason = "unexpected field"
            elif field not in actual:
                reason = "missing field"
            elif actual[field] == target[field]:
                continue
            elif actual[field] == original[field]:
                reason = "planned change missing"
            else:
                reason = "unexpected text change"
            issues.append(f"{rid}.{field} {reason}")
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "plan"):
        parser.add_argument(name, type=Path, help=f"{name} JSON file")
    args = parser.parse_args(argv)
    try:
        before, after, plan = map(load, (args.before, args.after, args.plan))
        issues = compare(before, after, plan)
    except (OSError, ValueError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2
    for issue in issues:
        print(f"REVIEW {issue}")
    if issues:
        return 1
    print(f"PASS {len(after['resources'])} resources checked, "
          f"{len(plan['edits'])} text edits verified, all relationships as expected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
