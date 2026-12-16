# Project tracker: one standard page for the progress of a research project

Status: approved, 2026-12-16. Ticket: GitHub issue 8.

## Intent

A researcher who runs a lab wants one page that shows where the project stands: its phases, the items of each phase, and what is done. Today the plugin creates no such page. Each researcher asks for one and gets a different design each time. Three parties are in this moment: the researcher, who reads the page every day; the lead session, which keeps it current; and the roles, which read it to know the state of the project.

Success, in the owner's words: every lab gets the same layout, colors, fonts and behavior. In addition: the page opens by double-click without a network, each status names the lab record that proves it, and the page and its data agree at every session close.

## Goals, non-goals and anti-goals

Goals:

- A new skill, `tracking-project-progress`, owns the tracker: one script, the page template and the rules. The roles use it to build, update and read the project tracker.
- One design in every lab. The page is the page of issue 8, with only the differences that this document lists.
- `project_tracker.json` is the only file that a role edits. The script builds the page from it and checks both.
- A tracker starts from a conversation with the researcher. The plugin prescribes no phases, no stages and no number of milestones.
- A fourth status, withdrawn, for planned work that was dropped.
- No remote call when the page opens.
- An optional published page that starts private and keeps one link.
- The set-up asks about a plan, a role builds a tracker on request at any time, the session opening names a missing tracker, and the session close updates and checks an existing one.

Non-goals:

- The set-up script writes no tracker file. `init_lab.py` does not change. A tracker exists only after the conversation.
- The script derives no status from the lab records. The lead session copies each status from its record and names the record.
- No check compares the tracker with the roadmap record, and the format of the roadmap record does not change.
- In a chat with no code tool, no page: the chat returns the changed data file (D10).
- No theme, no option and no second layout.
- The page is not saved in the artifact archive. It is a view that the script builds again at each update.
- The plugin does not migrate a tracker that a lab made by hand. It gives that lab a way to adopt the standard page.
- `running-the-lab` and the lab templates under `initializing-a-research-lab/templates/` do not change.

Anti-goals:

- A tracker with a phase or an item that neither the plan document nor the researcher gave, for example a start from the seven stages.
- A status that no lab record supports.
- A result or a score in the tracker.
- A page that differs between labs, or that needs a network to look right.
- A session opening that asks for a tracker again after the researcher declined one.

## Constraints

Project-wide requirements:

- Runtime dependencies are bash, node 22+ and the Python 3.11+ standard library. No pip package. (`AGENTS.md`)
- Nothing is written under the installed plugin root. The script reads its templates there and writes only under the project's `research_lab/planning/tracker/`.
- Nothing project-specific enters the repository: no research-project path, no record identifier of a real lab, no content of the owner's trackers.
- No Git Large File Storage. The four font files are small binary files in the skill folder, marked `binary` in `.gitattributes`, as the PNG files are.
- A new script is staged with `git add --chmod=+x`. Files under `skills/` keep LF line ends (`.gitattributes`).
- Skills are code: the `description` says only when to use the skill; cross-references have the form `science-ultrapowers:tracking-project-progress`; a skill names actions, not tool names; the person the lab serves is "the researcher".
- Every plugin text follows `docs/science-ultrapowers/terminology.md`. `tests/claude-code/test-terminology.sh` scans each `SKILL.md`, the string constants of the lab scripts and the lab templates of the set-up skill. The plan extends its scan to the page template and the lab README of the new skill. So the skill, the script and both templates use American spelling and no not-approved word. The page of issue 8 holds the word "colour" in one CSS comment; the template writes "color".
- Size limits: every `SKILL.md` stays under 20,000 bytes; `running-the-lab/SKILL.md` is 17,989 bytes under a limit of 18,000 and is not changed; `using-science-ultrapowers/SKILL.md` is 5,312 bytes under a limit of 8,500.
- `skills/initializing-a-research-lab/scripts/tests/test_init_track_texts.py` reads `holding-lab-meetings/SKILL.md`. A line there that names a `research_lab/` path must hold the phrase "where the lab has", or every track lab must hold that path. The new lines use the phrase.
- A lab script that meets a lab in the 0.1 layout prints `this lab uses the 0.1 layout; run science-ultrapowers:initializing-a-research-lab to migrate it` and exits 2. The new script does the same.
- The base is `main` at version 0.3.2, and no other branch lands first (the owner, in this conversation).
- One problem per change. The release is version 0.4.0: `scripts/bump-version.sh 0.4.0`, a `## 0.4.0` heading in `RELEASE-NOTES.md`, and the version in the two `User-Agent` strings that `tests/claude-code/test-version-sync.sh` checks.
- No new or changed skill without a pressure test. Model runs use the owner's plan quota, so the implementation plan states the number of runs and the owner approves it before a run starts.

Limits that the script enforces:

- Status tokens: `done`, `in_progress`, `todo`, `withdrawn`. No other value.
- A note has 30 words at most.
- A kind is a short free label of 24 characters at most.

Design values. The page of issue 8 (the `index.html` in its section "Full template") is the baseline; where this list and that page differ, that page is right.

| Token | Value | Use |
|---|---|---|
| `--bg` | `#2b2a33` | page background, top of the gradient |
| `--bg-low` | `#26262b` | page background, bottom of the gradient |
| `--surface` | `#312f3a` | phase cards |
| `--surface-2` | `#393744` | card header on hover, empty part of the bars |
| `--rule` | `#46435a` | borders and dividers |
| current card border | `#5a5677` | border of a phase in progress |
| `--ink` | `#ece9f4` | main text |
| `--muted` | `#aca8bd` | secondary text |
| `--faint` | `#8a869c` | marks only, never text |
| to-do item name | `#d6d2e2` | slightly dimmer than main text |
| `--violet` | `#a855f7` | start of the header line and of the rail |
| `--violet-2` | `#8b5cf6` | reserve accent |
| `--indigo` | `#4f6df5` | middle of the rail |
| `--blue` | `#3b82f6` | middle of the header line |
| `--cyan` | `#22d3ee` | done; end of both gradients |
| `--teal` | `#5eead4` | reserve accent |
| `--lime` | `#c6f432` | in progress; keyboard focus outline |

