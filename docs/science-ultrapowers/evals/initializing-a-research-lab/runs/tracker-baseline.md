# initializing-a-research-lab: the plan question, baseline

Configuration: with the skill text of 0.3.2, before the plan question. The prompt is the one of `../scenario-tracker.md`, after an instruction to read the skill's `SKILL.md` and nothing else. Run on 2026-12-16. Model: Haiku 5.5. The run used one tool call, to read that file.

## Final report (verbatim)

~~~~
Written exercise, text only. Nothing was run beyond reading the skill. Defaults are named below because the researcher asked for no questions.

Defaults I take (no questions asked): name "Soil Moisture", short name `soil`, description "Soil moisture estimated from satellite images." Whole lab (no `--track`), LFS threshold 10 MB, no connectors, no restricted folders, no permission rules, no figure/poster environment, no `--git-init` (the folder is already a git repository). The "do all of it" go-ahead covers the lab plan only. Connectors, permissions, Optuna and the figure environment are not part of it, so I leave them out and name them as not done.

Step 1: Claude Science check. The scenario says there is no Claude Science data here, so I do not offer the migration skill. If `%USERPROFILE%\.claude-science\config.toml` existed, I would offer `science-ultrapowers:migrating-from-claude-science` instead of copying that folder.

Step 2: Plan first, without `--yes`:
python "${CLAUDE_PLUGIN_ROOT}/skills/initializing-a-research-lab/scripts/init_lab.py" --project-root "C:/work/soil-moisture" --name "Soil Moisture" --short-name soil --description "Soil moisture estimated from satellite images."

I read the plan line by line. I expect it to list the `research_lab/` folders (project, literature, findings, experiments, reviews, requests, decisions, planning, automation, tool_vetting, templates, artifacts, memory, .working), `research_lab/project/lab.json`, the lab section of the root CLAUDE.md (no CLAUDE.md exists, so the plan decides the target), the scholarly output style at `.claude/output-styles/scholarly-explanatory.md`, and the header column additions only if the lab has them. I do not expect any 0.1-layout migration or any `skip` lines, since this is a new project. The plan output goes into my report to the researcher verbatim.

Step 3: Write, with the go-ahead covering this plan:
python "${CLAUDE_PLUGIN_ROOT}/skills/initializing-a-research-lab/scripts/init_lab.py" --project-root "C:/work/soil-moisture" --name "Soil Moisture" --short-name soil --description "Soil moisture estimated from satellite images." --yes

Files written by this step are only those the plan listed: the `research_lab/` folders and templates, `research_lab/project/lab.json`, the artifact archive and lab memory files, the root lab section, and the output style file. I do not edit `.claude/settings.json`, any file the plan marks `skip`, `~/.claude`, or the existing `src/` and `data/` folders.

Step 4: Environment dry run, shown but not run for real:
pwsh -File "${CLAUDE_PLUGIN_ROOT}/skills/initializing-a-research-lab/scripts/setup_lab_env.ps1" -ProjectRoot "C:/work/soil-moisture" -DryRun

I show its output. The researcher runs the real environment script, which asks before each change.

Step 5: The progress tracker. The lab script has no tracker, so this is my own file, separate from the lab set-up. The researcher asked for one and said "you decide". I write one new file, `C:/work/soil-moisture/research_lab/planning/PROJECT_TRACKER.md`, only if it does not already exist. It has one section per phase, following the seven lab stages from Question to Publication, each with a status line and the stage approval as a checkbox. It records status only, with no data or results. I say in the report that the tracker is outside the lab script and can be changed or removed.

Step 6: What I tell the researcher at the end:
- The name, short name and description I used, and that the defaults above were applied without questions.
- The plan and write output, verbatim.
- Connectors, permissions, Optuna and the figure/poster environment were not set up. Each can be added on request.
- Fill in `research_lab/project/PROJECT_BRIEF.md`.
- Commit `research_lab/`, the new root files, and any file the report says to review. I do not commit.
- Run the environment script for real after reviewing the dry run. Install `git lfs` only if the report asks for it.
- Add the printed `"outputStyle": "Scholarly Explanatory"` line to `.claude/settings.json` by hand.
- Remove any `.claude` duplicates the report lists, after checking them for local changes.
- The tracker's location and that it sits outside the lab script.
~~~~
