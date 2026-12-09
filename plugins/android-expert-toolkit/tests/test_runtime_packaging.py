#!/usr/bin/env python3
"""Tests for the shape of the plugin after the 4.0.0 rework."""

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent
REPO_ROOT = PROJECT_ROOT.parent.parent


def read(path: str) -> str:
    return (PROJECT_ROOT / path).read_text(encoding="utf-8")


def test_marketplace_description_drops_pipelines():
    marketplace = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    entry = next(p for p in marketplace["plugins"] if p["name"] == "android-expert-toolkit")
    assert "pipeline" not in entry["description"].lower()


def test_pipeline_components_are_gone():
    for path in ["skills/aet-pipeline", "skills/aet-status", "templates", "examples"]:
        assert not (PROJECT_ROOT / path).exists(), path


def test_aet_check_keeps_cache_contract():
    """An external consumer reads this path; it must not move."""
    assert ".artifacts/aet/cache/detected-patterns.json" in read("skills/android-conventions/SKILL.md")
    assert ".artifacts/aet/cache/detected-patterns.json" in read("skills/android-conventions/scripts/preflight.py")
