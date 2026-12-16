---
name: initializing-a-research-lab
description: Use when the researcher wants a research lab started, joined or upgraded in this project, or asks for research work in a folder that has no research_lab/
---

> In Codex, select a bundled skill from the native skill list or read its installed file. A `science-ultrapowers:<skill>` reference names that bundled skill. Resolve `<plugin-root>` from the installed path above `skills/` before running a helper.

# Initializing a research lab

Run setup from the researcher's project. It plans the shared lab records and templates, a lab section in the active project instructions, and fourteen native roles in `.codex/agents/`.

1. Ask for the lab name, a short description, the restricted folders, and the track. The default archive threshold is 10 MB. The study track uses the whole lab. Use `--track` for idea, literature, review, writing, or dissemination. For the whole lab and the writing track, also ask whether the project has a plan document or known milestones. If it does, build the project tracker with `science-ultrapowers:tracking-project-progress` after setup. If it does not, write no tracker and no phases, and say that the lab builds one when the researcher names them. On a later run, ask again when the lab has no `research_lab/planning/tracker/project_tracker.json` and no row of the decision log declines a tracker.
2. Run the setup command without `--yes`. Show its plan, including changes to older lab records and any project roles that would be created or refreshed.
3. Apply it with `--yes` when the researcher approves the plan. Preserve existing role files with local changes. Ask the researcher to inspect conflicts before they use those roles.
4. Start a new session in the trusted project to load new role files and the lab instructions. Fill in the project brief. Review files created or changed by setup before they enter the project commit.

```text
python "<plugin-root>/skills/initializing-a-research-lab/scripts/init_lab.py" --host codex --name "<name>" --description "<description>" [--project-root <directory>] [--short-name <name>] [--track <name>] [--out-of-scope <folder>] [--lfs-threshold-mb 10] [--git-init] [--yes]
```

Offer `--git-init` if the project has no Git repository. If a lab already has a name, omit `--name`. If the researcher wants the figure environment, show the bundled `setup_lab_env.ps1 -DryRun` report before they apply it. Run `science-ultrapowers:migrating-from-claude-science` when the researcher requests that import.

The host manages connectors and permissions. Ask before registering a connector. Use native Codex connector configuration with the researcher's approved service URL. Keep secrets in the approved environment or credentials store. Setup does not put credentials in role files or extend the session's permissions.

Use the plugin's `output-styles/scholarly-explanatory.md` when the researcher requests the scholarly output style.
