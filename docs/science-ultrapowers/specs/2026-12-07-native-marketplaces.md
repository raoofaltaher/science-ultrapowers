# Native marketplaces and plugins

Status: draft, 2026-12-07. Ticket: none.

## Intent

The researcher can install science-ultrapowers on their chosen surface and resume with the lab rules that surface can execute. The same project can use both local runtimes without changing its lab records. A chat with supplied files can carry a traceable handover to another session.

## Goals, non-goals and anti-goals

- Retain the current Claude marketplace identity. Add the installation path for Claude on the web and in the desktop app, including Cowork.
- Ship a native Git marketplace for local Codex and an importable ChatGPT workspace marketplace. Produce a portable, skills-only submission package for ChatGPT Chat and Work.
- Preserve the fourteen research roles, seven stage approvals, evidence rule, registration check, artifact archive and memory. In local Codex, configure the roles in the project. In chat, leave unavailable checks pending and provide an independent review assignment.
- Keep each installation honest about the files and execution facilities it can reach. An upload, a change of role in the same session, or a self-report never substitutes for a record, an independent review, or the researcher's approval.
- Scope includes deployment on the existing GitHub repository and private ChatGPT package ingestion where available. A public directory listing also depends on the vendor's verified developer, attestation, and review workflow.

## Constraints

- Python 3.11 standard library for package generation and adapters. Retain the existing Claude Code installation and Git for Windows support. Keep executable files executable and package paths relative.
- Keep the canonical `skills/`, `agents/`, `hooks/`, `output-styles/`, and `research_lab/` layout. Put platform adapters under `platforms/` and retain `science-ultrapowers:<skill>` references.
- No dependency on a hosted service for this release. Use only Git-tracked package inputs and include the root and vendored licenses. No release artifact contains lab user data, test fixtures, local configuration, or credentials.
- Write lab setup only after the existing dry-run and apply flow. Never modify either client's installed plugin root or user configuration. Keep existing role files and keep project instructions outside the lab markers.

## Decision record

### D1: Generate distributions from the existing plugin

