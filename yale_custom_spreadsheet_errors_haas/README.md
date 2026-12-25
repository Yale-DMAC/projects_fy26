# Yale Custom Spreadsheet Errors — Diagnosing an Excel-to-EAD Transformation Failure at Haas

**Will Nyarko · Special Collections Metadata Services · RITM0410969**

Robert B. Haas Family Arts Library · Last updated 12/25/2026

## A year cell that looked empty

Staff at the Arts Library were converting a legacy Yale Custom spreadsheet to EAD for import into ArchivesSpace. The `ContainerList` worksheet spanned 10,936 rows and 56 columns. In oXygen, Saxon-EE 12.5 stopped with a message that gave no cell address.

```text
FORG0001  Cannot convert string " " to double
```

The requester, Adrienne Pruitt, narrowed the failure to around row 185 by transforming progressively smaller portions of the spreadsheet. Retyping that row and changing the date column’s display format did not clear the error.

## Finding the character

I checked which values in column F (`year begin`) Excel stored as text. Excluding the header, ten cells stood out. Nine contained years stored as text. **F184 contained a single nonbreaking space (U+00A0).**

The [year conversion in Excel-to-DSC](https://github.com/fordmadox/Excel-to-DSC/blob/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl#L581-L593) checks for content with `normalize-space()` before formatting a year as a number. An ordinary space disappears in that check. A nonbreaking space survives, so the stylesheet tries to format it as a number and fails.

I cleared F184 and converted the nine year strings to numbers. A controlled test showed that a string of digits such as `1980` could pass the same transformation. Checking the cell type helped locate candidates. Inspecting the character identified the blocker.

## Why the first repair failed

My first corrected workbook lost the template’s defined names. The visible headers still looked familiar, but the transformation now reported missing named cells.

The distinction matters when saving Excel data as XML Spreadsheet 2003. The workbook defines 29 names, including five for controlled vocabularies. The [stylesheet checks the other 24 names](https://github.com/fordmadox/Excel-to-DSC/blob/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl#L244-L265) in the first row of the exported `ContainerList` sheet, in order. A header that reads `year begin` cannot supply the missing `year_begin` marker by itself.

## How staff completed the import

Adrienne compared the XML with a working export and spotted the missing names. She transferred the cleaned data into an intact template and successfully generated EAD. She then resolved separate line-break and closing-tag problems, validated the EAD and imported it into **test ArchivesSpace**. She confirmed that the ticket could close.

In a separate check after the test import, I compared a corrected workbook with the reference template. Both worksheet names and all 29 template names and their references matched. F184 was empty and the other nine cells held numbers.

## Reproduce the two failures

The three XML Spreadsheet 2003 examples use one invented record, *Exhibition sketches*. Its date expression is `undated`, so the beginning year should be empty. The test cell is **F2**. These are inputs for the transformation, with only the names needed by the stylesheet.

| Example | What changes | Expected result |
| --- | --- | --- |
| [Corrected year](examples/corrected-year.xml) | F2 is empty and the `year_begin` name is present. | The component’s EAD date reads `undated`. |
| [Nonbreaking space](examples/nonbreaking-space.xml) | F2 contains `&#xA0;`, the XML character reference for U+00A0. | Saxon stops with `FORG0001`. |
| [Missing named cell](examples/missing-named-cell.xml) | F2 is empty and the visible header remains, but the `year_begin` name is missing. | The stylesheet reports `year_begin` missing before processing the record. |

I tested these examples with Saxon-HE 12.9 and [Excel-to-DSC revision `f505822`](https://github.com/fordmadox/Excel-to-DSC/blob/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl). From this directory, use a shell with `curl` and the `saxon` command available. Keep the stylesheet and generated EAD in a temporary directory.

```bash
work=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/fordmadox/Excel-to-DSC/f5058221efde32175dccc1caffbdbb999e1a0fa9/Excel-to-DSC.xsl -o "$work/Excel-to-DSC.xsl"
saxon -s:examples/corrected-year.xml -xsl:"$work/Excel-to-DSC.xsl" -o:"$work/corrected.ead.xml"
grep 'Exhibition sketches' "$work/corrected.ead.xml"
```

Run each command below separately. Both are expected to stop with the errors in the table.

```bash
saxon -s:examples/nonbreaking-space.xml -xsl:"$work/Excel-to-DSC.xsl"
saxon -s:examples/missing-named-cell.xml -xsl:"$work/Excel-to-DSC.xsl"
```

## Checks to use on another workbook

1. Work on a copy. In spare cells, use `=ISTEXT(F184)` to check the type and `=IF(F184="","",UNICODE(LEFT(F184,1)))` to inspect the first character. Substitute the suspect address. A result of `32` means an ordinary space and `160` means a nonbreaking space.
2. Check the descriptive date before clearing a value. Preserve meaningful years and keep unknown dates out of numeric fields.
3. Compare worksheet names, defined names and their references with the working template. After exporting to XML, check the named cells in the first row and their order.
4. Run the transformation, validate the generated EAD and check the import in a test environment. Each step can reveal a different problem.
