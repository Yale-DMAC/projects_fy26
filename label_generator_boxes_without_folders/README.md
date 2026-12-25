# Label Generator — Boxes without folders (RITM0431484)

Last updated on 12/25/2026 by Will Nyarko.

**Informed stakeholders** · Mary Caldera, Beinecke Archival Description Unit

## A box label without a folder line

Some archival boxes hold material directly. A folder count on the box label would suggest an arrangement that does not exist. Other boxes contain folders that need their own labels, but staff still want the box label to show only the box information.

In both the guided command-line tool and the desktop app, staff choose which labels to generate. That choice determines which sheets and data files they get. If they choose box labels, a separate setting controls what folder information appears on each box.

For boxes that hold material directly, choose **Box labels only** and leave folder information off. The generator uses the box information in the finding aid or spreadsheet. It produces box labels and box rows even when the source supplies no folder numbers.

## Three ways to label the same box

At staff request, [Desktop 2.0.5](https://github.com/willnyarko/label-generator/commit/1442b4ca9708bfb3e224a4a42534c3eeb2ce8989) made omitting folder information the default. [Desktop 2.1.0](https://github.com/willnyarko/label-generator/releases/tag/v2.1.0) lets staff choose numbers or ranges, a count, or neither, independently of the numbering scheme.

In the [example spreadsheet](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/desktop/examples/example-yale.csv), box 7 contains folders 10 and 11. Box 8 contains folder 12. Keep **Folder and box labels** selected and change only the folder text on the boxes.

| Box setting | Folder line on box 7 | Folder line on box 8 | Box CSV for box 7 |
| --- | --- | --- | --- |
| Leave folder information off (default) | No line | No line | All three folder fields blank |
| Show folder numbers or ranges | Folders 10–11 | Folder 12 | First 10, last 11, count blank |
| Show the folder count | 2 folders | 1 folder | Count “2 folders”, both endpoints blank |

I generated all three versions. The folder CSV and the contents of the Word folder labels stayed identical. Leaving the box fields blank also keeps a later mail merge from putting the folder line back.

**A range can have gaps.** In a second example, the label reads **Folders 1–3, 5, 5A, 7–8**. The count is seven. The box CSV stores only the endpoints 1 and 8 in range mode. Use the [individual folder rows](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/docs/technical/rules.md#L146-L158) to check which folders are present.

## What I verified

For the packages containing Desktop 2.0.5, I compared seven cases across two tools and three builds (42 runs). For Desktop 2.1.0, I checked eight cases per tool on each of the three builds (48 runs), including separate runs for ranges and counts. I ran the Apple Silicon build natively, the Intel Mac build under Rosetta and the Windows build under Wine. The Word document contents and CSV outputs agreed across the two tools. The [automated comparison](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/desktop/tests/test_box_layout.py#L44-L143) shows how the checks work.

The generator also adjusts [text placement](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/docs/technical/rules.md#L172-L176). On Avery 5161 folder sheets, both labels in a row use the inset needed by the longer text. On Avery 5164 full-size box sheets, the text block moves down by up to 7.2 points when space permits, retaining 10-point Arial and 11.5-point line spacing.

**Staff review pending.** I delivered the three verified packages. Staff still need to confirm the default and spacing on their equipment. Physical alignment also needs a print check. Print a generated sheet from Word and again from the browser on plain US Letter paper at actual size. In the browser, turn off margins, headers and footers. Hold each page against the matching label stock and check the first and last rows in both columns.

[INC3225881 — Code access and staff instructions](../label_generator_code_access_and_instructions/README.md) explains when the guided tool asks about numbering.
