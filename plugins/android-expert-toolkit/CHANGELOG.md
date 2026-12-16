# Changelog

All notable changes to the Android Expert Toolkit plugin.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html), scoped as described in `CLAUDE.md`: major for breaking skill or agent contract changes, minor for new skills, agents, or pipeline types, patch for docs, references, hook fixes, and agent prompt tuning.

## [4.8.5] - 2026-12-16

### Fixed

- `/android-material-design` no longer web-fetches m3.material.io: the site is a JavaScript app and a plain fetch returns an empty page. Design rules now come from the official skills, then Android's design guides, then m3.material.io in a browser tool; otherwise the answer says the guideline was not read. The MDC-Android docs are cited for API only, not as a copy of m3.material.io's guidance.

### Added

- `/android-material-design` routes Material topics to the vendored official skills (`/adaptive`, `/edge-to-edge`, `/navigation-3`, `/navigation-event`, `/migrate-xml-views-to-jetpack-compose`, `/jetpack-compose-performance`), and has an eval for the app bar, tabs and rail case.

## [4.8.4] - 2026-12-09

### Changed

- `android-developer` and `android-architect` search the feature for code that already does the job or holds the state before adding a type, file, state or flag, and open their output with an **Already exists** list (`file:line`, reused or why not). Matching the style alone let agents build a parallel rule next to one the feature already had.

### Fixed

- `AGENTS.md` layout tree listed `android-sources/` twice.

## [4.8.3] - 2026-12-02

### Fixed

- All five agents list `mcp__plugin_android-expert-toolkit_kotlinlang__*` in `tools`, so they can call the kotlinlang MCP.

### Changed

- `/android-conventions`, `/android-error-handling`, `/android-expert`, `/android-material-design`, `/android-sources` and `/android-testing` add the kotlinlang MCP tools to `allowed-tools`.
- `android-developer`, `android-architect`, `android-testing-specialist`, `gradle-build-engineer` and `/android-error-handling` check Kotlin language, coroutines and compiler-option facts with `search_kotlinlang` and `get_kotlinlang_page`.

## [4.8.2] - 2026-12-01

### Changed

- `/android-conventions`, `/android-error-handling`, `/android-expert`, `/android-material-design`, `/android-sources` and `/android-testing` descriptions trimmed to the text that routes the skill.

## [4.8.1] - 2026-12-01

### Changed

- `/android-conventions`, `/android-material-design`, `/android-sources`, `/android-testing`, `/android-error-handling` and `/android-expert` declare `allowed-tools` in frontmatter, after `argument-hint`.

### Removed

- "Platform notes" lines from `/android-conventions`, `/android-material-design` and `/android-sources`: they restated the runtime mapping and drifted.

## [4.8.0] - 2026-12-01

### Added

- `/android-sources`: reads Android library source from the Gradle cache, or decompiles a binary JAR or AAR, as ground truth for how a dependency behaves. `scripts/find-artifact.py` and `scripts/decompile.py` do the lookups. Moved here from a personal harness.

## [4.7.1] - 2026-11-30

### Fixed

- Codex manifest declares `mcpServers: ./.mcp.json`, so Codex loads the plugin's MCP server from the manifest instead of relying on root-file discovery.

## [4.7.0] - 2026-11-23

### Added

- `/android-material-design`: answers Material Design 3 questions for Compose and Views (XML) from official docs fetched at answer time. Compose pages come from the Android Knowledge Base via `android docs`; Views pages from `material-components-android` via `scripts/resolve-doc.py` and `scripts/fetch-doc.py`. Moved here from a personal harness.
- `references/material-compose.md`: Compose M3 page map, the Android mobile design guides, and design rules (8 dp grid, 48 dp touch targets, dynamic color, experimental opt-in).
- `references/material-views.md`: Views status (maintenance mode since I/O 2026), theme parents, theme attributes and style rules.

## [4.6.3] - 2026-11-21

### Fixed

