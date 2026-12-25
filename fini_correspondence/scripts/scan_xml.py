"""Inspect Excel XML Spreadsheet 2003 input before running Excel-to-DSC."""

from xml.etree import ElementTree as ET

from diagnostics import FIELDS, Report, letters, run

SS = "{urn:schemas-microsoft-com:office:spreadsheet}"


def indexed(parent, tag, start=1):
    """An omitted Index advances from the last explicit position."""
    position = 1
    for element in parent.findall(SS + tag):
        index = int(element.get(SS + "Index", position))
        if index < position:
            raise ValueError(f"Overlapping or invalid {tag} index: {index}")
        yield start + index - 1, element
        position = index + 1
        if tag == "Cell":
            position += int(element.get(SS + "MergeAcross", 0))


def check_header(report, markers):
    actual = [name for _, name in markers]
    for column, name in FIELDS.items():
        detail = {"field": name, "cell": letters(column) + "1"}
        if name not in actual:
            report.flag("missing_name", "error", **detail)
        elif (column, name) not in markers:
            report.flag("misplaced_name", "error", **detail)
    if actual != list(FIELDS.values()) and set(FIELDS.values()) <= set(actual):
        report.flag("unexpected_header_sequence", "error")


def scan(path, show_values=False):
    report = Report(show_values)
    root = ET.parse(path).getroot()
    if root.tag != SS + "Workbook":
        raise ValueError("Expected Excel XML Spreadsheet 2003 input, not EAD or XLSX.")
    for worksheet in root.findall(SS + "Worksheet"):
        sheet = report.sheet(worksheet.get(SS + "Name", ""))
        markers = []
        for table in worksheet.findall(SS + "Table"):
            top = int(table.get(SS + "TopCell", 1))
            left = int(table.get(SS + "LeftCell", 1))
            for number, row in indexed(table, "Row", top):
                values = {}
                for column, cell in indexed(row, "Cell", left):
                    if number == 1 and sheet == "ContainerList":
                        for marker in cell.findall(SS + "NamedCell"):
                            name = marker.get(SS + "Name", "")
                            if not name.startswith("_"):
                                markers.append((column, name))
                    data = cell.find(SS + "Data")
                    if data is None:
                        continue
                    kind = data.get(SS + "Type", "String")
                    text = "".join(data.itertext())
                    if kind == "Number" and "\u00a0" not in text:
                        try:
                            values[column] = float(text)
                            continue
                        except ValueError:
                            pass
                    # The stylesheet explicitly handles DateTime values for years.
                    if kind == "DateTime" and column in (6, 9, 12, 15) and "\u00a0" not in text:
                        continue
                    values[column] = text
                report.row(sheet, number, values)
        if sheet == "ContainerList":
            check_header(report, markers)
    return report.result()


if __name__ == "__main__":
    run(scan, __doc__)
