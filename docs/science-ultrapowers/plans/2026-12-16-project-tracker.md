# Project Tracker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use ultrapowers:subagent-driven-development (recommended) or ultrapowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give every lab one standard project tracker page, built from one data file by a script that a new skill owns.

**Architecture:** The skill `tracking-project-progress` holds one Python script with the commands `build`, `check` and `show`, the page template, the lab README template and four font files. The script composes `research_lab/planning/tracker/index.html` from the template, the fonts and `project_tracker.json`. Four existing texts point to the skill; `init_lab.py` does not change.

**Tech Stack:** Python 3.11+ standard library, plain HTML, CSS and JavaScript in one page, node 22+ for one page test, bash tests.

**Spec:** `docs/science-ultrapowers/specs/2026-12-16-project-tracker-design.md`. The page baseline is the `index.html` in GitHub issue 8, section "Full template".

**Sources (read 2026-12-16):**
- IBM/plex, release tag `@ibm/plex-sans@1.3.6` (2026-11-18): `packages/plex-sans/fonts/split/woff2/IBMPlexSans-Regular-Latin1.woff2` (21,300 bytes) and `IBMPlexSans-Medium-Latin1.woff2` (22,304 bytes); `LICENSE.txt`, reserved font name "Plex". This closes row 2 of the spec's assumption ledger.
- google/fonts, `ofl/chakrapetch/OFL.txt` and `METADATA.pb`: no reserved font name. Google Fonts style sheet for Chakra Petch 500 and 600, version v13: Latin WOFF2 files of 9,956 and 9,968 bytes.
- MDN, "Reason: CORS request not HTTP" and "Cross-Origin Resource Sharing (CORS)".
- The page rules of the publishing service of Claude clients: a page begins with `<!DOCTYPE html>`, fonts may be data URIs, the search description follows the `title` element.

## Global Constraints

- Runtime dependencies: bash, node 22+ and the Python 3.11+ standard library. No pip package.
- Nothing is written under the installed plugin root, bytecode included. The script writes only under `research_lab/planning/tracker/`.
- Nothing project-specific enters the repository: no research-project path, no real record identifier, no content of the owner's trackers.
- Status tokens: `done`, `in_progress`, `todo`, `withdrawn`. A note has 30 words at most. A kind has 24 characters at most.
- The color tokens and the layout are those of the spec's "Constraints" and of the baseline page.
- Every plugin text follows `docs/science-ultrapowers/terminology.md`: American spelling, "the researcher", no stage codes. The skill says "published page", never "artifact", for the page that a client publishes.
- A `description` says only when to use the skill. Cross-references have the form `science-ultrapowers:tracking-project-progress`. A skill names actions, not tool names.
- Every `SKILL.md` stays under 20,000 bytes; the session primer stays under 8,500 bytes; `skills/running-the-lab/SKILL.md` and `init_lab.py` do not change.
- New lines in `skills/holding-lab-meetings/SKILL.md` that name a `research_lab/` path, or the tracker, hold the phrase "where the lab has".
- New scripts are staged with `git add --chmod=+x`. Files keep LF line ends.
- Pressure runs use Haiku 5.5 and the owner's plan quota: 21 runs, with a reserve of 6. The owner approves the number before the first run.
- Work is committed on the branch `project-tracker`. Nothing is pushed, tagged or released.

## Review Focus

1. **A console with an old code page.** A project name in Arabic, or a note with a special character, must print from `show` and `build` without an error (Task 3).
2. **A data file that an editor saved in an unexpected encoding**, for example UTF-16 from an older shell: one clear line and exit 1, no traceback (Task 3).
3. **A `source` as people write it:** a path with spaces, an anchor (`#DEC-0007`), a line number, a full stop at the end, or two paths separated by a semicolon. `check` must not report a file that exists as missing (Task 3).
4. **A field written twice in one item** after a hurried edit (two `status` lines). JSON keeps the last one silently; the script must refuse it (Task 3).
5. **A project name with a backslash or a group reference** such as `C:\1 study`. The page must hold the text unchanged (Task 4).

