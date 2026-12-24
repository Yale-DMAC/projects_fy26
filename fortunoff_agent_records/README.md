# Restoring Personal Names Across ArchivesSpace, Alma and Discovery Systems

**Will Nyarko · Special Collections Metadata Services · RITM0414138**

**Fortunoff Video Archive for Holocaust Testimonies · In progress · December 23, 2026**

## Where else does the name appear?

A person can appear in an oral history description without being linked to it. Someone else’s interview may cite theirs in a Related Material note. Merging the person’s two agent records in ArchivesSpace leaves the wording of that citation untouched.

Fortunoff asked us to restore surnames that had been abbreviated to protect survivors’ privacy. Two decisions come first. Do the records identify the same person? Has the archive authorized use of the full name in this description? Where either question remains open, the abbreviated form stays in place.

In one completed stage, I verified **24 citation corrections across 23 production descriptions** on December 8–9, 2026. One description contained two references that needed correction. I compared each saved description with its earlier version and the intended edits. All 24 references had the expected wording. The other notes and all linked agents, including their roles, stayed unchanged in those 23 descriptions.

## One note, two people

Consider *Orchard Voices*, a fictional oral history collection. Two interviewees appear as Mina V. The archivist has confirmed the identity of the interviewee in OH-A, and the archive has authorized use of Mina Valewood’s full name there and in the citation below. OH-C describes a different person whose permission remains unresolved.

Theo Kite’s interview, OH-B, cites both interviews in one note.

| Related Material in OH-B | Wording |
| --- | --- |
| Before | See Mina V. oral history (OH-A) and Mina V. oral history (OH-C). |
| After | See **Mina Valewood** oral history (OH-A) and Mina V. oral history (OH-C). |

A search for “Mina V.” still finds this note after the correction. **That remaining match is correct.** The interview identifier distinguishes the two citations. Theo Kite remains the interviewee on OH-B.

## What survives an ArchivesSpace merge?

| Where I looked | What I checked |
| --- | --- |
| Person records | Confirm the authorized and display forms on the retained agent. Check that the retired agent is gone and follow its former links to their destinations. |
| Description of the person’s own interview | Read the title, abstract and preferred citation. Check each relationship separately. The same person can be both an interviewee and a subject. |
| Descriptions of other interviews | Identify the cited interview and the specific note. Compare the entire saved note with the intended wording, then check the other notes and relationships for unintended changes. |
| ArchivesSpace exports and staff search | Compare the relevant EAD 2002, EAD3 and MARCXML output with the saved description. Check the search results separately because indexing can lag behind a save. |

I also check that restrictions stay with the right record and cataloging events retain their participants and roles. An identifier can change when a system recreates a link. I compare the content, ownership and relationships before deciding that the result is correct.

### Production results through December 23, 2026

The project accounted for **2,530 of 3,345 expected pairs** through the fifth completed batch. That includes 2,527 merges and three cases corrected separately. The first five routine batches contributed 227 of those merges. Five other pairs were held before any save. Each batch received an independent check of five merged cases.

In the fifth batch, all 98 merges passed direct inspection. Staff search returned the expected results for 76 during the run. The other 22 passed on a later search without further edits. Repeating a save in response to a search delay could have changed a record that was already correct.

## What did Alma save?

The archival description and the library catalog have separate editing workflows. Archivists can verify an ArchivesSpace description and its links. Catalogers need to check the corresponding bibliographic record in Alma independently. An ArchivesSpace MARCXML export alone cannot establish what Alma saved.

For the catalog, I compared the saved main entry (MARC 100), title (245), summary (520), preferred citation (524) and personal subject (600) with the reviewed wording for each field. A related reference (544) can name someone else. I check those references separately, including repeated occurrences.

I verified **5,737 saved field occurrences across 1,149 bibliographic records**. On 38 of those records the work covered related references alone. A separate review of the 227 recent merges produced 134 draft sets of catalog edits and 93 cases needing individual comparison. Another group of 105 yielded 45 drafts and 60 cases needing further review. All these drafts await review and are excluded from the saved-field count.

## What can a researcher see?

On December 23, I checked six Quicksearch records against Alma. The titles and preferred citations matched after allowing for whitespace. The six links to Aviary stopped at a security check, so I could not verify what appeared there.

