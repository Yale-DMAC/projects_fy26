# Finding microfilm access instructions in ArchivesSpace

**Will Nyarko · Special Collections Metadata Services · RITM0415051**

Manuscripts and Archives (MSSA) and Beinecke Rare Book and Manuscript Library (BRBL)

Last updated 12/23/2026

Beinecke Public Services and Operations reported that some finding aids still offered a scanning service that had been paused. Others told researchers they had to use microfilm even when staff no longer enforced that requirement. Which collection descriptions should archivists read first?

Consider two notes from the [fictional examples](examples/resources.json).

> Patrons must use the microfilm.

> A microfilm copy of volume 1 is available in the reading room.

Both contain the same search term. The first directs a researcher to use a particular copy. The second describes a choice. Keeping the full note and its field makes that difference visible.

## Which collection descriptions matched?

I searched collection-level resource records for `micro`, ignoring case, in **Conditions Governing Access**, **Existence and Location of Copies** and **Conditions Governing Use**. The requested search was deliberately broad. I prepared a workbook with one row per matching resource, flags for the three fields and the matching note text.

| Repository | Resources searched | Resources with a match | Matching notes | Word occurrences |
| --- | ---: | ---: | ---: | ---: |
| BRBL | 2,034 | 83 | 88 | 89 |
| MSSA | 3,557 | 197 | 284 | 330 |
| **Total** | **5,591** | **280** | **372** | **419** |

The resource counts come from the original search. I counted matching notes and word occurrences separately in the same records. Ninety-one resources matched in more than one field. The 280 records give archivists a starting point for review. The search alone cannot establish which descriptions were visible to researchers or required a change.

## What I learned by checking the results

The original frequency summary combined individual words with longer fragments beginning at the same words. I could reproduce all 280 resources, but the fragments sometimes lost the instruction preceding the word `microfilm`.

Searching **complete matching notes** found “must use” in 104 MSSA resources. Searching the shortened fragments found 99. The extra five show why a report intended for editorial review needs the sentence around the match. A phrase can refer to another part of the collection, so a person still needs to read the note.

The [search and classification guide](docs/search-and-classification.md) explains the corrected counts, how to handle unrelated matches like microscope slides and how to keep a separate check for instructions that mention only a film call number.

## Try the report

The [Python utility](review_microfilm_notes.py) uses the standard library and runs offline with Python 3.10 or later. Run these commands from this directory.

```sh
python3 review_microfilm_notes.py examples/resources.json
python3 -m unittest discover -s tests
```

The ten fictional resources yield **eight candidates, ten matching notes and twelve word occurrences**. One additional resource has a “Patrons must use HM” instruction outside the broad search. For a worked example, trace the West Pier weather logs through the [guide](docs/search-and-classification.md#one-resource-three-notes).

To make a private review list, supply unused paths for the two CSVs.

```sh
python3 review_microfilm_notes.py examples/resources.json --notes matches.csv --hm-only hm-review.csv
```

The default report and `--json` output contain aggregate counts. The optional CSVs contain identifiers and full note text. Keep real exports and review files outside this repository.

## Related SCMS work

Kylene Hutchinson’s [FY27 Microfilm Notes Report](https://github.com/Yale-DMAC/projects_fy27/tree/10e5eaeda4e78e219fef11161d2adf2f8a07ad0f/microfilm_notes) searches archival objects for specific “Patrons must use” phrases and provides columns for editorial decisions. The FY26 search described here covers resource records. The two reports answer related questions at different levels of description.
