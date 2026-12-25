# Fini Correspondence — Diagnosing Excel-to-EAD Transformation Failures and Missing Components

**Will Nyarko · Special Collections Metadata Services · RITM0425765**

Last updated 12/25/2026

The Fini correspondence spreadsheet raised two questions. Why did Saxon stop while converting a date? Once the transformation ran, did every descriptive row reach the EAD?

A nonbreaking space in a day field was enough to reproduce the numeric conversion error. The corrected XML produced **708 components**, yet eight titles on rows without hierarchy levels were absent from the output. The examples below show how to check both outcomes.

## Tracing the conversion error

I compared the Yale Custom workbook with its XML Spreadsheet 2003 export. The workbook retained all 29 template names and their references. The [Excel-to-DSC stylesheet](https://github.com/fordmadox/Excel-to-DSC/blob/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl#L244-L265) checks 24 named cells in the first row of `ContainerList`, in order.

The workbook scan found 44 cells containing a nonbreaking space (U+00A0). Of these, 43 were on `ContainerList` row 185. One was on another worksheet.

| Location on row 185 | Cells | What the scan found |
| --- | ---: | --- |
| H–K | 4 | Beginning day and ending year, month and day |
| L–Q | 6 | Beginning and ending bulk dates |
| C, R–U, W and the range Y through AY | 33 | Fields outside the date columns |

Each of those 43 cells contained only a nonbreaking space. The [date logic](https://github.com/fordmadox/Excel-to-DSC/blob/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl#L600-L607) checks for text before formatting a day as a number. The character survives `normalize-space()` and reaches numeric conversion, where Saxon raises `FORG0001`.

## Testing the candidate correction

The candidate XML clears the 43 whitespace-only values on row 185. It leaves the other worksheet and the eight blank levels untouched. To isolate the failure, I restored selected values in temporary copies of the candidate using the recorded change list.

| Values restored on row 185 | Saxon-HE 12.9 result |
| --- | --- |
| None | EAD generated |
| All 43 cells | `FORG0001` |
| Only the 33 cells outside H–Q | EAD generated |
| Only the ten date cells H–Q | `FORG0001` |
| Only H185 (`day_begin`) | `FORG0001` |
| Only the six bulk-date cells L–Q | `FORG0001` |

H185 was sufficient to trigger the error. The bulk-date test shows why checking only the first suspect cell could leave the transformation blocked. A nonbreaking space inside descriptive prose may be intentional. Review it in context before changing it.

## Checking what reached the EAD

Eight rows had a title in D and no level number in A. I compared the titles with the retained EAD and a fresh transformation. Both produced one series, two subseries and 705 files. Neither contained any of the eight titles.

The stylesheet uses [level numbers to select rows](https://github.com/fordmadox/Excel-to-DSC/blob/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl#L389-L407). A row can therefore disappear without a transformation error. The intended place of each title in the description still needs review. The scanners flag those rows and leave their levels unchanged.

**Verification scope.** The command-line tests establish the conversion failure and the candidate’s output. The ticket evidence does not establish a completed oXygen scenario run, staff acceptance or an ArchivesSpace import.

## Try the examples

Each [XML example](examples/) describes an invented exhibition series. Row 185 follows row 2 using the XML `ss:Index` attribute. The month is known, but the day is unknown. Compare each variation with the corrected example.

| Example | Scanner result | Transformation result |
| --- | --- | --- |
| [Contaminated](examples/contaminated.xml) | `date_nbsp` at H185 | `FORG0001` |
| [Corrected](examples/corrected.xml) | No findings | Series and file, with the file date normalized to `1987-05` |
| [Missing level](examples/missing-level.xml) | `missing_level` at A185, title in D185 | Series only, despite a successful exit |

Run these commands from this directory with Python 3.12. The [XML scanner](scripts/scan_xml.py) uses the Python standard library. The [workbook scanner](scripts/scan_workbook.py) uses openpyxl.

```bash
work=$(mktemp -d)
python3 -m venv "$work/venv"
source "$work/venv/bin/activate"
export PYTHONDONTWRITEBYTECODE=1
python -m pip install -r requirements.txt
python scripts/scan_xml.py examples/contaminated.xml
python scripts/scan_xml.py examples/corrected.xml
python scripts/scan_xml.py examples/missing-level.xml
```

For an existing Yale Custom workbook, run `python scripts/scan_workbook.py "path/to/workbook.xlsx"`. Use the XML scanner on the Excel XML input before transformation. It expects the Microsoft spreadsheet namespace, not an EAD file.

### Reading the JSON report

Both tools read the input without saving it. A completed scan prints JSON and exits successfully even when it finds issues. Inspect `counts` and `findings`. Counts refer to flagged cells or rows. For cells with nonbreaking spaces, `occurrences` counts the characters.

| Finding | What to check |
| --- | --- |
| `date_nbsp` | Inspect the value in the date columns F–Q. A field containing only U+00A0 can look empty. |
| `numeric_text` or `date_text` | Check text found in a numeric field. Digits stored as text can still convert successfully. |
| `other_nbsp` | Review whitespace outside those date fields. The scan includes other worksheets. |
| `missing_level` | Compare the title in D with the generated EAD and establish the intended hierarchy. |
| `missing_name`, `misplaced_name` or `unexpected_header_sequence` | Check workbook column references or exported first-row markers against the Yale Custom layout. |
| `missing_container_list` | Confirm the worksheet name and input format. |

The [shared rules](scripts/diagnostics.py) target the 24 columns used by this stylesheet. The workbook check inspects workbook-level references. The XML check inspects the header markers, including their order. Neither scanner evaluates formulas, validates calendar dates or assigns hierarchy levels.

By default, reports omit file paths, source values, titles and the names of other sheets. Use `--show-values` only for local review. That option can reveal private descriptions.

### Run the regression tests

`python -m unittest discover -s tests -v` runs the scanner tests. To include all three transformation tests, install Saxon-HE with the `saxon` command on your path and run the following in the same shell. The tests use a pinned stylesheet and check the generated components and date as well as the exit status.

```bash
curl -fsSL https://raw.githubusercontent.com/fordmadox/Excel-to-DSC/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl -o "$work/Excel-to-DSC.xsl"
FINI_XSL="$work/Excel-to-DSC.xsl" python -m unittest discover -s tests -v
```

## Related case

[Haas spreadsheet errors](../yale_custom_spreadsheet_errors_haas/README.md) shows how to identify an invisible character in Excel and why the template’s defined names matter when repairing a workbook.
