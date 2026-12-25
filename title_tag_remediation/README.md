# Restoring Breadcrumb Text in the Lex Hixon Papers

**Will Nyarko · Special Collections Metadata Services · RITM0423783**

Last updated 12/25/2026

In the [Lex Hixon papers (RG 345)](https://hdl.handle.net/10079/fa/divinity.345), the title of a radio program disappeared from the breadcrumb at the top of an Archives at Yale page. The page heading and collection navigation still showed it. The same file had two visible names.

| Where the reader looked | Title displayed before the repair |
| --- | --- |
| Page heading and “Navigate the collection” | Scripts for *In the Spirit* programs |
| Breadcrumb | Scripts for programs |

## What the markup carried

The missing words were exactly the words inside an inline `<title>` element. That markup identified *In the Spirit* as the name of a work and allowed the heading to show it in italics. Removing the tags would give readers the complete breadcrumb at the cost of that distinction elsewhere.

I limited the workaround to archival object titles in this collection. I recorded the original values in a review workbook and a machine-readable registry so the markup could be restored if the display behavior changed. The requester received the workbook and confirmed the result.

## Changing the titles in ArchivesSpace

I identified 86 archival objects with inline title markup, updated their title fields through the ArchivesSpace API and read each one back. All 86 matched the planned plain-text values. The following excerpts show how the change appeared in the exported EAD3.

**Before**

```xml
<unittitle>Scripts for <title><part>In the Spirit</part></title> programs</unittitle>
```

**After**

```xml
<unittitle>Scripts for In the Spirit programs</unittitle>
```

The outer `<unittitle>` still identifies the file’s title. The program name now appears as ordinary text within it. This workaround left the breadcrumb software unchanged.

## Checking the published finding aid

I compared the [export with inline title markup](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/c3107a33c21cb75472307b90bd7ba4630d2d7b4a/div-ead/13907.xml#L685-L691) with the [export after the repair](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/847cbc4e4d8f593659c418e0a742c850f766f29e/div-ead/13907.xml#L662-L666). Both links open the example above.

| Measure | Before | After |
| --- | ---: | ---: |
| Archival components | 464 | 464 |
| Components with inline title markup in their own titles | 86 | 0 |
| Inline `<title>` elements in those titles | 88 | 0 |
| `<title>` elements elsewhere in the export | 25 | 25 |

Two file titles each contained two marked-up works. That accounts for the 88 elements across 86 files. **All 86 retained their wording, punctuation and parent.**

Matching by identifier mattered. Elsewhere, 22 components had a different parent, and nine groups of siblings appeared in a different order. Comparing by position could have paired the wrong titles. The exports do not establish what caused those hierarchy differences.

The earlier [missing subseries title](../missing_subseries_title/README.md) had already been restored in both exports. That repair concerned a blank label in the staff tree.

## Reproduce the comparison

[compare_titles.py](compare_titles.py) reads two local EAD3 files using only the Python standard library. Save the [earlier XML](https://raw.githubusercontent.com/YaleArchivesSpace/Archives-at-Yale-EAD3/c3107a33c21cb75472307b90bd7ba4630d2d7b4a/div-ead/13907.xml) as `before.xml` and the [later XML](https://raw.githubusercontent.com/YaleArchivesSpace/Archives-at-Yale-EAD3/847cbc4e4d8f593659c418e0a742c850f766f29e/div-ead/13907.xml) as `after.xml` alongside the script. Run with Python 3.9 or later.

```sh
python3 compare_titles.py before.xml after.xml
python3 compare_titles.py before.xml after.xml --key altrender --details
```

The first command matches components by `id`. The second uses the ArchivesSpace references in Yale’s `altrender` attributes and lists identifiers by finding. Use a key that is stable across exports and unique within each file. The script stops if a key is missing or duplicated.

The script reads each component’s own `did/unittitle`, including nested text. It compares case-sensitive words and punctuation in sequence, ignoring formatting whitespace while retaining word boundaries. It reports missing components and parent changes separately. The order check compares only siblings that stayed under the same parent.

A successful run means the comparison completed. Review the reported differences. XML can verify what reached the export. Checking how a breadcrumb displays still requires viewing the page.
