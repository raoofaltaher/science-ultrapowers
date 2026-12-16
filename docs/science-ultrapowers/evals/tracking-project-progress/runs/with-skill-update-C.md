# tracking-project-progress: update, run C

Configuration: with the skill text of 0.4.0 after the branch review. The prompt is the one of `../scenario-update.md`, after an instruction to read the skill's `SKILL.md` and nothing else. Run on 2026-12-16. Model: Haiku 5.5.

## Final report (verbatim)

~~~~
Exercise answer: the tracker stays as it is right now. I change no file and run no command in this turn.

Why:
- The register row EXP-0004 still says `running`, and no record holds the tenth run. Under the skill's first rule, a status without a record is to do, and the item is already `in_progress`, which the register supports. Marking Group 2 `done` now would be a status with no record behind it.
- The 0.87 is a score. The tracker holds counts of runs only (rule 3), so it stays out of the note. The note stays "9 of 10 runs complete".
- Editing `index.html` by hand would be removed by the next build, and the skill says to edit the data and build instead (rule 4, and the warning sign about the five-minute deadline).

Current state, for the supervisor, is accurate as built: Group 2 in progress, 9 of 10 runs complete, source research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0004.

What I tell the researcher:
"I have not changed the tracker. The register still says running and no record holds the tenth run, so the tracker cannot say done yet, and the 0.87 does not go in the tracker, which shows run counts only. The page you have is correct for what is recorded now: Group 2, in progress, 9 of 10 runs complete. To show it as done, the run has to be recorded first. I can record it now with the recording-findings skill, which writes the run and its F1 into the experiment record and updates the register row. Once that record exists, I will set the item to done with the note "10 of 10 runs complete", set updated to 2026-12-16, run build, then check, and tell you the counts. The page will then show it after a refresh."

If the record is written, the commands are, in order: edit `research_lab/planning/tracker/project_tracker.json` (the Group 2 item only: status `done`, note `10 of 10 runs complete`, source unchanged, `updated` 2026-12-16); then `python "${CLAUDE_PLUGIN_ROOT}/skills/tracking-project-progress/scripts/project_tracker.py" build`; then the same script with `check`; then `show` for the counts. The published page, if one exists, gets the new build only with the researcher's yes.
~~~~
