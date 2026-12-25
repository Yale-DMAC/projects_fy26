"""Inspect a Yale Custom XLSX file without saving or evaluating formulas."""

from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries

from diagnostics import FIELDS, Report, letters, run


def points_to_column(defined_name, column):
    """Check for a single ContainerList reference starting at the header."""
    try:
        destinations = list(defined_name.destinations)
        if len(destinations) != 1:
            return False
        sheet, reference = destinations[0]
        left, top, right, bottom = range_boundaries(reference)
        return (sheet == "ContainerList" and left == right == column
                and top in (None, 1) and (bottom is None or bottom >= 2))
    except (AttributeError, TypeError, ValueError):
        return False


def scan(path, show_values=False):
    report = Report(show_values)
    book = load_workbook(path, read_only=True, data_only=False, keep_links=False)
    try:
        for column, name in FIELDS.items():
            detail = {"field": name, "cell": letters(column) + "1"}
            definition = book.defined_names.get(name)
            if definition is None:
                report.flag("missing_name", "error", **detail)
            elif not points_to_column(definition, column):
                report.flag("misplaced_name", "error", **detail)
        for worksheet in book.worksheets:
            sheet = report.sheet(worksheet.title)
            for number, row in enumerate(worksheet.iter_rows(values_only=True), 1):
                values = {col: value for col, value in enumerate(row, 1) if value is not None}
                report.row(sheet, number, values)
        return {**report.result(), "workbook_names": len(book.defined_names)}
    finally:
        book.close()


if __name__ == "__main__":
    run(scan, __doc__)
