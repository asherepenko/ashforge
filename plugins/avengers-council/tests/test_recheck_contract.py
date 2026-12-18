"""Re-check mode: a later round of one plan review.

A plan review once ran its rounds 2 and 3 as bare messages to the members still
open from round 1: no grade, no verdict file, and round 3 asked 5 of 9 members.
Re-check is the mode for those rounds, and it keeps everything a council run keeps.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(rel):
    return (ROOT / rel).read_text()


def recheck_section():
    protocol = read("references/orchestration-protocol.md")
    assert "## Re-check Mode" in protocol
    return protocol.split("## Re-check Mode", 1)[1].split("\n## ", 1)[0]


def test_plan_review_skill_takes_the_recheck_flag():
    skill = read("skills/council-plan-review/SKILL.md")
    assert "**--recheck <previous verdict path>**" in skill
    mode = skill.split("### Step 2 — Determine Mode", 1)[1].split("### Step 3", 1)[0]
    assert "--recheck" in mode and "#re-check-mode-later-rounds" in mode


def test_toc_lists_recheck_mode():
    protocol = read("references/orchestration-protocol.md")
    toc = protocol.split("## Table of Contents", 1)[1].split("\n## ", 1)[0]
    assert "(#re-check-mode-later-rounds)" in toc


def test_recheck_keeps_the_whole_roster_with_fresh_spawns():
    s = recheck_section()
    assert "every member who voted in the previous verdict" in s
    assert "Never a subset" in s
    assert "Spawn fresh" in s
    assert "never a message to a member left over from an earlier run" in s


def test_recheck_members_settle_every_earlier_finding():
    s = recheck_section()
    for phrase in ("CONFIRMED FIXED", "REOPENED", "STILL OPEN", "NEW"):
        assert phrase in s
    assert "A real defect the last run missed still counts at its severity" in s


def test_recheck_grades_saves_and_compares():
    s = recheck_section()
    assert "### Council — Re-check" in s
    assert "verdict.py --mode full" in s
    assert "review-grade.py --ladder severity" in s
    assert "risk-tier.py" in s
    assert "domain-score.py" in s
    assert "Since last run" in s and "required" in s
    assert "Phase 5" in s and "never overwrites the previous verdict" in s
    assert "The grade is never skipped" in s


def test_template_marks_since_last_run_for_recheck():
    template = read("assets/verdict-template.md")
    assert "Since last run (re-review or re-check only" in template
    assert "Re-check of `[previous verdict path]`" in template


# A code review once ran each /verify confirm round as a fresh quick council on
# whole files, with no earlier findings: every round found something new and
# the loop never converged. Code review now has the same re-check mode, scoped
# to the fix delta.


def test_code_review_skill_takes_the_recheck_flags():
    skill = read("skills/council-code-review/SKILL.md")
    assert "**--recheck <previous verdict path>**" in skill
    assert "**--since <rev>**" in skill and "**--settled <file>**" in skill
    assert "--recheck" in skill.split("argument-hint:", 1)[1].split("\n", 1)[0]
    mode = skill.split("### Step 2 — Determine Mode", 1)[1].split("### Step 3", 1)[0]
    assert "--recheck" in mode and "#re-check-mode-later-rounds" in mode
    step1 = skill.split("### Step 1", 1)[1].split("### Step 2", 1)[0]
    assert "git diff <rev>..HEAD" in step1


def test_recheck_scopes_a_code_round_to_the_delta():
    s = recheck_section()
    assert "`--since <rev>`" in s
    assert "git diff <rev>..HEAD" in s
    assert "only at HIGH or above, tagged missed-in-round-1" in s
    assert "not re-raised unless the code contradicts them" in s
    assert "/verify" in s


# In an e2e re-check a member held a finding "still open (partly)" for boundary
# tests that were only in the earlier suggested fix, not in the recorded defect.
# A member that strict could block a round on advice that was never a finding.


def test_recheck_settles_the_recorded_defect_not_the_suggested_fix():
    s = recheck_section()
    assert "against the defect it records, not the fix it suggested" in s
    assert "leftover advice from the earlier suggested fix is a follow-up" in s
