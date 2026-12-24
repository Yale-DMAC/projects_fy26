"""Fictional records for testing the offline review utility."""

import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from review_microfilm_notes import analyze, main

EXAMPLE = ROOT / "examples" / "resources.json"


def note(text, field="accessrestrict"):
    return {"type": field, "subnotes": [{"content": text}]}


def resource(*notes, uri="/fiction/resources/demo"):
    return {"uri": uri, "notes": list(notes)}


class CountingTests(unittest.TestCase):
    def test_example(self):
        records = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        audit = analyze(records)
        totals = audit["summary"]
        self.assertEqual(totals["resources"], 10)
        self.assertEqual(totals["with_target_fields"], 9)
        self.assertEqual(totals["matching_resources"], 8)
        self.assertEqual(totals["matching_notes"], 10)
        self.assertEqual(totals["field_flags"], 9)
        self.assertEqual(totals["occurrences"], 12)
        self.assertEqual(totals["distinct_terms"], 6)
        self.assertEqual(totals["hm_only_resources"], 1)
        self.assertEqual(totals["categories"], {
            "microfilm": 3, "microfiche": 1, "microcassette": 1,
            "microscope": 1, "malformed": 1, "mixed": 1,
        })
        self.assertEqual(totals["cues"], {
            "must_use": 1, "service": 2, "availability": 4, "negation": 1,
        })

    def test_fields_and_words_do_not_multiply_each_other(self):
        record = resource(note("Microfilm"), note("Microfiche microfiche.", "altformavail"))
        result = analyze(record)
        self.assertEqual(result["summary"]["terms"], {"microfilm": 1, "microfiche": 2})
        self.assertEqual(result["summary"]["occurrences"], 3)
        self.assertEqual([(r["field"], r["terms"]) for r in result["notes"]],
                         [("accessrestrict", ["microfilm"]),
                          ("altformavail", ["microfiche", "microfiche"])])
        self.assertEqual(result["candidates"][0]["category"], "mixed")

    def test_separate_note_instances_share_one_resource_flag(self):
        record = resource(note("Microfilm"), note("Microfilm"))
        data = analyze(record)
        self.assertEqual([r["note_index"] for r in data["notes"]], [1, 2])
        self.assertEqual(data["summary"]["field_flags"], 1)
        self.assertEqual(data["summary"]["matching_notes"], 2)
        self.assertEqual(data["summary"]["terms"], {"microfilm": 2})

    def test_note_types_present_and_matched_are_different(self):
        record = resource(note("Open"), note("Microfilm", "altformavail"),
                          note("Permission required", "userestrict"))
        totals = analyze(record)["summary"]
        self.assertEqual(totals["with_all_fields"], 1)
        self.assertEqual(totals["fields"], {
            "accessrestrict": 0, "altformavail": 1, "userestrict": 0,
        })

    def test_out_of_scope_text_is_excluded(self):
        record = resource(note("Microfilm", "scopecontent"), note("Microfilm", "odd"))
        record["title"] = "Microfilm and microfiche"
        self.assertEqual(analyze(record)["summary"]["with_target_fields"], 0)
        self.assertFalse(analyze(record)["notes"])

    def test_original_note_indexes_and_full_context(self):
        parts = [{"content": "Patrons must"}, {"content": "use the MICROFILM."}]
        record = resource(note("Ignored", "odd"), {"type": "accessrestrict", "subnotes": parts})
        row, = analyze(record)["notes"]
        self.assertEqual(row["note_index"], 2)
        self.assertEqual(row["text"], "Patrons must use the MICROFILM.")
        self.assertTrue(row["must_use"])
        self.assertEqual(parts[1]["content"], "use the MICROFILM.")

    def test_array_text_and_newlines(self):
        record = resource({"type": "altformavail", "content": ["Microfilm.", "Microfilms\nmicrofilm."]})
        self.assertEqual(analyze(record)["summary"]["occurrences"], 3)

    def test_broad_match_is_retained_even_without_word_boundary(self):
        data = analyze(resource(note("Ultramicrographic process.")))
        self.assertEqual(data["summary"]["occurrences"], 0)
        self.assertEqual(data["summary"]["categories"], {"other": 1})

    def test_microform_with_film_does_not_inflate_resource_total(self):
        data = analyze(resource(note("Microform available. Three microfilm reels.")))
        self.assertEqual(data["summary"]["categories"], {"microfilm": 1})
        self.assertEqual(data["summary"]["distinct_terms"], 2)

    def test_unrecognized_token_is_retained(self):
        data = analyze(resource(note("Micrograph and microscope.")))
        self.assertEqual(data["summary"]["categories"], {"mixed": 1})
        self.assertIn("micrograph", data["summary"]["terms"])

    def test_negation_does_not_erase_service_language(self):
        data = analyze(resource(note("Scanning from microfilm is not available.")))
        row, = data["notes"]
        self.assertTrue(row["service"] and row["negation"] and row["availability"])

    def test_hm_only_is_a_separate_resource_set(self):
        hm = note("Patrons must use HM DEMO-A.")
        records = [resource(hm, hm), resource(hm, note("Microfilm", "altformavail"), uri="B")]
        data = analyze(iter(records))
        self.assertEqual(data["summary"]["matching_resources"], 1)
        self.assertEqual(data["summary"]["hm_only_resources"], 1)
        self.assertEqual(len(data["hm_only"]), 2)
        self.assertTrue(all(r["must_use"] for r in data["hm_only"]))
        self.assertFalse(data["candidates"][0]["must_use"])

    def test_no_matching_resources(self):
        data = analyze([resource(), resource(note("Patrons must use HMx"), uri="B")])
        self.assertEqual(data["summary"]["matching_resources"], 0)
        self.assertFalse(data["hm_only"])
        self.assertFalse(data["candidates"])

    def test_require_distinct_resource_identifiers(self):
        for records in [[resource(uri="")], [{}], [resource(), resource()]]:
            with self.assertRaises(ValueError):
                analyze(records)

    def test_unsupported_records_and_subnotes(self):
        for item in [dict(resource(), jsonmodel_type="archival_object"),
                     resource({"type": "userestrict", "subnotes": [{"items": ["Microfilm"]}]}),
                     resource(note([{"value": "Microfilm"}])), resource(None)]:
            with self.assertRaises(ValueError):
                analyze(item)


class OutputTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.input = self.folder / "private.json"
        records = [resource(note("=MicroPrivateWord"), uri="=privateURI"),
                   resource(note("Patrons must use HM DEMO-B."), uri="HM")]
        self.input.write_text(json.dumps(records), encoding="utf-8-sig")

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            main([str(self.input), *map(str, args)])
        return out.getvalue(), err.getvalue()

    def test_default_and_json_are_aggregate_only(self):
        for options in [[], ["--json"]]:
            out, err = self.run_cli(*options)
            self.assertNotIn("private", out.lower() + err.lower())
            self.assertNotIn("456", out)
            if options:
                self.assertEqual(json.loads(out)["occurrences"], 1)
        self.assertEqual(list(self.folder.iterdir()), [self.input])

    def test_optional_files_keep_context_and_neutralize_formula_prefixes(self):
        path = self.folder / "matches.csv"
        hm = self.folder / "other.csv"
        _, err = self.run_cli("--notes", path, "--hm-only", hm)
        self.assertIn("private", err)
        with path.open(encoding="utf-8-sig", newline="") as stream:
            row, = csv.DictReader(stream)
            self.assertEqual(row["text"], "'=MicroPrivateWord")
            self.assertEqual(row["uri"], "'=privateURI")
        with hm.open(encoding="utf-8-sig", newline="") as stream:
            row, = csv.DictReader(stream)
            self.assertEqual(row["uri"], "HM")
            self.assertEqual(row["category"], "hm_only")

    def test_existing_and_duplicate_output_paths_are_refused(self):
        copy = self.input.read_bytes()
        path = self.folder / "review.csv"
        for dest in (self.input, path):
            with self.assertRaises(SystemExit):
                self.run_cli("--notes", path, "--hm-only", dest)
            self.assertEqual(self.input.read_bytes(), copy)
            self.assertFalse(path.exists())

    def test_bad_json_fails_without_disclosing_input(self):
        self.input.write_text("{secret", encoding="utf-8")
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit):
            main([str(self.input)])
        self.assertNotIn("secret", err.getvalue())
        self.assertNotIn("private.json", err.getvalue())


if __name__ == "__main__":
    unittest.main()
