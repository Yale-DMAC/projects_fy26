# Matching tapes to archival objects

[Rights and Wrongs (MS 1821)](../README.md) · [Field crosswalk](field-crosswalk.md)

The December comparison started with 2,135 existing archival objects and 3,219 rows from the primary tape inventory. I kept the original labels alongside the comparison keys. That made it possible to explain why two similar identifiers led to different decisions.

## How I selected inventory rows

1. **Follow the existing record.** I used the archival object URI to connect the May and December records. Of the 2,132 objects linked to boxes, 1,914 had a different displayed box number by December. The box barcodes still agreed across the two captures. Three objects lacked a box link.
2. **Compare the full identifier.** I kept the project, project year, tape number and letter suffix together. A tape number alone could recur across projects. I accepted a category suffix as a variant only when an older export corroborated the printed identifier, project, tape, category and description. A and B tapes stayed separate.
3. **Check the description against the record.** I compared the series, creation date and distinctive words in the title. When a project year was absent, a date or subject could support one of several possibilities. A conflicting known year ruled out matching on the number alone.
4. **Check the match in both directions.** I looked for other objects with a claim on the same source row. An unnumbered tape with similar wording could be a lead, but an existing stronger claim prevented reassignment. Each of the 1,868 selected inventory rows belongs to just one object.

Of the **267 objects without a single supported match**, 13 had no candidate, 137 had one and 117 had several. A lone candidate could still conflict with the series or belong to another object. The December review found support for 78 objects left unmatched in May and set aside 24 earlier one-to-one assignments.

## When the description is clearer than the identity

For 16 unresolved objects, several unclaimed candidates in the right series had enough supporting evidence to compare individual fields. I considered a value only when every eligible candidate supplied it, all agreed and the existing description raised no contradiction.

One Stock Footage record illustrates the difference. Two inventory rows agreed on the description. I proposed that title and left the exact source row and format open. That accounts for one of the 1,191 title proposals on objects without an item barcode. The other 1,190 each had a single supported source row.

## Why repeated labels matter

I grouped the 697 recorded child indicators by linked box and exact indicator text. Six combinations appeared twice. In five pairs, the two records carried distinct item barcodes. In the sixth, the descriptions supported different inventory rows and only one record carried a barcode. I kept all twelve records separate.

## Reading the fictional example

The [offline tool](../review_tape_matches.py) illustrates a smaller set of rules. It uses UTF-8 CSV files with the headers in [objects.csv](../examples/objects.csv) and [inventory.csv](../examples/inventory.csv). Supply unique `ao_id` and `row_id` values. Keep identifiers as text so leading zeros survive.

The tool ignores case, repeated whitespace and spacing between an alphabetic prefix and digits. It keeps the project year and suffix. The `candidate_rows` column lists all rows with the same comparison key, including candidates from another series. The tool then checks the series and compares supplied dates as text. Use a consistent date format.

| Objects | What to look for in the [expected review](../examples/expected_review.csv) |
| --- | --- |
| AO-01 and AO-02 | The A and B suffixes identify separate tapes. The existing descriptive title on AO-02 survives. |
| AO-03 and AO-04 | Exact dates distinguish two inventory rows. Both records retain the repeated-label flag. |
| AO-05 | The only candidate conflicts with the record’s date. |
| AO-06 and AO-07 | Two objects claim one row. Both stay on hold regardless of input order. |
| AO-08 | Neither of two candidates can be selected without further evidence. |
| AO-09 and AO-10 | A different project year and a different series each prevent a match. |
| AO-11 | The series distinguishes the two candidates. |

A `supported` result names one `selected_row`. A `held` result leaves that field blank and explains why in `reason`. The example flags repeats using the normalized tape key within a box. The collection figures above use the literal child indicator. The tool omits historical aliases, subject analysis, common-field proposals and judgments about date corrections. It cannot reproduce the full collection review.
