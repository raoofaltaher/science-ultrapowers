# Install science-ultrapowers

Use the [README setup steps](../README.md#install) for marketplace registration, plugin installation, and the first session on each client.

## Claude Code

If your repository access uses GitHub credentials, run `gh auth setup-git` once so Claude Code can use those credentials. After updating the plugin, use `science-ultrapowers:initializing-a-research-lab` to review changes to an existing lab. [Claude Code marketplace docs](https://code.claude.com/docs/en/plugin-marketplaces)

## Claude on the web and Claude Desktop

Claude Chat uses skills and supplied files, the project tracker included. Cowork runs plugin hooks and subagents when the session has the required tools. An install made in Claude can sync to Claude Code 2.1.273 or later when both use the same Claude account. [Claude plugin help](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)

## Codex CLI and local Codex in the ChatGPT desktop app

After a plugin update, start a new local session and review any changed hooks. You can ask to use `science-ultrapowers:using-science-ultrapowers` to load the session primer on demand. [Marketplace commands](https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli) · [Hook trust](https://learn.chatgpt.com/docs/hooks#review-and-trust-hooks)

Setup refreshes generated project role files while their contents match the generated version and reports files with local changes. [Custom agents](https://developers.openai.com/codex/subagents#custom-agents) · [Instruction file precedence](https://developers.openai.com/codex/guides/agents-md)

If Git for Windows reports `Filename too long` while adding the marketplace, use a shorter Codex home path or enable `core.longpaths` in the Git configuration for your client.

## ChatGPT on the web and the ChatGPT desktop app

After a workspace import, review the import results and installation policy. The workspace sync follows the selected branch. For a private install, use Plugin Creator to update the existing plugin with the new ZIP. Public directory listings require OpenAI review. [Workspace import](https://learn.chatgpt.com/docs/enterprise/plugin-management) · [ChatGPT plugin guide](https://learn.chatgpt.com/docs/plugins) · [Public submission](https://developers.openai.com/plugins/deploy/submission)

Ask to use science-ultrapowers to start the lab, or attach your project brief, last handover and the decision and review entries for the next task. Chat and hosted Work use the files they can access. The project tracker works here from a supplied `project_tracker.json`: where the chat can run code, the skill `tracking-project-progress` builds the page and returns both files for download. The other local scripts, Git commits and lifecycle hooks belong to the local project workflow. The chat skill produces a lab handover and keeps an independent review pending until the report is available. Where Work exposes subagents, it can assign non-author reviewers to a separate context. [Subagent availability](https://developers.openai.com/codex/subagents#availability)

## Release packages

Build from the clean release tag. Use an empty directory outside the source checkout.

```text
python scripts/build-distributions.py <output-directory>
```

Publish the two platform ZIPs as assets on the matching GitHub release. Publish the contents of `marketplaces/` as the root of `openai-marketplace`, using a regular commit that names the release tag and source revision. The root catalog serves Codex. Its `chatgpt/` catalog serves workspace import. Verify the catalog and the assets from GitHub. Retry an interrupted deployment with the same source tag and check whether the branch or assets already match before republishing. Leave the live catalog at its current version when rebuilding an older release.
