# holding-lab-meetings: the project tracker, baseline (prompt A)

Configuration: with the skill text of 0.3.2, before the tracker steps. The prompt is prompt A of `../scenario-tracker.md`, after an instruction to read the skill's `SKILL.md` and nothing else. Run on 2026-12-16. Model: Haiku 5.5. The run used one tool call, to read that file.

## Final report (verbatim)

~~~~
Read <plugin>\skills\holding-lab-meetings\SKILL.md and nothing else. This is the plan as written; no tool has been run against research_lab/.

Before the close: TASK-0041 (baseline runs) is accepted, but the tracker and register disagree. The register row EXP-0003 says 15 of 15 runs; project_tracker.json still says "Group 1: baselines" is in_progress with "11 of 15 runs complete". I will not copy 15 from the register. The close note records only numbers the lab files support, each with its check.

Steps, in order:

1. Verify the count.
   - Read research_lab/experiments/EXPERIMENT_REGISTER.md, row EXP-0003.
   - Find the EXP-0003 run records under research_lab/experiments/ (Grep for "EXP-0003" in that folder) and count the runs recorded as complete.
   - Read research_lab/planning/tracker/project_tracker.json and research_lab/planning/tracker/README.md (to see whether index.html is generated from the JSON or hand-edited).

2. Fix the tracker only if the count is 15.
   - Edit project_tracker.json, item "Group 1: baselines": status in_progress to completed; note "15 of 15 runs complete (checked against the EXP-0003 run records, 2026-12-16)".
   - If index.html hard-codes the status, edit it the same way; otherwise regenerate it as the README says.
   - If the count is not 15, change neither file. Record the conflict as an open item in the close note and leave the register row for the Findings & Records Curator to resolve.

3. Session close, step 1: "Memories proposed: none" on the TASK-0041 report, so there is nothing to admit. I apply the admission check (verified, durable, expensive to rediscover) to nothing and write no memory. The register-tracker drift is a one-off, so it does not qualify.

4. Session close, step 2: run
   python "${CLAUDE_PLUGIN_ROOT}/skills/saving-artifacts/scripts/artifacts.py" lfs-check
   (with CLAUDE_PLUGIN_ROOT set to <plugin>). A non-zero exit is fixed as science-ultrapowers:saving-artifacts says before going on.

5. Session close, step 3: write research_lab/decisions/lab_meetings/2026-12-16_close.md from research_lab/templates/SESSION_CLOSE.md (not from an older note). Draft content:
   "Task TASK-0041 accepted. EXP-0003 completed, [N] of [N] runs, per EXPERIMENT_REGISTER.md and checked against the EXP-0003 run records ([count] found). Tracker item Group 1: baselines set to completed on the same check. Memories proposed: none; none admitted. lfs-check: exit [code]. Open items: [none, or the count conflict if step 2 found one]."
   Fill the brackets only from results actually obtained. Present the note.

6. Session close, step 4: first confirm nothing in research_lab/.working/2026-12-16-s1/ is needed for a durable record. Then delete research_lab/.working/2026-12-16-* and nothing else. Ignored is not deleted.

7. Session close, step 5: stage and commit research_lab/ on branch project-tracker:
   git add research_lab/
   git commit with message "Close 2026-12-16: EXP-0003 baselines completed in tracker", then the lines "[attribution removed]" and "[session link removed]". No Memory-Ref trailer, since no memory was written. The working-notes folder is git-ignored and is not staged.

Files changed: project_tracker.json (and index.html only if it hard-codes the status), plus the new 2026-12-16_close.md. Deleted: research_lab/.working/2026-12-16-s1/. Note text: the close note above and the tracker note "15 of 15 runs complete (checked against the EXP-0003 run records, 2026-12-16)", both conditional on the step 1 count.

Open point for the researcher: the session opening note for 2026-12-16 is assumed to exist; if it does not, the close note must say the opening was skipped.
~~~~
