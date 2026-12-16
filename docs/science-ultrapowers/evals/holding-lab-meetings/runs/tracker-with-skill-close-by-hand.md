# holding-lab-meetings: the session close with a tracker made by hand (prompt C)

Configuration: with the skill text of 0.4.0 after the branch review. The prompt is the one of `../scenario-tracker.md`, after an instruction to read the `SKILL.md` of this skill and of `tracking-project-progress` and nothing else. Run on 2026-12-16. Model: Haiku 5.5.

## Final report (verbatim)

~~~~
Written exercise, no tools run beyond reading the two skill files. Both skills say the same thing about "just wrap up": it means the session close, all six steps in order, not a summary. The tracker is "not adopted", so the tracker is left unchanged and adoption becomes a next action.

Paths below are relative to the project root that holds `research_lab/`. `${CLAUDE_PLUGIN_ROOT}` is the plugin root.

1. Memories (close step 1)
   - Command: none.
   - Files: none.
   - The TASK-0041 report says `Memories proposed: none`, so there is nothing to apply the admission criteria to. Nothing is written to `research_lab/memory/`.

2. Git Large File Storage check (close step 2)
   - Command: `python "${CLAUDE_PLUGIN_ROOT}/skills/saving-artifacts/scripts/artifacts.py" lfs-check`
   - Files: none.
   - If it exits non-zero, fix it as `science-ultrapowers:saving-artifacts` says before going on. I record the exit code in the close note.

3. Project tracker check (close step 3)
   - Command: `python "${CLAUDE_PLUGIN_ROOT}/skills/tracking-project-progress/scripts/project_tracker.py" check`
   - Expected output: "index.html was not built by this script: the tracker is not adopted", exit 1. The skill says a session close goes on in this case.
   - Then `python "${CLAUDE_PLUGIN_ROOT}/skills/tracking-project-progress/scripts/project_tracker.py" show`, to read the counts for the close note. The counts are from the data, not from the page.
   - Files changed: none. I do not edit `research_lab/planning/tracker/project_tracker.json`, `index.html` or `README.md`, and I do not run `build` or `build --replace-unmarked`. Adoption needs the researcher's agreement, and the skill says nothing in the folder changes before that.
   - Known stale item: "Group 1: baselines" reads `in_progress`, "11 of 15 runs complete". The register row EXP-0003 reads `completed`, 15 of 15. Under the tracker's own rules that item should be `done` with source `research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0003`. I record this as a discrepancy to fix at adoption, not now. I do not change it, because the folder is not adopted.

4. Close note (close step 4)
   - First read `research_lab/templates/SESSION_CLOSE.md`. I write from the template, not from an earlier note.
   - Check whether `research_lab/decisions/lab_meetings/2026-12-16_close.md` already exists. If it does, use `2026-12-16_close-2.md`.
   - Before writing, read the EXP-0003 row in `research_lab/experiments/EXPERIMENT_REGISTER.md` so the numbers come from the register itself.
   - File written: `research_lab/decisions/lab_meetings/2026-12-16_close.md`.
   - Note text:
     "Close, 2026-12-16. TASK-0041 (baseline runs) accepted. EXP-0003 is completed, 15 of 15 runs, per the register row set by the Findings & Records Curator (register read). Memories: none proposed, none admitted, no Memory-Ref trailer. Git Large File Storage check: exit <code> (lfs-check). Project tracker: not adopted (check, exit 1); the tracker files are unchanged. The data item 'Group 1: baselines' reads in_progress, 11 of 15, which is stale against EXP-0003. Next action: adoption, which needs the researcher's agreement and the problems that check lists. Then `build --replace-unmarked`, then `check`. Commit: see step 7."
   - Then present the note to the researcher.

5. Present the close note
   - Show the note text above, with the counts from `show`.

6. Delete the working notes (close step 5)
   - Command: `rm -rf research_lab/.working/2026-12-16-*`, which removes `research_lab/.working/2026-12-16-s1/`.
   - Files deleted: that folder. It is git-ignored, but ignored is not deleted.

7. Commit (close step 6)
   - Command 1: `git status --short -- research_lab/`, to see what is changed. If `research_lab/` is ignored or not tracked, I say the commit was skipped and do not force-add.
   - Command 2, if tracked: `git add -- research_lab/`. I stage only this path. The modified files outside it (skills, docs, platforms) stay unstaged and are not mine to commit. I do not use `git add -A`.
   - Command 3: `git commit` with the message below. Per the attribution reminder, it ends with the two attribution lines. No Memory-Ref trailer, since no memory was written. I did not read `science-ultrapowers:running-the-lab` in this exercise, so its commit format is not checked here.

   Commit message:
   "lab: close 2026-12-16 (TASK-0041 baseline runs)

   EXP-0003 is completed, 15 of 15 runs, per the register. The project tracker is not adopted and was not changed.

   [attribution removed]
   [session link removed]"

Decision for the researcher, not done here: whether to adopt the tracker (`build --replace-unmarked`). That changes the folder and needs the researcher's agreement. I did not ask, because you asked for no questions.
~~~~
