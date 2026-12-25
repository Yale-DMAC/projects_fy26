# Finding Aid Validation — Restoring the MSS 44 Nightly EAD3 Export

**Will Nyarko · Special Collections Metadata Services · RITM0416134**

Last updated 12/25/2026

## Overview

ArchivesSpace accepted a staff edit to the [Pugin family archive](https://hdl.handle.net/10079/fa/ycba.mss.0044) at the Yale Center for British Art. The nightly EAD3 export then skipped the finding aid. The staff export contained **262 components**, while the earlier copy still on GitHub had an empty component list.

I traced the failure to one Scope and Contents note in Series I, Augustus Charles Pugin. Wrapping the note’s text and title in a paragraph in ArchivesSpace restored publication of all 262 components.

## Why the save succeeded

Staff entered the description directly in ArchivesSpace. Saving the note and validating the exported XML happened at different times. The staff interface accepted the text, but the nightly job checked the structure of the resulting EAD3. When that check failed, the previous GitHub file stayed in place.

## Finding the offending title

The exporter reported a `<title>` where it expected a paragraph or another permitted block. I mapped all 31 title elements in the staff export before the correction to their parent elements. Six appeared in Scope and Contents notes. Five were inside paragraphs. The sixth, on line 161, sat directly under `<scopecontent>` alongside the surrounding text.

The [EAD3 1.1.1 content model for scope notes](https://github.com/SAA-SDT/EAD3/blob/f069085559e65a642ffd0e61e05528464bd02ed2/ead3.rng#L1587-L1606) allows an optional heading followed by blocks or nested scope notes. A paragraph can contain both prose and a marked-up title. That meant I could preserve the title markup and correct its position.

## The correction

These abbreviated XML fragments show the exported structure. The heading stays outside the paragraph.

**Before** — the sentence and title sit directly under `<scopecontent>`.

```xml
<scopecontent>
  <head>Scope and Contents</head>
  Prospectuses for <title><part>Views of London and Westminster</part></title>.
</scopecontent>
```

**After** — the paragraph encloses the whole sentence.

```xml
<scopecontent>
  <head>Scope and Contents</head>
  <p>Prospectuses for <title><part>Views of London and Westminster</part></title>.</p>
</scopecontent>
```

## How I verified publication

I compared the staff exports with the corresponding versions in Yale’s public EAD3 repository. The component counts show where the change took effect.

| Check | Before correction | After correction |
| --- | ---: | ---: |
| Components in the staff export | 262 | 262 |
| Titles directly under `<scopecontent>` in the staff export | 1 | 0 |
| Titles inside scope-note paragraphs in the staff export | 5 | 6 |
| Components in the published export | [0](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/58ca6ea76f1bd4dfc47bb32075870e115c9ac90b/ycba-ia-ead/31.xml#L198) | [262](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/f580687823ec6ffa121ad689e8657639f76c01bc/ycba-ia-ead/31.xml#L303-L319) |

The published export after the correction shows the corrected Series I paragraph. Its nine series and 253 subordinate components match the hierarchy in the corrected staff export.

## What the checks establish

Both published files passed a separate check against the [EAD3 1.1.1 Relax NG schema](https://github.com/SAA-SDT/EAD3/blob/f069085559e65a642ffd0e61e05528464bd02ed2/ead3.rng), including the earlier file with an empty `<dsc/>`. A passing result alone could not tell me whether the latest description had reached GitHub.

The corrected staff export still had unrelated validation errors under that schema. The reported scope-note error was gone, and the nightly job had published the complete hierarchy. Those were the two checks that resolved this ticket.
