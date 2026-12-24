"""Exercise the catalog comparison without any external service."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import unittest

from reconcile_records import main, reconcile
from verify_references import load


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.plan = load(EXAMPLES / "review-plan.json")
        self.observed = load(EXAMPLES / "rechecked.json")

    def check(self):
        return reconcile(self.plan, self.observed)

    def test_sequence(self):
        for filename, expected in [
            ("observations.json", ["REVIEW", "REVIEW", "PENDING", "HOLD"]),
            ("after-save.json", ["REVIEW", "PASS", "HOLD"]),
            ("rechecked.json", ["PASS", "PASS", "HOLD"]),
        ]:
            with self.subTest(filename=filename), redirect_stdout(StringIO()) as out:
                self.assertEqual(main(list(map(str, [EXAMPLES / "review-plan.json", EXAMPLES / filename]))), 1)
                self.assertEqual([line.split()[0] for line in out.getvalue().splitlines()], expected)
                self.assertNotIn("Mina", out.getvalue())

    def test_identity_hold_survives_a_match(self):
        self.plan["OH-A"]["identity_confirmed"] = False
        self.assertTrue(self.check()[0].startswith("HOLD OH-A"))

    def test_hold_does_not_hide_unapproved_changes(self):
        self.observed["OH-C"]["saved"]["alma_100"] = "Another name"
        self.assertIn("REVIEW OH-C alma_100 differs from plan", self.check())

    def test_changed_protected_reference(self):
        self.observed["OH-B"]["saved"]["alma_544"][0] = "Globally replaced"
        self.assertIn("REVIEW OH-B alma_544 differs from plan", self.check())

    def test_missing_repeated_reference(self):
        self.plan["OH-B"]["expected"]["alma_544"].append("See also the garden club minutes.")
        self.assertIn("REVIEW OH-B alma_544 differs from plan", self.check())

    def test_independent_title_forms(self):
        self.plan["OH-A"]["expected"]["archival_title"] = "Archival form"
        self.observed["OH-A"]["saved"]["archival_title"] = "Archival form"
        self.observed["OH-A"]["search_title"] = " Mina  Valewood oral history "
        self.assertTrue(self.check()[0].startswith("PASS OH-A"))

    def test_only_cleared_matches_pass(self):
        self.plan["OH-C"]["use_approved"] = True
        self.assertTrue(all(line.startswith("PASS ") for line in self.check()))

    def test_missing_and_unexpected_keys(self):
        self.observed["OH-X"] = self.observed.pop("OH-A")
        self.assertIn("REVIEW OH-A missing record", self.check())
        self.assertIn("REVIEW OH-X unexpected record", self.check())

    def test_invalid_decision(self):
        self.plan["OH-C"]["use_approved"] = "false"
        with self.assertRaises(ValueError):
            self.check()

    def test_invalid_evidence(self):
        del self.observed["OH-A"]["saved"]["alma_245"]
        with self.assertRaises(ValueError):
            self.check()

    def test_reject_empty_plan(self):
        with self.assertRaises(ValueError):
            reconcile({}, {})

    def test_cli_rejects_wrong_format(self):
        with redirect_stderr(StringIO()):
            self.assertEqual(main(list(map(str, [EXAMPLES / "plan.json", EXAMPLES / "observations.json"]))), 2)
