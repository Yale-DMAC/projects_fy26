# Investigating Library and Location Assignments for Analytic Records in Alma

**Will Nyarko · Special Collections Metadata Services · RITM0410633**

Last updated 12/23/2026

A request to change the library and location on **76 analytic records** gave me one call number. My search returned **80 holdings**. Before I could identify which ones needed a change, I had to answer two questions. Which holdings belonged to the works in the request? What location did each holdings record actually carry?

## Finding the holdings

An analytic record describes a work contained in a larger publication. In a collection of voyages, for example, a reader might find a record for one voyage and another for the multivolume work that contains it. Both can lead to the same shelf. A search by call number can bring back both.

I used **Physical holdings** in Alma Advanced Search and joined these conditions with **AND**.

| Holdings search field | Operator | Value |
| --- | --- | --- |
| Permanent call number type | Equals | Other scheme |
| Permanent call number | Contains Phrase | Base call number supplied in the request |

I exported the results with both the Holdings ID and the MMS ID, which identifies the bibliographic record. The 80 rows had 80 distinct Holdings IDs and 80 distinct MMS IDs, but only 19 different call number strings. Counting each call number once would have hidden most of the works.

## What the extra rows revealed

I grouped the exported rows by call number, displayed location and item availability. All 80 showed **Library Shelving Facility** as the library.

| Holdings | Call number | Displayed location | Items shown |
| ---: | --- | --- | --- |
| 77 | Base plus a volume or part designation | Remote (LSF) – General Collections | No items |
| 2 | Base alone | Remote (LSF) – Beinecke | No items |
| 1 | Base alone | Remote (LSF) – General Collections | 17 items |

The row with 17 items appeared to describe the host publication. The other two rows with the base call number already displayed the requested destination. Even setting those three aside would leave **77**. The export gave me no basis for dropping a fourth holding to reach 76.

All 77 holdings with a volume or part designation shared a modification date between the request and the review. The export did not identify which fields changed, so I could not tell whether anyone had updated the location.

## Checking the location

The spreadsheet showed location names. For this investigation, the values to compare with the requested codes were in the holdings record’s [MARC 852](https://www.loc.gov/marc/holdings/hd852.html), in `$b` for the library and `$c` for the shelving location. The records I sampled did not show the reported review location.

I shared the spreadsheet with the requester, explained the count and location discrepancies and asked for identifiers if the search had missed the intended records. The requester responded favorably. The surviving evidence leaves the exact set of 76 and any subsequent batch change unconfirmed.

## Before changing a similar set

- [ ] Count distinct Holdings IDs and MMS IDs separately. Keep repeated call numbers visible.
- [ ] Check which records describe components and which describe the host. Where present, [MARC 773](https://www.loc.gov/marc/bibliographic/bd773.html) can identify the host. Item counts alone cannot establish that relationship.
- [ ] Compare the reported and requested codes with each holding’s actual `852 $b` and `$c`. Keep the display names alongside the codes.
- [ ] Separate holdings already at the destination from those needing a change. Resolve exceptions with the requester by identifier.
- [ ] If a change proceeds, compare the same Holdings IDs before and after the job and account for every exception.
