# Identifying Very Small and Very Large Books Using MARC Bibliographic Dimensions

**Will Nyarko · Special Collections Metadata Services · RITM0417097**

Exhibition research · Last updated 12/23/2026

An exhibition team wanted to see the books at both ends of the size range. Which books at the Beinecke were **under 3 inches tall**? Which stood **over 2 feet**? The team later asked me to extend the search to the Haas Arts Library.

I used the dimensions already recorded in the library catalog to assemble candidate lists. Two manuscripts the team expected to find made me check the search and the measurements separately.

## Where did the two books go?

Both records were in the expanded Beinecke results. Only one belonged on the large list.

| Recorded dimensions | Height in centimeters | Height in inches | Decision |
| --- | ---: | ---: | --- |
| `950 × 520 mm.` | 95 | 37.40 | Include on the large list |
| `595 × 435 mm.` | 59.5 | 23.43 | Keep in the full results |

The second book fell just over half an inch short. If I had kept only the two shortlists, I could have searched them again and still had no way to distinguish a missing record from a book that fell inside the limits.

## How I built the lists

1. **Define the population in Alma.** I started in Physical titles and limited the search by holding library. A bound manuscript can have a Resource Type of *Manuscripts – Physical* and a Material Type of *Book*. I expanded the search at both libraries to include physical books and manuscripts by Resource Type, or books and mixed material by Material Type. A broader set also brings in objects that need a closer look.
2. **Check the export.** I used the resulting MMS IDs to retrieve full records in All titles and export MARCXML. In a first sample of 10,000 records, 8,447 had a physical description. Of those, 136 lacked dimensions. That left 8,311 records with something to interpret. A page count alone tells us little about height.
3. **Read the dimension in context.** In [MARC 21 field 300](https://www.loc.gov/marc/bibliographic/bd300.html), `$a` describes extent and `$c` supplies dimensions. I kept the original text alongside the numeric height. For example, `19-1/2 cm.` means 19.5 cm. Taking the last digit before the unit would put an ordinary book on the miniature list.
4. **Return candidates and keep the exceptions.** I produced lists for each library and retained the other results for follow-up. A record can describe a case, a folded sheet or several volumes. The exhibition team still needs to check the object before selecting it.

## Try the analysis

[analyze_books.py](analyze_books.py) is a standalone adaptation of the method. It works offline with Python 3.12 and the standard library. The [eight example records](examples/sample_records.xml) have fictional identifiers. They illustrate measurement patterns from the project.

From this directory, run

```sh
python3 analyze_books.py examples/sample_records.xml results.csv
```

Compare your file with [expected_results.csv](examples/expected_results.csv). You should find one very small book, one very large book, four within the limits and two records for review. The program requires a new output filename each time.

| Open the CSV and filter `category` | What to inspect |
| --- | --- |
| `very_small` | Heights below 7.62 cm. Sort smallest first. |
| `very_large` | Heights above 60.96 cm. Sort largest first. |
| `normal` | Heights between the limits, including the endpoints. Look here for familiar books missing from the shortlists. |
| `unparseable` | Check `parsing_notes` and `raw_value` against the source record. A missing identifier, conflicting values or an ambiguous measurement can all require review. |

For different exhibition criteria, supply both cutoffs in inches. For example, to find books below 4 inches or above 30 inches, run

```sh
python3 analyze_books.py examples/sample_records.xml other_limits.csv --small-inches 4 --large-inches 30
```

## What the example assumes

- The input contains MARCXML records with or without the MARC21 slim namespace. In an Alma export, control field `001` holds the MMS ID. The CSV preserves one row per record in source order, even for repeated IDs. Import identifiers and raw text as **text** in a spreadsheet to preserve leading zeros, long numbers and literal strings.
- The [parser](book_analyzer/parser.py) uses the first dimension of a pair or triple as height. For `9 × 7 × 3 cm` it uses 9 cm. For a range it uses the upper end. For a folded item it uses the primary size before the fold. These are screening choices for this project. A search for the widest object or the smallest volume in a set needs a different rule.
- Identical repeated values count once within a record. Distinct values are shown together for review. The parser also flags missing units, malformed measurements and primary dimensions over 1,000 cm. This last safeguard catches values that can resemble dates.
- The [conversion](book_analyzer/normalizer.py) handles millimeters, centimeters, inches and feet. The [classification](book_analyzer/categorizer.py) uses exact inch cutoffs before rounding for display. The earlier reports used rounded metric limits and manual review, so rerunning this version can change the shortlist near either boundary.

## Run the tests

The [tests](tests/) cover measurement variants, strict boundaries, missing or conflicting fields, output protection and the complete example. Only the tests require an extra package.

```sh
python3 -m pip install -r requirements.txt
python3 -m pytest -q
```