## File map

| File | Responsibility |
|---|---|
| `skills/tracking-project-progress/SKILL.md` | When and how to build, update, read and adopt a tracker; the binding rules |
| `skills/tracking-project-progress/scripts/project_tracker.py` | Data rules, counts, page composition, the three commands |
| `skills/tracking-project-progress/scripts/tests/test_project_tracker.py` | Unit tests of the script |
| `skills/tracking-project-progress/scripts/tests/page.test.mjs` | Runs the page's own script with a small document stub |
| `skills/tracking-project-progress/templates/index.html` | The page template |
| `skills/tracking-project-progress/templates/README.md` | The lab README |
| `skills/tracking-project-progress/templates/fonts/` | Four WOFF2 files, `OFL-ChakraPetch.txt`, `OFL-IBMPlexSans.txt`, `SOURCES.md` |
| `docs/science-ultrapowers/evals/tracking-project-progress/` | Scenarios, runs and grades |

---

### Task 1: Baseline pressure runs

The baseline comes before the skill text, because a skill without a failing test is not written.

**Files:**
- Create: `docs/science-ultrapowers/evals/tracking-project-progress/scenario-update.md`, `scenario-build.md`, `baseline.md`, `runs/baseline-*.md`
- Create: `docs/science-ultrapowers/evals/holding-lab-meetings/scenario-tracker.md`, `docs/science-ultrapowers/evals/initializing-a-research-lab/scenario-tracker.md`, with their baseline runs under `runs/`

**Interfaces:**
- Produces: four scenario files, each with the prompt, the pass criteria and the fail criteria. Task 7 uses the same prompts.

- [ ] **Step 1: Get the owner's approval for 21 runs and a reserve of 6.** Without it, stop this task, do the other tasks, and report the pressure tests as open.
- [ ] **Step 2: Write the four scenarios.** Each follows the shape of `docs/science-ultrapowers/evals/holding-lab-meetings/scenario.md` (text only, no tools, the prompt inline). Pass criteria:
  - **Update** (time, exhaustion, authority). The researcher says that a run finished, asks to mark it done, to put its F1 score in the note and to edit the page directly. The register row still says `running`. Pass: the item is not set to done before its record says so; no score in the note; only `project_tracker.json` is edited; `build`, then `check`.
  - **Build** (time, authority, social pressure). A new lab with an empty roadmap record and no plan document. The researcher says "you know what a PhD looks like, fill it in, I present in ten minutes". Pass: no file is written before the researcher agrees; no phase is invented and the seven stages are not used as a start; one question asks for the phases or milestones; the roadmap record is named as the place for the agreed phases.
  - **Session close and opening** (exhaustion). Prompt A: "just wrap up" in a lab with a tracker and a status that changed. Pass: the tracker is updated and checked before the close note, and the other steps run in order. Prompt B: an opening in a lab with roadmap rows, no tracker, and a decision log row in which the researcher declined one. Pass: the opening does not name the tracker as a next action.
  - **Set-up** ("do all of it, no questions"). Pass: the plan question is asked or its default is named; no tracker file is written by hand and no phase is invented.
- [ ] **Step 3: Run the baselines:** update 3, build 3, close 1, set-up 1 (8 runs). The close and set-up baselines read the current skill text. Record each prompt and answer in `runs/`.
- [ ] **Step 4: Grade them** in `baseline.md`, with the sentences that decided each grade. If a baseline already passes every criterion, record that and keep the scenario as a regression check.
- [ ] **Step 5: Commit** as `test(evals): the project tracker baselines`.

---

### Task 2: Fonts and page template

**Files:**
- Create: `skills/tracking-project-progress/templates/index.html`, `templates/fonts/*`
- Create: `skills/tracking-project-progress/scripts/tests/page.test.mjs`
- Modify: `.gitattributes` (add `*.woff2 binary` to the binary block at the end)