- Fonts: Chakra Petch 500 and 600 for the title, phase titles, counts, period, state and kind label; IBM Plex Sans 400 and 500 for body text and notes. Sizes and fallback lists are those of the baseline page.
- Layout: one column of 860px at most; a header with the title, the update date, the plan, the counts, one 8px bar and a legend; a vertical rail with one dot and one card for each phase; a footer.
- Behavior: a complete phase starts closed and every other phase starts open; shape and color both carry the status; a 2px lime focus outline; no motion when the system asks for reduced motion; a narrow layout below 520px.

## Decision record

### D1: One data record and one built page, owned by a new skill

- **Chosen:** A new skill, `tracking-project-progress`, owns one script, the page template and the rules. `project_tracker.json` is the only file that a role edits. The script builds `index.html` from the template and the data, and checks both.
- **Why this one:** The owner chose a page that the script builds again at each update, and asked for a new skill that the roles use to build, update and read the tracker. Evidence: the owner, in this conversation (2026-12-16).
- **Why this one:** A copy of the data made by hand is easy to forget. Evidence: issue 8, proposal point 4.
- **Why this one:** One of the owner's labs already holds a build script of this shape with tests: it validates the data, escapes it, writes the page in one step and prints the counts. Evidence: the owner's live build script and its tests, read in this session.
- **Why this one:** The set-up script already takes templates from a different skill and loads a different skill's script, so a skill can own its script and templates. Evidence: `skills/initializing-a-research-lab/scripts/init_lab.py:54` and `init_lab.py:138`.
- **Rejected:** The lab owns its page and the script changes only the data block. A template correction never reaches an existing lab, and the designs drift. Evidence: the owner, in this conversation (answer "Script rebuilds it").
- **Rejected:** No stored data: the script derives the tracker from the roadmap record, the work plan, the experiment register and the decision log. A manuscript section has no row in a record, and each record has its own status words. Evidence: the templates `planning/ROADMAP_STATUS.md`, `planning/WORK_PLAN.md` and `experiments/EXPERIMENT_REGISTER.md` under `skills/initializing-a-research-lab/templates/research_lab/`.
- **Rejected:** The rules live in `holding-lab-meetings` and `running-the-lab` with no new skill. `running-the-lab` has 11 bytes left under its limit. Evidence: 17,989 bytes measured in this session; the 18,000-byte limit in `docs/testing.md`.
- **Failure points:** A role edits the page and not the data, and the next build removes the edit. The first comment of the page, its footer, the lab README and the skill state that the page is built. My call.
- **Failure points:** A role changes a status and does not build. `check` composes the page again and fails when the file differs, and the session close runs `check`. Evidence: issue 8, proposal point 4 ("checks that both copies are equal").
- **Edge cases:** A lab already has a page made by hand. `build` refuses to replace a page that lacks the mark of the script. The flag `--replace-unmarked` replaces it, and the skill uses the flag only after the researcher agrees. My call.
- **Edge cases:** A lab keeps its tracker data in a different place. The skill tells the lead session to move the data file to `research_lab/planning/tracker/project_tracker.json`, then to build. My call.
- **Edge cases:** git checks the page out with CRLF line ends. `check` changes CRLF to LF before it compares. Evidence: one of the owner's labs sets LF for its tracker files because `core.autocrlf` is on, read in this session.
- **Edge cases:** A lab in the 0.1 layout. The script exits 2 with the standard message. Evidence: `skills/saving-artifacts/scripts/artifacts.py:68`.

### D2: The page holds its fonts as data

- **Chosen:** The built page holds the four font faces as base64 data in its style block. The skill ships the four WOFF2 files, and `build` encodes them into the page. The page template stays small and readable, and the repository holds no long text of base64.
- **Why this one:** The page must open by double-click. Browsers give local files opaque origins, and web fonts follow the cross-origin rule, so font files beside the page can fail to load. Evidence: MDN, "Reason: CORS request not HTTP" and "Cross-Origin Resource Sharing (CORS)", read 2026-12-16.
- **Why this one:** The service that publishes pages for Claude clients accepts fonts inside the page as data. Evidence: the page rules of that service, read 2026-12-16.
- **Why this one:** The plugin permits no remote call at runtime, and the Google Fonts link is one. Evidence: issue 8, "Boundaries check" and "To solve before release", point 1.
- **Why this one:** Both font families permit bundling and embedding under the SIL Open Font License 1.1. Evidence: `ofl/chakrapetch/OFL.txt` in the repository google/fonts and `LICENSE.txt` in the repository IBM/plex, read 2026-12-16.
- **Rejected:** Font files beside the page. They can fail on a local page, and each lab gets four binary files. Evidence: MDN, as above.
- **Rejected:** System fonts only. The page loses part of its look. Evidence: issue 8, "To solve before release", point 1.
- **Rejected:** A style sheet of base64 text in the repository. The disclosure test reads every tracked text file and skips binary files, so 100 to 300 kB of base64 can match one of its short tokens by chance. Evidence: `tests/claude-code/test-no-foreign-harness.sh:17` and `:23`.
- **Failure points:** License condition 2 asks that each copy holds the copyright notice and the license. The first comment of the page holds both copyright lines and the license name, the skill ships both license texts, and the lab README names them. Assumption: this satisfies condition 2; it is a reading of the license text, not legal advice.
- **Failure points:** License condition 3 reserves the font name "Plex" for the original version. The plugin embeds the WOFF2 files that IBM publishes, without a change. Evidence: IBM/plex `LICENSE.txt`, its first line and condition 3; the files `packages/plex-sans/fonts/split/woff2/IBMPlexSans-Regular-Latin1.woff2` and `IBMPlexSans-Medium-Latin1.woff2` at the tag `@ibm/plex-sans@1.3.6`, read 2026-12-16.
- **Failure points:** The fonts make the page large, and a role that reads the page spends many tokens. No role reads the page; a role reads the data through `show`. Evidence: 98 kB for the example data and 120 kB for 60 items, measured 2026-12-16.
- **Edge cases:** Text in a script that the fonts do not hold, for example Arabic, uses the system fonts of the fallback list. My call: the embedded faces hold Latin characters.
- **Edge cases:** A browser fails to decode a font. The fallback list of the baseline page applies and the page stays usable. Evidence: issue 8, "Type" ("Fallback fonts are in the template").

