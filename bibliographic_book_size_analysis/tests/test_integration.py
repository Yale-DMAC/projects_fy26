import csv
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET

import pytest

from analyze_books import analyze, settings

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples" / "sample_records.xml"


def test_shipped_example(tmp_path):
    out = tmp_path / "screen.csv"
    result = subprocess.run(
        [sys.executable, str(ROOT / "analyze_books.py"), str(SAMPLE), str(out)],
        check=True, capture_output=True, text=True,
    )
    assert "8 records" in result.stdout
    assert out.read_text(encoding="utf-8") == (ROOT / "examples" / "expected_results.csv").read_text(
        encoding="utf-8"
    )


def test_rows_and_conflicts(tmp_path):
    source, dest = tmp_path / "source.xml", tmp_path / "result.csv"
    source.write_text("""<collection>
      <record><controlfield tag="001">00001234567890123456</controlfield>
        <datafield tag="300"><subfield code="c">65 mm</subfield>
        <subfield code="c">65 mm</subfield></datafield></record>
      <record><controlfield tag="001">00001234567890123456</controlfield>
        <datafield tag="300"><subfield code="c">3 cm</subfield></datafield>
        <datafield tag="300"><subfield code="c">24 cm</subfield></datafield></record>
      <record><datafield tag="300"><subfield code="c">61 cm</subfield></datafield></record>
      <record><controlfield tag="001">01</controlfield><controlfield tag="001">02</controlfield></record>
    </collection>""", encoding="utf-8")
    assert analyze(source, dest, settings()) == {"very_small": 1, "unparseable": 3}
    with dest.open(encoding="utf-8", newline="") as stream:
        a, b, c, d = csv.DictReader(stream)
    assert a["mms_id"] == b["mms_id"] == "00001234567890123456"
    assert b["raw_value"] == "3 cm | 24 cm"
    assert b["parsing_notes"] == "multiple_300_c"
    assert c["record_number"] == "3" and c["parsing_notes"] == "missing_001"
    assert d["parsing_notes"] == "multiple_001, missing_300_c"


@pytest.mark.parametrize("xml", ["<collection/>", "<collection><record/></wrong>"])
def test_invalid_inputs_leave_no_csv(tmp_path, xml):
    source, dest = tmp_path / "bad.xml", tmp_path / "new.csv"
    source.write_text(xml, encoding="utf-8")
    with pytest.raises((ET.ParseError, ValueError)):
        analyze(source, dest, settings())
    assert not dest.exists()


def test_refuse_overwrite(tmp_path):
    path = tmp_path / "input.xml"
    path.write_bytes(SAMPLE.read_bytes())
    with pytest.raises(FileExistsError):
        analyze(path, path, settings())
    assert path.read_bytes() == SAMPLE.read_bytes()


def test_custom_limits_and_precision(tmp_path):
    source, dest = tmp_path / "data.xml", tmp_path / "screen.csv"
    source.write_text("""<record><controlfield tag="001">A</controlfield>
      <datafield tag="300"><subfield code="c">50.801 cm</subfield></datafield>
    </record>""", encoding="utf-8")
    assert analyze(source, dest, settings(2, 20)) == {"very_large": 1}
    with dest.open(encoding="utf-8", newline="") as stream:
        assert next(csv.DictReader(stream))["height_inches"] == "20.00"