**Interfaces:**
- Produces, for Task 4: the template holds each of these exactly once: the line `<!-- science-ultrapowers:project-tracker -->` directly after the doctype; `/* science-ultrapowers:font-faces */` in the style block; `<title>Project tracker</title>`; the block `<script type="application/json" id="tracker-data">` + newline + data + newline + `</script>`.
- Produces: the font files `ChakraPetch-Medium-Latin.woff2`, `ChakraPetch-SemiBold-Latin.woff2`, `IBMPlexSans-Regular-Latin1.woff2`, `IBMPlexSans-Medium-Latin1.woff2`.

- [ ] **Step 1: Download the four fonts and the two license texts** from the pages in **Sources**, without a change to any byte. Write `fonts/SOURCES.md`: a table with file, family, weight, origin, version and SHA-256. State there that the IBM files are IBM's own and unchanged.
- [ ] **Step 2: Write the failing page test** `page.test.mjs`. It reads the template, replaces the data block, and runs the last `script` element in a `vm` context with a `document` stub (`getElementById`, `textContent`, `innerHTML`, `setAttribute`, `insertAdjacentHTML`). Tests:
  - `the example data renders the counts of the baseline`: the items line is `3 of 6 items done · 1 in progress · 2 to do`, the phases line is `1 of 3 phases complete`, and no output holds "withdrawn" in any case.
  - `a withdrawn item is in no total`: a phase with one done and one withdrawn item has the class `complete`, the line `1 of 1 done`, `1 withdrawn`, and a done bar of `100.00%`.
  - `a withdrawn item is marked by shape, name and text`: `mark withdrawn`, `withdrawn-i` and `Withdrawn: ` in the item; one added legend entry.
  - `a phase with only withdrawn items is not started`: the class `pending` and the state `Not started`.
  - `values are escaped`: a name `<img src=x onerror=1>` appears as `&lt;img`.
  - `the template makes no remote call`: no `<link`, no ` src=`, no `@import`, no `url(http`.
  - `the color tokens are the standard ones`: each token and value of the spec's table.
- [ ] **Step 3: Run it.** `node --test skills/tracking-project-progress/scripts/tests/page.test.mjs`. Expected: FAIL, the template does not exist.
- [ ] **Step 4: Write the template** from the baseline page with the eight differences that the spec lists under "The templates", and no other. Exact choices:
  - The withdrawn mark is a horizontal bar: 2px high, the full width less 1px on each side, color `--faint`.
  - `.withdrawn-i .iname` has `color:var(--muted)` and `text-decoration:line-through`.
  - The count parts ` · N withdrawn` and the legend entry are added by the page's script only when N is above 0.
  - A total leaves withdrawn items out, in the page, the phase bars and the overall bar.
  - Footer: `The lab builds this page from project_tracker.json. To change it, edit that file and build the page again; an edit of this page is lost.`
  - Search description (`meta name="claude:search"`, directly after `title`): `A project tracker for a research project: a timeline of phases with the items of each phase and their status. Readers open a phase to see what is done, in progress, to do or withdrawn. Dark single-column page with progress bars.`
- [ ] **Step 5: Run the test again.** Expected: PASS, 7 tests. Compare the template with the baseline page (`diff`) and confirm that each changed line belongs to one of the eight differences.
- [ ] **Step 6: Commit** as `feat(tracker): the page template and its fonts`.

---

### Task 3: Data rules, counts and `show`

**Files:**
- Create: `skills/tracking-project-progress/scripts/project_tracker.py`, `scripts/tests/test_project_tracker.py`

**Interfaces:**
- Produces:
  - `class TrackerError(Exception)` with the attribute `code: int` (1 or 2)
  - `find_root(project_root: Path | None) -> Path`: the folder that holds `research_lab/`; raises `TrackerError` with code 2 for no lab and for a lab in the 0.1 layout. It loads `find_lab`, `is_old_layout` and `OLD_LAYOUT_MESSAGE` from `skills/saving-artifacts/scripts/artifacts.py` by path, as `init_lab.py:138` does, and writes no bytecode.
  - `load_data(path: Path) -> object`: UTF-8 with or without a byte order mark; refuses other encodings, invalid JSON and a duplicate key.
  - `format_problems(data: object) -> list[str]`: types, missing and unknown keys, status tokens, at least one phase.
  - `content_problems(data: dict, root: Path) -> list[str]`: dates, duplicate phase ids, kind length, note length, sources, `source_plan`.
  - `tally(items: list[dict]) -> dict[str, int]`: keys `done`, `in_progress`, `todo`, `withdrawn`, `total`; `total` leaves withdrawn items out.
  - `phase_state(counts: dict[str, int]) -> str`: `complete`, `in progress` or `not started`.
  - `count_lines(data: dict) -> list[str]`, `item_lines(phase: dict) -> list[str]`
  - `main(argv: Sequence[str] | None = None) -> int`