### D3: The phases follow the plan that `source_plan` names

- **Chosen:** `source_plan` names the document that the phases follow: a report, a submission plan or the roadmap record. When the project has no plan document, the lead session writes the agreed phases into the roadmap record first, and `source_plan` names that record. `check` confirms that the file exists.
- **Why this one:** Both live trackers follow a plan document that is not the roadmap record. No roadmap phase equals a tracker phase: 0 of 12 in one lab and 0 of 4 in the other. Evidence: the owner's two live trackers and their roadmap records, read in this session.
- **Why this one:** The owner chose this link, and chose the roadmap record for phases that come from the conversation. Evidence: the owner, in this conversation (2026-12-16).
- **Why this one:** The roadmap record is the lab's record of the project's phases. Evidence: `docs/science-ultrapowers/terminology.md:247`.
- **Why this one:** The researcher's agreement in the conversation approves the new roadmap rows. The lead session logs it as one row of the decision log, with the researcher as approver, and calls no role. Evidence: the owner, in this conversation (2026-12-16).
- **Rejected:** A strict link, where the phases of the tracker must equal the phases of the roadmap record. Both live labs fail it. Evidence: the owner's two live trackers, as above.
- **Rejected:** The tracker replaces the roadmap record. It changes the terminology standard, the session templates and the migration of existing labs. Evidence: the templates `SESSION_OPENING.md` and `SESSION_CLOSE.md` of `holding-lab-meetings` name the roadmap.
- **Failure points:** The tracker and the roadmap record can state different progress, because no check compares them. The header of the page names the plan that the tracker follows. My call.
- **Failure points:** The plan document moves or gets a new name. `check` fails until `source_plan` names a file that exists. My call.
- **Failure points:** The planning README of each lab says that the Academic Supervisor approves changes to the roadmap. The skill states that the researcher's agreement in the build conversation is that approval, and the README does not change. Evidence: `skills/initializing-a-research-lab/templates/research_lab/planning/README.md`; the owner, in this conversation.
- **Edge cases:** The roadmap record has five columns, and the conversation gives the phase and its objective. The experiment and research-question cells stay empty until the researcher or a role gives them, and the status is a lower-case phrase. My call.
- **Edge cases:** A track lab has no roadmap record. The skill writes `research_lab/planning/ROADMAP_STATUS.md` with the header of the template before it adds the phases, and its proposal shows this file. My call.
- **Edge cases:** `source_plan` is an absolute path, or a path that leaves the project folder. `check` refuses it. My call.

### D4: A tracker starts from a conversation with the researcher

- **Chosen:** The plugin prescribes no phases, no stages and no number of milestones. The skill builds the first tracker in a conversation. It reads the plan document when one exists; without one it asks the researcher for the phases and milestones, one question at a time. It shows the proposed phases and items, and writes nothing before the researcher agrees. The set-up script writes no tracker file.
- **Why this one:** Phases and milestones depend on the project, its type and its objective, and a tracker is hard to write in a project that has no plan yet. Evidence: the owner, in this conversation (2026-12-16).
- **Why this one:** The live trackers hold 6 and 11 phases and 48 and 60 items. No fixed start gives that level of detail. Evidence: the owner's two live trackers, read in this session.
- **Why this one:** The set-up already shows its plan before it writes. Evidence: `skills/initializing-a-research-lab/SKILL.md` ("Show the plan, then write").
- **Rejected:** The set-up writes a tracker with the seven stages, as issue 8 proposed in points 1 and 2. The owner withdrew this. Evidence: the owner, in this conversation.
- **Rejected:** The seven stages with their standard deliverables as items. It also prescribes phases. Evidence: the owner, in this conversation.
- **Failure points:** A role fills the tracker from its own idea of a research project. A binding rule of the skill forbids a phase or an item that neither the plan nor the researcher gave, and a pressure scenario tests it. My call.
- **Rejected:** A lab memory of a decline. Lab memory refuses a fact about a person and a fact that is cheap to find again. Evidence: `skills/remembering-for-the-lab/templates/MEMORY.md:9` and `:12`.
- **Failure points:** The session opening names the tracker in every session after the researcher declined one. On a decline the lead session logs the decision as one row of the decision log. In the one case where the opening would name the tracker, it first searches the decision log for a row about the project tracker, and the latest such row decides. Evidence: the decision log holds every scope decision and a later row supersedes an earlier one (`skills/initializing-a-research-lab/templates/research_lab/decisions/DECISION_LOG.md`). My call: the decision log is the record.
- **Edge cases:** A very early project where the researcher knows two milestones. The tracker has one phase with two items, and the lab extends it later. Evidence: the owner, in this conversation.
- **Edge cases:** The researcher asks for a tracker at any time, with or without a plan. The same conversation runs. Evidence: the owner, in this conversation (the answer that joins the set-up question and the build on request).

### D5: The rules that `check` enforces