- Miscounting patterns: Hilt no longer matches bare `@Inject`; Dagger is `@Component`/`@Subcomponent` and yields to Hilt; MockK needs `every {`/`verify {`/`mockk<`/`@MockK` and wins over Mockito; Mockito's `@Mock` no longer matches `@MockK`; ViewModel counts class declarations, not `hiltViewModel()` calls.
- `testing_assertions` reports `assertthat` instead of `truth` (AssertJ and Hamcrest share `assertThat`).
- `project_hash` is now content-based and identical in both toolkits: sha256 over sorted `<path>\t<sha256>` lines for every scanned source file plus every build file at any depth (empty → `NO_PROJECT_FILES`). Code or build-file edits anywhere, including subfolder projects, refresh the cache. `detect-patterns.py --hash` prints it; `preflight.py` imports the same function.
- Sweeps ignore matches inside comments and string literals (`strip_code`), except sweeps that target string contents.

## [4.6.2] - 2026-11-21

### Added

- `/android-conventions` runs `scripts/detect-patterns.py`: per-category file counts, shares, dominant pattern and 80/20 verdict, with `--write-cache`. The cache path and existing keys are unchanged; `testing_mocks`, `testing_assertions` and `presentation` are new keys.

## [4.6.1] - 2026-11-21

### Changed

- `scripts/sync-android-skills.sh` is now `scripts/sync-android-skills.py` (Python, same CLI and output).
- Own skills follow the /create-skill rules: descriptions at 400 characters or less, Codex labels at 64 or less, a `Done means` section, and `evals/evals.json` for each.
- Skills, agents and references name skills as `/{name}`; `tests/test_skill_references.py` guards it.

## [4.6.0] - 2026-11-21

### Added

- Vendored official skill `ios-to-android` from android/skills, routed from `android-expert` for porting iOS/Swift apps or features to Android.

### Changed

- Refreshed the 15 vendored official skills to android/skills@c729425.
- Codex manifest version now matches the Claude manifest.

## [4.5.1] - 2026-11-13

### Added

- `pragmatics.md` has an "Editing an existing file" section: read the whole file first, follow its existing member order (with a fallback order when it has none), keep sibling modifiers, use `@PublishedApi internal` instead of dropping `inline`, and use targeted edits instead of splice scripts. The android-expert router row for pragmatics now lists "editing an existing file, member order".

## [4.5.0] - 2026-11-12

### Added

- Third-party library facts point to a docs lookup tool when one is installed. `AGENTS.md` Agents section is runtime-neutral (no Claude model/tools copy).
- `AGENTS.md` aligned with the other plugins: an own-skills-via-`/create-skill` rule and a Kotlin docs MCP section.
- Skills are referenced as `/{name}` in skills, agents, references and router tables, and as `/{plugin}:{name}` in README and install docs. The rule is in `AGENTS.md`.
- Review mode (`references/review-rules.md`): reviews use fixed rows (C1–C5, A1–A5, reference checklist items), PASS/FAIL/N/A per row, one verdict rule, and one output block in `assets/review-template.md`, matching the avengers-council verdict block. On a diff, problems in untouched code are listed as pre-existing and do not change the verdict. The android-expert router and the android-architect agent point to it.
- `kotlinlang` MCP server (`https://mcp.kotlinlang.org/mcp`) in `.mcp.json` for Kotlin language and stdlib lookups. The android-expert router names it next to `android docs`.
- Kotlin rules adapted from ECC `kotlin-patterns` and `kotlin-coroutines-flows`: `remember` a Flow built in a composable, no in-place mutation of `StateFlow` collections (`coroutines.md`), no `!!` in production code, and flat safe-call chains (`architecture.md`).
- Rules adapted from haidrrrry/compose-kotlin-agent-skills: no lazy list inside a same-axis scroll, theme tokens over raw sizes and colors (`compose-ui.md`); Room `@Index` on queried columns, no blocking DataStore reads on main, Paging `loadState` handling (`data-layer.md`).

## [4.4.0] - 2026-11-05

