# Install science-ultrapowers

## Claude Code

Register the repository and install the plugin. Project scope applies to the project you opened.

```text
claude plugin marketplace add raoofaltaher/science-ultrapowers
claude plugin install science-ultrapowers@science-ultrapowers --scope project
```

Start a session in the project's root. Ask science-ultrapowers to open the lab session. To update, refresh the marketplace, update the plugin, and restart Claude Code. Use `science-ultrapowers:initializing-a-research-lab` to review any changes to an existing lab. [Claude Code marketplace docs](https://code.claude.com/docs/en/plugin-marketplaces)

## Claude on the web and Claude Desktop

1. Open **Customize → Plugins → Add → Add marketplace → Add from a repository**.
2. Enter `raoofaltaher/science-ultrapowers`. Select **science-ultrapowers** from the marketplace and add it.
3. In Chat, ask to start a science-ultrapowers lab in this chat, or attach the records needed to resume it. In Cowork, give the session access to the project folder and ask it to open the lab session.

You can also upload the `science-ultrapowers-claude-<version>.zip` from [GitHub Releases](https://github.com/raoofaltaher/science-ultrapowers/releases/latest) through **Customize → Plugins → Add**. Claude Chat uses skills and supplied files. Cowork runs plugin hooks and subagents when the session has the required tools. A Claude account install can sync to Claude Code 2.1.273 or later when both use the same Claude account. [Claude plugin help](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)

## Codex CLI and local Codex in the ChatGPT desktop app

Register the local-runtime marketplace from its release branch.

```text
codex plugin marketplace add raoofaltaher/science-ultrapowers --ref openai-marketplace
codex plugin add science-ultrapowers@science-ultrapowers
```

You can also choose the plugin in `/plugins` in the command-line interface or in the desktop Plugins tab after registering the marketplace. Start a new session in the local project. Review the bundled hooks in `/hooks` or the desktop **Settings → Hooks** to enable session and memory reminders. If you leave hooks disabled, ask to use the session primer by name. [Marketplace commands](https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli) · [Hook trust](https://learn.chatgpt.com/docs/hooks#review-and-trust-hooks)

Ask for the setup or upgrade plan before applying it. Setup uses the shared `research_lab/` and adds the lab section to the active `AGENTS.md` or `AGENTS.override.md`, plus fourteen native roles in `.codex/agents/`. Start a new session in the trusted project to load the roles. Setup refreshes its role files while their contents match the generated version and reports any files with local changes. Configure external connectors in Codex after reviewing their permissions. [Custom agents](https://developers.openai.com/codex/subagents#custom-agents) · [Instruction file precedence](https://developers.openai.com/codex/guides/agents-md)

To refresh the catalog, run `codex plugin marketplace upgrade science-ultrapowers`. Update the local plugin from the Plugins view if it offers an update, then start a new session and review any changed hooks. Local helper scripts use Python 3.11 or later, Node.js 22 or later, and Bash for the bundled shell workflows. The lab project needs Git Large File Storage (LFS) to archive files above its configured threshold.

If Git for Windows reports `Filename too long` while adding the marketplace, use a shorter Codex home path or enable `core.longpaths` in the Git configuration for your client.

## ChatGPT on the web and the ChatGPT desktop app

For a workspace, an admin can import the native cloud marketplace. Open **Admin → Plugins → Add → Import marketplace** and enter these values.

| Field | Value |
| --- | --- |
| Source | `https://github.com/raoofaltaher/science-ultrapowers` |
| Path | `chatgpt` |
| Branch, tag, or commit | `openai-marketplace` |

Review the import results. Workspace members can then install **science-ultrapowers** from **Plugins**. The workspace sync follows the branch. [Workspace import docs](https://learn.chatgpt.com/docs/enterprise/plugin-management)

For a personal install, give the `science-ultrapowers-chatgpt-<version>.zip` from [GitHub Releases](https://github.com/raoofaltaher/science-ultrapowers/releases/latest) to Plugin Creator and ask it to save the package privately. Install it from **Plugins** under your account, then start a new Chat or Work session. Public directory discovery begins when a publisher completes OpenAI review and publishes the package. [ChatGPT plugin guide](https://learn.chatgpt.com/docs/plugins) · [Public submission](https://developers.openai.com/plugins/deploy/submission)

Ask to use science-ultrapowers to start the lab, or attach your project brief, last handover and the decision and review entries for the next task. Chat and hosted Work use the files they can access. Local scripts, Git commits and lifecycle hooks belong to the local project workflow. The chat skill produces a lab handover and keeps an independent review pending until the report is available. Where Work exposes subagents, it can assign non-author reviewers to a separate context. [Subagent availability](https://developers.openai.com/codex/subagents#availability)

## Release packages

Build from the clean release tag. Use an empty directory outside the source checkout.

```text
python scripts/build-distributions.py <output-directory>
```

Publish the two platform ZIPs as assets on the matching GitHub release. Publish the contents of `marketplaces/` as the root of `openai-marketplace`, using a regular commit that names the release tag and source revision. The root catalog serves Codex. Its `chatgpt/` catalog serves workspace import. Verify the catalog and the assets from GitHub. Retry an interrupted deployment with the same source tag and check whether the branch or assets already match before republishing. Leave the live catalog at its current version when rebuilding an older release.
