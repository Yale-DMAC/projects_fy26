"""Fictional cases for the offline tape review."""

from contextlib import redirect_stderr, redirect_stdout
import csv
import io
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import review_tape_matches as tapes


def obj(key="A", tape="HV93 021A", **values):
    row = dict(ao_id=key, series="III", box_id="Pier", box_barcode="0007",
               tape_id=tape, title=tape, date="", item_barcode="")
    return {**row, **values}


def item(key="I", tape="HV93 021A", **values):
    row = dict(row_id=key, series="III", tape_id=tape,
               description="Boat launch", date="1993-06-04")
    return {**row, **values}


class MatchTests(unittest.TestCase):
    def test_barcode_absence_allows_description(self):
        source = obj(tape="hv 93   021a")
        row, = tapes.review([source], [item()])
        self.assertEqual(row["selected_row"], "I")
        self.assertEqual(row["proposed_title"], "Boat launch")
        self.assertEqual(row["proposed_date"], "1993-06-04")
        self.assertEqual(row["barcode_status"], "missing")
        for field in tapes.OBJECT:
            self.assertEqual(row[field], source[field])

    def test_existing_description_and_date_preserved(self):
        row, = tapes.review([obj(title="Interview at the launch", date="1993-06-04")], [item()])
        self.assertEqual(row["status"], "supported")
        self.assertEqual((row["proposed_title"], row["proposed_date"]), ("", ""))

    def test_project_year_leading_zeros_and_suffix_matter(self):
        for tape in ("HV94 021A", "HV 021A", "HV 93021A", "HV93 21A", "HV93 021B", "HV93 021"):
            with self.subTest(tape=tape):
                row, = tapes.review([obj()], [item(tape=tape)])
                self.assertEqual((row["status"], row["candidate_rows"]), ("held", ""))

    def test_box_and_label_can_repeat(self):
        objects = [obj("A", date="1993-06-04", item_barcode="0008"),
                   obj("B", date="1993-06-05")]
        inventory = [item("I"), item("J", date="1993-06-05", description="Shipyard tour")]
        a, b = tapes.review(objects, inventory)
        self.assertEqual((a["selected_row"], b["selected_row"]), ("I", "J"))
        self.assertEqual((a["item_barcode"], b["item_barcode"]), ("0008", ""))
        self.assertEqual((a["duplicate_box_tape"], b["duplicate_box_tape"]), ("yes", "yes"))
        self.assertEqual((a["proposed_title"], b["proposed_title"]), ("Boat launch", "Shipyard tour"))

    def test_missing_box_is_not_a_shared_location(self):
        rows = tapes.review([obj("A", box_id=""), obj("B", box_id="")], [])
        self.assertEqual([r["duplicate_box_tape"] for r in rows], ["no", "no"])

    def test_owner_conflict_holds_both_in_either_order(self):
        objects = [obj("A"), obj("B", box_id="Dock")]
        for order in (objects, objects[::-1]):
            rows = tapes.review(order, [item()])
            self.assertEqual([r["ao_id"] for r in rows], [o["ao_id"] for o in order])
            for row in rows:
                self.assertEqual(row["status"], "held")
                self.assertEqual(row["candidate_rows"], "I")
                self.assertFalse(row["selected_row"] or row["proposed_title"] or row["proposed_date"])

    def test_different_dates_override_apparent_one_to_one(self):
        row, = tapes.review([obj(date="1993-06-05", item_barcode="0009")], [item()])
        self.assertEqual(row["reason"], "Conflicting dates")
        self.assertEqual(row["barcode_status"], "recorded")
        self.assertEqual(row["item_barcode"], "0009")
        self.assertEqual(row["selected_row"], "")

    def test_identical_dates_do_not_break_tie(self):
        row, = tapes.review([obj(date="1993-06-04")], [item("I"), item("J")])
        self.assertEqual((row["status"], row["candidate_rows"]), ("held", "I | J"))

    def test_placeholder_descriptions_do_not_become_titles(self):
        for text in ("Missing", " missing ", "I", "i", " HV93 021A "):
            with self.subTest(text=text):
                row, = tapes.review([obj()], [item(description=text)])
                self.assertEqual(row["status"], "supported")
                self.assertEqual(row["proposed_title"], "")
                self.assertEqual(row["proposed_date"], "1993-06-04")

    def test_placeholder_dates_are_neither_proposals_nor_evidence(self):
        for text in (" Undated ", "unknown", "n.d.", "N.D", "missing", "nd"):
            with self.subTest(text=text):
                candidate = item(date=text)
                row, = tapes.review([obj()], [candidate])
                self.assertEqual(row["proposed_date"], "")
                row, = tapes.review([obj(date=text)], [candidate, item("J")])
                self.assertEqual(row["status"], "held")
                self.assertEqual(row["date"], text)

    def test_only_same_series_eligible(self):
        source = item("Other", series="IV")
        row, = tapes.review([obj()], [source])
        self.assertEqual(row["status"], "held")
        row, = tapes.review([obj()], [source, item()])
        self.assertEqual((row["selected_row"], row["candidate_rows"]), ("I", "Other | I"))

    def test_blank_clues_do_not_match_each_other(self):
        for values in (dict(tape=""), dict(series=" ")):
            row, = tapes.review([obj(**values)], [item(**values)])
            self.assertEqual(row["status"], "held")

    def test_blank_or_duplicate_identifiers_rejected(self):
        for key in ("", " ", "01", " 01 "):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    tapes.review([obj("01"), obj(key)], [])
                with self.assertRaises(ValueError):
                    tapes.review([], [item("01"), item(key)])


class FileTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "review.csv"

    def test_short_or_extra_rows_and_invalid_headers(self):
        for data in ("", "a\nx\n", "a,a\nx,y\n", "a,\nx,y\n", "a,b\nx\n",
                     "a,b\nx,y,z\n", 'a,b\nx,"unclosed'):
            with self.subTest(data=data):
                self.file.write_text(data, encoding="utf-8")
                with self.assertRaises((ValueError, csv.Error)):
                    tapes.read_rows(self.file, ("a", "b"))

    def test_text_safe_csv_with_quotes_and_line_breaks(self):
        rows = tapes.review([obj(title="  =1+1", item_barcode="0032")], [item()])
        rows[0]["reason"] = 'Contains a comma, "quotes"\nand a new line'
        tapes.write_review(self.file, rows)
        saved, = tapes.read_rows(self.file, tapes.REVIEW)
        self.assertEqual(saved["item_barcode"], "0032")
        self.assertEqual(saved["title"], "'  =1+1")
        self.assertEqual(saved["reason"], rows[0]["reason"])

    def test_cli_example_and_overwrite_protection(self):
        args = [str(ROOT / "examples" / name) for name in ("objects.csv", "inventory.csv")]
        args.append(str(self.file))
        with redirect_stdout(io.StringIO()):
            tapes.main(args)
        rows = tapes.read_rows(self.file, tapes.REVIEW)
        expected = tapes.read_rows(ROOT / "examples" / "expected_review.csv", tapes.REVIEW)
        self.assertEqual(rows, expected)
        self.assertEqual(len(rows), 11)
        self.assertEqual(sum(r["status"] == "supported" for r in rows), 5)
        self.assertEqual(sum(r["barcode_status"] == "missing" for r in rows), 5)
        previous = self.file.read_bytes()
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            tapes.main(args)
        self.assertEqual(self.file.read_bytes(), previous)
