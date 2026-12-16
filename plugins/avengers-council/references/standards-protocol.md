# Standards Detection & Validation Protocol

## Overview

Every Avengers Council review session begins with comprehensive standards detection. Captain America's job is to surface what standards exist in the project and validate whether the plan or code aligns with them.

For detailed examples, see @assets/standards-examples.md

## Table of Contents

- [Phase 1 — Discover Project Standards](#phase-1-discover-project-standards) — locate CLAUDE.md files, supporting docs, REVIEW.md review rules, index conventions
- [Phase 2 — Categorize Standards by Impact](#phase-2-categorize-standards-by-impact) — mandatory / strong guidance / aspirational
- [Phase 3 — Apply Standards During Review](#phase-3-apply-standards-during-review) — plan and code validation checklists
- [Phase 4 — Document Standards Impact in Verdict](#phase-4-document-standards-impact-in-verdict) — compliance status, violations
- [Phase 5 — Determine Verdict Based on Standards](#phase-5-determine-verdict-based-on-standards) — automatic downgrade rules
- [Tips for Council Members](#tips-for-council-members) — how to cite and challenge

## Phase 1: Discover Project Standards

### Locate CLAUDE.md Files (Hierarchy)

Search in this order; stop when found:

1. **Project level**: `./CLAUDE.md` (shared team conventions)
2. **Local level**: `./.claude/CLAUDE.md` (local overrides)
3. **Global level**: `~/.claude/CLAUDE.md` (user's personal preferences)

### Locate Additional Standards Documents

Check for: `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `docs/standards/`, `docs/contributing/`

### Locate REVIEW.md (Review Rules)

`REVIEW.md` holds the repo's own review rules: what failure looks like in this repo, paths to skip, and how to calibrate severity. The council reads it from the **base ref**, never from the change under review. A change that edits `REVIEW.md` could otherwise switch off its own review.

1. **Resolve the base ref:**
   - `--pr <ref>`: `origin/<base>`, with `base` from the `pr.json` that `scripts/fetch_pr.py` wrote (GitHub or Bitbucket). Run `git fetch origin <base>` first.
   - `--diff`: `HEAD`. The change under review is the uncommitted work.
   - `--files` and plan reviews: the merge base the preflight resolves (`git merge-base HEAD origin/main`, then `main`, then `master`).
2. **Collect candidate paths:** `REVIEW.md` at the repo root, plus `<dir>/REVIEW.md` for every parent directory of every changed file. Plan reviews have no changed files and use the root file only.
3. **Read each candidate with `git show <base>:<path>`.** A path that does not exist at the base ref is skipped silently. Never read `REVIEW.md` from the working tree or from the PR head.
4. **If the base ref cannot be resolved,** skip `REVIEW.md` and say so in the verdict's standards section. Do not fall back to the working tree.

When at least one file is found, pass its text to every member in the spawn prompt's `REVIEW RULES` block (`orchestration-protocol.md#step-3-spawn-teammates`), with the path and base ref of each file. A deeper file applies to its own subtree in addition to the root file. Large files follow the Context Management rule in `orchestration-protocol.md`.

Members apply `REVIEW.md` as follows:

- **What failure looks like here**: add these failure modes to the member's domain checks.
- **Paths to skip**: do not review style or quality in those paths. Red line violations and security issues in a skipped path are still reported.
- **Severity calibration**: use the repo's calibration when it is stricter or more specific than [Severity Guidelines](verdict-rules.md#severity-guidelines).

`REVIEW.md` never overrides `red-lines.md`, Black Widow's VETO, or the anti-leniency directive. If the diff edits a `REVIEW.md`, review that edit like any other change, and note in the verdict that the base version was used.

When no `REVIEW.md` exists at the base ref, omit the `REVIEW RULES` block entirely. No warning.

### Locate Domain Artifacts

Domain artifacts are not standards documents — they're *bindings* between the plan's vocabulary and the project's existing concept model. A plan that contradicts an accepted ADR is a real failure mode that has nothing to do with code style.

> **Opt-in by file presence.** Domain alignment is *enabled* by the existence of `DOMAIN.md` (or `DOMAIN-MAP.md`; legacy `CONTEXT.md`/`CONTEXT-MAP.md` still count) and/or `docs/adr/`. Absence is not a warning — it's an explicit signal that the repo doesn't use this pattern (greenfield, operational, infra-only, etc.). When neither is present, every reference to domain alignment downstream (Phase 3 checklist item, Phase 5 rule #4, red-lines.md ADR row, agent ADR-consistency criteria, verdict-template Domain Alignment section, spawn-brief `DOMAIN MODEL` block) is silently skipped. No warnings to Andrew. No "missing domain model" messages. The council operates exactly as it did pre-domain-awareness for these repos.

Check for, in this order:

1. **Domain glossary**: `DOMAIN-MAP.md` (multi-context repos) → if absent, `DOMAIN.md` (single-context repos) at the repo root → if both absent, the legacy names `CONTEXT-MAP.md` → `CONTEXT.md`. A legacy hit is read as-is; the council never renames files, but notes in the verdict that the project can `git mv` it to the `DOMAIN*` name
2. **Architecture Decision Records**: `docs/adr/*.md` (and any per-context `<context>/docs/adr/*.md` if `DOMAIN-MAP.md` exists)

When found, capture for downstream phases:

- **Glossary excerpt** (cap at ~60 lines) — terms reviewers must use canonically
- **ADR list** (titles + paths, most recent 20) — decisions reviewers must not contradict without explicit acknowledgement

These feed two places:
- **Phase 3 plan checklist** (a new ADR-consistency item)
- **Phase 5 downgrade rules** (unacknowledged ADR contradiction → minimum NEEDS REVISION)
- **Per-agent spawn brief** in `orchestration-protocol.md#step-3-spawn-teammates` (the agents need to see them)

If neither artifact exists, skip silently — greenfield repos and operational changes (CI, deps, infra) don't require domain alignment.

### Index Standards Found

Create an index of all conventions discovered, covering:
- Naming conventions (files, functions, variables)
- Testing standards (coverage targets, required test types)
- Commit format requirements
- Security/compliance review triggers
- Documentation requirements
- Performance baselines
- Deprecated/restricted technologies

## Phase 2: Categorize Standards by Impact

### Mandatory Standards (MUST comply)

Security/compliance requirements, legal/regulatory mandates, anti-pattern blockers, process requirements tied to tooling or team agreement.

**Violation handling:** Any violation automatically triggers "NEEDS REVISION" minimum

### Strong Guidance (SHOULD comply)

Naming conventions, code style/formatting, testing coverage targets, documentation standards, commit message format.

**Violation handling:** Violations flagged as HIGH severity, don't automatically block approval

### Aspirational Guidance (NICE to have)

Performance optimization tips, architecture patterns, code comment density, refactoring suggestions.

**Violation handling:** Flagged as MEDIUM or LOW, noted for future improvement

## Phase 3: Apply Standards During Review

### For Plans

**Standards Validation Checklist:**
- [ ] Technology choices follow approved stack
- [ ] Naming conventions for new resources consistent
- [ ] Process/workflow follows documented practice
- [ ] Documentation plan includes required updates
- [ ] Testing strategy meets project baseline
- [ ] Security/compliance review required?
- [ ] Performance SLAs stated and achievable?
- [ ] **Domain alignment**: plan terminology matches `DOMAIN.md` glossary (when present); plan does not contradict any accepted ADR in `docs/adr/` without explicitly proposing to supersede it

### For Code

**Standards Validation Checklist:**
- [ ] Naming convention violations?
- [ ] Code style violations?
- [ ] Testing coverage below project baseline?
- [ ] Commit message format violated?
- [ ] Deprecated/discouraged tech patterns used?
- [ ] Documentation not updated?
- [ ] Security-sensitive code without review/audit?

## Phase 4: Document Standards Impact in Verdict

Include in the verdict: applicable standards, compliance status (met/violated/conditional), specific violations with severity, location, and recommendation.

## Phase 5: Determine Verdict Based on Standards

### Automatic Downgrade Rules

1. **CRITICAL mandatory standard violation** → minimum "NEEDS REVISION"
2. **Unmitigated CRITICAL security finding** → minimum "NEEDS REVISION" (in code reviews, only findings marked `Introduced here: yes` count — see `verdict-rules.md#pre-existing-findings`)
3. **Missing required documentation for deployment** → minimum "APPROVED WITH CONDITIONS"
4. **Unacknowledged contradiction with an accepted ADR** → minimum "NEEDS REVISION" unless the plan explicitly proposes superseding the ADR (and names it as such — silent contradiction does not qualify)

### Standard Compliance Consensus Rules

Apply consensus rules per `verdict-rules.md` (single source of truth), with the automatic downgrade rules above applied first.

## Tips for Council Members

1. **Reference CLAUDE.md by line number** — makes it easy for the user to find context
2. **Distinguish mandatory from guidance** — mandatory violation = HIGH minimum, strong = MEDIUM, aspirational = LOW
3. **Offer a fix** — don't just cite the violation, provide a concrete recommendation
4. **Challenge other members** on standards interpretation — debate the standard's intent
5. **Give Captain America clear signals** — if a violation blocks your approval, say so explicitly
