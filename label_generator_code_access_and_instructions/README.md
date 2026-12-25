# Label Generator — Code access and staff instructions (INC3225881)

Last updated on 12/25/2026 by Will Nyarko.

**Informed stakeholders** · Mary Caldera

## Why did the numbering question disappear?

Staff writing instructions for the Label Generator had been piecing together screenshots from guided runs. Two people could start with the same unnumbered file, choose **Box labels only** and see different questions. The difference could come from a single choice about what to print on the box.

I shared the [source code](https://github.com/willnyarko/label-generator), prompt definitions and guides for both interfaces. Box labels omit folder information by default. Staff can choose to show folder numbers or ranges, or a folder count.

## Trace a question from the review screen

In the guided command-line tool, choose **Change which labels to make and what they show**. After choosing the labels, return to the review screen and select **Change scope or other settings**. This is where the tool can ask **How should the generator number folders?**

| Labels selected | Folder text on boxes | Does the numbering question appear in scope settings? |
| --- | --- | --- |
| Box labels only | Leave folder information off | No. The box needs no folder numbers. |
| Box labels only | Show the folder count | No. Counting folders does not require assigning numbers. |
| Box labels only | Show folder numbers or ranges | Only if the file leaves the numbering scheme undecided. |
| Folder and box labels | Any of the three choices | Only if the file leaves the numbering scheme undecided. The folder labels still need numbers. |
| Folder labels only | No box text question | Only if the file leaves the numbering scheme undecided. |

Try the [example spreadsheet](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/desktop/examples/example-yale.csv). Folders 10 and 11 in box 7 continue with folder 12 in box 8. The tool recognizes continuous numbering and skips the question even when ranges are requested. In a copy, clear the three values under `child_ind` and leave the box numbers intact. Repeat the box-only run. Selecting ranges now prompts for numbering, while selecting a count still skips it.

## Where to check the instructions

These links point to the [source revision for Desktop 2.1.0](https://github.com/willnyarko/label-generator/commit/c50fb0402380bca283546a73fae6f1ef0aeb71e8) so the wording and conditions can be checked together.

| Question | Evidence |
| --- | --- |
| What exactly does the guided tool ask? | [Label and numbering questions](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/code/config/content.toml#L231-L243) and [review menu wording](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/code/config/content.toml#L260-L265) |
| Which menu leads to the question? | [Review screen choices](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/code/main.py#L369-L381) and [conditions for the label and scope questions](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/code/main.py#L430-L462) |
| How does the file affect the decision? | [The check for an existing numbering scheme](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/code/pipeline.py#L47-L49) |
| How do staff make labels and find the output? | [Guided command-line instructions](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/cli/docs/end-user/running-the-cli-tool.md#review-and-make-labels) and [desktop preview and download instructions](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/desktop/docs/user-guide.md#make-a-whole-or-partial-run) |

## Which version do staff have?

The three staff packages included the desktop app, guided command-line tool, examples and instructions. If you use Desktop 2.0.5, [install Desktop 2.1.0 manually once](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/desktop/docs/user-guide.md#open-the-app). [Subsequent in-app updates](https://github.com/willnyarko/label-generator/blob/c50fb0402380bca283546a73fae6f1ef0aeb71e8/interfaces/desktop/docs/user-guide.md#install-an-update) cover the desktop app only. Replace the guided command-line tool separately when it changes. First launch and file dialogs on managed staff computers still need checking.

Staff tested the guided tool and supplied feedback on box labels. Confirmation that staff can open the source links and use the guides to write local instructions remains pending.

[RITM0431484 — Boxes without folders](../label_generator_boxes_without_folders/README.md) compares the printed lines, CSV fields and placement checks.
