# Reporting Born-Digital Extents from ArchivesSpace Collection Records

**Will Nyarko · Special Collections Metadata Services · RITM0389013**

Yale Center for British Art, Institutional Archives · Last updated 12/23/2026

An archivist asked how much born-digital material each collection held. I started with the extent statements in ArchivesSpace. The first question I could answer was **which collections had a recorded digital size?** To understand how those files originated, I had to read the descriptions as well.

## Two collections that make the distinction clear

These examples are fictional. They illustrate two patterns I found when I reviewed the report against the source descriptions.

| Collection | Extents | What the description adds |
| --- | --- | --- |
| Harbour Sound Project | 3.5 linear feet and 18 GB | The 18 GB includes 12 GB of born-digital sessions and 6 GB of digitized tapes. |
| Lantern Society | 2 linear feet | A scope note mentions born-digital minutes on a USB drive. It gives no size for the files. |

For Harbour Sound, I would report **18 GB of digital material** and cite the description for the **12 GB born-digital portion**. Adding the two components to the recorded total would count the same files twice. For Lantern Society, I would record the presence of born-digital minutes and leave their size unknown. A blank GB column cannot tell us that the collection has no digital files.

## How I built the report

I retrieved the Institutional Archives resource records through the ArchivesSpace API and kept the production and test snapshots separate. I worked at the collection level. I did not measure files on disk or add component-level quantities to collection totals.

Each resource can have several extent statements. I kept the original quantity, unit, portion and descriptive context together in a detail sheet. A second sheet brought those statements together in one row per resource, with separate columns for gigabytes, megabytes, linear feet, photographs and collections. Two filtered sheets helped the archivist find resources by their recorded measurements.

The production report contained **161 extent statements across 146 resource records**. Seventeen records had a positive GB or MB quantity. Fourteen of those also recorded linear feet. Three had only a digital measurement.

When I compared the filtered sheets with the full report, the counts came up one short. A recorded zero had become a blank and the resource had dropped out of both lists. I also found a repeated whole extent that the original summary had added twice. The example below keeps zero visible and sends possible duplicates to review.

## Try the offline example

From this directory, run the following command with Python 3.10 or later. The script uses the standard library and requires no ArchivesSpace connection.

```sh
python3 summarize_extents.py examples/sample_resources.json summary.csv
```

The [sample](examples/sample_resources.json) contains seven fictional resources. Compare your file with [expected_summary.csv](examples/expected_summary.csv). Six rows carry review flags. The third row demonstrates exact decimal addition of two GB parts while keeping 75 MB in its own column.

For your own export, pass one ArchivesSpace resource object or a JSON array of resources and choose a new CSV filename. [The script](summarize_extents.py) leaves the input untouched and refuses to replace existing output. The CSV retains resource identifiers, titles and descriptive extent text. Keep real exports and reports in an appropriate local workspace. Import identifiers as text.

### Reading the results

- **Measurements.** Each unit has its own column. One numeric statement supplies its value. Multiple statements for a unit are added only when they are distinct and all are marked `part`. A repeated statement or a possible overlap between whole and part leaves that unit’s total blank for review. Check that the parts really are additive.
- **Status.** `digital_only`, `physical_only` and `digital_and_physical` describe the positive measurements found in the structured fields. A resource with only physical measurements can still contain digital files. `review` identifies a missing identifier, missing or ambiguous extent information, or a record with no positive quantity.
- **Flags.** Filter this column even when a status has been assigned. The script distinguishes a recorded zero from a missing or invalid number. It also looks for selected terms about digitization, born-digital files and storage media. These clues prompt a reading of the description. They never supply a file size or certify origin.
- **Statements.** This column preserves the recorded measurement fields as JSON so that a reviewer can trace the summary back to the statements. Unsupported units remain visible here. The script does not extract quantities from prose.

### Run the tests

```sh
python3 -m unittest discover -s tests
```

The [tests](tests/test_summarize_extents.py) check the worked examples, missing and invalid values, duplicate and overlapping statements, multipart identifiers, unit handling and output protection.
