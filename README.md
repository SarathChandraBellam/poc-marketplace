# poc-marketplace

A sample [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces). Each plugin shows a different way to extend Claude Code.

| Plugin | Shows | What you get |
| --- | --- | --- |
| `poc-code-reviewer` | Agent and skill | `/poc-code-reviewer:review-changes`, which runs the read-only `reviewer` agent |
| `poc-safety-guard` | Hook | Asks before commands such as `rm -rf` or `git push --force` |
| `poc-dev-utils` | MCP server | `generate_uuid`, `hash_text` and `base64_convert` tools |

`poc-safety-guard` and `poc-dev-utils` need `python3` on your PATH. There is nothing else to install.

`poc-safety-guard` matches patterns to catch accidents. It is not a security boundary.

## Install

In Claude Code, add the marketplace:

```text
/plugin marketplace add SarathChandraBellam/poc-marketplace
```

Then install a plugin:

```text
/plugin install poc-code-reviewer@poc-marketplace
```

## Layout

```text
.claude-plugin/marketplace.json     the catalog: lists every plugin and where it is
plugins/<name>/
  .claude-plugin/plugin.json        the plugin's name, version and description
  skills/<skill>/SKILL.md           skills
  agents/<agent>.md                 agents
  hooks/hooks.json                  hooks
  .mcp.json                         MCP servers
tests/                              tests for the hook and the MCP server
```

## Add a plugin

1. Create `plugins/<name>/.claude-plugin/plugin.json` and the plugin's files.
2. Add an entry to `plugins` in `.claude-plugin/marketplace.json`, with `"source": "./plugins/<name>"`.
3. Run the checks below.

When you change a plugin, raise `version` in its `plugin.json`. Installed copies update only when the version changes.

## Check

```bash
claude plugin validate .
```

```bash
python3 -m unittest discover tests
```