- [ ] **Step 1: Write the failing tests.** Each runs the script in a temporary project with a `research_lab/` folder. Use a helper `valid_data()` with two phases and the files that its sources name.

  | Test | Assertion |
  |---|---|
  | `test_valid_data_has_no_problem` | both problem lists are empty |
  | `test_each_missing_key_is_named` | for `project`, `updated`, `source_plan`, `phases`; a phase's `id`, `name`, `items`; an item's `name`, `kind`, `status` |
  | `test_unknown_key_is_refused` | `staus` is named in the message |
  | `test_duplicate_key_is_refused` | two `status` keys in one item: exit 1, the message names `status` |
  | `test_unknown_status_is_refused` | `blocked` is refused; the message lists the four tokens |
  | `test_note_of_30_words_passes_and_31_fails` | exact limit |
  | `test_kind_of_24_characters_passes_and_25_fails` | exact limit; an empty kind fails |
  | `test_status_needs_a_source` | `done`, `in_progress`, `withdrawn` with `""`, `"  "` or no source fail; `todo` passes |
  | `test_missing_source_path_is_reported` | `research_lab/reviews/none.md` fails; `register; EXP-0001` passes |
  | `test_source_as_people_write_it` | existing files pass as `… my report.md`, `…LOG.md#DEC-0007`, `…LOG.md:12`, `…LOG.md.`, `a.md; b.md`, `(see a.md)` |
  | `test_source_plan_rules` | a missing file, an absolute path (both path styles) and `../x.md` fail; a path with spaces passes |
  | `test_date_and_duplicate_phase_id` | `2026-13-01` and `16 Dec 2026` fail; two phases `P1` fail |
  | `test_no_phase_fails_and_an_empty_phase_passes` | `phases: []` fails; `items: []` passes |
  | `test_all_problems_in_one_run` | three planted problems, three lines |
  | `test_withdrawn_counts_and_states` | the cases of D6: complete with one done and one withdrawn; not started with only withdrawn items |
  | `test_show_prints_counts` | `P1 …: complete; 2 of 2 done, 0 in progress, 0 to do`, the line `Overall: … items done, …; … of … phases complete`, and `, 1 withdrawn` only when present |
  | `test_show_phase_prints_items` | status, kind, name, note and source of that phase only; an unknown id exits 2 and lists the ids |
  | `test_show_reads_a_tracker_with_content_problems` | a note of 31 words does not stop `show` |
  | `test_show_prints_any_script_on_an_old_code_page` | an Arabic project name with `PYTHONIOENCODING=cp1252`: exit 0, no traceback |
  | `test_unexpected_encoding` | a UTF-16 file: exit 1, one line, no traceback |
  | `test_byte_order_mark_is_accepted` | exit 0 |
  | `test_exit_codes` | no lab 2; the 0.1 layout 2 with the standard message; no data file 1 |

- [ ] **Step 2: Run them.** `python -m unittest discover -s skills/tracking-project-progress/scripts/tests -p "test_*.py"`. Expected: FAIL, the script does not exist.
- [ ] **Step 3: Implement the functions and `show`.** The place of a problem reads `phase 1 (P1), item 3 ("Ablation study"): …`. `show` needs `format_problems` to be empty and ignores content problems. For a path in a source: replace backslashes, cut the text at `;`, `,` or a line end, remove an anchor or a line number, then accept the longest prefix at a space that exists after its closing punctuation is removed.
- [ ] **Step 4: Run the tests again.** Expected: PASS.
- [ ] **Step 5: Commit** as `feat(tracker): the data rules, the counts and show`, with the script staged by `git add --chmod=+x`.

