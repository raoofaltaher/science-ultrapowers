# Native marketplaces implementation plan

**Goal**

Release native marketplace and plugin packages for Claude and OpenAI surfaces while keeping one research methodology.

**Sources**

[Design](../specs/2026-12-07-native-marketplaces.md), [Claude marketplace creation](https://code.claude.com/docs/en/plugin-marketplaces), [OpenAI package format](https://developers.openai.com/plugins/build/plugins), [workspace import](https://learn.chatgpt.com/docs/enterprise/plugin-management), and [submission](https://developers.openai.com/plugins/deploy/submission).

## 1. Build and inspect packages

- [ ] Write a test that runs `python scripts/build-distributions.py <empty-output-directory>` twice. Compare the ZIPs and verify identities, local marketplace paths, shared version, Claude runtime, and the absence of hooks in the ChatGPT ZIP.
- [ ] Build the two marketplace roots and archives from Git-tracked inputs. Include copyright and license files and exclude test fixtures. Use the Claude manifest version as the version of both OpenAI manifests.
- [ ] Project local skill instructions and role definitions into the Codex package. Use explicit paths inside the installed package for helpers. Validate the seven stages and fourteen roles against the canonical source when producing chat references.

## 2. Connect the local runtime

- [ ] Test `init_lab.py --host codex` against an empty project and a project that already has native settings and lab records. Verify dry run, held role files, update of intact generated roles, and existing records.
- [ ] Add the Codex project adapter and role generator. Preserve Claude's setup path and shared archive. Distribute read-only session and memory hooks and document hook trust.
- [ ] Verify native catalog discovery, installation, and skill enumeration with isolated local client profiles.

## 3. Verify the chat workflow

- [ ] Run missing-record and stale-review pressure scenarios with the current skills. Add the chat entry skill and rerun them with fresh agents.
- [ ] Check that chat continuation uses supplied records, preserves the artifact version and evidence trail, and produces a handover with pending work. Check that a requested independent review stays pending unless an independent report has returned.
- [ ] Document installation and execution on each named surface. Update the harness guard with narrow allowances for the new adapter paths and keep the existing privacy checks.

## 4. Review and release

- [ ] Run the full suite and native validators. Request independent review, resolve findings, and rerun checks.
- [ ] Update the version and release notes. Deploy the Git marketplace from the clean release commit and publish its archives with the existing GitHub release. Check both native CLI installs from GitHub.
- [ ] Ingest the skills-only package through Plugin Creator if the account permits it. Verify the saved release and skill list. Record any workspace import, vendor review, or UI check that is awaiting access.
