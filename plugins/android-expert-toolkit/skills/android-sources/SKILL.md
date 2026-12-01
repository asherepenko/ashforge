---
name: android-sources
description: "Use when checking how an Android library really behaves by reading its source from the Gradle cache, or decompiling a JAR or AAR. Trigger on 'library internals', 'how does this dependency work', 'read the source of', 'decompile this AAR'. Not for documented API usage or deprecations (use a docs lookup) or Material component choice (use /android-material-design)."
argument-hint: "<library> [<class-or-query>]"
---

# Android Sources

Read actual library source code from Gradle cache as ground truth for how
dependencies work. Complements a docs lookup (documented intent) with what the
code actually does.

> **Platform notes:** Read-only — uses shell and Read. No subagent dispatch. Works the same on every runtime (Claude Code, Codex, and others); substitute the runtime's shell tool where this says Bash.

## Prerequisites

- `jadx` (`brew install jadx`) — for decompiling binary JARs/AARs
- `fd` (`brew install fd`) — fallback search when structured lookup finds nothing
- Gradle cache at `~/.gradle/caches/` (populated by project builds)

## Scripts

Deterministic operations live in `scripts/` inside this skill's folder (the folder holding this SKILL.md) — use them instead of hand-rolling commands:

| Script | Purpose |
|--------|---------|
| `scripts/find-artifact.py <query> [--sources-only]` | Find JARs/AARs in Gradle cache. Outputs TSV: type, group, artifact, version, filename, path (`-` for group/artifact/version on the `fd` fallback). Sources listed first, versions descending. `--sources-only` drops binaries. |
| `scripts/decompile.py <path> <output-dir> [--fresh]` | Extract source JAR or decompile binary. Caches results. Reports file count and top packages. |

## Assets

Gradle task templates for project-level source extraction:

| Template | Language |
|----------|----------|
| `assets/extract-sources.gradle.kts` | Kotlin DSL |
| `assets/extract-sources.gradle` | Groovy DSL |

These register an `extractSources` task that downloads source JARs for all
`debugCompileClasspath` dependencies and extracts them into
`build/extractedSources/<artifact-name>/`.

## Workflow

Your invocation arguments are `$ARGUMENTS` — first token is the library, the rest an optional class-or-query. Parse these before starting.

The typical flow is a single question — "how does X work?" — which chains
find → decompile → read/search automatically. Don't make the user run each
step manually.

### 0. Check for project-extracted sources (fastest path)

If the current working directory is an Android project, check for pre-extracted
sources first — these are the highest quality (original source, no decompilation):

```
Glob: **/build/extractedSources/**/<query>*.{java,kt}
```

Some projects define an `extractSources` Gradle task that downloads and extracts
source JARs into `build/extractedSources/`. If this directory exists, search it
directly — skip the find/decompile steps entirely.

If not found, check whether the task exists:
```bash
# `find` does the matching — a bare `*/build.gradle.kts` aborts the whole grep
# under zsh's default `nomatch` when no submodule has one (a flat project).
find . -maxdepth 2 \( -name build.gradle.kts -o -name settings.gradle.kts \) \
  -exec grep -l "extractSources" {} + 2>/dev/null
```

- **Task exists but not run:** suggest `./gradlew extractSources`
- **Task doesn't exist:** offer to add it from `<this-skill-folder>/assets/extract-sources.gradle.kts`
  (or `.gradle` for Groovy projects). Read the template and paste into the
  app-level `build.gradle.kts`.

### 1. Resolve the artifact

Run the find script to locate the library in Gradle cache:

```bash
python3 <this-skill-folder>/scripts/find-artifact.py "<query>"
```

The script outputs TSV with `sources` entries first (original source JARs —
always preferred over decompiled output because they preserve comments,
variable names, and Kotlin-specific constructs).

**If nothing found:** The library isn't in Gradle cache yet. Suggest:
- `./gradlew dependencies` or `./gradlew assembleDebug`
- Check the spelling matches the Maven artifact name

**Version selection:** When multiple versions appear, use the latest unless
the user specifies otherwise. If working in a project, check `build.gradle.kts`
or version catalog for the actual version in use.

### 2. Decompile / extract

```bash
python3 <this-skill-folder>/scripts/decompile.py "<artifact-path>" ~/.cache/android-sources/<group>/<artifact>/<version>
```

The script handles:
- Source JARs → direct extraction (best quality)
- Binary JARs/AARs → jadx decompilation
- AARs → also extracts AndroidManifest.xml and res/
- Caching → skips if already extracted (pass `--fresh` to force)

### 3. Read or search

Once sources are extracted, use standard tools:

**Read a specific class:**
```
Glob: ~/.cache/android-sources/<group>/<artifact>/<version>/sources/**/<ClassName>.java
→ Read the matching file
```

**Search for patterns:**
```
Grep: pattern across ~/.cache/android-sources/<group>/<artifact>/<version>/sources/
```

**Browse package structure:**
```
Glob: ~/.cache/android-sources/<group>/<artifact>/<version>/sources/**/*.{java,kt}
```

Present findings with file paths and relevant code. When the user asks "how
does X work?", trace the execution path — don't just dump a single class.

## Cache

Decompiled sources persist at `~/.cache/android-sources/` across sessions.

```
~/.cache/android-sources/
  <group>/<artifact>/<version>/
    sources/              # Java/Kotlin files
    AndroidManifest.xml   # AARs only
    res/                  # AARs only
    _artifact.path        # original artifact location
```

To clean: `rm -rf ~/.cache/android-sources/<group>/<artifact>/` (selective)
or `rm -rf ~/.cache/android-sources/` (all). Ask before deleting.

## Gotchas

- **Decompiled code isn't perfect** — jadx output may have synthetic variable
  names (`f123`), missing generics, or `/* JADX WARNING */` blocks. Source JARs
  don't have this problem, which is why the find script prioritizes them.
- **Large libraries** (e.g., `play-services`, full `compose-*`) can have 1000+
  classes. Narrow to the specific class or package before browsing.
- **Transforms cache** — Gradle sometimes stores transformed artifacts at
  different paths. If `find-artifact.py` misses something, try a broader query.
- **ProGuarded libraries** — some libraries ship obfuscated. jadx `--deobf`
  helps but the result may still be hard to follow.

## Constraints

- **Read-only** — never modify artifacts or cached sources
- **No network** — only use what's already in Gradle cache
- **Context budget** — don't dump entire classes into output unless asked.
  Summarize and show the relevant section.
