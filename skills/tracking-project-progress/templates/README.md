# Project tracker

This folder shows the progress of the project: its phases, the items of each phase and the status of each item.

| File | What it is |
|---|---|
| `project_tracker.json` | The data. It is the only file to edit. |
| `index.html` | The page. Open it in a browser; it needs no network. The lab builds it from the data, and an edit of the page is lost at the next build. |
| `README.md` | This guide. The lab writes it one time and never overwrites it. |

Published page: none

## How it is updated

The lead session changes an item in `project_tracker.json` and sets `updated` to the date of today. Then it runs the script of `science-ultrapowers:tracking-project-progress`:

- `project_tracker.py build` writes the page from the data.
- `project_tracker.py check` reports every problem of the data and of the page.
- `project_tracker.py show` prints the counts of each phase, and `show --phase <ID>` the items of one phase.

To change the tracker yourself, edit `project_tracker.json` and ask the lab to build the page.

`source_plan` names the document that the phases follow.

## The four status words

| In the data | Meaning | The record that proves it |
|---|---|---|
| `done` | The work is finished. | The record that says so, for example a register row or a decision log row. |
| `in_progress` | The work started. | The record of the start. |
| `todo` | The work did not start, or no record says that it did. | None needed. |
| `withdrawn` | Planned work that was dropped. It is in no count and in no bar. | The decision that dropped it. |

## Rules for the content

- `source` names the lab record that proves the status. A status without a record is to do.
- A note has 30 words at most. It holds progress, such as a count of runs, and never a result or a score. The check refuses a named measure with its value, such as "accuracy 91%".
- An experiment is done when the experiment register says `completed`. The check compares the two.
- `kind` is a short label of your own choice, 24 characters at most, such as experiment, writing, review or milestone.

## Fonts

The page holds two font families under the SIL Open Font License, Version 1.1 (https://openfontlicense.org): Chakra Petch, Copyright 2018 The Chakra Petch Project Authors, and IBM Plex Sans, Copyright © 2017 IBM Corp. with Reserved Font Name "Plex". The license texts are in the plugin, in `skills/tracking-project-progress/templates/fonts/`.