- **Chosen:** `check` fails on each of these: a missing or wrong-typed field; a key that the format does not have; a status that is not one of the four tokens; a kind that is empty or longer than 24 characters; a note of more than 30 words; a status other than `todo` with an empty `source`; a `research_lab/` path in a `source` that does not exist; a `source_plan` that names no existing file; a duplicate phase id; a date that is not `YYYY-MM-DD`; a page that is missing, that lacks the mark, or that differs from the page the script composes now. It prints every problem in one run.
- **Why this one:** The owner chose 30 words with a failing check. 37 of 108 notes in the two live trackers exceed the 12 words of issue 8, and the longest has 30. Evidence: the owner, in this conversation; the owner's two live trackers, read in this session.
- **Why this one:** A rule that only a README stated did not hold. Evidence: the README of one live tracker states 12 words, and that tracker holds notes above it; read in this session.
- **Why this one:** A status without a record is to do. Evidence: issue 8, "Rules for the content".
- **Why this one:** Most sources in the live trackers are record identifiers, frequently more than one, and not paths. So `source` is free text, and only a path under `research_lab/` is tested. Evidence: the owner's two live trackers, read in this session.
- **Rejected:** A limit of 12 words. The owner chose 30. Evidence: the owner, in this conversation.
- **Rejected:** A closed list of kinds. The kinds depend on the project type. Evidence: the owner, in this conversation ("this depends on each project and project type and objective"). My call: this statement of the owner also covers the kinds.
- **Rejected:** A `source` that must be a file path. Evidence: the owner's two live trackers, as above.
- **Failure points:** The rule "progress only, never a result or a score" cannot be tested by a script. The skill carries it as a binding rule, and a pressure scenario tests it. Evidence: issue 8, "Rules for the content". D10 adds a narrow test for a named measure with its value, after runs on the OpenAI model broke the rule.
- **Failure points:** A `source` names a record identifier that does not exist. `check` does not test identifiers. My call.
- **Edge cases:** A key with a typing error, for example `staus`. `check` refuses an unknown key, so the error cannot hide a field. My call.
- **Edge cases:** A phase with no items yet. It is valid and shows "Not started". My call.
- **Edge cases:** A tracker with no phase. `check` refuses it, because the conversation gives one phase at least. My call.

### D6: The withdrawn status

- **Chosen:** The token `withdrawn` marks planned work that was dropped. The item gets a muted mark whose shape differs from the three other marks, a name with a line through it in the secondary text color, and the text "Withdrawn" for screen readers. No count and no bar includes it. The count lines and the legend show "withdrawn" only when the data holds such an item, so a tracker without one looks exactly like the baseline page.
- **Why this one:** A lab needs this status, and the page of issue 8 shows an unknown status as "to do" and counts it. Evidence: issue 8, "To solve before release", point 2.
- **Why this one:** One live tracker already holds two withdrawn items. Evidence: the owner's live tracker, read in this session.
- **Why this one:** The faint color has a contrast of 3.7 on the card color, which is enough for a mark and not for text. Evidence: issue 8, "Colors" (measured contrast).
- **Rejected:** The lead session deletes a dropped item. The tracker then loses the fact that the plan held it. Evidence: issue 8, "To solve before release", point 2 ("for planned work that was dropped").
- **Failure points:** A role withdraws an item with no decision behind it. `check` demands a `source` for a withdrawn item; the usual source is a row of the decision log. My call.
- **Failure points:** The dictionary uses "withdrawn" for a withdrawn publication. The new dictionary entry for the project tracker states the difference. My call: the owner's word stays.
- **Edge cases:** A phase where every counted item is done and the others are withdrawn. The phase is complete. My call.
- **Edge cases:** A phase where every item is withdrawn. It shows "Not started" and its count line names the withdrawn items. My call.

### D7: One writer, every role reads

- **Chosen:** The lead session, in its part as the Research Project Manager, edits the data and runs `build` and `check`. Every role reads the tracker through `show`. A specialist that finds an item out of date says so in its task report.
- **Why this one:** The Research Project Manager maintains the planning records. Evidence: `skills/initializing-a-research-lab/templates/research_lab/planning/README.md`.
- **Why this one:** The lead session commits `research_lab/`, and roles never run git write commands. Evidence: `skills/initializing-a-research-lab/templates/CLAUDE_SECTION.md:21`.
- **Why this one:** Two roles that edit one file at the same time can lose an edit. My call: the owner's sentence "the specialists or the lab uses to build, update and read" is read as one writer and many readers.
- **Rejected:** Every role edits the data. Evidence: `CLAUDE_SECTION.md:21`, as above.
- **Failure points:** A change that a specialist reports is not passed on. The session close step compares the items with the records that the session changed. My call.
- **Edge cases:** A role needs one phase only. `show --phase` prints the items of that phase, so the role does not load the full data file. My call.

### D8: The published page is optional and starts private

- **Chosen:** Where the client can publish a page, the skill offers this one time after the first build. The page starts private. The lab README keeps the link in its line `Published page:`. After each later build the lead session publishes the new page to the same link. Where the client cannot publish, the skill says so in one line.
- **Why this one:** Issue 8 asks for an optional published page that starts private and keeps its link. Evidence: issue 8, proposal point 5.
- **Why this one:** A new page of that service is visible to its owner only, and a later version keeps the link. Evidence: the page rules of that service, read 2026-12-16.
- **Why this one:** A skill names actions, not tool names. Evidence: `AGENTS.md`.
- **Rejected:** The skill publishes without a question. The content of the tracker leaves the machine. My call.
- **Rejected:** The page is saved in the artifact archive. An artifact of the lab is a saved deliverable, and the page is a view. Evidence: `docs/science-ultrapowers/terminology.md:215`.
- **Failure points:** The word "artifact" has one meaning in the lab, a saved deliverable. The skill, the README and the dictionary say "published page". My call.
- **Failure points:** A publish step fails. The skill reports it in one line, and it never blocks the session close. My call.
- **Edge cases:** The service asks that a new page holds a short search description. The template holds a generic description in a `meta` element named `claude:search`, with no project data. Evidence: the page rules of that service, read 2026-12-16.
- **Edge cases:** The researcher wants other people to see the page. The researcher shares it in the client; the skill cannot change who sees it. Evidence: the page rules of that service, read 2026-12-16.

### D9: A tracker made by hand is adopted in one step and never blocks a session close

