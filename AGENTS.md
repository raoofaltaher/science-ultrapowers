# science-ultrapowers — contributor guide

science-ultrapowers is a research-lab methodology for Claude Code, Claude Chat and Cowork, Codex, and ChatGPT: fourteen research roles, seven stages from Question to Publication (each ending in a stage approval), a DOI-verified evidence rule, a versioned artifact archive and lab memory, with migration from Claude Science. See `docs/platforms.md` for the platform capabilities.

## Skills are code

- Skills shape agent behavior. Binding rules, rationalization tables and warning signs are deliberate devices, not decoration.
- A skill's `description` says only when to use it ("Use when..."), never its workflow.
- No new or changed skill without a pressure test, as `science-ultrapowers:writing-skills` describes.
- Keep "the researcher": it is deliberate terminology for the person the lab serves (the roster row "Principal Researcher (you)").
- Cross-reference skills as `science-ultrapowers:<skill>`, never with `@` links.
- Skills name actions, not tool names.
- Every plugin text follows `docs/science-ultrapowers/terminology.md`. `tests/claude-code/test-terminology.sh` enforces its not-approved list, the stage codes, the spelling list and the abbreviation rule. `tests/terminology-allow.txt` lists the paths still to be renamed (empty after phase 0).

## What the plugin may contain

- Runtime dependencies are bash (Git for Windows on Windows), node 22+ and the Python 3.11+ standard library only. No pip packages.
- Nothing project-specific (no research-project paths, no decision ids) and nothing Claude-Science-specific.
- No `CLAUDE.md` at the repository root. Claude Code does not load it from a plugin; instructions live in skills.
- Nothing is ever written under the installed plugin root.
- No Git Large File Storage (LFS) in this repository.
- `tests/claude-code/test-no-foreign-harness.sh` enforces these rules: no project-specific or Claude-Science-specific string (the design documents under `docs/science-ultrapowers/specs/` and `plans/` included), no unsupported harness name or template remnant, no root `CLAUDE.md`, an executable bit on every script and hook in the index, and no Git LFS attribute. Review runtime dependencies and writes to the installed plugin root by hand. Keep host adapters under `platforms/` and build packages from tracked source.

## Windows

- Git records new files as 100644 here, so stage every script with `git add --chmod=+x`.
- `.gitattributes` keeps hooks and scripts LF.
- Hooks run through `hooks/run-hook.cmd`.

## Testing

`bash tests/claude-code/run-tests.sh` runs every test. See docs/testing.md.

## Releasing

- `scripts/bump-version.sh <version>` updates both Claude manifests. The OpenAI packages inherit the plugin version when built.
- Add a `## <version>` heading at the top of RELEASE-NOTES.md; `tests/claude-code/test-version-sync.sh` checks the manifests against it.
- `scripts/bump-version.sh --check` reports drift.
- The `User-Agent` strings of `verify_doi.py` and `search_openalex.py` carry the version; `tests/claude-code/test-version-sync.sh` checks them, and the bump script does not change them.
- Build the ZIPs and publish the marketplace directories from the tagged source as `docs/platforms.md` describes.

## Changes

One problem per change.
