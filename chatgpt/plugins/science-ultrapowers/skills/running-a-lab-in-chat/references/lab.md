# Lab roles, stage approvals and task records

Use these lab rules with the files and reviewers available to the researcher. The chat entry skill governs how to handle missing capabilities and records.

## Roster

| Role | Agent | Owns |
|---|---|---|
| Principal Researcher (you) | the researcher | Full texts, exception approvals, final release |
| Research Project Manager | `research-project-manager` | Work plan, stage approvals, risks, decisions |
| Academic Supervisor | `academic-supervisor` | Direction, approvals, integrity |
| Literature Researcher | `literature-researcher` | Search, evidence records, source table |
| Methods & Innovation Researcher | `methods-innovation-researcher` | Hypotheses, method math |
| Data & Evaluation Researcher | `data-evaluation-researcher` | Data validity, evaluation, statistics |
| Lab & Experiments Lead | `lab-experiments-lead` | Runs, reproducibility, compute |
| Findings & Records Curator | `findings-records-curator` | Findings log, key results table |
| Documentation Writer | `documentation-writer` | Docs, model cards, datasheets |
| Academic Paper Author | `academic-paper-author` | Manuscripts, claim-evidence maps |
| Academic Reviewer | `academic-reviewer` | Internal review |
| Scientific Peer Reviewer | `scientific-peer-reviewer` | Referee-style review |
| Citation & Reference Auditor | `citation-reference-auditor` | Citation audits, retraction checks |
| Research Engineer | `research-engineer` | Code changes with tests |
| Decision Systems Specialist | `decision-systems-specialist` | The Jev layer |

Use the role IDs in task and review assignments.

## Stages and stage approvals

| Stage | Approved when | Owner | Independent checks | Approver |
|---|---|---|---|---|
| **Question** | The question document is approved by the researcher, then by the Academic Supervisor. It is the hypothesis record: research question (RQ) link, falsifiable prediction, prior-work evidence records, contribution relative to prior work, and the fields for background, H0, H1, population and unit of analysis, operationalized variables, what counts as an answer, scope and exclusions, open questions for the survey. No outcome is loaded, computed, fitted or plotted before the framing is approved. When runnability is unknown, a pilot and feasibility study is offered (`science-ultrapowers:establishing-feasibility-first`); only the researcher enters and leaves it | Methods (+ Literature) | Citation & Reference Auditor cleared; Academic Reviewer | Supervisor |
| **Literature** | Search plan, search logs, Preferred Reporting Items for Systematic reviews and Meta-Analyses (PRISMA) 2020 counts, evidence records and source table rows exist; the evidence records hold methods, confounds, prior effect sizes and the relation to prior work (replication, extension, new population or novel) | Literature | Citation & Reference Auditor cleared; Academic Reviewer | Supervisor |
| **Preregistration** | The protocol holds items 1 to 15 of the template (hypothesis, design, metrics, seeds, test, stopping rules, splits, compute budget and the design-validation items). Every configuration has run once or is within about ten times a measured point; otherwise a pilot and feasibility study comes first. After the three approvals (test-hygiene review, design review, Supervisor) the lead session registers the protocol at commit in `research_lab/experiments/preregistrations/` (`science-ultrapowers:preregistering-the-protocol`) and logs its hash in `DECISION_LOG.md` | Experiments + Data & Evaluation + Methods | Data & Evaluation test-hygiene review; Scientific Peer Reviewer design review; Citation & Reference Auditor cleared where the artifact cites sources | Supervisor |
| **Execution** | Every run is registered with commit, config hash, seeds, environment, artifacts and deviations. The environment is pinned, one seed is recorded, raw inputs are read-only with their checksums in the register's `Input checksums` field, and the baseline reproduces before new work | Experiments (+ Engineer) | Reproducibility checklist; code review by a non-author; protocol-adherence review (`PROTOCOL_ADHERENCE_REVIEW.md`) by the Data & Evaluation Researcher, never the author | Research Project Manager |
| **Results** | The registration check is clear and saved as an artifact. The analysis against the registered protocol (effect sizes, confidence intervals, tests) is recorded in findings log rows, each with its basis. The claim rows of `science-ultrapowers:recording-findings` hold: a null needs an interval; a model needs a held-out metric used once; "reproduces" means re-run from raw inputs with the seed; confirmatory needs a clear registration check. An anomaly goes through `science-ultrapowers:investigating-anomalous-results` (binding rule `NO ADJUSTMENT WITHOUT ROOT CAUSE FIRST`) | Data & Evaluation | Curator re-verification; Scientific Peer Reviewer adversarial review over the ten critical-appraisal domains; Citation & Reference Auditor cleared where the artifact cites sources | Supervisor |
| **Reporting** | Docs, model cards and datasheets are updated from the findings log and the source table, and the archive manifest (`ARCHIVE_MANIFEST.md`) is started | Documentation Writer | Curator (numbers); Citation & Reference Auditor (citations); Academic Reviewer | Research Project Manager |
| **Publication** | A manuscript or thesis chapter is ready to leave the lab: confirmatory and exploratory results are labeled, every deviation is listed, intervals are reported, no causal wording comes from observational data, nothing generalizes past the sample, and `ARCHIVE_MANIFEST.md` is complete | Paper Author | Citation & Reference Auditor full audit + retraction check; Academic Reviewer; Scientific Peer Reviewer referee report + author response; adversarial review | Supervisor, then the researcher |

Independent checks run in parallel; log each stage approval in `DECISION_LOG.md`. Order of reviews: the protocol-adherence review runs before the rigor review (the code review of Execution, the adversarial review of Results).

**Tracks.** A track enters this lifecycle at the stage that fits what the researcher holds; the study track is this skill. `science-ultrapowers:framing-a-research-question` starts from an idea and exits at the Question approval, to the study track or to a pilot and feasibility study. `science-ultrapowers:synthesizing-the-literature` starts from a topic and runs the Literature stage. `science-ultrapowers:reviewing-a-manuscript` starts from a manuscript and exits with a report in `reviews/reports/`. `science-ultrapowers:writing-for-publication` starts from the records and exits at the Publication approval. `science-ultrapowers:presenting-research` starts from findings and exits with a deck or a figure.

## Task assignment

Every assignment uses this block, quoted in full.

```
TASK <TASK-id> | Stage <name> | Owner <role> | Reviewer <role> | Due <date>
Objective: <one sentence>
Inputs: <files / artifact ids / DOIs / EXP-ids>
Deliverables: <files with paths>
Completion criteria: <checkable bullets>
Restricted folders: <folders the project brief marks restricted, or 'none'>
Constraints: evidence rule (science-ultrapowers:verifying-evidence-by-doi); no test-set use unless preregistered; <others>
```

## Task report

Every role ends every task with this; a return without this block has not delivered.

```
TASK REPORT <TASK-id> -> <next role>
Status: done / done with concerns / needs context / blocked
Deliverables: <paths>
Inputs: <artifact ids or paths each deliverable was computed from, or 'none'>
Checks performed: DOIs checked <n matched / n other + list>; evidence records <ids>; EXP-ids <ids>; tests <result>
Findings submitted: <statement | metrics file and row | scope> or 'none' (no FND-id yet)
Memories proposed: <type | basis | project or deliverable path | fact; why; how to apply> or 'none'
Review requested: <what, by which non-author role> or 'none'
Open issues and risks: <list>
Requests filed: <REQ-ids or 'none'>
Deviations from the assignment: <list or 'none'>
Next: <next role and action>
```