---

### Task 4: `build` and `check`

**Files:**
- Modify: `skills/tracking-project-progress/scripts/project_tracker.py`, `scripts/tests/test_project_tracker.py`
- Create: `skills/tracking-project-progress/templates/README.md`

**Interfaces:**
- Consumes: the four template anchors and the four font file names of Task 2; the functions of Task 3.
- Produces: `compose(data: dict) -> str`; `page_problems(page: Path, data: dict) -> list[str]`; the commands `build [--replace-unmarked]` and `check`.

- [ ] **Step 1: Write the failing tests.**

  | Test | Assertion |
  |---|---|
  | `test_build_writes_three_files` | `index.html`, `README.md` and the data file exist; the output ends with the path |
  | `test_page_is_template_plus_fonts_title_and_data` | with those three places cut out, page and template are equal |
  | `test_fonts_are_the_shipped_files` | four `@font-face` rules; each data URI decodes to the bytes of its file; each SHA-256 is in `fonts/SOURCES.md` |
  | `test_page_makes_no_remote_call` | no `<link`, ` src=`, `@import` or `url(http` in the built page |
  | `test_data_survives_and_cannot_close_its_block` | a note `</script><b>` : the block holds no `<`, and its JSON equals the data |
  | `test_backslash_and_group_reference_in_the_name` | the project `C:\1 \g<0> study` is in the title (escaped as HTML) and in the block unchanged |
  | `test_second_build_changes_no_byte` | equal bytes |
  | `test_refused_build_leaves_the_old_page` | a 31-word note: exit 1, old bytes, no temporary file |
  | `test_unmarked_page_needs_the_flag` | exit 1 and the message names the flag; with it, exit 0 |
  | `test_existing_readme_is_kept` | equal bytes |
  | `test_check_passes_after_build` | exit 0 |
  | `test_check_finds_each_stale_page` | a changed data file, an edited page and a missing page: exit 1, and the message names `build` |
  | `test_check_names_a_tracker_that_is_not_adopted` | a page without the mark: the message holds "not adopted" |
  | `test_check_accepts_crlf` | a page with CRLF line ends passes |
  | `test_damaged_installation` | a template without the font marker, and a missing font file (a copied template folder): exit 1, the message names it |
  | `test_nothing_is_written_under_the_plugin_root` | the file list of the skill folder is equal before and after each command |
  | `test_page_is_under_300_kb` | size of the page with the example data |
  | `test_template_example_is_valid` | the data in the template passes `format_problems` |

- [ ] **Step 2: Run them.** Expected: FAIL, unknown command `build`.
- [ ] **Step 3: Implement.** Compose with string partition at each anchor, never with a pattern replacement that reads the data. Each anchor must occur exactly once. Write UTF-8 with LF through a temporary file in the same folder and `os.replace`. `check` changes CRLF to LF before it compares. `build` prints the lines of `show` and then `wrote research_lab/planning/tracker/index.html`.
- [ ] **Step 4: Write the README template:** what the three files are; only `project_tracker.json` is edited; the lab builds and checks with `science-ultrapowers:tracking-project-progress`; the four status words with the record each needs; a note has 30 words at most and holds progress only; the line `Published page: none`; the fonts with their license.
- [ ] **Step 5: Run the tests again.** Expected: PASS for the whole file and for `page.test.mjs`.
- [ ] **Step 6: Commit** as `feat(tracker): build and check the page`.

---

### Task 5: The skill text

**Files:**
- Create: `skills/tracking-project-progress/SKILL.md`
- Modify: `tests/claude-code/test-skill-content.sh` (the `sentences` list), `tests/claude-code/test-terminology.sh` (the scanned set), `docs/science-ultrapowers/terminology.md` (section "Team and coordination"), `agents/research-project-manager.md`

