# agent-workflows

Claude Code plugin marketplace (`qjcina`) with reusable development workflow plugins.

## Plugins

### devflow

Implementation pipeline for AI-assisted changes.

| Part | What it does |
|---|---|
| `/devflow:comment-cleanup` | Classifies comments added in the current change (excuse / explanation / docs): fixes minor excuses, raises the rest, removes needless explanations, aligns docs with the repo's style. |
| `/devflow:review-loop` | Fresh-context reviewer subagent reviews the diff against the requirement; findings are fixed or rebutted over up to 3 rounds. |
| `/devflow:decision-record` | Writes a decision record, checks it against existing ones and keeps links and the index consistent. Also accepts, rejects or retires records and checks the whole set. A repo's own rules and template override the bundled defaults. |
| `/devflow:feature-record` | Creates, updates or checks the living doc for one feature: how it works at a high level, key files, limits and links to its decision records. |
| `devflow:reviewer` agent | Read-only reviewer subagent (Read/Glob/Grep only) used by review-loop. |
| Hooks | Track code files where Claude wrote comment lines; on Stop, nudge Claude once to run comment-cleanup. |

Requires `python3` and `git` on `PATH`.

## Install

In a project's `.claude/settings.json` (shared with all contributors):

```json
{
  "extraKnownMarketplaces": {
    "qjcina": { "source": { "source": "github", "repo": "qjcina/agent-workflows" } }
  },
  "enabledPlugins": {
    "devflow@qjcina": true
  }
}
```

Or for yourself only:

```bash
claude plugin marketplace add qjcina/agent-workflows
claude plugin install devflow@qjcina
```

## Development

```bash
claude plugin validate .
claude --plugin-dir ./plugins/devflow     # try local changes in one session
```

Bump `version` in `plugins/devflow/.claude-plugin/plugin.json` on every change; users update with `/plugin marketplace update qjcina`.
