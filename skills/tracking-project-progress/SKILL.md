---
name: tracking-project-progress
description: Use when the project tracker is built, updated or read - the project has a plan or known milestones and no tracker, the researcher asks for a tracker, a status changed in a lab record, a session closes, a stage approval is logged, an experiment starts or ends, or a role needs the progress of the project by phase
---

# Tracking Project Progress

## Overview

The project tracker is one page that shows the phases of the project, the items of each phase and the status of each item. Every lab has the same page. It lives in `research_lab/planning/tracker/`: `project_tracker.json` is the data, `index.html` is the page, `README.md` is the guide. The script builds the page from the data. A client that cannot run local scripts has no tracker; say so.

**Core principle:** The tracker repeats what the lab records and the plan say. It never says it first.

## The binding rules

1. A status without a record is to do.
2. No phase and no item enters the tracker before the plan or the researcher gives it.
3. The tracker holds progress only: counts of runs, never a result or a score.
4. `project_tracker.json` is the only file a role edits; the script writes the page.

The lead session edits the data and runs the script. Every other role reads the tracker and names an item that is out of date in its task report.

## Commands

`python "${CLAUDE_PLUGIN_ROOT}/skills/tracking-project-progress/scripts/project_tracker.py" <command>`, with `--project-root <dir>` outside the project.

```
build      write index.html from the data; refuses data that breaks a rule
check      report every problem of the data and of the page; exit 1 when there is one
show       print the counts of each phase; show --phase <ID> prints the items of one phase
```

## Read

Use `show`, then `show --phase <ID>` for the phase you need. Do not open `index.html`: it holds the fonts and costs far more to read than it tells.

## Build the first tracker

1. **Find the plan:** the document the researcher names, else `research_lab/planning/ROADMAP_STATUS.md` when it has rows. `source_plan` names this file. It must be a file in the project folder, so a plan that is a link or lies elsewhere needs a copy in the project first; ask before you copy it.
2. **With a plan,** read it and propose its phases and items in its own words, with the periods it gives.
3. **Without a plan,** ask the researcher which phases or milestones the project has: one question in a message, and nothing else asked. Name no number of them; a short answer makes a good first tracker. Say in the same message that the agreed phases go into the roadmap record first. Until the answer comes there is no tracker, no skeleton and no placeholder. The seven stages of the lab are not a plan, and "you decide" is not one either.
4. **Show the proposal:** each phase, each item with its kind, its status and the record that proves the status, and each file you will write. Write nothing before the researcher agrees.
5. **Only when the phases came from step 3,** write them into `research_lab/planning/ROADMAP_STATUS.md` first, and let `source_plan` name that file. One row for each phase: the phase, its objective and its status; leave the other cells empty. A lab without that file gets it with the header `| Phase | Objective | EXP-ids (experiments) | Research questions | Status |`. The researcher's agreement is the approval of these rows; log it as one row of `research_lab/decisions/DECISION_LOG.md` with the researcher as approver.
6. Write `project_tracker.json`, run `build`, then `check`, and show the counts.
7. Offer the published page once.

If the researcher declines a tracker, log that as one row of the decision log. The session opening and the set-up read it and do not offer a tracker again.

```json
{
  "project": "Project title",
  "updated": "YYYY-MM-DD",
  "source_plan": "path of the plan, from the project root",
  "phases": [
    {
      "id": "P1", "name": "Phase title", "period": "optional", "summary": "optional, one sentence",
      "items": [
        { "name": "Item name", "kind": "experiment", "status": "in_progress",
          "note": "4 of 10 runs complete", "source": "research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0004" }
      ]
    }
  ]
}
```

`kind` is a short label that fits the project, 24 characters at most: experiment, writing, review, milestone, or another. `note` is optional, 30 words at most. `source` names a record: a path under `research_lab/`, a record id, or both.

| Status word | Use it when | The record in `source` |
|---|---|---|
| `done` | The work is finished. | A register row with `completed`, a decision log row, a task that closed |
| `in_progress` | The work started. | The row that records the start |
| `todo` | It did not start, or no record says that it did. | None needed |
| `withdrawn` | Planned work was dropped. | The decision that dropped it |

There is no other status word. A record's own word, such as `completed`, becomes one of these four.

## Update

Update at the session close, after a stage approval is logged, when an experiment starts or ends, and when the plan changes.

1. Read the record. If the researcher reports something that no record holds yet, offer to record it now (`science-ultrapowers:recording-findings` for a run); the status stays until the record exists. Never say that a record holds a value before it does.
2. Edit the item in `project_tracker.json`: status, note, source. Set `updated` to today.
3. Run `build`, then `check`. Correct every problem it prints.
4. Tell the researcher what changed in one line, with the counts.

A new, renamed or withdrawn phase or item needs the plan or the researcher's agreement first.

## A tracker made by hand

`check` says "not adopted" for a page that this script did not build. Nothing is broken, and a session close goes on. That page holds its own copy of the data, so change nothing in the folder before the researcher agrees. Then:

1. Put the data in `research_lab/planning/tracker/project_tracker.json`, run `check` and show its problems. A done item that no record proves gets its source or becomes to do; the researcher sees each one before it changes.
2. Bring the old `README.md` in line with the skill's `templates/README.md`, with the link of a page that is already published.
3. Run `build --replace-unmarked`, then `check`.

## The published page

Where the client can publish a page, offer it once after the first build: the page starts private, and only the researcher can share it. It leaves this machine with the names, notes and sources of the tracker, so publish only after a yes. Write its link into the line `Published page:` of the tracker's `README.md`. After a later build, publish the new page to the same link. If the client cannot publish, or a publish step fails, say so in one line and go on.

Do not save the page in the artifact archive: it is a view, and the next build replaces it.

## Warning signs

| Thought | Reality |
|---|---|
| "The run finished, the register can catch up later" | The record comes first. Until then the item stays in progress. |
| "I'll note the score as reported, not yet recorded" | A labeled score is still a score. The note says how many runs are complete. |
| "It is a skeleton, not a plan" | A skeleton holds invented phases. Ask for the milestones. |
| "Every project has these seven stages" | The stages belong to the lab. The phases belong to this project. |
| "The researcher said to decide myself" | Nobody can guess the plan of a project. Ask one question. |
| "They need it in five minutes, so I edit the page" | The next build removes that edit. Edit the data and build; it takes seconds. |
| "I'll write my own tracker file" | There is one tracker and one design. Use the script. |
| "The check can wait for the next session" | A stale page misleads today. Run `check` after every `build`. |
