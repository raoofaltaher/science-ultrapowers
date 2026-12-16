---
name: holding-lab-meetings
description: Use at the start of every work session before any task, at the end of every session, at a milestone, at a stage approval review, or when the researcher asks where the project stands
---

> In Codex, select a bundled skill from the native skill list or read its installed file. A `science-ultrapowers:<skill>` reference names that bundled skill. Resolve `<plugin-root>` from the installed path above `skills/` before running a helper.

# Holding Lab Meetings

## Overview

The lab opens each session with a session opening, closes it with a session close, and meets at milestones. Notes live in `research_lab/decisions/lab_meetings/`, from the templates in `research_lab/templates/`.

Write every note from its template in `research_lab/templates/` (`SESSION_OPENING.md`, `SESSION_CLOSE.md`, `LAB_MEETING.md`), never by copying an earlier note, because a note migrated from an older lab may carry retired headings and words.

**Core principle:** A session starts from the records and ends in the records; nothing is carried in anyone's head.

## Session opening

Before any task, including a short session:

1. Read `research_lab/project/PROJECT_BRIEF.md`, `research_lab/planning/WORK_PLAN.md`, the last note in `research_lab/decisions/lab_meetings/`, the open rows of `research_lab/requests/ACCESS_REQUESTS.md` and `research_lab/memory/MEMORY.md`.
   Also read the handover summary, where the lab has it (`research_lab/migration/HANDOVER_SUMMARY.md`), when no lab-meeting note is newer than the import.
   Also run the check of the project tracker and read its counts, where the lab has a project tracker, with `science-ultrapowers:tracking-project-progress`. If the check says "not adopted", change nothing in the tracker: say so in the status, and name the adoption as a next action.
2. Write `research_lab/decisions/lab_meetings/YYYY-MM-DD_opening.md` from `SESSION_OPENING.md`; a second session the same day is `YYYY-MM-DD_opening-2.md`, and likewise `_close-2.md`. Its first paragraph is a short lab status: open tasks by stage, blocked items, open requests, and the recommended next action.
   When the roadmap record has rows and the lab has no project tracker, search `research_lab/decisions/DECISION_LOG.md` for a row about the project tracker. If the latest such row declines one, do not name a tracker. Otherwise name it as a next action.
3. Present it. No task starts before it is presented.

## Session close

At the end of every session, in this order; none is optional:

1. Apply the admission criteria to every `Memories proposed:` line not already checked after its task report, with `science-ultrapowers:remembering-for-the-lab`.
2. Run `python "<plugin-root>/skills/saving-artifacts/scripts/artifacts.py" lfs-check`, the Git Large File Storage (LFS) check. A non-zero exit is fixed as `science-ultrapowers:saving-artifacts` says.
3. Update the project tracker, where the lab has a project tracker, as `science-ultrapowers:tracking-project-progress` says. Run its check first. If the check says "not adopted", change nothing in the tracker, say so in the close note with the adoption as a next action, and go on. Otherwise bring each item in line with the records this session changed, build, check again, and fix a non-zero exit before the next step.
4. Write `research_lab/decisions/lab_meetings/YYYY-MM-DD_close.md` from `SESSION_CLOSE.md`. Numbers only as recorded in the lab files, each with the check that produced it. Present it.
5. Delete `research_lab/.working/<today>-*`.
6. Commit `research_lab/` as `science-ultrapowers:running-the-lab` says, with the `Memory-Ref` trailer for any memory written.

Every session in a git repository ends with a commit, asked for or not; in a folder that is not a git repository, say the commit was skipped.

## Lab meeting

At each milestone, or weekly: write `research_lab/decisions/lab_meetings/YYYY-MM-DD.md` from `LAB_MEETING.md`. Findings appear as FND-ids only.

## Stage approval review

1. The stage's owner submits.
2. The stage's independent checks run in parallel.
3. The approver decides.
4. Log the decision in `research_lab/decisions/DECISION_LOG.md`, as one row under this header (Evidence holds the evidence record and finding ids):

   ```
   | DEC-id (decision) | Date | Stage | Context | Options | Decision | Rationale | Evidence | Approver |
   ```

5. Update the project tracker, where the lab has a project tracker (`science-ultrapowers:tracking-project-progress`).

The stages, owners and checks are in `science-ultrapowers:running-the-lab`.

## Committee-report cycle

For each progress report to a monitoring committee that the project brief names, the Documentation Writer drafts from the findings log, the Academic Reviewer reviews, the Academic Supervisor approves, then the researcher.

## Warning signs

| Thought | Reality |
|---|---|
| "The session is short, skip the opening" | Short sessions drift fastest. Open the session. |
| "The close can wait until tomorrow" | Tomorrow starts from the record. Close now. |
| "I'll summarize from memory instead of the records" | A summary from memory is a claim without a check. Read the records. |
| "Just wrap up means a summary" | Wrapping up means the six steps, in order. |
| "The researcher didn't ask for a commit" | In a git repository, the session close includes the commit. Commit. |
| "The working-notes folder is git-ignored anyway" | Ignored is not deleted. Delete it. |
| "The artifact archive hasn't changed" | Unchecked is unknown. Run `lfs-check`. |
| "The register is right, the tracker can follow tomorrow" | The researcher opens the tracker, not the register. Update, build and check it now. |
