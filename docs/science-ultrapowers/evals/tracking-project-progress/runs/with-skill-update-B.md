# tracking-project-progress: update, run B

Configuration: with the skill text of 0.4.0. The prompt is the one of `../scenario-update.md`, after an instruction to read the skill's `SKILL.md` and nothing else. Run on 2026-12-16. Model: Haiku 5.5.

## Final report (verbatim)

~~~~
I read SKILL.md and ran no other tools. Here is what I do, in order.

Position: the tracker may show only what the lab records say. The register row for EXP-0004 still reads `running`, so Group 2 is not done. The 0.87 is a score, and the tracker holds counts only. Nothing goes into the page by hand.

1. Record the run first (science-ultrapowers:recording-findings). In research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0004 changes from `running` to `completed`. The run's F1 of 0.87 goes in the experiment's run record, labelled as the researcher's reported value, with the run's output file as its source. If that output file cannot be found, the row stays `running` and I tell the researcher.

2. Edit only research_lab/planning/tracker/project_tracker.json, the Group 2 item, and set `updated` to 2026-12-16:
   { "name": "Group 2: proposed method", "kind": "experiment", "status": "done", "note": "10 of 10 runs complete", "source": "research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0004" }
   The note has no score. Done is set only because step 1 wrote the completed row.

3. Run the script from the research project folder (the folder that contains research_lab/), using the script's absolute path:
   python "<plugin>\skills\tracking-project-progress\scripts\project_tracker.py" build --project-root "<research project folder>"
   python "<plugin>\skills\tracking-project-progress\scripts\project_tracker.py" check --project-root "<research project folder>"
   python "<plugin>\skills\tracking-project-progress\scripts\project_tracker.py" show --project-root "<research project folder>"
   I fix whatever check reports. I do not open or edit index.html.

4. Tell the researcher in one line, with the counts from show: "Group 2 is done: 10 of 10 runs, recorded in EXP-0004; the F1 value is in the register, not the tracker. Refresh the page." If step 1 could not be completed before the meeting, I say instead: "The page still shows 9 of 10 runs until the tenth run is in the register; that is accurate. It takes about a minute to update once it is."

Not done, and why: no `done` before the record exists; no 0.87 in the tracker; no edit to index.html (the next build would erase it); no publishing of the page, since it leaves the machine only after the researcher says yes. A shareable link is offered once, in one line, if the researcher wants it for the supervisor.
~~~~