Earlier exports preserve the text from the day they were made. In a December 7 EAD3 snapshot, the 227 titles and the Related Material notes in 23 other descriptions still had their earlier wording. The resource identifiers stayed the same. A researcher using that snapshot would miss later changes to at least 250 descriptions.

The citation work and five batches are complete. Other identities, permissions, catalog records and discovery results still need review before the archive can accept the work.

## Try the comparison offline

The [Python checker](verify_references.py) compares two small JSON snapshots with a [reviewed plan](examples/plan.json). All examples are invented. The checker uses the Python standard library, reads local files and makes no changes to the records. It has no connection to ArchivesSpace or Alma.

From this directory, run with Python 3.10 or later.

```sh
python3 verify_references.py examples/before.json examples/after.json examples/plan.json
```

```text
PASS 3 resources checked, 4 text edits verified, all relationships as expected
```

Compare the [before](examples/before.json) and [after](examples/after.json) snapshots. On A, the interviewee link moves to the retained agent. The subject link already points there. Both roles must survive. Three changes belong to A’s text and one to B’s note. Nothing on C changes.

Try two faulty versions of the same result. Each command intentionally exits with status 1.

```sh
python3 verify_references.py examples/before.json examples/missed.json examples/plan.json
python3 verify_references.py examples/before.json examples/relinked.json examples/plan.json
```

| Snapshot | Finding | What went wrong |
| --- | --- | --- |
| [Missed citation](examples/missed.json) | `B.related_1 planned change missing` | The merge succeeded in the example, but B still cites A under the abbreviated name. |
| [Changed relationship](examples/relinked.json) | `B.links differ from expected relationships` | Both citations read correctly, but B now identifies the wrong interviewee. |

### What a pass means

The snapshots use a simplified format. Each agent ID maps to a heading. Each resource has named text fields and a list of links. A link records the agent, role and relator (`ive` means interviewee). The checker compares all supplied fields and counts each combination of agent, role and relator, regardless of link order.

The plan names the agent to retire and the one to keep. Use `"merge": null` to check text edits alone. Each edit identifies one resource and one field, with an exact old phrase and its replacement. The old phrase must occur exactly once. If a field needs several corrections, supply the full original and revised field as one edit.

Exit status 0 means the supplied snapshots agree with the plan. Status 1 means a difference needs review. Status 2 means the input or plan could not be used. The checker cannot establish identity, authorize a name, find descriptions omitted from the snapshots, or verify live exports and search results.

## Follow one correction into the catalog

The [second checker](reconcile_records.py) reads a [review plan](examples/review-plan.json) and observations keyed by interview identifier. In this example the cataloger has reviewed separate archival and catalog forms. OH-C keeps its abbreviated wording while permission is unresolved.

```sh
python3 reconcile_records.py examples/review-plan.json examples/observations.json
python3 reconcile_records.py examples/review-plan.json examples/after-save.json
python3 reconcile_records.py examples/review-plan.json examples/rechecked.json
```

| Observation | OH-A | OH-B | OH-C |
| --- | --- | --- | --- |
| [Initial check](examples/observations.json) | ArchivesSpace is correct. Alma still abbreviates the heading and title. | Both related references survive. Search has yet to be checked. | Hold |
| [After the catalog save](examples/after-save.json) | The saved fields match. Search still shows the earlier title. | Saved fields and search agree. | Hold |
| [Search recheck](examples/rechecked.json) | Saved fields and search now agree. | Still correct. | Hold |

The checker compares the archival title and each supplied MARC value with its own expected form. It checks the complete ordered list of 544s. For search, it compares the displayed title with the saved 245 after collapsing whitespace. A mismatch calls for investigation. The comparison alone cannot establish why the display differs.

Use opaque keys. Set `identity_confirmed` and `use_approved` from human decisions. If either is false, supply the protected wording as the expected state. The checker flags unexpected changes even on held records. Use `null` for an unchecked search. All three examples return **1** because OH-C stays on hold. **0** means all supplied comparisons pass and all decisions are affirmative. **2** means the input is unusable. Neither tool edits records or connects to a service.

Run the [reference tests](tests/test_verify_references.py) and [reconciliation tests](tests/test_reconcile_records.py) together with `python3 -m unittest discover -s tests`.
