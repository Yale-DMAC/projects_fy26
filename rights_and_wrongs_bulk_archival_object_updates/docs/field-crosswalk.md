# Field crosswalk for existing archival objects

[Rights and Wrongs (MS 1821)](../README.md) · [Matching methodology](matching-methodology.md)

Each decision belongs to one archival object and one field. Keep the current value, proposed value, supporting evidence and decision together. A selected inventory row can support a description while the physical item still needs identification.

## The seven requested fields

The figures below count proposed changes from the December comparison. One object can appear in several rows. The barcode row counts gaps.

| ArchivesSpace field | Evidence and decision | December review |
| --- | --- | ---: |
| Title | Compare the inventory description with the existing wording. Keep meaningful details and question discrepancies. Preserve the tape label in the child indicator when proposing a descriptive title. | 1,840 proposed changes |
| Creation date | Compare the footage date with the existing expression and supporting evidence. Preserve uncertainty when only an approximate date is known. | 27 replacements for “Undated” and 8 other revisions |
| Extent quantity | Establish that the record describes one physical tape. Review quantity separately from its format. | 1,874 proposed additions |
| Extent type | Map the documented recording format to the appropriate extent term. A neighboring tape’s format alone is insufficient. | 1,634 proposed additions |
| Child container type | Check for an Item under the correct linked box. Preserve existing child containers. | 1,435 proposed additions |
| Child indicator | Retain the identifying text, including year, leading zeros and letter suffix. Keep any normalized lookup key separate. | 1,435 proposed additions |
| Child barcode | Verify the individual tape barcode on that specific item. Never copy a box barcode or a value from a similarly labeled tape. | 696 recorded and 1,439 missing |

A quantity of one can be supported before the format is known. The comparison has 2,131 populated proposed quantities and 1,891 populated proposed types, including values already present. Review the complete extent before saving it.

## What the export could tell us

The full EAD3 export contained 697 child item containers with tape indicators. None carried a barcode attribute. The ArchivesSpace staff records showed 696 distinct child barcodes. Relying on the export alone would have treated every one of those values as missing.

The box link and the box barcode identify the parent container. Keep both alongside the archival object URI when reviewing the child item. Repeated tape indicators within a box require checking the individual object.

## What the example proposes

The [sample output](../examples/expected_review.csv) preserves the object columns. The tool suggests a title only for a blank or identifier-only title, and a date only for a blank date. A blank proposal means there is no suggested edit. The tool never fills a barcode. It reports `barcode_status` and `duplicate_box_tape` independently of the inventory match. Extents and container edits remain outside the example.

## How to verify an eventual update

A trial in the test environment lost the child container type. A successful save alone would have missed that problem. The next test needs to demonstrate an edit to an existing record.

1. Record the object’s URI, parent, series, linked box, child fields and descriptive values before the test.
2. Apply the agreed field change in the test environment. Reopen the same URI and compare each changed field and the fields expected to remain unchanged.
3. Confirm that the item type, indicator and any existing barcode survived under the correct box. Check that the edit created no additional archival object or container.
4. Test each kind of change before production use. For any authorized production edit, reread the current object first, then verify the saved result on that same object and record any exceptions.

The comparison is complete. Field decisions, confirmation of the update method and verification of production results remain open.