### Added

- Vendored two official Android skills: `glance-appwidget-updates-and-memory` and `glance-canonical-layouts`. The android-expert router and the compose-expert agent route home screen widget work to them.

### Changed

- Synced the vendored Android skills to android/skills@bf68e2d. `android-intent-security` and `android-permissions-security` changed upstream.

## [4.3.2] - 2026-11-04

### Fixed

- The android-conventions pattern report prints as rendered markdown, never inside a code fence.

## [4.3.1] - 2026-11-04

### Added

- `references/coroutines.md`: dispatchers, scopes, Flow sharing, cancellation, exceptions, testing. The coroutine bullets moved out of `architecture.md`.

### Changed

- `android-expert` router uses the iOS router shape: "Rules up front" (now including a minSdk/targetSdk/compileSdk availability check) and trigger-phrase rows with no phrase in two rows.

### Fixed

- Plugin file references are relative links, so skills and agents resolve on Codex, Cursor, Pi and Zcode.
- Skills run their scripts by a path relative to the skill folder, and scripts locate the plugin root from their own file. No env vars or plugin-cache search.

## [4.3.0] - 2026-11-03

### Changed

- The Codex and Cursor link hooks and the `android-conventions` preflight are Python now (`hooks/link-codex-agents.py`, `hooks/link-cursor-agents.py`, `skills/android-conventions/scripts/preflight.py`). Same behavior; needs `python3` on PATH. `sync-android-skills.sh` stays shell.
- Official Android skills moved from the top of `skills/` into `skills/android/`. Their names, content and `android-skills.lock` entries are unchanged, and `scripts/sync-android-skills.sh` now writes to `skills/android/`.
- Claude manifest lists skill groups: `"skills": ["./skills/", "./skills/android/"]`, so both the own skills and the vendored group load.
- Codex manifest is unchanged: `"skills": "./skills/"` scans nested directories, so `skills/android/` loads with no array.

### Added

- Tests that pin the layout: no stale vendored copy at the top level of `skills/`, skill names unique across groups, and the Codex skills shape (nested groups found by the plain `skills` string).

## [4.2.0] - 2026-10-30

### Added

- Claude `SessionStart` hook (`hooks/link-cursor-agents.sh`, registered in `hooks/hooks.json`) that keeps `~/.cursor/agents/<agent>.md` symlinked to the installed `agents/*.md`, so Cursor gets the five agents with no manual step. Runs only when `~/.cursor` exists; no-ops on valid links, repairs missing, broken or stale ones, drops links to removed agents, never replaces a real file.

## [4.1.0] - 2026-10-30

### Added

- Codex-only `SessionStart` hook (`hooks/link-codex-agents.sh`) that keeps `$CODEX_HOME/agents/android-expert-toolkit` symlinked to the installed `codex-agents/`, so Codex gets the five agents on install and update with no manual step. It no-ops when the link is valid, repairs missing, broken or stale links, and never replaces a real directory. Claude registers no hooks.

## [4.0.0] - 2026-10-30

Breaking: the multi-agent pipeline is gone. The plugin is now a lean Android knowledge plugin — a router skill, focused skills, vendored official Android skills, and standalone agents.

### Renamed

- Skill `/aet-check` is now `/android-conventions`. Its cache path `.artifacts/aet/cache/detected-patterns.json` is unchanged.

### Removed