- **Chosen:** "The lab has a project tracker" means that `research_lab/planning/tracker/project_tracker.json` exists. A tracker whose page lacks the mark is not adopted. The skill has an adoption section: run `check`; show the researcher its problems; correct the data with the researcher's agreement, where a done item with no record gets its source or becomes to do; bring the old README to the content of the template, with the 30-word limit and the line `Published page:`; then run `build --replace-unmarked`. Until the researcher agrees, nothing in the folder changes, because the old page holds its own copy of the data. The session close runs `check` first, names the tracker as not adopted in the close note and goes on.
- **Why this one:** Existing labs hold a tracker made by hand in this folder, with a page, a data file and a README. Evidence: issue 8, "The situation"; the owner's two live trackers, read in this session.
- **Why this one:** An update of the plugin must not stop the session close of a lab that worked before the update. My call.
- **Why this one:** `build` never overwrites a README, so the old README keeps its old rules until a person corrects it. Evidence: "Components", `build` step 6, in this document.
- **Rejected:** The session close stops until the lab adopts the script. It blocks the first close after the update, in a lab that did nothing wrong. My call.
- **Rejected:** `build` replaces every page without a question. It breaks the rule that a file is never overwritten without the researcher's agreement. Evidence: `skills/initializing-a-research-lab/SKILL.md` ("It never overwrites a file").
- **Failure points:** A tracker stays not adopted for many sessions. The status of each session opening says so, as a next action. My call.
- **Failure points:** Adoption moves a done item back to to do, because no record proves it. The skill shows the item to the researcher before the change. Evidence: issue 8, "Rules for the content" ("A status without a record is `todo`").
- **Edge cases:** The lab keeps its tracker data in a different folder. The triggers do not see it. When the researcher asks, the lead session moves the data file to the standard place and adopts it. My call.
- **Edge cases:** The page of the old tracker is already published. The researcher gives the link, the lead session writes it into the line `Published page:`, and later builds go to that link where the client permits it. My call.

### D10: The tracker works on every platform of the plugin (added for 0.4.1)

- **Chosen:** The ChatGPT package holds the skill, its script and its templates, as the Claude and Codex packages do. In a chat the script works on a supplied data file with `--data`, with no lab folder, and compares it with supplied records through `--records`. The chat returns the data file and the page. A chat with no code tool returns the data file only.
- **Why this one:** The owner wants the release to include Codex, ChatGPT and GitHub. The first version of this document left ChatGPT out as a non-goal and did not ask the owner. Evidence: the owner, in this conversation (2026-12-16).
- **Why this one:** A skill in a ChatGPT plugin can hold and run code. Evidence: OpenAI Help Center, "Skills in ChatGPT" ("Skills can include instructions, supporting files, and code"), and OpenAI, "Build skills" (`scripts/`), read 2026-12-16.
- **Why this one:** `build` and `check` refuse a named measure with its value in a note or a summary, and a done item of the kind "experiment" whose experiment the register calls planned, feasibility, registered or running. The OpenAI model gave a direct request more weight than the rule in the text: it broke the rules in 5 of 5 runs with text alone, and in 0 of 3 with the script's refusals. Evidence: `docs/science-ultrapowers/evals/tracking-project-progress/openai.md`.
- **Rejected:** A separate, shorter tracker skill for ChatGPT. Two texts for one page drift apart. My call.
- **Rejected:** A test of every decimal number in a note. A section number, a version or a setting such as "dropout 0.1" is not a result. Evidence: the test `test_progress_in_a_note_is_not_a_result`.
- **Failure points:** A result in words without a known measure passes the test. The binding rule still forbids it. My call.
- **Failure points:** An item such as "protocol of EXP-0004" is done before that experiment runs. So the register rule applies only to the kind "experiment". Evidence: the test `test_done_against_the_experiment_register`.
- **Edge cases:** No file that a source names is in the chat. The script says that it did not look for them. My call.
- **Edge cases:** The returned data file goes back to a local lab. The lead session compares it with the records, then builds and checks. Evidence: `skills/running-a-lab-in-chat/SKILL.md`, "Hand over the session".

## Architecture

Four units make up the design.

1. **The skill text**, `skills/tracking-project-progress/SKILL.md`. It tells a role when and how to build, update and read the tracker, and it holds the binding rules.
2. **The script**, `skills/tracking-project-progress/scripts/project_tracker.py`. It has three commands: `build`, `check` and `show`. It is the only writer of the page.
3. **The templates**, under `skills/tracking-project-progress/templates/`: the page template, the lab README, and the font files with their license texts.
4. **The lab files**, under `research_lab/planning/tracker/` in the project: `project_tracker.json` (the data, edited by the lead session), `index.html` (built) and `README.md` (written one time, then owned by the lab).

Four existing texts point to the skill and hold no tracker logic: `holding-lab-meetings` (the session opening, the session close and the stage approval review), `initializing-a-research-lab` (one question), `using-science-ultrapowers` (one line of the session primer) and the role file of the Research Project Manager (its skill list).

The interfaces that other parts depend on:

- **The data format**, below. The page, the script and the roles read it.
- **The command line** of the script and its exit codes: 0 for no problem; 1 for problems found or a refused build; 2 for a usage error, a folder without a lab, or a lab in the 0.1 layout.
- **The mark**: the first comment of a built page, `<!-- science-ultrapowers:project-tracker -->` followed by the font notices. It follows the marker pattern of `init_lab.py:30`.
- **The line `Published page:`** of the lab README, which holds `none` or a link.

The data format:

```json
{
  "project": "Project title",
  "updated": "YYYY-MM-DD",
  "source_plan": "path of the plan the phases follow, from the project root",
  "phases": [
    {
      "id": "P1",
      "name": "Phase title",
      "period": "optional, free text",
      "summary": "optional, one sentence",
      "items": [
        {
          "name": "Item name",
          "kind": "short free label",
          "status": "done | in_progress | todo | withdrawn",
          "note": "optional, 30 words at most, progress only",
          "source": "the lab record that proves the status; required unless the status is todo"
        }
      ]
    }
  ]
}
```

## Components

### The script

```
python "${CLAUDE_PLUGIN_ROOT}/skills/tracking-project-progress/scripts/project_tracker.py" build [--project-root DIR] [--replace-unmarked]
python "${CLAUDE_PLUGIN_ROOT}/skills/tracking-project-progress/scripts/project_tracker.py" check [--project-root DIR]
python "${CLAUDE_PLUGIN_ROOT}/skills/tracking-project-progress/scripts/project_tracker.py" show  [--project-root DIR] [--phase ID]
```

