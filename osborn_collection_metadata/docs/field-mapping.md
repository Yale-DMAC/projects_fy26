# Mapping the request to three exports

[Osborn Collection Metadata](../README.md) · [How to interpret the links](reconciliation.md)

The curator wanted descriptive data suitable for quantitative exploration. Collection-level descriptions were acceptable for archives. The request also invited information on separate accessions where available. The public example uses invented records. The counts below compare the three original exports with their source records.

## Bibliographic descriptions

Each row represents a distinct Voyager bibliographic ID. All 6,088 had a corresponding Alma MMS ID. Keep both identifiers as text.

| Requested information | Field and coverage | Interpretation |
| --- | --- | --- |
| Title, creator and call number | `title` and `call_number` on 6,088, `creators` on 5,010 | The export selected one call number per bibliographic ID. Several holdings can point to that ID. |
| Date created | `dates_008` on 6,081, `dates_transcribed` on 770 in the original export and 3,619 in the corrected copy | Read MARC 008 positions 07–10 with the date type at 06 and second date at 11–14. Keep uncertain digits such as `189u`. The first date need not denote creation. |
| Location published | `publication_place` on 562, `legacy_260_place` on 2,861 more | MARC 264 with second indicator 1 identifies publication. A legacy 260 `$a` can refer to another imprint function. Keep the origin visible when searching both. |
| Language | `languages` on 6,072 | Ignore blank positions and whole-cell MARC fill characters. |
| Subjects | `standard_subjects` on 5,219, `special_collections_subjects` on 691 | The two fields can overlap. The observed special collections coverage corresponds to 690, 691 and 655 with second indicator 7 and `$2 local`. Local practices can differ. |

I recovered 2,849 additional transcriptions from MARC 260 `$c`. All those records already had a coded first date. Four other records had a transcription alone. Three had neither. More transcriptions improved the available evidence without increasing the number of records with any date.

## Archival resources

All 189 descriptions were at collection level. Each supplied a title, call number and extent. Creators appeared on 155 and subjects on 177.

| Information | Source and treatment |
| --- | --- |
| Languages of the material | Read `lang_materials[].language_and_script.language`. Deduplicate codes within each resource. All 189 had codes and 15 had several. The language of the finding aid describes the document itself. |
| Dates | Keep the 137 supplied inclusive creation expressions. Use separate `dates_begin` and `dates_end` columns for structured bounds, available on all 189. Keep bulk dates separate. |
| Extent | Preserve the number, unit, portion and associated container summary together. When a zero quantity points to a container summary, inspect that text before interpreting the value. |
| Finding aid | Use `ead_location` for the recorded location and `ead_id` for a separate identifier check. A shared call number is a clue for review. |

## Accessions

The seven selected records have independent accession numbers, titles and extent statements. Six values under the original `accession_date` heading were creation-date expressions. The seventh cell was blank. All seven records had a dedicated accession date in ArchivesSpace. The correction uses that field and retains dates of the material separately.

Linked agents can have several roles. Only three of the seven records included a creator. Preserve source and creator roles separately. A related resource URI supports a relationship to a collection description without making its title, subjects or extent properties of the accession.

## Input requirements

The [script](../reconcile_metadata.py) accepts three rectangular UTF-8 CSV files with a header and at least one record each. A byte order mark is optional. Each row needs a unique, nonblank value in the first field **listed in the table**. Column order in the files is flexible.

| Input | Required column names |
| --- | --- |
| [Bibliographic](../examples/bibliographic.csv) | `bib_id`, `call_number`, `finding_aid_urls` |
| [Resources](../examples/resources.csv) | `resource_uri`, `call_number`, `ead_location`, `ead_id` |
| [Accessions](../examples/accessions.csv) | `uri`, `related_resource_uris` |

Leave missing values blank. Separate multiple finding-aid URLs or related resource URIs with `|` or `⟐`. Supply bare HTTP or HTTPS URLs on `hdl.handle.net`. Query strings, fragments, trailing slashes and other hosts are excluded from the comparison. For resource locations use one URL per row. The utility treats identifiers as text and compares resource references exactly after trimming surrounding whitespace.

The report shows coverage for recognized columns present in the files. A present column with zero values differs from an omitted column. The combined resource date count includes a row with either an expression or a beginning date. The tool counts filled fields. Only comparison with the source record can tell you whether a populated value answers the intended question.
