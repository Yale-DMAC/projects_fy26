# Investigating Aeon Request Links in PDF Finding Aids

**Will Nyarko · Special Collections Metadata Services · RITM0418641**

Last updated 12/23/2026

## A link opened Aeon, but where did it land?

The public finding aid omitted restricted folder descriptions. University Archives supplied authorized staff in the originating offices with a PDF that included those descriptions and a way to request the records. They expected a folder link to open a retrieval form with the collection and container already filled in. Instead, they sometimes landed on their Aeon account page.

The first PDF I tested opened the expected form. Then I noticed that the attached PDF and EAD described a different collection from the one shown in the reported example. That successful test left the original question open. **Which PDF did the person use, and where did that particular link take them?**

## Following one request

The archivist used an oXygen transformation scenario and Apache FOP to turn Encoded Archival Description (EAD) XML into a PDF. Each folder link carried request information. I wanted to know whether Aeon received that information when the browser took the user through sign-in.

I obtained a sample for the collection shown in the report. It contained a folder link with request routing and descriptive information. I tested that same link twice in a browser PDF viewer.

| Starting point | What happened |
| --- | --- |
| Already signed in to Aeon | The retrieval form opened with collection and container details filled in. |
| Fresh private browser session | After single sign-on, I reached the same prefilled form. |

Both tests succeeded with my account. We lacked the exact copy and session details from a reported failure, so I could not reproduce the affected user’s experience.

## What the investigation established

The oXygen review identified local and remote dependencies that could change a transformation’s output. The age of the scenarios alone could not explain the symptom. A useful comparison would run the same EAD through both the original scenario and a reference scenario, then inspect the links in each output.

SCMS closed its investigation. University Archives brought the remaining question to Library IT, which requested a failing example. The available evidence leaves the cause and the outcome for the affected offices unresolved.

## Inspect a PDF locally

I compared two PDFs describing the same collection. One contained no detectable Aeon links. The other contained populated request links. I also found a request label split across two lines, each with its own clickable area pointing to the same URL.

I wrote [inspect_request_links.py](inspect_request_links.py) to check these differences offline. It reads a local PDF and prints aggregate counts. It never follows links or prints filenames, request URLs, parameter values or descriptive text.

I tested the utility with Python 3.12 and `pypdf` 6.21.4. Install the dependency in your Python environment, then run the inspector from this directory with the path to a local PDF.

```sh
python3 -m pip install pypdf
python3 inspect_request_links.py /path/to/example.pdf
```

### Try a fictional example

Save this snippet as `make_example.py` in a scratch directory and run it with `python3 make_example.py`. Give the inspector the path to the resulting PDF. The blank page has three clickable rectangles with fictional destinations. No live account is involved.

```python
from pathlib import Path
from pypdf import PdfWriter
from pypdf.annotations import Link

writer = PdfWriter()
writer.add_blank_page(width=300, height=300)
base = "https://aeon.example.invalid/request"
full = base + "?Action=A&Form=B&Value=C&Site=D&DocumentType=E&SystemID=F"
partial = base + "?Action=A&Form=B&Value=C&DocumentType=E&SystemID=F"
for y, url in [(200, full), (185, full), (100, partial)]:
    writer.add_annotation(
        page_number=0,
        annotation=Link(rect=(20, y, 130, y + 12), url=url),
    )
with Path("example.pdf").open("xb") as output:
    writer.write(output)
```

| Selected results | Expected count | Interpretation |
| --- | ---: | --- |
| Aeon link annotations | 3 | Three clickable areas |
| Distinct Aeon URLs | 2 | Two different URL strings |
| URLs used by multiple annotations | 1 | Two rectangles point to the same destination |
| Missing or blank Site | 1 | One annotation lacks the Site parameter |
| Distinct complete routing profiles | 1 | One combination of all six values |

### Read the results

- The script counts HTTP or HTTPS URI actions on PDF link annotations when `aeon` appears as a separate token in the host or path. Custom hostnames, redirects and links created by a viewer can escape detection.
- It compares URL strings exactly. Different encodings or parameter orders count separately. Neither the annotation count nor the distinct URL count establishes how many folders can be requested.
- The six case-sensitive query keys for this workflow are `Action`, `Form`, `Value`, `Site`, `DocumentType` and `SystemID`. A complete profile has one nonblank value for each. The script flags repeated keys separately. Other Aeon workflows may use different fields.
- A single profile means the complete links share one combination of routing values. Only an authorized test can establish whether a specific link reaches the expected form.

## If a request fails again

1. Preserve the exact PDF before regenerating it. Record the page, link label and time of failure.
2. Record the PDF viewer, browser and sign-in state. Identify the expected form and what actually opened.
3. Compare the embedded destination with the landing page. A request URL can contain restricted descriptions. Keep files, URLs and screenshots in the approved private support channel.
4. If output differs between copies, trace the EAD, scenario and dependencies with the archivist who generated the PDF. If the same populated link lands differently across sessions, bring that comparison to the service owner.