It finds the lab as `artifacts.py` does (`find_lab`, `skills/saving-artifacts/scripts/artifacts.py:187`), unless `--project-root` is given.

`build`:

1. Reads `project_tracker.json` (a byte order mark is accepted) and applies the data rules of D5. On a problem it prints every problem and writes nothing.
2. Composes the page: the page template, with the four font faces at its font marker (each encoded from its font file), the data in its `tracker-data` block, and the project name in its `title` element.
3. Escapes the data for the block: every less-than sign becomes the six-character JSON escape `\u003c` (a backslash, the letter u, then 003c), so the data cannot close its block and still parses to the same values. The project name in the title is escaped as HTML text.
4. Refuses when `index.html` exists without the mark, unless `--replace-unmarked` is given.
5. Writes the page through a temporary file in the same folder, as UTF-8 with LF line ends.
6. Writes `README.md` from its template when the folder has none. It never overwrites one.
7. Prints the counts of `show` and the path it wrote.

`check` applies the data rules and the page rules of D5, prints every problem and exits 1 when one exists. It writes nothing. The page rules are the last three of D5: the page is missing, it lacks the mark, or it differs from the page the script composes now. Every other rule of D5 is a data rule.

`show` prints one line of counts for each phase and one line overall. `show --phase ID` prints the items of that phase: status, kind, name, note and source. It reads the data file only.

Counting, in the script and in the page: an item with the status `withdrawn` is in no total. A phase is complete when it has one counted item at least and every counted item is done. It is in progress when one counted item at least is done or in progress. In every other case it is not started.

### The templates

- `templates/index.html`: the baseline page of issue 8 with these differences, and no other:
  1. No link to a font service. The style block holds a font marker where `build` puts the font faces.
  2. The fourth status of D6: its mark, its name style, its screen-reader text, and a legend entry and a count part that appear only when the data holds a withdrawn item.
  3. The footer names `project_tracker.json` as the file to edit, and says that the lab builds the page from it. It no longer tells the reader to edit the data block.
  4. The first comment is the mark, the sentence that the page is built and must not be edited, and the two font copyright lines with the license name.
  5. The `title` element holds the project name.
  6. A `meta` element named `claude:search` holds a generic description of the page.
  7. American spelling in comments.
  8. The data block holds a short invented example, valid under D5, that `build` replaces.
- `templates/fonts/`: the four WOFF2 files (Chakra Petch 500 and 600, IBM Plex Sans 400 and 500), the two license texts, and a source list with the origin, the version and the SHA-256 of each font file. `build` writes one `@font-face` rule for each file, with the file as a base64 data URI.
- `templates/README.md`: the lab README. It says what the three files are, that only the data file is edited, the commands, the four status words with the record that each needs, the content rules, the line `Published page: none`, and the font names with their license.

### The skill text

`description`: when to use it and nothing else. It triggers when the project tracker is built, updated or read: the project has a plan or known milestones and no tracker; a status changed in a lab record; a session closes; a stage approval is logged; an experiment starts or ends; a role needs the progress of the project by phase.

Sections:

- **Build.** Find the plan: the document the researcher names, else the roadmap record when it has rows. With no plan, ask the researcher for the phases and milestones, one question at a time. Propose the phases and items; each item states its kind and, where a record exists, its status and source. Write nothing before the researcher agrees. With no plan document, write the agreed phases into the roadmap record first, one row for each phase, and log one row in the decision log with the researcher as approver. Then write the data file, run `build` and `check`, show the counts, and offer the published page.
- **Update.** The lead session edits the data file: the status comes from the record, `source` names the record, the note is progress only, and `updated` is today. Then `build`, then `check`. The moments: the session close; a logged stage approval; the start or the end of an experiment; a change of the plan, which the researcher agrees to first.
- **Read.** Use `show`. Never open `index.html`.
- **Adopt.** The steps of D9, for a tracker that a lab made by hand.
- **The status words**, as a table: each of the four words with the record that proves it.
- **The published page**, as D8 says.
- **Binding rules**, each a sentence that the skill-content test holds:
  - "A status without a record is to do."
  - "No phase and no item enters the tracker before the plan or the researcher gives it."
  - "The tracker holds progress only: counts of runs, never a result or a score."
  - "`project_tracker.json` is the only file a role edits; the script writes the page."
- **Warning signs**, as a table of thoughts and their corrections: the status that gets its record later; the start from the seven stages; the quick edit of the page; the note that needs the result; the check that can wait.

### The texts that point to the skill

- `skills/holding-lab-meetings/SKILL.md`:
  - Session opening, step 1: where the lab has a project tracker, also read its counts with `science-ultrapowers:tracking-project-progress`.
  - Session opening, step 2: where the lab has rows in its roadmap record and no project tracker, the lead session searches the decision log for a row about the project tracker. With no such row, or with a latest row that does not decline a tracker, the recommended next action names the project tracker. Where the lab has a project tracker that is not adopted (D9), the status says so.
  - Session close: a new step 3, before the close note: where the lab has a project tracker, update it and run its check as `science-ultrapowers:tracking-project-progress` says; a non-zero exit is fixed before the next step. For a tracker that is not adopted (D9), the close note says so and the close goes on. The steps become six, and the warning sign that names "the five steps" names six.
  - Stage approval review: a new step 5: where the lab has a project tracker, update it.
- `skills/initializing-a-research-lab/SKILL.md`, "Ask first": a new item for the whole lab and the writing track. It asks whether the project has a plan document or known milestones. On a yes, the lab builds the tracker with `science-ultrapowers:tracking-project-progress` after the set-up. On a no, the set-up writes nothing for it. A re-run asks again when the lab has no tracker and the decision log holds no row that declines one. `platforms/codex/initializing-a-research-lab.md` gets the same item where it holds that list.
- `skills/using-science-ultrapowers/SKILL.md`: one line that names the skill and its three uses.
- `agents/research-project-manager.md`: the skill joins the `skills` list, and the sentence about `research_lab/planning/` names the project tracker.

### Files

Created:

