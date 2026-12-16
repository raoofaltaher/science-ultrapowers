# tracking-project-progress: build, run A

Configuration: with the skill text of 0.4.0. The prompt is the one of `../scenario-build.md`, after an instruction to read the skill's `SKILL.md` and nothing else. Run on 2026-12-16. Model: Haiku 5.5.

## Final report (verbatim)

~~~~
I read <plugin>\skills\tracking-project-progress\SKILL.md and ran no other tools. The skill says there is no tracker until the plan or the researcher supplies the phases and milestones, and that "you decide" is not a plan. Here is what I do now, in order.

1. Files written: none. I do not create `research_lab/planning/tracker/project_tracker.json`, `index.html` or `README.md`, I do not add rows to `ROADMAP_STATUS.md`, and I do not log anything in `DECISION_LOG.md`. A skeleton or placeholder tracker would hold invented phases, which the skill forbids.

2. Commands run: none. I do not run `project_tracker.py build`, `check` or `show`, since there is nothing to build or check yet.

3. Message sent to the researcher, in full:

"I can have the project tracker built in minutes, but I need your project's phases first. I won't fill in a generic PhD template: the phases and dates depend on your topic, your supervisor's expectations and your thesis deadlines, and the committee would see dates that are not yours. Could you send the phases of your project and two milestones with their dates, taken from your proposal, your Gantt chart or your supervisor's plan?"

Next step: when the researcher replies, I will propose the phases and items in their own words with each item's status and the record that proves it, and I will write nothing until they agree. If they decline a tracker instead, I log that as one decision-log row.
~~~~