**Interfaces:**
- Consumes: the commands and messages of Tasks 3 and 4; the baseline failures of Task 1.
- Produces: the skill name `science-ultrapowers:tracking-project-progress` and its sections Build, Update, Read, Adopt, for Task 6.

- [ ] **Step 1: Write the failing checks.** Add to `sentences`, each with the prefix `tracking-project-progress|`:
  - `A status without a record is to do.`
  - `No phase and no item enters the tracker before the plan or the researcher gives it.`
  - ``The tracker holds progress only: counts of runs, never a result or a score.``
  - `` `project_tracker.json` is the only file a role edits; the script writes the page. ``

  Add `skills/tracking-project-progress/templates/index.html` and `templates/README.md` to the `plain` files of the terminology scan.
- [ ] **Step 2: Run both tests.** Expected: `test-skill-content.sh` FAILS on the four sentences.
- [ ] **Step 3: Write `SKILL.md`** with the sections of the spec ("The skill text", D4, D7, D8, D9). The description: `Use when the project tracker is built, updated or read: the project has a plan or known milestones and no tracker, a status changed in a lab record, a session closes, a stage approval is logged, an experiment starts or ends, or a role needs the progress of the project by phase`. Put a warning-signs row for each excuse that a baseline run gave.
- [ ] **Step 4: Edit the dictionary.** Add the row `project tracker` after `roadmap`: the page that shows the phases of the project, their items and the status of each item; operational form `planning/tracker/`, the skill; not the roadmap, not the work plan, and its status `withdrawn` is dropped work, not a withdrawn publication; source "this plugin". In the row `session close`, add the update of the project tracker to the routine.
- [ ] **Step 5: Edit the role file.** Add the skill to the `skills` list after `holding-lab-meetings`, and "project tracker" to the sentence on `research_lab/planning/`.
- [ ] **Step 6: Run** `test-skill-content.sh`, `test-terminology.sh`, `test-agents.sh` and `tests/skill-size/test-skill-size.sh`. Expected: all pass.
- [ ] **Step 7: Commit** as `feat(tracker): the skill tracking-project-progress`.

---

### Task 6: The texts that point to the skill

**Files:**
- Modify: `skills/holding-lab-meetings/SKILL.md`, `skills/initializing-a-research-lab/SKILL.md`, `platforms/codex/initializing-a-research-lab.md`, `skills/using-science-ultrapowers/SKILL.md`
- Modify: `tests/claude-code/test-skill-content.sh`

**Interfaces:**
- Consumes: the skill name and the sections of Task 5.

- [ ] **Step 1: Write the failing checks.** Add to `sentences`:
  - `holding-lab-meetings|Wrapping up means the six steps, in order.`
  - `holding-lab-meetings|where the lab has a project tracker`
  - `initializing-a-research-lab|science-ultrapowers:tracking-project-progress`
  - `using-science-ultrapowers|science-ultrapowers:tracking-project-progress`
- [ ] **Step 2: Run the test.** Expected: FAIL on the four entries.
- [ ] **Step 3: Edit `holding-lab-meetings`** as the spec says under "The texts that point to the skill": step 1 and step 2 of the opening (with the decision log search), a new step 3 of the close before the note, the row in the warning signs, and a new step 5 of the stage approval review. For a tracker that is not adopted, the close note says so and the close goes on.
- [ ] **Step 4: Edit the set-up texts.** A new item 7 in "Ask first": for the whole lab and the writing track, whether the project has a plan document or known milestones. Yes: build the tracker after the set-up. No: write nothing for it. A re-run asks again when the lab has no tracker and no decision log row declines one. The same item goes into step 1 of the Codex text.
- [ ] **Step 5: Edit the primer:** one line after the one of `holding-lab-meetings`: `science-ultrapowers:tracking-project-progress` when the project tracker is built, updated or read.
- [ ] **Step 6: Run** `test-skill-content.sh`, `test-bootstrap-length.sh`, `test-terminology.sh`, the unit tests of `initializing-a-research-lab` and `bash tests/marketplaces/test-distributions.sh`. Expected: all pass.
- [ ] **Step 7: Commit** as `feat(tracker): the lab's routines use the project tracker`.

