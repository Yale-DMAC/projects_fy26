"""Run from the entry directory with python3 -m unittest discover -s tests."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from verify_references import compare, load, main


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ReferenceChecks(unittest.TestCase):
    def setUp(self):
        self.before = load(EXAMPLES / "before.json")
        self.after = load(EXAMPLES / "after.json")
        self.plan = load(EXAMPLES / "plan.json")
        self.a = self.after["resources"]["A"]
        self.b = self.after["resources"]["B"]

    def check(self):
        return compare(self.before, self.after, self.plan)

    def test_planned_changes_only(self):
        original = deepcopy(self.before)
        self.assertEqual(self.check(), [])
        self.assertEqual(self.before, original)

    def test_citation_only(self):
        self.before = load(EXAMPLES / "missed.json")
        self.plan = {"merge": None, "edits": self.plan["edits"][-1:]}
        self.assertEqual(self.check(), [])
        self.b["links"].clear()
        self.assertIn("B.links differ from expected relationships", self.check())

    def test_match_must_identify_one_citation(self):
        self.plan["edits"][-1]["old"] = "Mina V."
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.check()

    def test_stale_plan(self):
        self.plan["edits"][0]["old"] = "Unexpected wording"
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.check()

    def test_repeated_instruction(self):
        self.plan["edits"].append(self.plan["edits"][0])
        with self.assertRaisesRegex(ValueError, "repeated edit"):
            self.check()

    def test_invalid_agent_pair(self):
        for target in ("short", "unknown"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.plan["merge"]["keep"] = target
                self.check()

    def test_global_replacement_changes_other_person(self):
        note = self.b["text"]["related_1"]
        self.b["text"]["related_1"] = note.replace("Mina V.", "Mina Valewood")
        self.assertEqual(self.check(), ["B.related_1 unexpected text change"])

    def test_unrelated_note(self):
        self.b["text"]["related_2"] += " Extra words."
        self.assertEqual(self.check(), ["B.related_2 unexpected text change"])

    def test_link_order_does_not_matter(self):
        self.a["links"].reverse()
        self.assertEqual(self.check(), [])

    def test_preserve_both_roles(self):
        self.a["links"].pop()
        self.assertEqual(self.check(), ["A.links differ from expected relationships"])

    def test_duplicate_link(self):
        self.a["links"].append(self.a["links"][0])
        self.assertEqual(self.check(), ["A.links differ from expected relationships"])

    def test_changed_relator(self):
        self.a["links"][0]["relator"] = "ivr"
        self.assertEqual(self.check(), ["A.links differ from expected relationships"])

    def test_dangling_reference(self):
        self.a["links"][0]["agent"] = "short"
        self.assertIn("A.links reference a missing agent", self.check())

    def test_unresolved_before_link(self):
        del self.before["agents"]["other"]
        with self.assertRaisesRegex(ValueError, "unresolved link"):
            self.check()

    def test_retired_agent_still_present(self):
        self.after["agents"]["short"] = "Mina V."
        self.assertEqual(self.check(), ["agents.short unexpected"])

    def test_altered_heading(self):
        self.after["agents"]["full"] = "Different heading"
        self.assertEqual(self.check(), ["agents.full heading changed"])

    def test_missing_resource_and_field(self):
        del self.after["resources"]["C"]
        del self.a["text"]["abstract"]
        self.assertEqual(self.check(), ["resources.C missing", "A.abstract missing field"])

    def test_unplanned_additions(self):
        self.after["resources"]["D"] = self.b
        self.a["text"]["related_3"] = "Another note"
        self.assertEqual(self.check(), ["resources.D unexpected", "A.related_3 unexpected field"])

    def test_unrecognized_record_structure(self):
        self.b["extra"] = "unmodeled"
        with self.assertRaisesRegex(ValueError, "must contain exactly"):
            self.check()

    def run_example(self, path):
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = main([str(EXAMPLES / "before.json"), str(path), str(EXAMPLES / "plan.json")])
        return code, output.getvalue()

    def test_example_results(self):
        for name, code, message in [
            ("after", 0, "PASS 3 resources checked, 4 text edits verified"),
            ("missed", 1, "REVIEW B.related_1 planned change missing"),
            ("relinked", 1, "REVIEW B.links differ from expected relationships"),
        ]:
            with self.subTest(name=name):
                result, output = self.run_example(EXAMPLES / f"{name}.json")
                self.assertEqual(result, code)
                self.assertIn(message, output)
                self.assertNotIn("Mina", output)
                self.assertNotIn("Theo", output)

    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            path.write_text('{"A": 1, "A": 2}', encoding="utf-8")
            code, message = self.run_example(path)
            self.assertEqual(code, 2)
            self.assertIn("duplicate JSON key", message)


if __name__ == "__main__":
    unittest.main()
