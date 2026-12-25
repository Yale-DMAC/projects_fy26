"""Synthetic regression cases. Set FINI_XSL to run the Saxon checks as well."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(SCRIPTS))
from diagnostics import FIELDS, letters
import scan_workbook
import scan_xml

SS = "urn:schemas-microsoft-com:office:spreadsheet"
OOXML = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def fixture(path):
    """Minimal read-only test input with a missing name and a misdirected one."""
    names = []
    for col, name in FIELDS.items():
        if name == "barcode":
            continue
        letter = "V" if name == "component_id" else letters(col)
        names.append(f'<definedName name="{name}">ContainerList!${letter}:${letter}</definedName>')
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    pkg = "http://schemas.openxmlformats.org/package/2006"
    with ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", f"""
          <Types xmlns="{pkg}/content-types">
            <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
            <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
            <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
          </Types>""")
        z.writestr("_rels/.rels", f"""
          <Relationships xmlns="{pkg}/relationships">
            <Relationship Id="r1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/>
          </Relationships>""")
        z.writestr("xl/_rels/workbook.xml.rels", f"""
          <Relationships xmlns="{pkg}/relationships">
            <Relationship Id="r1" Type="{rel}/worksheet" Target="worksheets/sheet1.xml"/>
          </Relationships>""")
        z.writestr("xl/workbook.xml", f"""
          <workbook xmlns="{OOXML}" xmlns:r="{rel}">
            <sheets><sheet name="ContainerList" sheetId="1" r:id="r1"/></sheets>
            <definedNames>{''.join(names)}</definedNames>
          </workbook>""")
        z.writestr("xl/worksheets/sheet1.xml", f"""
          <worksheet xmlns="{OOXML}"><sheetData><row r="185">
            <c r="D185" t="inlineStr"><is><t>Private heading</t></is></c>
            <c r="F185" t="inlineStr"><is><t>1987</t></is></c>
            <c r="G185"><v>5</v></c>
            <c r="H185" t="inlineStr"><is><t>&#160;</t></is></c>
          </row></sheetData></worksheet>""")


class ScannerTests(unittest.TestCase):
    def xml(self, body, show=False):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.xml"
            path.write_text(body, encoding="utf-8")
            return scan_xml.scan(path, show)

    def test_clean_example(self):
        self.assertEqual(scan_xml.scan(EXAMPLES / "corrected.xml")["findings"], [])

    def test_explicit_row_index(self):
        report = scan_xml.scan(EXAMPLES / "contaminated.xml")
        self.assertEqual(report["counts"], {"date_nbsp": 1})
        item = report["findings"][0]
        self.assertEqual((item["cell"], item["field"]), ("H185", "day_begin"))
        self.assertTrue(item["whitespace_only"])

    def test_missing_level_does_not_publish_title_by_default(self):
        path = EXAMPLES / "missing-level.xml"
        report = scan_xml.scan(path)
        item = report["findings"][0]
        self.assertEqual((item["cell"], item["title_cell"]), ("A185", "D185"))
        self.assertNotIn("spring exhibition", json.dumps(report))
        self.assertIn("spring exhibition", scan_xml.scan(path, True)["findings"][0]["title"])

    def test_named_markers_and_order(self):
        xml = (EXAMPLES / "corrected.xml").read_text(encoding="utf-8")
        absent = self.xml(xml.replace('<NamedCell ss:Name="day_begin"/>', "", 1))
        self.assertEqual(absent["counts"], {"missing_name": 1})
        swapped = xml.replace('"day_begin"', '"tmp"').replace('"month_begin"', '"day_begin"')
        report = self.xml(swapped.replace('"tmp"', '"month_begin"'))
        self.assertEqual(report["counts"], {"misplaced_name": 2, "unexpected_header_sequence": 1})

    def test_sparse_cells_rich_text_and_other_sheets(self):
        xml = (EXAMPLES / "corrected.xml").read_text(encoding="utf-8")
        extra = """
        <Worksheet ss:Name="Private sheet"><Table>
          <Row ss:Index="20"><Cell ss:Index="27" ss:MergeAcross="1"/>
            <Cell><Data><B>Private</B>&#160;text&#xA0;</Data></Cell></Row>
          <Row><Cell ss:Index="6"><Data>&#xA0;</Data></Cell></Row>
        </Table></Worksheet>"""
        report = self.xml(xml.replace("</Workbook>", extra + "</Workbook>"))
        self.assertEqual(report["counts"], {"other_nbsp": 2})
        self.assertEqual([(x["cell"], x["occurrences"]) for x in report["findings"]],
                         [("AC20", 2), ("F21", 1)])
        self.assertNotIn("Private", json.dumps(report))

    def test_xml_rejects_ead(self):
        with self.assertRaises(ValueError):
            self.xml("<ead/>")

    def test_template_sheet_required(self):
        report = self.xml(f'<Workbook xmlns="{SS}"/>')
        self.assertEqual(report["counts"], {"missing_container_list": 1})

    def test_workbook_names_types_coordinates_and_privacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private-input.xlsx"
            fixture(path)
            before = path.read_bytes()
            report = scan_workbook.scan(path)
            self.assertEqual(report["workbook_names"], 23)
            self.assertEqual({f["issue"]: f["cell"] for f in report["findings"]},
                             {"missing_name": "U1", "misplaced_name": "BA1",
                              "missing_level": "A185", "numeric_text": "F185",
                              "date_nbsp": "H185"})
            self.assertNotIn("Private heading", json.dumps(report))
            self.assertNotIn(tmp, json.dumps(report))
            self.assertEqual(path.read_bytes(), before)

    def test_cli_handles_paths_with_spaces_without_rewriting_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private input.xml"
            original = (EXAMPLES / "contaminated.xml").read_bytes()
            path.write_bytes(original)
            result = subprocess.run([sys.executable, SCRIPTS / "scan_xml.py", path],
                                    capture_output=True, check=True)
            self.assertEqual(json.loads(result.stdout)["counts"], {"date_nbsp": 1})
            self.assertNotIn(path.name.encode(), result.stdout)
            self.assertEqual(path.read_bytes(), original)


@unittest.skipUnless(os.getenv("FINI_XSL"), "Set FINI_XSL to the pinned Excel-to-DSC.xsl")
class TransformTests(unittest.TestCase):
    def transform(self, name):
        return subprocess.run(["saxon", "-s:" + str(EXAMPLES / (name + ".xml")),
                               "-xsl:" + os.environ["FINI_XSL"]], capture_output=True)

    def test_conversion_error(self):
        result = self.transform("contaminated")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"FORG0001", result.stderr)

    def test_corrected_component_and_date(self):
        result = self.transform("corrected")
        result.check_returncode()
        root = ET.fromstring(result.stdout)
        components = root.findall(".//{*}c")
        self.assertEqual(len(components), 2)
        self.assertEqual(components[1].findtext("{*}did/{*}unittitle"),
                         "Letters about the spring exhibition")
        self.assertEqual(components[1].find("{*}did/{*}unitdate").get("normal"), "1987-05")

    def test_successful_transform_can_omit_an_untagged_row(self):
        result = self.transform("missing-level")
        result.check_returncode()
        root = ET.fromstring(result.stdout)
        self.assertEqual(len(root.findall(".//{*}c")), 1)
        self.assertIn(b"Exhibition correspondence", result.stdout)
        self.assertNotIn(b"Letters about the spring exhibition", result.stdout)


if __name__ == "__main__":
    unittest.main()