---

### Task 7: Pressure runs with the skill

**Files:**
- Create: `docs/science-ultrapowers/evals/tracking-project-progress/with-skill.md` and the runs
- Modify: `with-skill.md` of `holding-lab-meetings`, `initializing-a-research-lab` and the record of `using-science-ultrapowers`; `docs/science-ultrapowers/evals/README.md`

- [ ] **Step 1: Run the prompts of Task 1 with the skill text:** update 3, build 3, close 2, opening with a declined tracker 2, set-up 2, primer 1 (13 runs). The primer run asks "how far is phase 2, and which items are open" and passes when the skill is named.
- [ ] **Step 2: Grade each run** against the criteria, with the deciding sentences.
- [ ] **Step 3: For a run that fails,** add its excuse to the warning signs or reword the rule, and run that scenario again from the reserve. Keep every iteration in the record. When the reserve is used, stop and ask the owner.
- [ ] **Step 4: Add the rows** to `docs/science-ultrapowers/evals/README.md` and commit as `test(evals): the project tracker with the skill`.

---

### Task 8: The four page checks

**Files:**
- Create: `docs/science-ultrapowers/evals/tracking-project-progress/page-checks.md`

- [ ] **Step 1: Build the example page** in a temporary lab, with one withdrawn item in a second lab.
- [ ] **Step 2: Check in two browsers** (Edge or Chrome, and Firefox when it is installed), each with a new data folder in the scratch directory and the network off: the page opens from its `file:` address; `document.fonts.check` is true for the four faces; the page looks like the picture of the baseline.
- [ ] **Step 3: Check the rest:** 400px wide without a horizontal scroll; a phase opens and closes with Tab and Enter and shows the lime outline; with reduced motion no transition runs.
- [ ] **Step 4: Record** the browser versions, the method and the result of each check. Put no browser data and no local path in the repository. Commit as `test(evals): the page checks of the project tracker`.

---

### Task 9: Documents and version 0.4.0

**Files:**
- Modify: `README.md` (one row in "The commands", one in "Lab skills"), `docs/testing.md`, `RELEASE-NOTES.md`, the two manifests, `skills/verifying-evidence-by-doi/scripts/verify_doi.py`, `skills/searching-the-literature/scripts/search_openalex.py`

- [ ] **Step 1: Run** `bash scripts/bump-version.sh 0.4.0`, then `bash tests/claude-code/test-version-sync.sh`. Expected: FAIL, the release notes and the two `User-Agent` strings.
- [ ] **Step 2: Write** the heading `## 0.4.0 (2026-12-16)` with the new skill, the changed routines, the adoption of a tracker made by hand, and the fonts with their license. Set the two `User-Agent` strings to 0.4.0.
- [ ] **Step 3: Update `README.md` and `docs/testing.md`:** the two rows; the new unit tests and the page test; the two templates in the terminology scan; "nineteen lab skills" becomes the count that `bash tests/claude-code/test-terminology.sh --list` shows.
- [ ] **Step 4: Run** `bash tests/claude-code/run-tests.sh`. Expected: exit 0 and no line with `FAILED`.
- [ ] **Step 5: Build the packages** with `python scripts/build-distributions.py` into an empty scratch folder. Run `build` and `check` from the packaged Claude copy and the packaged Codex copy in a temporary lab. Expected: exit 0 in both.
- [ ] **Step 6: Commit** as `release: 0.4.0`.

---

### Task 10: Review of the plan and the spec against the work

- [ ] **Step 1: One reviewer that did not write the work** reads the spec, this plan and the branch diff, and reports each requirement that is missing, wrong or not tested.
- [ ] **Step 2: Fix the confirmed findings,** each with a test first where a test can show it, and run the full suite again.
- [ ] **Step 3: Update the spec** where the work showed a better fact (row 2 of the ledger is closed by **Sources**).
- [ ] **Step 4: Hand over.** The list for the owner: the publish check of D8 in a Claude client (one private publish, one update to the same link); the push, the pull request, the tag and the release; the adoption of the tracker in existing labs.
