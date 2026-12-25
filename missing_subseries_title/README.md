# Restoring a Missing Subseries Title in the Lex Hixon Papers

**Will Nyarko · Special Collections Metadata Services · RITM0423834**

Last updated 12/25/2026

## Overview

A subseries in the [Lex Hixon papers (RG 345)](https://hdl.handle.net/10079/fa/divinity.345) lost its label in the ArchivesSpace staff tree after an edit. With no title to click, staff could no longer open the subseries to correct it. They could still open its only child, *Hard drive, 2013*.

## Finding the right record

I followed the staff link to *Hard drive, 2013* and traced its parent relationship up one level to the unlabeled subseries. That gave me a specific check for the repair. The same file should appear under *In the Spirit recordings* within the series *In the Spirit*.

```text
Before                                  After
Lex Hixon papers (RG 345)               Lex Hixon papers (RG 345)
└── In the Spirit                       └── In the Spirit
    └── [blank subseries label]             └── In the Spirit recordings
        └── Hard drive, 2013                    └── Hard drive, 2013
```

## What the API revealed

The published EAD3 had an empty `<unittitle/>` for the subseries. The ArchivesSpace API still returned title text with malformed markup. The stored value began with `<title render="italic>`, missing the closing quotation mark after `italic`.

```text
<title render="italic>In the Spirit</title> recordings
```

The API showed that the title text survived the edit. The evidence leaves open exactly why the staff tree displayed a blank label.

## Restoring the title

I used the test environment to check how to retrieve a record through the API. Its collection data differed from production, so I checked the target against the production hierarchy. After a dry run, I sent a `POST` to update the parent’s title to the requested plain text, `In the Spirit recordings`. I then read the parent back through the API and confirmed the exact value.

## Verifying the repair

The staff tree showed the restored label. A fresh production export kept *Hard drive, 2013* under the same subseries. The requester confirmed the result.

I compared two historical exports in Yale’s public EAD3 repository. Each link opens the same subseries and its child.

| EAD3 export | Subseries title at line 715 |
| --- | --- |
| [Before the repair](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/1b48e5a39717c18196596909384d62a47652d9e6/div-ead/13907.xml#L711-L744) | `<unittitle/>` |
| [After the repair](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/c3107a33c21cb75472307b90bd7ba4630d2d7b4a/div-ead/13907.xml#L711-L744) | `<unittitle>In the Spirit recordings</unittitle>` |

Across the complete exports, the subseries title was the only descriptive change. The other two changes recorded when ArchivesSpace generated the export. The child record and its position in the hierarchy were unchanged.
