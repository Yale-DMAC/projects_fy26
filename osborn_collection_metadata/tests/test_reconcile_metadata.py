"""Offline checks for field coverage, relationship evidence and safe reporting."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reconcile_metadata import analyze, audit, format_report

EXAMPLES = [ROOT / "examples" / f"{name}.csv" for name in ("bibliographic", "resources", "accessions")]
HANDLE = "https://hdl.handle.net/demo/fiction/Papers"


def bib(key="B", call="BOOK 1", urls=HANDLE, **other):
    return dict(bib_id=key, call_number=call, finding_aid_urls=urls, **other)


def resource(key="R", call="BOOK 1", url=HANDLE, ead="Papers", **other):
    return dict(resource_uri=key, call_number=call, ead_location=url, ead_id=ead, **other)


def accession(key="A", links=""):
    return dict(uri=key, related_resource_uris=links)


class LinkTests(unittest.TestCase):
    def test_example_counts(self):
        report = audit(*EXAMPLES)
        self.assertEqual(report["records"], dict(bibliographic=4, resources=3, accessions=4))
        self.assertEqual(report["finding_aids"]["matched_pairs"], 2)
        self.assertEqual(report["finding_aids"]["matching_call_number_pairs"], 1)
        self.assertEqual(report["finding_aids"]["ead_id_candidate_pairs"], 1)
        self.assertEqual(report["call_numbers"], dict(
            shared_keys=2, ambiguous_keys=1, candidate_pairs=3, ambiguous_pairs=2,
        ))

    def test_scheme_and_host_variants_count_once_per_record(self):
        urls = " HTTP://HDL.HANDLE.NET/demo/fiction/Papers | " + HANDLE
        report = analyze([bib(urls=urls)], [resource()], [accession()])
        self.assertEqual(report["finding_aids"]["bib_handle_references"], 1)
        self.assertEqual(report["finding_aids"]["matched_pairs"], 1)

    def test_paths_are_case_sensitive(self):
        result = analyze([bib(urls=HANDLE.lower())], [resource()], [accession()])
        self.assertEqual(result["finding_aids"]["matched_pairs"], 0)
        self.assertEqual(result["finding_aids"]["ead_id_candidate_pairs"], 0)

    def test_ignore_other_hosts_deceptive_hosts_and_nonbare_urls(self):
        for url in ("https://example.org/demo/Papers", "https://hdl.handle.net.fake/demo/Papers",
                    "https://x@hdl.handle.net/demo/Papers", "https://hdl.handle.net/Papers",
                    HANDLE + "?redirect=yes", HANDLE + "#anchor", "ftp://hdl.handle.net/demo/Papers"):
            with self.subTest(url=url):
                result = analyze([bib(urls=url)], [resource(url=url)], [accession()])
                self.assertEqual(result["finding_aids"]["bib_handle_references"], 0)
                self.assertEqual(result["finding_aids"]["matched_pairs"], 0)

    def test_many_to_many_is_visible_without_inflating_agreement(self):
        bibs = [bib("01"), bib("1", call="Box 2"), bib("2", call="BOOK 1")]
        resources = [resource("R1", call="book 1 "), resource("R2")]
        report = analyze(bibs, resources, [accession()])
        self.assertEqual(report["finding_aids"]["matched_pairs"], 6)
        self.assertEqual(report["finding_aids"]["ambiguous_handle_keys"], 1)
        self.assertEqual(report["finding_aids"]["matching_call_number_pairs"], 4)
        self.assertEqual(report["call_numbers"]["ambiguous_pairs"], 4)

    def test_blanks_never_link_or_agree(self):
        report = analyze([bib(call=" ")], [resource(call="")], [accession()])
        self.assertEqual(report["call_numbers"]["candidate_pairs"], 0)
        self.assertEqual(report["finding_aids"]["matching_call_number_pairs"], 0)

    def test_ambiguous_call_numbers_do_not_override_handles(self):
        bibs = [bib("A"), bib("B", urls="")]
        report = analyze(bibs, [resource()], [accession()])
        self.assertEqual(report["finding_aids"]["matched_pairs"], 1)
        self.assertEqual(report["call_numbers"]["candidate_pairs"], 2)

    def test_suffix_candidates_require_missing_location_and_exact_case(self):
        resources = [resource("R1", url="", ead="papers"), resource("R2", url=HANDLE + "2"),
                     resource("R3", url=" ", ead="Papers")]
        urls = HANDLE + " | " + HANDLE.replace("fiction", "draft")
        report = analyze([bib(urls=urls)], resources, [accession()])
        self.assertEqual(report["finding_aids"]["matched_pairs"], 0)
        self.assertEqual(report["finding_aids"]["ead_id_candidate_pairs"], 1)
        self.assertEqual(report["finding_aids"]["ead_id_candidates_agreeing_on_call_number"], 1)

    def test_matched_handles_do_not_also_produce_suffix_candidates(self):
        report = analyze([bib()], [resource(), resource("other", url="")], [accession()])
        self.assertEqual(report["finding_aids"]["ead_id_candidate_pairs"], 0)

    def test_accession_statuses_and_deduplication_within_each_accession(self):
        accessions = [accession("A1", "R ⟐ R | R"), accession("A2", "R | S ⟐ S"),
                      accession("A3", "S"), accession("A4", " | ⟐ ")]
        report = analyze([bib()], [resource()], accessions)
        self.assertEqual(report["accession_links"], dict(
            all_in_extract=1, some_in_extract=1, none_in_extract=1, no_references=1,
            multiple_references=1, references_in_extract=2, references_outside_extract=2,
        ))

    def test_coverage_uses_populated_rows_and_separates_structured_dates(self):
        bibs = [bib(dates_008="\xa0" * 4, languages="|||", legacy_260_place="Place")]
        res = [resource("1", dates_expression="Spring", dates_begin="1910"),
               resource("2", dates_expression=" ", dates_begin="1822")]
        coverage = analyze(bibs, res, [accession()])["coverage"]
        self.assertEqual(coverage["bibliographic"]["dates_008"], 0)
        self.assertEqual(coverage["bibliographic"]["languages"], 0)
        self.assertEqual(coverage["bibliographic"]["legacy_260_place"], 1)
        self.assertNotIn("publication_place", coverage["bibliographic"])
        self.assertEqual(coverage["resources"]["dates_expression"], 1)
        self.assertEqual(coverage["resources"]["expression_or_begin"], 2)


class InputTests(unittest.TestCase):
    def test_no_primary_identifier_collisions(self):
        for i, key in enumerate(("bib_id", "resource_uri", "uri")):
            for bad in (" ", " first "):
                with self.subTest(key=key, bad=bad):
                    inputs = [[bib("first")], [resource("first")], [accession("first")]]
                    inputs[i].append(dict(inputs[i][0], **{key: bad}))
                    with self.assertRaises(ValueError):
                        analyze(*inputs)

    def test_utf8_bom_and_multiline_titles(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "demo.csv"
            path.write_text('bib_id,call_number,finding_aid_urls,title\n1,,,"First\nSecond"\n',
                            encoding="utf-8-sig")
            result = audit(path, *EXAMPLES[1:])
            self.assertEqual(result["coverage"]["bibliographic"]["title"], 1)

    def test_missing_headers_short_extra_or_unreadable_rows(self):
        header = b"bib_id,call_number,finding_aid_urls\n"
        cases = [b"", b"bib_id\n1\n", b"bib_id,call_number,bib_id,finding_aid_urls\n",
                 header, header + b"1,x\n", header + b"1,x,,extra\n", header + b'1,x,"open',
                 header + b"1,\xff,\n"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "demo.csv"
            for data in cases:
                with self.subTest(data=data):
                    path.write_bytes(data)
                    with self.assertRaises(ValueError):
                        audit(path, *EXAMPLES[1:])

    def test_no_identifiers_titles_or_links_in_reports(self):
        result = analyze([bib("PRIVATE", title="Hidden Title")], [resource()], [accession()])
        for content in (format_report(result), json.dumps(result)):
            for value in ("PRIVATE", "Hidden Title", "BOOK 1", "Papers", "hdl.handle.net"):
                self.assertNotIn(value, content)

    def test_json_cli_matches_importable_function(self):
        result = subprocess.run([sys.executable, ROOT / "reconcile_metadata.py", "--json", *EXAMPLES],
                                check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(result.stdout), audit(*EXAMPLES))

    def test_cli_failure_does_not_echo_local_paths(self):
        path = ROOT / "examples" / "private-missing-file.csv"
        result = subprocess.run([sys.executable, ROOT / "reconcile_metadata.py", path, *EXAMPLES[1:]],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn(path.name, result.stderr)
        self.assertNotIn(str(ROOT), result.stderr)


if __name__ == "__main__":
    unittest.main()
