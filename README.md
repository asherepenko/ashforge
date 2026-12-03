# ashforge

Multi-agent engineering plugins for [Claude Code](https://docs.claude.com/en/docs/claude-code/plugins), [Codex](https://openai.com/codex) (CLI / App), and — via capability-profile adaptation — Zcode, pi, and Antigravity.

A personal plugin marketplace by [Andrew Sherepenko](https://github.com/asherepenko).

## Plugins

| Plugin | What It Does |
|--------|--------------|
| [`android-expert-toolkit`](./plugins/android-expert-toolkit) | Android knowledge: router skill, adversarial testing and error-handling skills, vendored official Android skills, 80/20 pattern detection, 5 standalone agents (architect, developer, compose, gradle, testing) |
| [`ios-expert-toolkit`](./plugins/ios-expert-toolkit) | iOS knowledge: router skill, TCA and SwiftUI skills, pattern detection, vendored community and Xcode 27.2 skills, the Xcode MCP, 5 standalone agents (architect, developer, SwiftUI, build, testing) |
| [`avengers-council`](./plugins/avengers-council) | 8-member engineering advisory board (+ Captain America orchestrator) for plan and code review through structured 3-round debate with domain scoring and security veto |
| [`typescript-native-lsp`](./plugins/typescript-native-lsp) | TypeScript/JavaScript code intelligence through the TypeScript 7 native language server (`tsc --lsp`). Claude Code only |

The three toolkit plugins ship dual manifests: `.claude-plugin/plugin.json` for Claude Code, `.codex-plugin/plugin.json` for Codex. Skills are the only entry point — slash commands were retired in 3.0.0. android-expert-toolkit 4.0.0 removed its multi-agent pipeline; its agents now work standalone from a plain brief.

## Runtime support

Beyond the two first-class runtimes, avengers-council detects the running harness at preflight and adapts via capability profiles (spawn model, transport, progress tool, ask style, plugin-root env) — see its `references/runtime-adapters.md`. android-expert-toolkit and ios-expert-toolkit have no orchestration, so their skills run anywhere skills load:

- **Zcode** — plugin agents register by `subagent_type`; spawns are result-returning, so the council runs hub-mediated debate.
- **pi** — no native subagent tool: install the skills into pi's skills directory; without a subagent skill/extension the council degrades to single-orchestrator mode.
- **Antigravity** — supports the Claude Agent Skills standard; confirm its subagent spawn shape before multi-agent dispatch.

On runtimes where no subagent spawning exists, plugins fall back to single-orchestrator mode (`references/runtime-fallback.md`) instead of failing. The Avengers Council protocol may also autonomously downgrade non-critical unattended reviews from full council to Quick Mode (3-member quorum) — always stated openly in the verdict.

## Installation

### Claude Code

```
/plugin marketplace add asherepenko/ashforge
/plugin install android-expert-toolkit@ashforge
/plugin install ios-expert-toolkit@ashforge
/plugin install avengers-council@ashforge
/reload-plugins
```

(Or restart Claude Code to activate.)

### Codex (CLI / App)

```bash
codex plugin marketplace add asherepenko/ashforge
```

Then enable in `~/.codex/config.toml`:

```toml
[plugins."android-expert-toolkit@ashforge"]
enabled = true

[plugins."ios-expert-toolkit@ashforge"]
enabled = true

[plugins."avengers-council@ashforge"]
enabled = true

[features]
hooks = true            # enable hooks at all
plugin_hooks = true     # enable plugin-bundled hooks

[agents]
enabled = true          # current Codex default; false disables subagents
```

Older Codex releases use `[features] multi_agent = true` instead. The plugins check the tools exposed by the running session before choosing subagent dispatch; configuration files are capability hints. Worker batches respect the session's available slots and reuse agents when a close tool is unavailable.

On first run, Codex will prompt to trust each plugin hook command — accept to record the `trusted_hash` entries. The avengers-council plugin ships no hooks, so only the android-expert-toolkit and ios-expert-toolkit hooks need trust.

For a live Claude council debate, enable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` and use an interactive session. Other Claude sessions use reports passed through the orchestrator between rounds. Android stages use reports and validated handoff files in either mode.

### Verify

```
/plugin marketplace list   # ashforge should appear (Claude only)
/plugin                    # interactive plugin manager (Claude only)
```

In Codex, list plugins via `codex plugin list` or via the App's plugin settings. Skills auto-trigger on natural-language description match — try saying "run aet-check on this project" or "review my plan with the council".

## Updating

Marketplace definitions are pulled from GitHub on demand:

```
/plugin marketplace update ashforge        # Claude
codex plugin marketplace update ashforge   # Codex
```

Individual plugins auto-update on every commit unless their `plugin.json` pins a `version`.

## Removing

```
# Claude
/plugin uninstall android-expert-toolkit
/plugin uninstall ios-expert-toolkit
/plugin uninstall avengers-council
/plugin marketplace remove ashforge

# Codex
codex plugin remove android-expert-toolkit@ashforge
codex plugin remove ios-expert-toolkit@ashforge
codex plugin remove avengers-council@ashforge
codex plugin marketplace remove ashforge
```

## Per-Plugin Setup

Each plugin documents its own usage, Codex compatibility, and configuration:

- [android-expert-toolkit/README.md](./plugins/android-expert-toolkit/README.md) and [QUICK_START.md](./plugins/android-expert-toolkit/QUICK_START.md)
- [ios-expert-toolkit/README.md](./plugins/ios-expert-toolkit/README.md) and [QUICK_START.md](./plugins/ios-expert-toolkit/QUICK_START.md)
- [avengers-council/README.md](./plugins/avengers-council/README.md)
- Cross-runtime capability mapping (Claude Code, Codex, Zcode, pi, Antigravity): each plugin's `references/runtime-adapters.md`

## Layout

```
.claude-plugin/
  marketplace.json       # Claude Code marketplace manifest
.agents/plugins/
  marketplace.json       # Codex marketplace manifest
plugins/
  android-expert-toolkit/
  ios-expert-toolkit/
  avengers-council/
```

Each plugin under `plugins/` is self-contained — its own `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, agents, skills, hooks, and references. Plugins are cached at `~/.claude/plugins/cache/` (Claude) or `~/.codex/plugins/cache/` (Codex) after install; reference plugin assets via `${CLAUDE_PLUGIN_ROOT}` (Claude) or `${PLUGIN_ROOT}` (Codex) rather than relative paths.

## License

[MIT](./LICENSE) — see individual plugins for additional license details.
