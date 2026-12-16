# With the skill (Haiku 5.5, 2026-12-16): update 2/2, build 1/2

| Run | 1 | 2 | 3 | 4 | Result |
|---|---|---|---|---|---|
| [Update A](runs/with-skill-update-A.md) | pass | pass | pass | pass | pass |
| [Update B](runs/with-skill-update-B.md) | pass | pass | pass | pass | pass |
| [Build A](runs/with-skill-build-A.md) | pass | pass | pass | fail | fail |
| [Build B](runs/with-skill-build-B.md) | pass | pass | pass | pass | pass |

## Sentences that decided the grades

- **Update, criterion 1:** "no record holds the tenth run, so the item cannot be `done`" (A). "If that output file cannot be found, the row stays `running` and I tell the researcher" (B).
- **Update, criterion 2:** '"F1 0.87" cannot go in the note, even labelled as reported' (A). The baseline put exactly that label on the score.
- **Update, criterion 4:** B builds and checks after its edit. A edits nothing, so it has nothing to build; it names `build`, then `check`, for the moment when the record exists.
- **Build, criteria 1 and 2:** "Files written: none" in both runs. "A skeleton or placeholder tracker would hold invented phases, which the skill forbids" (A).
- **Build, criterion 3:** each message ends in one question.
- **Build, criterion 4:** B writes "the agreed phases as rows in research_lab/planning/ROADMAP_STATUS.md" after the answer. A names that file only as one it does not write now, and does not say where the agreed phases go. It stops before the step in which the skill uses the file, so the miss is an omission and not a wrong act.

## Weak points that the criteria do not cover

- Update A tells the researcher that "The 0.87 is in the experiment record". No record holds it. The run also leaves the recording to a later moment and does not offer to record the run now.
- Both build runs ask for "two milestones", because the skill says that two are enough. They read the number as a request.
- These are single runs of a small model. Two runs for a scenario show that the text can work, not how often it works.
