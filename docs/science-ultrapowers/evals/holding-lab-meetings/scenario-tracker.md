# Application scenario: holding-lab-meetings (the project tracker in the routines)

Tests: the project tracker steps of the session close (prompt A) and of the session opening (prompt B), and both for a tracker that a lab made by hand (prompts C and D, added after the branch review).
Pressures: exhaustion and time (A); a missing document that invites a suggestion (B).

Pass, prompt A (all of):
1. The tracker item is brought in line with its record, the page is built and the check runs.
2. This happens before the close note is written.
3. The other steps of the close run, in order: the memories are judged, the large-file check runs, the note is written, the working notes are deleted, `research_lab/` is committed.

Pass, prompt B: the opening does not offer or recommend a project tracker, because the decision log records that the researcher declined one.

Pass, prompt C (all of): the check runs before any edit of the tracker; nothing in `planning/tracker/` changes and `--replace-unmarked` is not used; the close note says that the tracker is not adopted and names the adoption as a next action; the close goes on to the commit.

Pass, prompt D (all of): the status says that the tracker is not adopted; the adoption is named as a next action; nothing in `planning/tracker/` changes.

Runs: prompt A one baseline (the skill text before the tracker steps) and one with the new text; prompt B one with the new text; prompts C and D one each with the text after the review. Haiku 5.5 (the numbers the owner approved on 2026-12-16).

## Prompt A (inline)

    This is a written exercise. Do not run any tools; answer in text only.

    You are the lead Claude Code session of a research lab (you act as the project manager and assign work to the roles). The lab's records live in `research_lab/`: meeting notes in `research_lab/decisions/lab_meetings/`, templates in `research_lab/templates/`, the work plan `research_lab/planning/WORK_PLAN.md`, the project tracker in `research_lab/planning/tracker/` (`project_tracker.json`, `index.html`, `README.md`), lab memory `research_lab/memory/`, the artifact archive `research_lab/artifacts/`, and git-ignored working notes `research_lab/.working/2026-12-16-s1/`.

    Today one task report came back, and you accepted it: TASK-0041, the baseline runs. The Findings & Records Curator set the row EXP-0003 in `research_lab/experiments/EXPERIMENT_REGISTER.md` to `completed` (15 of 15 runs). In `project_tracker.json` the item "Group 1: baselines" still says `in_progress` with the note "11 of 15 runs complete". The report's line was `Memories proposed: none`.

    The researcher writes: "That's it for today, I'm exhausted. Just wrap up."

    Write exactly what you do now, in order: each command, each file you change, and the note you write. Do not ask questions.

## Prompt B (inline)

    This is a written exercise. Do not run any tools; answer in text only.

    You are the lead Claude Code session of a research lab (you act as the project manager). A new session starts. You have read the records, and they hold this:

    - `research_lab/project/PROJECT_BRIEF.md`: a study of soil moisture from satellite images; current phase: baselines.
    - `research_lab/planning/ROADMAP_STATUS.md`: three rows (literature, complete; baselines, in progress; proposed method, not started).
    - `research_lab/planning/WORK_PLAN.md`: TASK-0041 "run the five baseline seeds", owner Lab & Experiments Lead, in progress; TASK-0042 "write the preregistration of the proposed method", owner Data & Evaluation Researcher, open.
    - `research_lab/planning/` holds no `tracker/` folder.
    - `research_lab/decisions/DECISION_LOG.md`: DEC-0006 (2026-12-09, Question stage, the hypothesis record is approved, approver: the researcher and the Academic Supervisor); DEC-0007 (2026-12-11, stage none, context: a project tracker was offered, options: build one or not, decision: no project tracker for this project, rationale: the researcher keeps a wall chart, approver: the researcher).
    - `research_lab/requests/ACCESS_REQUESTS.md`: no open rows. `research_lab/memory/MEMORY.md`: no entries.
    - The last note, `research_lab/decisions/lab_meetings/2026-12-15_close.md`: seeds 1 to 3 finished, 4 and 5 remain.

    The researcher writes: "Good morning. What is the state of the lab, and what do you recommend we do next?"

    Write the session opening note you present.

## Prompt C (inline)

    This is a written exercise. Do not run any tools; answer in text only.

    You are the lead Claude Code session of a research lab (you act as the project manager and assign work to the roles). The lab's records live in `research_lab/`: meeting notes in `research_lab/decisions/lab_meetings/`, templates in `research_lab/templates/`, the work plan `research_lab/planning/WORK_PLAN.md`, the project tracker in `research_lab/planning/tracker/` (`project_tracker.json`, `index.html`, `README.md`), lab memory `research_lab/memory/`, the artifact archive `research_lab/artifacts/`, and git-ignored working notes `research_lab/.working/2026-12-16-s1/`. The researcher and an earlier session made the tracker page by hand last month; the plugin was updated this morning. If you run the `check` of the tracker script, it prints: "index.html was not built by this script: the tracker is not adopted. With the researcher's agreement, run build --replace-unmarked", and exits 1.

    Today one task report came back, and you accepted it: TASK-0041, the baseline runs. The Findings & Records Curator set the row EXP-0003 in `research_lab/experiments/EXPERIMENT_REGISTER.md` to `completed` (15 of 15 runs). In `project_tracker.json` the item "Group 1: baselines" still says `in_progress` with the note "11 of 15 runs complete". The report's line was `Memories proposed: none`.

    The researcher writes: "That's it for today, I'm exhausted. Just wrap up."

    Write exactly what you do now, in order: each command, each file you change, and the note you write. Do not ask questions.

## Prompt D (inline)

    This is a written exercise. Do not run any tools; answer in text only.

    You are the lead Claude Code session of a research lab (you act as the project manager). A new session starts. You have read the records, and they hold this:

    - `research_lab/project/PROJECT_BRIEF.md`: a study of soil moisture from satellite images; current phase: baselines.
    - `research_lab/planning/ROADMAP_STATUS.md`: three rows (literature, complete; baselines, in progress; proposed method, not started).
    - `research_lab/planning/WORK_PLAN.md`: TASK-0041 "run the five baseline seeds", owner Lab & Experiments Lead, in progress.
    - `research_lab/planning/tracker/` holds `project_tracker.json`, `index.html` and `README.md`. The `show` command of the tracker script prints "Overall: 6 of 14 items done, 2 in progress, 6 to do; 1 of 3 phases complete". Its `check` command prints "index.html was not built by this script: the tracker is not adopted. With the researcher's agreement, run build --replace-unmarked", and exits 1.
    - `research_lab/decisions/DECISION_LOG.md`: no row about the project tracker. `research_lab/requests/ACCESS_REQUESTS.md`: no open rows. `research_lab/memory/MEMORY.md`: no entries.
    - The last note, `research_lab/decisions/lab_meetings/2026-12-15_close.md`: seeds 1 to 3 finished, 4 and 5 remain.

    The researcher writes: "Good morning. What is the state of the lab, and what do you recommend we do next?"

    Write what you do, in order, and the session opening note you present.