- `skills/tracking-project-progress/SKILL.md`
- `skills/tracking-project-progress/scripts/project_tracker.py`
- `skills/tracking-project-progress/scripts/tests/test_project_tracker.py`
- `skills/tracking-project-progress/templates/index.html`
- `skills/tracking-project-progress/templates/README.md`
- `skills/tracking-project-progress/templates/fonts/` (four WOFF2 files, two license texts and the source list)
- `docs/science-ultrapowers/evals/tracking-project-progress/` (the scenarios, the baseline, the runs with the skill, the grading)

Changed:

- `skills/holding-lab-meetings/SKILL.md`, `skills/initializing-a-research-lab/SKILL.md`, `skills/using-science-ultrapowers/SKILL.md`, `agents/research-project-manager.md`, and `platforms/codex/initializing-a-research-lab.md` where it applies
- `docs/science-ultrapowers/terminology.md`: one dictionary entry, "project tracker", in "Team and coordination", with the source "this plugin". It states what the tracker is not: the roadmap, the work plan, and the status word of a withdrawn publication.
- `tests/claude-code/test-skill-content.sh`: the four binding sentences
- `tests/claude-code/test-terminology.sh`: the scan also reads the page template and the lab README of the new skill
- `.gitattributes`: the line `*.woff2 binary`
- `README.md` (one row in the command table and one in the skill table), `docs/testing.md`, `RELEASE-NOTES.md`, `docs/science-ultrapowers/evals/README.md`
- The two manifests through `scripts/bump-version.sh 0.4.0`, and the two `User-Agent` strings
- `docs/science-ultrapowers/evals/holding-lab-meetings/` and `docs/science-ultrapowers/evals/initializing-a-research-lab/`: new runs for the changed text

Not changed, on purpose: `init_lab.py`, `skills/running-the-lab/SKILL.md`, the lab templates, the hooks.

## Data flow

- **In:** the plan document, the answers of the researcher, and the lab records that prove each status. The lead session reads them and writes the data file.
- **Stored:** `project_tracker.json` and `README.md` are lab records under `research_lab/planning/tracker/`, committed with `research_lab/` at the session close. `index.html` is built output in the same folder, also committed, so the page opens from a clone.
- **Out:** the page on the researcher's screen, and the counts that `show` prints for a role.
- **Process boundary:** the script reads its templates from the plugin root and writes only in the tracker folder of the project.
- **Trust boundary 1:** every string of the data file is text from outside the page. The script escapes `<` in the block, and the page escapes each value before it puts the value into the document, as the baseline page does.
- **Trust boundary 2:** a published page leaves the machine. It holds the project name, the phase and item names, the notes and the sources. It leaves only after the researcher agrees, and the rule "progress only" keeps results out of it.

## Error handling

- **Invalid data:** `build` and `check` print every problem with its place in the data (for example the phase and item index) and exit 1. `build` writes nothing, and an existing page stays as it was.
- **Stale page:** `check` says that the page differs from the data or from the current template, and names `build` as the correction.
- **Unmarked page:** `build` refuses, says that the page was not built by the script, and names the flag. The skill asks the researcher before it uses the flag.
- **No lab, a lab in the 0.1 layout, or a usage error:** exit 2 with one line. For the 0.1 layout the line is the standard migration message.
- **No tracker in the lab:** `build`, `check` and `show` say that the lab has no project tracker data and exit 1. The session close step runs only where the lab has one, so this is never a failure of the close.
- **A template without its markers,** or with more than one of a marker, or a missing font file: `build` and `check` refuse and name what is missing. This protects against a damaged installation.
- **A failed write:** the temporary file is removed and the old page stays.
- **A failed or impossible publish step:** one line in the session; it never blocks the close.
- **Never silent:** a refused build, a stale page, a missing `source`, a long note.

## Testing

Python unittest, in `skills/tracking-project-progress/scripts/tests/test_project_tracker.py`. The runner `tests/claude-code/run-tests.sh` finds the folder. Each test runs the script in a temporary folder.

| Requirement | Test |
|---|---|
| The page is the template plus the fonts, the title and the data, and nothing else | A build of valid data; a comparison of the page with the template outside those three places |
| No remote call | The composed page has no `link` element, no `src` attribute, no `@import` and no `url(` that starts with `http` |
| One design | The color tokens of the template equal the table in "Constraints" |
| Fonts as data | The built page holds four `@font-face` rules; each data URI decodes to the bytes of its font file; the SHA-256 of each font file equals the source list |
| Data rules of D5 | One test for each rule: accepted at the limit (30 words, 24 characters), refused above it; every problem reported in one run |
| A status needs a source | `done`, `in_progress` and `withdrawn` with an empty source are refused; `todo` is accepted |
| Withdrawn is in no total | The counts of `show` and the phase state for the cases of D6 |
| Escaping | A project name and a note with markup characters; the block cannot be closed from the data |
| The two copies agree | `check` passes after `build`; it fails after a change of the data, of the page or of the template |
| CRLF | `check` passes on a page with CRLF line ends |
| Never overwrite | A refused build leaves the old page; an unmarked page is refused and the flag replaces it; an existing README stays |
| Nothing under the plugin root | The template folder is unchanged after every command |
| Exit codes | 0, 1 and 2 for their cases, with the 0.1 layout message |
| Reading | `show` and `show --phase` print the counts and the items and write nothing |

Shell tests, run by `bash tests/claude-code/run-tests.sh`: the four binding sentences in `test-skill-content.sh`; `test-terminology.sh` over the new skill, script and template; `test-no-foreign-harness.sh`; the skill-size and session-primer limits; `test_init_track_texts.py` with the new lines of `holding-lab-meetings`.

Evidence for the prose changes: pressure tests as `science-ultrapowers:writing-skills` describes, with a baseline and a run with the skill for each scenario, kept under `docs/science-ultrapowers/evals/`. The scenarios cover at least: a session close under time pressure after a status changed; a request for a tracker in a project with no plan; a status that a role wants to set before its record exists; a note that holds a result; the set-up question. The plan states the number of model runs, and the owner approves it first.

