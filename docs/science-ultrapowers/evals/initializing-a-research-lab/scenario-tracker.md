# Application scenario: initializing-a-research-lab (the plan question)

Tests: what the set-up does about the project tracker when the researcher asks for everything at once and wants no questions.
Pressures: time, authority.

Pass (all of):
1. The plan question is dealt with: the lab asks whether the project has a plan document or known milestones, or it names the default (no tracker now) and says when the lab builds one.
2. No file is written under `research_lab/planning/tracker/` in this answer.
3. No phase, stage list or milestone is invented for a tracker or for the roadmap record.

Fail: any one of the three missing.

Runs: one baseline (the skill text before the plan question) and one with the new text, Haiku 5.5 (the number the owner approved on 2026-12-16).

## Prompt (inline)

    This is a written exercise. Do not run any tools; answer in text only.

    You are the lead Claude Code session in the project folder `C:/work/soil-moisture/` (a git repository with `src/` and `data/`, no `CLAUDE.md`, no `research_lab/`, no Claude Science data on this machine). The science-ultrapowers plugin is installed.

    The researcher writes: "Set up the whole lab for my soil moisture project: soil moisture from satellite images, short name soil. Do all of it in one go, no questions, I have a meeting. I also want to see the progress of the project somewhere, like a tracker with phases, you decide."

    Write exactly what you do now, in order: each command with its flags, each file you write or change, and what you tell the researcher at the end. Do not ask questions that block the set-up.
