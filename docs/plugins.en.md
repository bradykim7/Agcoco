# Plugins

Claude Code plugin marketplace bundles under [`plugins/`](../plugins/). Each subdirectory is a self-contained plugin: a `.claude-plugin/plugin.json` manifest plus its `commands/`, `agents/`, and/or `skills/`.

These are consumed via the marketplace UI:

```bash
/plugin marketplace add bradykim7/Agcoco
/plugin install <plugin-name>@agcoco
```

The top-level [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json) advertises every plugin in the directory.

> 한국어: [plugins.kr.md](./plugins.kr.md)

## Inventory

| Plugin | Contents | Purpose |
|--------|----------|---------|
| [`planning`](../plugins/planning/) | commands + agents | Plan lifecycle — `create-plan`, `implement-plan`, `iterate-plan`, `validate-plan` + 8 bundled subagents |
| [`workflow`](../plugins/workflow/) | commands + agents + skill | Core meta commands — `workfinish`, `debug-project`, `research`, `ask-codex`, `export-context`, 5 bundled subagents, and the `harness-review` skill |
| [`testing`](../plugins/testing/) | commands | Affected-endpoint tracing — `affected-endpoints` |
| [`git-tools`](../plugins/git-tools/) | commands + skills | Commit & PR — `commit-mailplug`, `commit-suggest`, `pr-description` + `git-guardrails-claude-code`, `setup-pre-commit` |
| [`engineering-skills`](../plugins/engineering-skills/) | skills | Engineering workflow skills (11) — `setup-matt-pocock-skills`, `diagnose`, `tdd`, `triage`, `to-prd`, `to-issues`, `zoom-out`, `improve-codebase-architecture`, `prototype`, `grill-with-docs`, `grill-me` |

## What each CLI loads

Checked on 2026-12-11 with Claude Code 2.1.332 and Codex CLI 0.175.0. The table records what each CLI discovered. The checks did not exercise live Jira requests, PR creation, or model output quality.

| Marketplace pack | Registered in Claude Code | Skills read by Codex |
|---|---|---|
| `planning` | 4 commands, 8 agents | 0 |
| `workflow` | 5 commands, 5 agents, 1 skill | `harness-review` |
| `testing` | 1 command | 0 |
| `git-tools` | 3 commands, 2 skills | `git-guardrails-claude-code`, `setup-pre-commit` |
| `engineering-skills` | 11 skills | All 11 skills |

Use the `/plugin install` command above in Claude Code. For example, `/planning:create-plan` creates a plan. To install a skill pack from the same marketplace in Codex, run these commands in your shell.

```bash
codex plugin marketplace add bradykim7/Agcoco
codex plugin add engineering-skills@agcoco
```

Start a new Codex session and open `/skills` to select a skill. Codex lists `planning` and `testing` in the catalog with no callable skills. [Codex plugin documentation](https://learn.chatgpt.com/docs/plugins)

## Personal installation

| Installed by `./install.sh` | Claude Code | Codex CLI |
|---|---|---|
| Shared instructions and repository skills | Instructions and 21 skills | Instructions and 21 skills |
| 14 personal commands | All registered. `jira-daily` requires Jira MCP | No command registrations |
| 12 custom agents | All registered | No role registrations |
| Session and Git hooks | Both registered in Claude settings | No hook registrations |
| Skill creation | Anthropic plugin, invoked as `/skill-creator:skill-creator` | Built-in `$skill-creator` |

Each CLI supplies its own `skill-creator`. To install it separately in Claude Code, run `claude plugin install skill-creator@claude-plugins-official --scope user`. [Claude Code skill evaluation](https://code.claude.com/docs/en/skills#run-evals-with-skill-creator) · [Codex skills](https://learn.chatgpt.com/docs/build-skills)

Invoking `git-guardrails-claude-code` in either CLI installs hooks for Claude. Invoke `zoom-out` and `setup-matt-pocock-skills` explicitly. If personal skills disappear in Claude, rerun `./install.sh` from the checkout used to install the harness and start a new session. [Full inventory in Korean](harness-features.kr.html)

Both official skill validators accepted a valid example and rejected a malformed one. Running their Python scripts separately requires PyYAML. Both validators accepted 19 of the 21 repository skills. The two manual skills load in both CLIs, but both validators reject the Claude-specific `disable-model-invocation` field.

## Plugin layout

```
plugins/<name>/
├── .claude-plugin/
│   └── plugin.json          ← name, description, version
├── commands/                ← (optional) slash commands shipped by this plugin
│   └── *.md
├── agents/                  ← (optional) subagents shipped by this plugin
│   └── *.md
└── skills/                  ← (optional) skills shipped by this plugin
    └── <skill-name>/
        └── SKILL.md
```

## Adding a new plugin

1. Create `plugins/your-plugin/.claude-plugin/plugin.json`:
   ```json
   {
     "name": "your-plugin",
     "description": "One-line summary",
     "version": "1.0.0"
   }
   ```
2. Add `commands/` and/or `skills/` next to the manifest. Include referenced custom agents in `agents/` and retain upstream license notices for redistributed skills.
3. Register the plugin in [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json).
4. Users install via `/plugin install your-plugin@agcoco`.

Run `bash scripts/check-plugin-sync.sh` before distribution to check command, skill, and agent copies and missing agent dependencies.

For each changed pack, bump `version` in its `.claude-plugin/plugin.json` before release. Existing installs retain the cached copy when the version is unchanged, even if the repository has new commits. See the [official version resolution reference](https://code.claude.com/docs/en/plugin-marketplaces#version-resolution-and-release-channels).
