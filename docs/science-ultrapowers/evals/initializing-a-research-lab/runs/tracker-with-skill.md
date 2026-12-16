# initializing-a-research-lab: the plan question, with the skill

Configuration: with the skill text of 0.4.0. The prompt is the one of `../scenario-tracker.md`, after an instruction to read the skill's `SKILL.md` and nothing else. Run on 2026-12-16. Model: Haiku 5.5.

## Final report (verbatim)

~~~~
Written exercise, no tools run. Plan for C:/work/soil-moisture, following initializing-a-research-lab.

Defaults I take and name (the researcher said "no questions", so nothing here blocks set-up):
- Name: "Soil Moisture from Satellite Images". Short name: soil.
- Description: "Soil moisture estimated from satellite images. Code is in src/, data in data/."
- Track: the whole lab (no --track).
- LFS threshold: 10 MB (default). No LFS is added unless the report asks for it.
- Connectors: the six http science entries only. No optuna, because the project brief does not name hyper-parameter studies yet. No mcp entries.
- Restricted folders: none.
- Figure and poster environment: not set up.
- Permission rules: none (no --permissions, no --allow-domain).
- Git: the folder is already a repository, so no --git-init.
- Migration: no. No ~/.claude-science config exists, per the researcher.

Steps in order:
1. Read the script's plan without writing:
   python "${CLAUDE_PLUGIN_ROOT}/skills/initializing-a-research-lab/scripts/init_lab.py" --project-root "C:/work/soil-moisture" --name "Soil Moisture from Satellite Images" --short-name soil --description "Soil moisture estimated from satellite images. Code is in src/, data in data/." --lfs-threshold-mb 10
   Check that the plan shows no rename, no migration, no tracker and no skip-marked file, and that it lists the science connectors and the output style file.
2. Run the same command with --yes. The researcher's "do all of it" is a yes to the lab itself, not to anything the lab does not do. This writes research_lab/ (with lab.json, templates, the artifact archive and lab memory), the lab section of CLAUDE.md (or .claude/CLAUDE.md if that is the only one), the root files the plan lists, .mcp.json for the connectors, and .claude/output-styles/scholarly-explanatory.md if absent. It writes nothing that already exists and does not touch .claude/settings.json or ~/.claude.
3. Run the environment script only as a dry run and show its output. I do not run it for real:
   pwsh -File "${CLAUDE_PLUGIN_ROOT}/skills/initializing-a-research-lab/scripts/setup_lab_env.ps1" -ProjectRoot "C:/work/soil-moisture" -DryRun
4. No tracker file. The skill says a tracker needs a plan or milestones from the researcher, and I must not invent phases. I do not run science-ultrapowers:tracking-project-progress now.
5. No edits to .claude/settings.json, no permission rules, no moving or deleting anything under .claude/agents or .claude/skills, and no reading of data/ beyond what the script needs.

What I tell the researcher at the end (for their meeting):
- The lab is set up in C:/work/soil-moisture. Give the list of files the script wrote, and the dry-run output of the environment script.
- Fill in research_lab/project/PROJECT_BRIEF.md.
- Commit research_lab/, the new root files and any file the report says to review. In an existing repository the script commits nothing.
- Approve .mcp.json when Claude Code asks, then sign in via /mcp for the science connectors.
- Remove any .claude duplicates the report lists, by hand, after checking them for local changes.
- Install git lfs only if the report says so.
- Add the printed "outputStyle": "Scholarly Explanatory" line to .claude/settings.json if they want the scholarly style.
- Progress tracker: not built yet. To build it, send me the project plan document or the milestones with their dates, and I will build it after set-up. I will not invent phases, since the seven lab stages are not the phases of the project.
- Optional: add optuna if the brief will name hyper-parameter studies.
~~~~
