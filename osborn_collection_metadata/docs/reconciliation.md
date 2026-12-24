# Following a finding aid across systems

[Osborn Collection Metadata](../README.md)

## Start with the relationship you want to test

A shared finding-aid link establishes that a bibliographic record points to the description associated with an archival resource. The bibliographic record might describe a portion of that collection. The link alone cannot tell us whether two descriptions cover exactly the same material.

I kept the selection in the final exports fixed. In the ArchivesSpace search results, a reference to Osborn could indicate an acquisition, a subject or a collection name. A call-number prefix also missed descriptions. Of the 189 selected resources, 17 had call numbers beginning with something other than `Osb`. Collection scope depends on the context of those references.

## Compare finding-aid links

1. Take URLs from MARC 856 `$u` where the same field identifies a finding aid in `$3`, `$y` or `$z`. One other Handle in the bibliographic records lacked that label.
2. Compare those links with `ead_location` on the selected resources. Treat HTTP and HTTPS as equivalent for the Handle resolver. Keep the full path, including case. Count each bibliographic and resource pair once.
3. For an unmatched path, compare its last segment with `ead_id` on resources missing a location. Keep this weaker evidence separate. A repeated identifier in a different namespace could give a misleading result.

| Evidence in the saved records | Result |
| --- | ---: |
| Bibliographic records with a labelled finding-aid Handle | 59 |
| Resources with a Handle location | 184 |
| Pairs with the same full Handle path | 57 |
| Additional candidate with an EAD identifier and no location | 1 |
| Labelled reference with neither match | 1 |

The 57 shared paths each connected one bibliographic record to one resource. These are comparisons of the saved URLs. Their current destinations were never queried.

## Test the tempting shortcut

I trimmed surrounding whitespace and ignored letter case in the selected call numbers. The two files shared 56 distinct strings. Fifty-five produced one pair apiece. The remaining string produced 13 pairs.

| Evidence for the 68 pairs suggested by call number | Pairs |
| --- | ---: |
| Same finding-aid Handle | 55 |
| EAD identifier candidate only | 1 |
| Call number alone | 12 |

Two further pairs shared a Handle despite different call numbers. One of the 55 agreements occurred in the group of 13. A human reviewer can follow the documented link and leave the other 12 open. These tests cover the call number selected for each bibliographic row. Additional holdings could supply other candidates.

## Follow accession references in both directions

Six of the seven selected accessions named a related resource. Two pointed into the resource file. Four pointed to two resources outside the saved search results. The seventh had no recorded reference. An out-of-scope target gives us no basis for declaring a link broken.

Looking in the other direction, 46 selected resources referenced 107 distinct accessions. Two appeared in the accession file. This makes the limits of a keyword search especially clear. A comprehensive accession history would require following those references and reviewing scope and access restrictions separately.

## Read the example report

The [utility](../reconcile_metadata.py) counts distinct Handle references per bibliographic record, distinct record pairs and distinct resource references per accession. Multiple records can share a Handle. The report flags paths yielding several pairs. The four accession coverage groups are mutually exclusive. An accession with no reference is counted separately from one whose references all fall outside the supplied resource file.

The utility compares prepared CSVs. It cannot reconstruct missing MARC or ArchivesSpace fields, evaluate collection membership or establish the identity of a physical item.
