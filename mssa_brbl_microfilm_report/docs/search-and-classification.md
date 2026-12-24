# Reading the results of a microfilm search

[Project overview](../README.md) · [Utility](../review_microfilm_notes.py) · [Fictional records](../examples/resources.json) · [Tests](../tests/test_review_microfilm_notes.py)

## One resource, three notes

The first example, West Pier weather logs, illustrates why the unit of counting matters.

| Note | Field | Matching words | What the archivist sees |
| --- | --- | --- | --- |
| 1 | Conditions Governing Access | microfilm | A mandatory instruction and the reason given for it |
| 2 | Existence and Location of Copies | microfilm | The availability of a copy of volume 1 |
| 3 | Existence and Location of Copies | microfilmed, microfilm | A statement about filming volumes 2 and 3 |

This is **one resource, two positive fields, three matching notes and four occurrences**. A term belongs to the note in which it appears. Assigning every term to every positive field would place `microfilmed` in the access note even though it occurs only in the copies note.

In the historical data each positive resource and field pair happened to contain one matching note. Both measures therefore came to 372. The example shows why they can diverge.

## Choose a starting point for review

| Field | ArchivesSpace type | Resource matches | Word occurrences | Question to ask |
| --- | --- | ---: | ---: | --- |
| Conditions Governing Access | `accessrestrict` | 114 | 123 | Does the note tell the researcher which copy they must use? |
| Existence and Location of Copies | `altformavail` | 244 | 280 | Does it describe a copy, its location, or a way to obtain one? |
| Conditions Governing Use | `userestrict` | 14 | 16 | Does it describe a reproduction service, a charge or a restriction? |

Start with `must_use` when reviewing instructions. Use `service` for wording about scanning, purchase, sale, cost, ordering or reproduction. Check `availability` and `negation` together. In the Harbor bells example, “Microfilm is no longer available for sale” triggers three cues. Treating each cue as an independent fact would reverse the meaning of the note. The flags can overlap and apply to the entire note.

For each candidate, read the full text and check which material it refers to. Confirm the current policy and the publication status of the description before proposing an edit. The script never edits records.

## Reconstructing the counts

The original expression `micro.*` retained text from a match through the end of its line. One line could include several occurrences. The historical text listing combined 394 such fragments with 419 individual word occurrences from the same notes. Its 813 entries therefore count overlapping evidence. The distinct entries similarly combined 356 fragments and 11 word forms. Another breakdown assigned a resource’s fragments to all its positive fields, yielding 589 assignments.

The revised method preserves two levels of evidence.

1. A case-insensitive substring search for `micro` retains the original broad population. It includes unrelated words and can match inside a word.
2. Within each matching note, `\bmicro\w*` identifies words beginning with `micro`. Count each occurrence, including repeats. Lowercase the spelling and retain the original field. A substring match inside a longer word can yield a candidate with no qualifying token.

Of the 280 historical resources, 272 included `microfilm`, `microfilms`, `microfilmed` or `microfilming`. One had the joined string `microfilmfrom`. One mentioned only microfiche, five only microcassettes and one only microscope slides. All remain in the broad results. The utility groups `microform` with a conventional film term when they co-occur, leaves unfamiliar forms for review and marks multiple families as `mixed`.

## Check for instructions outside the search

New Quay wharf ledgers says “Patrons must use HM DEMO-9001.” A search for `micro` misses it. The separate HM check looks for “Patrons must use HM” in the same three fields, allowing variations in capitalization and whitespace. It returns a note only when the resource has **no** broad match. An HM phrase does not establish the nature of a copy, its availability or whether an instruction is current.

## Input and output

Supply a UTF-8 JSON resource object or an array of resources, each with a unique nonblank `uri`. If present, `jsonmodel_type` must be `resource`. The utility reads direct note content and text subnotes in source order. Content may be a string or an array of strings. Unsupported structured subnotes in the selected fields stop the run for inspection. Notes in other fields, such as the Boat club minutes scope note, are outside this search.

The optional CSVs keep the resource URI, one-based position in the source note array, field, category, terms, four cues and full text. Repeated terms are separated by `|`. Spreadsheet-sensitive text can receive a leading apostrophe. The source JSON stays unchanged. A note’s position can change when someone edits the record, so compare against the same export.

The [tests](../tests/test_review_microfilm_notes.py) include repeated words, multiple notes per field, unrelated formats, HM-only records, malformed inputs and protection against replacing existing files.