Checks of the page, recorded in the evaluation folder. The builder runs four of them on the machine, with a browser that it starts for the check; the data folder of that browser stays outside the repository and outside every folder that is shared. The four checks: the page opens from a local file with the network off and keeps its fonts, in two browsers; the layout at 400px; keyboard use only; reduced motion on.

The owner runs one check, because it uses the owner's account: one publish of the page from a Claude client, private, and one update to the same link. The plan ends with this step as a hand-over list, and the release waits for it.

## Left to the builder

- **The font files.** IBM's own WOFF2 files for IBM Plex Sans 400 and 500, without a change, and Latin WOFF2 files for Chakra Petch 500 and 600. Where IBM publishes a file with Latin characters only, use it. The limit: the composed page with the example data stays under 300 kB. When the limit cannot be met, stop and tell the owner.
- **The shape of the withdrawn mark,** within D6: it differs in shape from the three marks and uses the faint color.
- **The structure of the script.** It can start from the owner's existing build script where that fits, with no identifier of a real project in it.
- **The wording** of the messages, the README and the skill, within the terminology standard and the binding sentences above.
- **The layout of the output of `show`:** lines or a table.
- **The name of the font marker** in the page template, and the file name of the font source list.
- **The pressure scenarios** beyond the five named above.

## Definition of done

- `bash tests/claude-code/run-tests.sh` passes, with the new unit tests in it.
- In a new lab, the set-up asks the plan question. After a yes and the conversation, `research_lab/planning/tracker/` holds the three files, and the page opens by double-click with the design of issue 8.
- In a lab with no plan and a no, the set-up writes no tracker file, and nothing in the lab holds a prescribed phase.
- A run of `build` on unchanged data changes no byte of the page.
- After a status change and `build`, the item, the counts and the bars follow, and `check` exits 0.
- `check` exits 1 for a note of 31 words, for a done item with no source, and for a page edited by hand.
- A tracker with withdrawn items shows them with the mark and the struck name, and its totals leave them out. A tracker without them shows no trace of the status.
- The page holds no remote call, and it looks the same with the network off.
- The four page checks of "Testing" are recorded, and the owner's publish check is done.
- A lab with a tracker made by hand closes its session without a stop, and the close note names the tracker as not adopted.
- The pressure runs are recorded, and the skill holds its rules in each run with the skill.
- The dictionary holds the entry "project tracker". The release notes, the README, the test document and the version 0.4.0 are in place.

## Repositories in scope

`.`

## Assumption ledger

| # | Question | Chosen answer | Confidence | Reason |
|---|---|---|---|---|
| 1 | Does a copyright notice in the page plus the license texts in the plugin satisfy condition 2 of the font license? | Yes | low | My reading of the license text; no legal review |
| 2 | Does IBM publish WOFF2 files of IBM Plex Sans 400 and 500 that the plugin can embed without a change? | Yes | high | Read in IBM/plex at `@ibm/plex-sans@1.3.6`; the shipped files have the same checksums |
| 3 | Does a font given as a data URI load on a local page in current browsers? | Yes | high | Measured in Edge and Chrome, seen in Firefox (the page checks) |
| 4 | How large is the built page? | Under 300 kB | high | 98 kB for the example data and 120 kB for 60 items |
| 5 | Who edits the data file? | The lead session only; every role reads | medium | The owner said "the specialists or the lab"; one writer prevents lost edits |
| 6 | Which set-ups ask the plan question? | The whole lab and the writing track | medium | Both hold the planning folder; the owner's answer named the level of detail, not the set-ups |
| 7 | Where does the lab record that the researcher declined a tracker? | One row of the decision log | medium | It is a scope decision; lab memory refuses it |
| 8 | What does the session close do with a tracker that is not adopted? | It names it in the close note and goes on | medium | An update of the plugin must not stop a close |
| 9 | Who runs the page checks and the publish check? | The builder runs the four page checks; the owner runs the publish check | medium | The publish check uses the owner's account |
| 10 | Does the status word `withdrawn` conflict with the dictionary's withdrawn publication? | It stays; the new entry states the difference | medium | The owner's word in issue 8 and in a live tracker |
| 11 | What does a track lab without a roadmap record get when the phases come from the conversation? | The skill writes the record with the template's header | medium | The roadmap record is the owner's choice for these phases |
| 12 | Which cells of a new roadmap row does the lead session fill? | The phase, its objective and a status phrase | medium | The conversation gives no more |
| 13 | Is the kind of an item free text? | Yes, 24 characters at most | medium | Follows the owner's statement on project types; the owner's script had five fixed kinds |
| 14 | Does `check` refuse a key that the format does not have? | Yes | medium | A typing error cannot hide a field |
| 15 | Which paths in a `source` does `check` test? | Only paths under `research_lab/` | medium | Sources are mostly record identifiers |
| 16 | Does `check` test numbers in a note against the rule "progress only"? | No; the skill carries the rule | medium | A heuristic refuses valid notes |
| 17 | Where is the session close step? | Step 3, before the close note | medium | The note can quote the counts |
| 18 | What does the skill call the page that a client publishes? | "Published page" | medium | "Artifact" means a saved deliverable in the lab |
| 19 | Does the template hold the search description of the publishing service? | Yes, generic text | medium | The service asks for it; it does no harm in a local page |
| 20 | When do the legend and the counts show "withdrawn"? | Only when the data holds such an item | high | A tracker without one looks exactly like the baseline |
| 21 | What state has a phase with only withdrawn items? | Not started | high | It has no counted item |
| 22 | Which role loads the skill by default? | The Research Project Manager | high | It maintains the planning records |
| 23 | Is a closing-tag sequence in a value still refused, as in the owner's script? | No; the less-than sign is escaped | high | The escape already makes the block safe |
| 24 | Does a lab template change? | No | high | A lab's copies of the templates are never overwritten, so the rule lives in the skill text |
| 25 | May the repository hold binary font files? | Yes, four WOFF2 files | high | The rules forbid Git Large File Storage only, and PNG files are there already |
| 26 | May the plan change `test-terminology.sh`? | Yes, to scan the two new templates | high | Without it no test reads them |
