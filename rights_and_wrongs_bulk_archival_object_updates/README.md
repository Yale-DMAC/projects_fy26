# Rights and Wrongs — Bulk Archival Object Updates (MS 1821)

**Will Nyarko · Special Collections Metadata Services · INC3249050**

Last updated 12/23/2026

**In progress.** The comparison of 2,135 archival objects is complete. Field decisions, testing the update method and verifying changes in production remain open.

## What can we describe before we have a barcode?

Two tapes in the same box carried the same identifier. The descriptions in the tape inventory helped distinguish them. Only one had an individual barcode recorded in ArchivesSpace.

That small example captures two questions I had to answer for the *Rights and Wrongs* records. Which inventory description belongs with this archival object? What evidence identifies the physical tape?

An archivist supplied a legacy tape inventory with descriptions, footage dates and formats. Many ArchivesSpace titles consisted largely of tape numbers. The goal was to make each tape easier to identify while keeping its existing record, its place in the collection and the identifier someone would need to locate it.

## What I compared

The request covered **Series III, Camera Originals** (1,106 records) and **Series IV, Stock Footage** (1,029 records). The spreadsheet import workflows I evaluated were designed to add records. This work required editing existing archival objects.

I used each archival object’s URI to connect successive views of the same record. I then compared project and tape identifiers, series, dates and descriptive wording with the inventory. For physical identification, I checked the barcode recorded on the child item in ArchivesSpace separately from the barcode on the box.

| Result of the inventory comparison | Item barcode recorded | No item barcode recorded | Total |
| --- | ---: | ---: | ---: |
| One inventory row supported | 675 | 1,193 | 1,868 |
| No single row selected | 21 | 246 | 267 |
| **Total** | **696** | **1,439** | **2,135** |

The comparison yielded **1,840 proposed title changes** and **35 proposed date additions or corrections**. Of those title proposals, **1,191 concerned records without an individual barcode**. A missing barcode could leave the question of physical identification open while the evidence supported a better description. Conversely, 21 records had individual barcodes but lacked a conclusive match to an inventory row.

These figures describe the review. They do not count changes applied in ArchivesSpace. The [matching methodology](docs/matching-methodology.md) explains how I handled conflicting evidence. The [field crosswalk](docs/field-crosswalk.md) shows what an archivist can evaluate separately on each record.

## Try the comparison

The [offline Python tool](review_tape_matches.py) demonstrates a subset of the matching rules using fictional harbor footage. It reads two CSV files and writes a new review file. It uses the standard library and makes no connection to ArchivesSpace.

From this directory, use Python 3.10 or later and choose an unused output filename.

```sh
python3 review_tape_matches.py examples/objects.csv examples/inventory.csv review.csv
python3 -m unittest discover -s tests
```

Compare the output with the [expected review](examples/expected_review.csv). Of eleven archival objects, five have supported matches and six are held for review. Five have no item barcode.

Start with `AO-03` and `AO-04` in the [archival objects](examples/objects.csv). They share a box and tape identifier. Their dates point to different rows in the [inventory](examples/inventory.csv).

| Object | Tape | Date | Proposed title | Item barcode |
| --- | --- | --- | --- | --- |
| AO-03 | HV 054 | 1994-06-01 | Rigging the east pier ferry | ITEM-C |
| AO-04 | HV 054 | 1994-06-02 | Sea trials of the east pier ferry | Missing |

Both objects keep the duplicate flag. The second barcode stays blank. Now compare `AO-06` and `AO-07`. They have distinct barcodes, but both claim the same inventory row. The tool holds both for review.

The [tests](tests/test_review_tape_matches.py) exercise these decisions independently of the collection data. The output is a comparison for human review. It has no import or update step.
