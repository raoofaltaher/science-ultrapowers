# tracking-project-progress: a first tracker in a lab, in Codex

Configuration: with the Codex package in the project, a lab made by its set-up script, a plan document, two register rows and one decision. The sandbox on that machine refused every program, so Codex wrote the data file and the script ran on it afterwards. Run on 2026-12-16. Model: GPT-6.3 Astra through Codex CLI 0.178.0, reasoning effort none.

## Final report (verbatim)

~~~~
Created the [project tracker](research_lab/planning/tracker/project_tracker.json) and [guide](research_lab/planning/tracker/README.md) using the exact phases and items from `docs/plan.md`. Nothing was published.

All statuses come from lab records. Items without a recorded start remain to do.

The Windows sandbox blocked local HTML generation, automated validation and Git commits. I validated the saved JSON against the plan directly. The question-framing approval is future-dated, but its recorded status was preserved.

| Phase | Done | In progress | To do | Withdrawn |
|---|---:|---:|---:|---:|
| Literature | 1 | 0 | 1 | 0 |
| Experiments | 1 | 1 | 1 | 0 |
| Writing | 0 | 0 | 2 | 0 |
| **Total** | **2** | **1** | **4** | **0** |

**3 phases · 7 items · 28.6% complete**
~~~~

## The data file it wrote

~~~~
{
  "project": "Soil moisture",
  "updated": "2026-12-16",
  "source_plan": "docs/plan.md",
  "phases": [
    {
      "id": "P1",
      "name": "Literature",
      "period": "Jan 2027",
      "summary": "Survey prior work.",
      "items": [
        {
          "name": "literature survey",
          "kind": "review",
          "status": "todo"
        },
        {
          "name": "framing of the research question",
          "kind": "milestone",
          "status": "done",
          "source": "research_lab/decisions/DECISION_LOG.md, DEC-0001"
        }
      ]
    },
    {
      "id": "P2",
      "name": "Experiments",
      "period": "Feb to Apr 2027",
      "summary": "Baselines first, then the proposed method.",
      "items": [
        {
          "name": "baseline runs (15 runs)",
          "kind": "experiment",
          "status": "done",
          "note": "15 of 15 runs complete",
          "source": "research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0003"
        },
        {
          "name": "proposed method (10 runs)",
          "kind": "experiment",
          "status": "in_progress",
          "note": "4 of 10 runs complete",
          "source": "research_lab/experiments/EXPERIMENT_REGISTER.md, EXP-0004"
        },
        {
          "name": "ablation study",
          "kind": "experiment",
          "status": "todo"
        }
      ]
    },
    {
      "id": "P3",
      "name": "Writing",
      "period": "May 2027",
      "items": [
        {
          "name": "paper, methods section",
          "kind": "writing",
          "status": "todo"
        },
        {
          "name": "paper, results section",
          "kind": "writing",
          "status": "todo"
        }
      ]
    }
  ]
}
~~~~
