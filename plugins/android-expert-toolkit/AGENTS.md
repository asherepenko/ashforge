# Android Expert Toolkit

Maintainer notes. Usage: [README.md](README.md), [QUICK_START.md](QUICK_START.md).

## Layout

```
android-expert-toolkit/
├── .claude-plugin/plugin.json   # Claude Code manifest
├── .codex-plugin/plugin.json    # Codex manifest (skills + agent-link hook)
├── agents/                      # 5 agents, canonical Markdown
├── codex-agents/                # generated Codex TOML agents — do not edit
├── skills/
│   ├── android-expert/          # router
│   ├── android-testing/         # own skill
│   ├── android-error-handling/  # own skill
│   ├── android-conventions/     # own skill: pattern detection + cache
│   ├── android-material-design/ # own skill: Material 3 for Compose + Views, docs fetcher
│   ├── android-sources/         # own skill: library source from the Gradle cache, decompiler
│   ├── android-sources/         # own skill: library source from Gradle cache, jadx decompile
│   └── android/                 # vendored official skills, listed in android-skills.lock — do not edit
│       └── <official skill>/    # one directory per upstream skill
├── references/                  # topic references, each ≤ ~300 lines
├── scripts/
│   ├── sync-android-skills.py  # vendors the official skills at a pinned commit
│   └── codex-agents-gen.py      # agents/*.md → codex-agents/*.toml
├── android-skills.lock         # upstream repo, commit, skill list
├── THIRD_PARTY_NOTICES.md       # Apache-2.0 attribution
└── tests/
```

## Rules

- **Skill references.** Name a skill as `/{name}` in skills, agents, references and router tables, so every runtime resolves it. README and install docs show the command a person types: `/{plugin}:{name}`. Agents stay plain backticked names (`{agent}`): they are not slash commands.
- **Thin skills, short agents.** Skills route or state rules; detail lives in `references/` or the official skills. Agents work from a plain brief (goal, acceptance criteria, files, verify command) and point at skills/references instead of embedding pattern dumps. Every agent keeps a `## Scope Boundaries` section.
- **Own skills via `/create-skill`.** Author or review every own skill and agent with it.
- **Defer to official skills.** When an official skill covers a topic, the reference keeps a one-line pointer, not a copy.
- **Stack-neutral.** Skills say "detect what the project uses (`/android-conventions`)"; don't mandate a DI framework, assertion library, HTTP client, or result type.
- **Verify facts.** API claims are checked with `android docs search` / `android docs fetch` (Android) or the Kotlin docs MCP (Kotlin language and stdlib), and third-party libraries with a docs lookup tool (such as a doc-lookup skill or the Context7 MCP), if one is installed; cite the page when a reference states a deprecation or threshold.
- **Cache contract.** `/android-conventions` writes `.artifacts/aet/cache/detected-patterns.json`. External tools read it; don't move it or rename existing keys.

## Vendored official skills

`scripts/sync-android-skills.py [ref]` downloads android/skills at `ref` (default: the locked commit), replaces each listed skill directory under `skills/android/`, copies upstream `LICENSE.txt` into it, and rewrites `android-skills.lock`. `android-cli` is excluded on purpose: users often install their own and a same-named copy would shadow it. To add a skill, add it to `SKILLS` in the script, run it, list it in `THIRD_PARTY_NOTICES.md`, and route it in `skills/android-expert/SKILL.md`.

## Kotlin docs MCP

`.mcp.json` declares `kotlinlang` (`https://mcp.kotlinlang.org/mcp`, HTTP, no auth): `search_kotlinlang` and `get_kotlinlang_page` over kotlinlang.org. Claude Code picks it up from the plugin root. Offline, the server fails to connect; skills still load.

## Codex

- Skills: `.codex-plugin/plugin.json` → `"skills": "./skills/"`. Codex scans that path recursively, so it also finds the vendored group in `skills/android/` with no array and no symlinks. Checked with Codex CLI 0.164.0: an isolated `CODEX_HOME`, `codex plugin marketplace add .`, `codex plugin add android-expert-toolkit@ashforge`, then `skills/list` over `codex app-server` returned all 17 skills once (before `/android-material-design` was added). A `["./skills/", "./skills/android/"]` array also loads (no duplicates), but is not needed. The Claude manifest does need the array. Each own skill has `agents/openai.yaml` with `interface.short_description`; vendored skills are left as upstream ships them.
- Agents: Codex custom agents are TOML. After editing `agents/*.md`, run `python3 scripts/codex-agents-gen.py --write`; `tests/test_codex_packaging.py` fails on drift.
- One hook per runtime, both `SessionStart` agent linkers: Claude runs `hooks/link-cursor-agents.py` (links `agents/*.md` into `~/.cursor/agents/`), Codex runs `hooks/link-codex-agents.py`.

## Agents

Five agents in `agents/*.md`; their roles are in the Agents table of `skills/android-expert/SKILL.md`. Each file's frontmatter sets the agent's model and tools for runtimes that read it. `codex-agents/*.toml` is generated from the same files.

## Tests

```bash
pytest tests -q
```

Covers agent frontmatter/size, Codex packaging and TOML drift, the vendored-skill lock, link and reference-path resolution, and manifest/CHANGELOG version agreement.

## Versioning

Semver in both manifests (they must match; the newest `CHANGELOG.md` heading must equal it):

- **Major**: removed or renamed skills/agents, breaking agent contracts.
- **Minor**: new skills, agents, or vendored official skills.
- **Patch**: reference and prompt fixes, upstream skill refreshes.