- **Chosen:** Keep the existing Claude marketplace on the default branch. Build two OpenAI marketplace directories on the `openai-marketplace` distribution branch from the canonical source.
- **Why this one:** Repo marketplaces are native to Codex. ChatGPT workspace admins can import a selected directory and ref. Evidence: [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins) and [workspace import](https://learn.chatgpt.com/docs/enterprise/plugin-management).
- **Rejected:** Uploading the native local package to the public directory would carry lifecycle hooks that fail admission. Maintaining separate editable copies of lab skills would split the project rules. Evidence: [OpenAI submission](https://developers.openai.com/plugins/deploy/submission#automatically-provide-submission-and-review-information) and `skills/running-the-lab/SKILL.md`.
- **Failure points:** Account and host permissions can block installs, trusted hooks can need review again after an update, and project agents require the project layer. Evidence: [Codex hooks](https://learn.chatgpt.com/docs/hooks) and [custom agents](https://developers.openai.com/codex/subagents#custom-agents).
- **Edge cases:** Claude Chat cannot run plugin hooks or subagents. The native plugin provides an explicit chat entry skill, which is also the public OpenAI package entry point. Evidence: [Claude plugin support](https://support.claude.com/en/articles/13837440-use-plugins-in-claude) and [OpenAI plugin support](https://learn.chatgpt.com/docs/plugins).

### D2: Keep distribution and execution scope explicit

- **Chosen:** The root of `openai-marketplace` serves Codex CLI and local Codex in the ChatGPT desktop app. The `chatgpt` path on that branch serves ChatGPT Chat and Work, and its plugin directory is exported as a ZIP.
- **Why this one:** Users can pick a Git ref in Codex and workspace admins can select a marketplace path. The cloud package can also be installed independently. Evidence: [marketplace commands](https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli), [workspace importer](https://learn.chatgpt.com/docs/enterprise/plugin-management), and [plugin ZIP submission](https://developers.openai.com/plugins/deploy/submission).
- **Rejected:** A ZIP alone gives local users no versioned Git catalog and gives workspace administrators no import to sync. Evidence: [workspace importer](https://learn.chatgpt.com/docs/enterprise/plugin-management).
- **Failure points:** Publishing an older build on the live branch would move new installs backwards. My call: publish the current release only and record the source ref on the distribution commit.
- **Edge cases:** My call: keep the cloud package focused on the chat workflow, with a reference to each stage, each role, and canonical research templates. Exclude local runtime procedures from its advertised features.

## Architecture

| Component | Contract |
| --- | --- |
| Claude marketplace | `.claude-plugin/marketplace.json` with the current plugin entry and runtime |
| Local Codex distribution | `.agents/plugins/marketplace.json` and `.codex-plugin/plugin.json` with local hooks, projected skills, and project agent templates |
| ChatGPT distribution | `chatgpt/.agents/plugins/marketplace.json` and one hook-free portable plugin, also packaged as an independent archive |
| Chat entry skill | The researcher's supplied records plus a Markdown handover that links evidence and independent reviews to the current work |
| Project setup | `init_lab.py --host codex` plans the shared lab, `AGENTS.md` and `.codex/agents/*.toml`. Existing Claude projects keep their setup path |

## Components

- Canonical skills and role definitions provide the package inputs. The builder normalizes local skill references, creates native project role files from the fourteen agent definitions, and compiles the chat reference from the same roster and stage rules.
- Codex hooks use the installed plugin root, the session input and the existing lab marker. They send session and memory context and write no files.
- Native testing on Codex 0.165.0 found the hooks through the Codex compatibility manifest. The portable-manifest probe loaded the skills and omitted the hooks, so the builder uses the compatibility format for local Codex and the portable format for ChatGPT.
- The chat workflow uses durable handovers and named reviewer assignments. A separate context must return a report for the same artifact version before the lead records the review. The researcher supplies records for an existing lab and approves release.
- The release builder emits a ChatGPT ZIP and a Claude upload ZIP with matching plugin versions. The Git distribution uses the same build, with all marketplaces referencing paths inside their selected roots.
- The maintainer builds from the clean release tag. The deployed marketplace commit records the source tag and commit. Publication appends to the branch, and retries use the same tag. An older tag may produce archives without replacing the live marketplace.
- A role generated by setup carries a digest of its body. An upgrade replaces a role only when the current body still matches that digest. A handover can resume either a chat or a local lab. The local lead reconciles it as an input against the current archive and decision log before recording anything.

## Data flow

The builder reads tracked release source and writes to an empty output directory. The Git branch and release assets receive package data only. Installation uses the clients' marketplace and plugin stores. The local initializer receives researcher-approved inputs and writes to the project. Chat receives only the records the researcher supplies or explicitly grants access to. A chat handover carries known facts, artifact versions, decisions, checks and pending work.

## Error handling

- Refuse unsafe package inputs and nonempty output directories. Keep private project data out of both ZIPs.
- If native role templates are unavailable, report the missing package files. If the project `.codex` directory resolves outside the project, report it and leave it alone. Preserve role files with collisions and report the names for inspection.
- Hook trust is a client decision. The researcher can start with the session entry skill when automatic context is unavailable.
- A missing approval, inconclusive DOI check, missing full text, wrong artifact version, or missing independent reviewer leaves the stage pending. Produce the handover and request only the missing material.

## Testing

- Run the current shell, Python and Node suite. Add package checks for native layout, stable identity and version, file allowlists, agent definitions, ZIP contents and deterministic builds.
- Exercise Codex project setup in a temporary project. Check dry run, repeat apply, user-edited instructions, role collisions and shared record preservation. Check hook output for the advertised lifecycle events and memory reminders.
- Run chat pressure scenarios with and without the chat entry skill. Try continuation without records and a stale review under time pressure.
- Use clean client profiles for CLI installation and Codex local marketplace discovery. Verify the public Git ref and release assets after publication. Record any account-level UI or review boundary.

## Left to the builder

Choose the smallest implementation for Markdown projection and native hook adaptation. Keep local transport configuration with each client and use the project's existing connector consent rules.

## Definition of done

The repository and ZIPs install through their documented native routes. Tests demonstrate project setup and lab integrity for each runtime. The Git release and marketplace ref are reachable. For any vendor listing, identify whether the release is private, under review, or published.

## Repositories in scope

`.`

## Assumption ledger

| # | Question | Chosen answer | Confidence | Reason |
| --- | --- | --- | --- | --- |
| 1 | How should a chat install expose the lab? | Use a chat entry skill with canonical stage, role, and record references. | High | It can run on subscribed surfaces with the skills feature and preserves the lab's approvals independently of local access. |