- Skills `/aet-pipeline` and `/aet-status`, with their preflight scripts.
- All hooks (`session-start.py`, `track-progress.*`, `validate-handoff.py`, `validate-dependencies.py`) and both hook manifests; the Codex manifest no longer declares `hooks`.
- Handoff templates, the example pipeline run, the settings template (`android-expert-toolkit.local.md`), and pipeline-only references (`handoff-protocol`, `pipeline-error-scenarios`, `conflict-resolution`, `runtime-adapters`, `runtime-fallback`, `agent-routing`).
- `scripts/review-grade.sh` and `scripts/change-size.sh` (only the pipeline's code-review report used them).
- The large references (`architecture-patterns`, `compose-patterns`, `developer-patterns`, `testing-patterns-detail`, `gradle-patterns`, `data-layer-patterns`, `ui-patterns`, `architect-code-examples`, `performance-targets`, `pragmatic-examples`), replaced by topic files below.

### Added

- Official Android skills vendored from android/skills at a pinned commit by `scripts/sync-android-skills.sh` (`android-skills.lock`, Apache-2.0 attribution in `THIRD_PARTY_NOTICES.md`): navigation-3, navigation-event, edge-to-edge, adaptive, jetpack-compose-performance, migrate-xml-views-to-jetpack-compose, agp-9-upgrade, r8-analyzer, anr-audit-and-fix, android-profiler, testing-setup, android-intent-security, android-permissions-security. `android-cli` is deliberately excluded.
- `android-testing` skill: adversarial break-vector method, the redundancy rule, unit = behavior, contract-first vectors, fakes first, SavedStateHandle testing.
- `android-error-handling` skill: closed typed errors at the catching layer, `CancellationException` rethrow, resource-based UI errors.
- Codex agent definitions in `codex-agents/*.toml`, generated from `agents/*.md` by `scripts/codex-agents-gen.py` and checked by tests.
- Topic references, each ≤ ~300 lines: architecture, presentation, data-layer, offline-sync, dependency-injection, compose-ui, accessibility, navigation, gradle-convention-plugins, gradle-build-config, security, performance, observability, testing-patterns, kotlin-java-interop, pragmatics.

### Changed

- `android-expert` is a short router: topic → reference, skill, or agent.
- Compose and presentation guidance checked against current Android docs: `compose-ui.md` gains state placement (hoisting), side-effect keys and `rememberUpdatedState`, state-based text fields (`TextFieldState`; value-based fields are deprecated), custom modifiers (`Modifier.Node`, never `composed {}`), an animation-API table, and design-system component rules; `presentation.md` models ViewModel-originated messages and navigation as state instead of event channels, holds text input as `TextFieldState` saved through `SavedStateHandle.saveable`, and requires `UiText` args as a `List`; `android-testing` adds format/path strings, mutable returned collections, and one redundancy case.
- The five agents work from a plain brief (goal, acceptance criteria, files, verify command) with no handoff files, and point at skills/references instead of embedding patterns.
- `aet-check` keeps its cache at `.artifacts/aet/cache/detected-patterns.json`.

### Fixed

- Navigation 2 code was labelled "Navigation 3"; Nav 2 is now labelled as such and Nav 3 defers to the `navigation-3` skill.
- Convention plugins are AGP 9-correct: no `org.jetbrains.kotlin.android`, `kotlin { compilerOptions }` instead of `kotlinOptions`, non-parameterized `CommonExtension`. The version catalog no longer references undefined `agp`/`ksp` versions and uses placeholders instead of hard-pinned versions.
- Catch-all `catch (e: Exception)` blocks that swallowed `CancellationException` now rethrow it or catch specific exceptions.
- UI state no longer carries `it.message ?: "Unknown error"` or a `retry: () -> Unit` lambda; errors are string-resource references and retry is an action.
- Adaptive guidance and the Compose rubric use `NavigationSuiteScaffold` and Nav 3 scene strategies instead of hand-rolled WindowSizeClass rails.
- R8 guidance drops package-wide keep rules and defers to `r8-analyzer`.
- Screenshot testing is no longer Roborazzi-only; tool choice defers to `testing-setup`.
- "No mocking" is now "fakes first; mocks for final framework classes".
- Compose performance no longer targets recomposition counts or "<8ms"; it defers to `jetpack-compose-performance`.
- `EncryptedFile`/`security-crypto` is no longer recommended: the library is deprecated (all APIs deprecated in 1.1.0, no further releases, per developer.android.com Cryptography guide); guidance uses Android Keystore AES-GCM.
- Performance targets use Play vitals bad-behavior thresholds instead of invented numbers.

## [3.4.0] - 2026-10-21

### Added

- Code-review reports carry a `**Quality:** X — N critical, N high, N medium, N low` line. The letter comes from `scripts/review-grade.sh --ladder severity`, which the android-architect runs after filling the Severity Summary. Info findings never count.
- `hooks/validate-handoff.py` rejects a code-review report that lacks a `**Quality:** [A-F] —` line.
- `scripts/review-grade.sh` and `scripts/change-size.sh`, vendored byte-identical from the dotfiles source. `tests/test_review_grade.py` checks the grade ladder and fails when either copy drifts from the avengers-council plugin copy or from `~/.agents/scripts/`.

## [3.3.3] - 2026-10-11

### Fixed

- Feature builds wait for Gradle setup when target modules or required build files do not exist. Gradle and implementation run in parallel only when their prerequisites are independent.
- Concurrent progress hooks lock the complete state update and replace JSON atomically, preserving reports from parallel stages. Platforms without the locking backend use the orchestrator's inline state updates.
- Runtime detection recognizes current Codex `agents.enabled` settings and legacy `features.multi_agent` settings. The running session's tools determine whether subagent dispatch is available.
- Dispatch instructions handle Claude teammate idle notifications, retain agent IDs for recovery, and use bounded worker batches with continuation when no close tool is available.

### Changed

- Runtime adapters, agent handoffs, routing examples, and setup documentation describe the same prerequisite and completion rules.

## [3.3.2] - 2026-09-16

### Fixed

- `QUICK_START.md` Scenario 4 used `aet-check ui`, which is not a valid detection category — the Compose-vs-XML sweep lives under `architecture`. Corrected to `aet-check architecture`.
- `skills/android-expert/SKILL.md` referenced companion skills in the retired slash-command form (`/aet-pipeline`, `/aet-status`, `/aet-check`); normalized to plain skill names.

### Added

- README "When to Use" section: a routing table mapping intents to the four skills, plus an explicit out-of-scope note (backend Kotlin, plain Gradle JVM), matching the avengers-council README structure.

## [3.3.1] - 2026-09-16

### Added

- `references/persisted-state-review.md`. Five checks for a change that touches state already stored on installed devices: a per-key upgrade-path table read from the old writer on the merge-base, ambiguous legacy values, composite string keys, locking changes that add callers, and test source sets that CI never invokes. Includes the evidence-rung requirement and a list of smaller repeats.

### Changed

- `skills/android-expert/SKILL.md` points at the new reference from the reference block and from the new-feature checklist.
- `agents/android-architect.md` reads the new reference on `code-review` and `migration` pipelines when the change touches persisted state.

## [3.3.0] - 2026-09-15

### Added

- Runtime-generic capability profiles (RUNTIME / SPAWN / TRANSPORT) emitted by the pipeline preflight, interpreted per `references/runtime-adapters.md`.
- Sequential single-orchestrator fallback for runtimes that report `SPAWN=none`, documented in `references/runtime-fallback.md`.

### Fixed

- Claude hook manifest commands no-op instead of failing when Codex auto-discovers `hooks/hooks.json` from the plugin cache.

## [3.2.0]

### Changed

- Audit hardening: plugin-root paths throughout, handoff contracts sourced from `hooks/validate-handoff.py` instead of hand-maintained lists, hook fixes.

### Added

- Skill-usage directive injected on session start.

## [3.1.2]

### Added

- Codex sandbox handling, `.gitignore`, end-to-end example pipeline output, and `update_plan` progress reporting.

## [3.1.1]

### Changed

- Codex documentation parity polish.

## [3.1.0]

### Added

- Codex `multi_agent` capability detection with fallback.

## [3.0.1]

### Added

- Explicit Codex hooks field in `.codex-plugin/plugin.json` and packaging tests.

## [3.0.0]

### Changed

- Dual-runtime support for Claude Code and Codex. Slash commands migrated to skills. Slash-command form is no longer supported.
