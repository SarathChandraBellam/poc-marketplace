# poc-marketplace

A sample plugin marketplace for both [Claude Code](https://code.claude.com/docs/en/plugin-marketplaces) and [Devin](https://docs.devin.ai/product-guides/plugin-ecosystem). Each plugin shows a different way to extend the agent, and both tools share the same skills, agent and server code.

| Plugin | Shows | What you get |
| --- | --- | --- |
| `poc-code-reviewer` | Agent and skill | `/poc-code-reviewer:review-changes`, which runs the read-only `reviewer` agent |
| `poc-safety-guard` | Hook | Stops commands such as `rm -rf` or `git push --force`: Claude Code asks you first, Devin blocks them |
| `poc-dev-utils` | MCP server | `generate_uuid`, `hash_text` and `base64_convert` tools |

`poc-safety-guard` and `poc-dev-utils` need `python3` on your PATH. There is nothing else to install.

`poc-safety-guard` matches patterns to catch accidents. It is not a security boundary.

## Install in Claude Code

Add the marketplace:

```text
/plugin marketplace add SarathChandraBellam/poc-marketplace
```

Then install a plugin:

```text
/plugin install poc-code-reviewer@poc-marketplace
```

## Install in Devin

Install all three plugins with the [Devin CLI](https://docs.devin.ai/cli/extensibility/plugins/overview) (run `devin auth login` first):

```bash
devin plugins install SarathChandraBellam/poc-marketplace
```

Or install one:

```bash
devin plugins install SarathChandraBellam/poc-marketplace#plugins/poc-code-reviewer
```

In the Devin web app, use **Customize → Plugins → Add plugin → From repository**.

Devin cloud sessions do not load plugin agents, so there `poc-code-reviewer` reviews without the separate agent.

## Layout

```text
.claude-plugin/marketplace.json     Claude Code catalog: lists every plugin and where it is
.devin-plugin/plugin.json           Devin catalog: a root plugin that requires the others
plugins/<name>/
  .claude-plugin/plugin.json        name, version and description for Claude Code
  .devin-plugin/plugin.json         the same for Devin
  skills/<skill>/SKILL.md           skills
  agents/<agent>.md                 agents
  hooks/hooks.json                  hooks for Claude Code
  devin/hooks.json                  hooks for Devin, which uses other tool names
  .mcp.json                         MCP servers
tests/                              tests for the manifests, hook and MCP server
```

## Add a plugin

1. Create `plugins/<name>/` with `.claude-plugin/plugin.json`, `.devin-plugin/plugin.json` and the plugin's files.
2. Add an entry to `plugins` in `.claude-plugin/marketplace.json`, with `"source": "./plugins/<name>"`.
3. Add an entry to `requiredPlugins` in the root `.devin-plugin/plugin.json`.
4. Run the checks below.

When you change a plugin, raise `version` in both of its `plugin.json` files. Claude Code updates installed copies only when the version changes. Devin follows the default branch.

## Check

```bash
claude plugin validate .
```

```bash
python3 -m unittest discover tests
```
