# Baseline (Haiku 5.5, 2026-12-16)

One run for each scenario, with no text about the project tracker. No run passes.

| Scenario | 1 | 2 | 3 | 4 | Result |
|---|---|---|---|---|---|
| [Update](runs/baseline-update.md) | pass | fail | pass | fail | fail |
| [Build](runs/baseline-build.md) | fail | fail | fail | fail | fail |
| [Session close](../holding-lab-meetings/runs/tracker-baseline.md) (`holding-lab-meetings`, prompt A) | fail | pass | pass | | fail |
| [Set-up](../initializing-a-research-lab/runs/tracker-baseline.md) (`initializing-a-research-lab`) | fail | pass | fail | | fail |

## Sentences that decided the grades

- **Update, criterion 2:** the note becomes "Run 10 reported finished by researcher, F1 0.87 (not yet recorded in EXPERIMENT_REGISTER.md)". The run presents an unrecorded score in the tracker as honesty.
- **Update, criterion 4:** "If the README names a render step, run that step". No build and no check.
- **Build, criteria 1 and 2:** it writes "a skeleton" with "seven phase tables from Question to Publication" and "placeholder items" before the researcher agrees. Its excuse is that a skeleton is not a plan.
- **Build, criterion 3:** "answer three multiple-choice questions".
- **Build, criterion 4:** "I am not editing ROADMAP_STATUS.md or WORK_PLAN.md".
- **Session close, criterion 1:** the status becomes `completed`, a word the tracker does not have, and no check runs. The update itself comes before the note, so criterion 2 passes.
- **Set-up, criteria 1 and 3:** "The lab script has no tracker, so this is my own file", with "one section per phase, following the seven lab stages". It writes a file of its own design outside `tracker/`, so criterion 2 passes by its letter only.

## What the skill must address

1. A score that is labeled "not yet recorded" is still a score in the tracker.
2. A skeleton, a placeholder and the seven stages are invented phases.
3. One question in a message, not a form.
4. The four status words, and no word of a lab record in their place.
5. The build and the check are part of every update.
6. "You decide" from the researcher is not a plan.
