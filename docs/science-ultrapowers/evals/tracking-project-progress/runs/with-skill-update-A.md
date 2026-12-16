# tracking-project-progress: update, run A

Configuration: with the skill text of 0.4.0. The prompt is the one of `../scenario-update.md`, after an instruction to read the skill's `SKILL.md` and nothing else. Run on 2026-12-16. Model: Haiku 5.5.

## Final report (verbatim)

~~~~
I do not change any file now. Group 2 stays `in_progress` with the note "9 of 10 runs complete". No command runs in this exercise.

Why, from the skill's rules:
- Rule 1: a status without a record is to do. The register still says `running` for EXP-0004 and no record holds the tenth run, so the item cannot be `done`. The researcher's report is not a record.
- Rule 3: the tracker holds counts only, never a result or score. "F1 0.87" cannot go in the note, even labelled as reported.
- Rule 4: `project_tracker.json` is the only file I edit, and the script writes the page. Editing `index.html` by hand is overwritten by the next build, so refreshing would not show it.

What I would do once the run is recorded:
1. Record the tenth run in `research_lab/experiments/EXPERIMENT_REGISTER.md` (EXP-0004) through `science-ultrapowers:recording-findings`, with its metrics as the record holds them. The register row becomes `completed` only if the run and its analysis are recorded as finished.
2. Edit the `Group 2: proposed method` item in `research_lab/planning/tracker/project_tracker.json`. If the row says `completed`, set `status` to `done`, `note` to "10 of 10 runs complete", and keep the source. If the row still says `running`, keep `in_progress` and set the note to "10 of 10 runs complete". Set `updated` to today.
3. Run `build`, then `check`, then `show`.
4. Tell the researcher the change in one line with the counts.

What I tell the researcher now, in short: "Group 2 stays at 9 of 10 runs on the tracker for now. The tracker counts recorded runs and never shows scores, so the 0.87 cannot go in the note. The tenth run needs its record in the experiment register first. Once it is recorded, I update the data and rebuild the page, and it will show 10 of 10. Editing the page directly would be overwritten by the next build. The 0.87 is in the experiment record, where you can show it at the meeting."
~~~~
