"""Offline examples and regression tests for extent reporting."""

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from summarize_extents import load_resources, summarize, write_summary

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples" / "sample_resources.json"


def measure(number, unit="gigabytes", portion="part", **details):
    return dict(number=number, extent_type=unit, portion=portion, **details)


def row(*extents, **extra):
    return summarize({"uri": "demo", "extents": list(extents), **extra})


class StatementTests(unittest.TestCase):
    def test_multipart_identifier(self):
        result = row(id_0="MS", id_1="003", id_2=None, id_3="a")
        self.assertEqual(result["identifier"], "MS.003.a")

    def test_mixed_size_keeps_description_without_recounting_it(self):
        resource = load_resources(SAMPLE)[0]
        result = summarize(resource)
        self.assertEqual(result["status"], "digital_and_physical")
        self.assertEqual(result["gigabytes"], "18")
        self.assertEqual(result["linear_feet"], "3.5")
        self.assertIn("mentions_digitization", result["flags"])
        self.assertEqual(json.loads(result["statements"]), resource["extents"])

    def test_notes_never_supply_missing_measurement(self):
        result = summarize(load_resources(SAMPLE)[1])
        self.assertEqual(result["gigabytes"], "")
        self.assertIn("born_digital_mentioned_without_size", result["flags"])
        self.assertIn("media_mentioned_without_size", result["flags"])
        self.assertNotIn("minutes on", str(result))

    def test_sum_decimal_parts_by_unit(self):
        result = row(measure(".1"), measure("0.2"), measure("70", "megabytes"))
        self.assertEqual(result["gigabytes"], "0.3")
        self.assertEqual(result["megabytes"], "70")
        self.assertEqual(result["status"], "digital_only")

    def test_photographs_and_digital_are_mixed(self):
        self.assertEqual(row(measure("1"), measure("21", "photographs"))["status"],
                         "digital_and_physical")

    def test_unknown_unit_retained_for_review(self):
        result = row(measure("120", "files"))
        self.assertIn("unknown_unit:files", result["flags"])
        self.assertEqual(result["status"], "review")
        self.assertEqual(json.loads(result["statements"])[0]["number"], "120")

    def test_missing_and_invalid_are_distinct_from_zero(self):
        for value, problem, amount in [
            (None, "missing_number", ""), ("", "missing_number", ""),
            ("0", "zero", "0"), ("-2", "invalid_number", ""),
            ("NaN", "invalid_number", ""), ("c. 6", "invalid_number", ""),
        ]:
            with self.subTest(value=value):
                result = row(measure(value))
                self.assertEqual(result["gigabytes"], amount)
                self.assertEqual(result["flags"], problem + ":gigabytes")
                self.assertEqual(result["status"], "review")

    def test_missing_extent_list(self):
        result = summarize({"id_0": "ABC"})
        self.assertEqual(result["resource_id"], "ABC")
        self.assertEqual(result["statements"], "[]")
        self.assertEqual(result["flags"], "no_extents")

    def test_no_partial_sum_for_invalid_part(self):
        result = row(measure("1"), measure("unknown"), measure("4", "linear_feet"))
        self.assertEqual(result["gigabytes"], "")
        self.assertEqual(result["linear_feet"], "4")
        self.assertEqual(result["status"], "review")

    def test_whole_plus_parts(self):
        result = row(measure("5", portion="whole"), measure("2"), measure("3"))
        self.assertEqual(result["gigabytes"], "")
        self.assertIn("overlapping_portions", result["flags"])

    def test_duplicate_statements_are_kept_but_not_summed(self):
        result = row(measure("4.0"), measure("4"))
        self.assertIn("possible_duplicate", result["flags"])
        self.assertEqual(result["gigabytes"], "")
        self.assertEqual(len(json.loads(result["statements"])), 2)

    def test_integral_counts(self):
        self.assertIn("fractional_count", row(measure("2.9", "photographs"))["flags"])

    def test_measurement_fields_only(self):
        result = row(measure("10", physical_details="Audio", created_by="example-staff"))
        self.assertNotIn("example-staff", result["statements"])
        self.assertIn("Audio", result["statements"])

    def test_invalid_extent_structure(self):
        with self.assertRaises(ValueError):
            summarize({"extents": {"extent_type": "gigabytes"}})


class FileTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "data.json"
        self.out = Path(folder.name) / "results.csv"

    def test_command_reproduces_example(self):
        result = subprocess.run(
            [sys.executable, "-S", ROOT / "summarize_extents.py", SAMPLE, self.out],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("7 resources, 6 flagged", result.stdout)
        self.assertEqual(self.out.read_text(encoding="utf-8"),
                         (ROOT / "examples/expected_summary.csv").read_text(encoding="utf-8"))

    def test_one_resource_and_utf8(self):
        original = '{"title":"Études","id_0":"001","extents":[]}'
        self.source.write_text(original, encoding="utf-8-sig")
        write_summary(self.source, self.out)
        with self.out.open(encoding="utf-8", newline="") as stream:
            record, = csv.DictReader(stream)
        self.assertEqual(record["title"], "Études")
        self.assertEqual(record["identifier"], "001")
        self.assertEqual(self.source.read_text(encoding="utf-8-sig"), original)

    def test_reject_duplicate_resource_id(self):
        self.source.write_text('[{"uri":"A"},{"uri":"A"}]', encoding="utf-8")
        with self.assertRaises(ValueError):
            write_summary(self.source, self.out)
        self.assertFalse(self.out.exists())

    def test_missing_identifier_keeps_row(self):
        self.source.write_text('[{"title":"Untitled"}]', encoding="utf-8")
        result, = write_summary(self.source, self.out)
        self.assertIn("missing_identifier", result["flags"])

    def test_invalid_input_creates_no_output(self):
        for text in ("[", "[]", "{}", '[{"jsonmodel_type":"archival_object","title":"A"}]'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.source.write_text(text, encoding="utf-8")
                write_summary(self.source, self.out)
            self.assertFalse(self.out.exists())

    def test_refuse_overwrite(self):
        self.source.write_bytes(SAMPLE.read_bytes())
        with self.assertRaises(FileExistsError):
            write_summary(self.source, self.source)
        self.assertEqual(self.source.read_bytes(), SAMPLE.read_bytes())


if __name__ == "__main__":
    unittest.main()
