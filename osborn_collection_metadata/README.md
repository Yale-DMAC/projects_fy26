# Osborn Collection Metadata

**Will Nyarko · Special Collections Metadata Services · RITM0408305**

Beinecke Rare Book and Manuscript Library · Last updated 12/23/2026

A curator at the Beinecke Library wanted to explore the James Marshall and Marie-Louise Osborn Collection quantitatively. Which languages appear in the collection? Where were works published? What could the archival descriptions tell us about extent and separate accessions?

When I compared call numbers without regard to capitalization, one archival collection matched **13 bibliographic records**. Only one of the 13 linked to that collection’s finding aid. Joining the files on call number alone would have assigned the same archival description to all 13.

## What a row represents

I worked with Alicia Detelich on the request. The requester confirmed receiving the data. The three retained files support different questions.

| File | Rows | What one row describes |
| --- | ---: | --- |
| Bibliographic records | 6,088 | A Voyager bibliographic record with its corresponding Alma MMS ID and one selected call number |
| Archival resources | 189 | An ArchivesSpace collection-level description with extent statements |
| Accessions | 7 | A selected accession, which can have a relationship to a resource |

The bibliographic work drew on an earlier review of medieval collections. That project asked which Osborn records might date through 1599. Here I used the full Osborn group. Each of the 8,843 starting rows paired a bibliographic record with a holding. I retained 6,285 rows and selected one per bibliographic ID. For 143 IDs, that choice left out at least one other call number.

A finding aid can describe material also represented in the bibliographic file. Adding the row counts could count the same material more than once. The files cannot tell us how many physical items the collection contains.

## What the source records revealed

I compared the exports with the saved MARCXML and ArchivesSpace records. Every archival language cell was blank, yet **all 189 resources had material-language codes**. The original extraction looked for languages at the top of the record. They were nested within the language-of-materials statements. An analysis based on the CSV alone would have hidden 15 multilingual collections.

I also compared finding-aid links recorded in MARC 856 with the locations in ArchivesSpace. I found **57 pairs sharing a persistent link**. Two had different call numbers. The [reconciliation notes](docs/reconciliation.md) explain which relationships the records support. The [field map](docs/field-mapping.md) shows which fields the original exports contained and which values I recovered from the source records.

## Try it with fictional records

Use Python 3.10 or later from this directory. The [utility](reconcile_metadata.py) reads three local CSVs and prints aggregate counts. It uses the standard library and makes no network requests.

```sh
python3 reconcile_metadata.py examples/bibliographic.csv examples/resources.csv examples/accessions.csv
```

Look for `Air 3` and `AIR 3` in the [bibliographic records](examples/bibliographic.csv) and [resources](examples/resources.csv). Two records share that call number. Only the Windmill letters link to the Windmill correspondence. Then look at Tide charts. Its call number differs from the Harbor survey records, yet both point to the same finding aid.

The report should show **two pairs sharing a Handle**, one with a shared call number, and **one additional EAD ID candidate**. The [accessions](examples/accessions.csv) illustrate complete, partial, absent and unrecorded references.

Append `--json` for machine-readable counts. Run the [tests](tests/test_reconcile_metadata.py) with `python3 -m unittest discover -s tests`. For your own files, follow the [input requirements](docs/field-mapping.md#input-requirements) and keep record-level data in an appropriate local workspace.
