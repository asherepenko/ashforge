#!/usr/bin/env python3
"""Behavior pins for the android-sources find-artifact and decompile scripts."""

import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parent.parent / "skills" / "android-sources" / "scripts"
FIND = SCRIPTS / "find-artifact.py"
DECOMPILE = SCRIPTS / "decompile.py"


def run(script: Path, *args: str, cwd: Path, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=cwd,
        env={**os.environ, **(env or {})},
        check=False,
    )


def touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x")


def test_decompile_extracts_then_caches(tmp_path: Path) -> None:
    jar = tmp_path / "lib-1.0-sources.jar"
    with zipfile.ZipFile(jar, "w") as z:
        z.writestr("com/ex/A.java", "class A {}\n")
        z.writestr("com/ex/B.kt", "class B\n")
        z.writestr("README.txt", "x\n")
    out = tmp_path / "out"

    first = run(DECOMPILE, str(jar), str(out), cwd=tmp_path)
    assert first.returncode == 0, first.stderr
    assert "SOURCE_JAR" in first.stdout
    assert "FILES: 2" in first.stdout
    assert "  2 com.ex" in first.stdout

    second = run(DECOMPILE, str(jar), str(out), cwd=tmp_path)
    assert "CACHED: 2" in second.stdout

    missing = run(DECOMPILE, str(tmp_path / "nope.jar"), str(out), cwd=tmp_path)
    assert missing.returncode == 1


@pytest.fixture
def gradle_home(tmp_path: Path) -> Path:
    files = tmp_path / ".gradle/caches/modules-2/files-2.1"
    for f in [
        "androidx.room/room-runtime/2.6.1/h1/room-runtime-2.6.1-sources.jar",
        "androidx.room/room-runtime/2.6.1/h2/room-runtime-2.6.1.aar",
        "androidx.room/room-runtime/2.10.0/h3/room-runtime-2.10.0.aar",
        "androidx.room/room-runtime/2.10.0/h4/room-runtime-2.10.0.pom",
        "com.squareup.okhttp3/okhttp/4.12.0/h5/okhttp-4.12.0.jar",
        "com.squareup.okhttp3/okhttp/4.12.0/h6/okhttp-4.12.0-javadoc.jar",
    ]:
        touch(files / f)
    return tmp_path


def test_find_artifact_orders_sources_first_and_versions_descending(gradle_home: Path) -> None:
    env = {"HOME": str(gradle_home)}
    r = run(FIND, "room", cwd=gradle_home, env=env)
    assert r.returncode == 0, r.stderr
    rows = r.stdout.strip().splitlines()
    assert len(rows) == 3
    assert rows[0].startswith("sources\tandroidx.room\troom-runtime\t2.6.1\t")
    assert rows[1].startswith("binary\tandroidx.room\troom-runtime\t2.10.0\t")

    only = run(FIND, "room", "--sources-only", cwd=gradle_home, env=env)
    assert only.stdout.count("\n") == 1


def test_find_artifact_matches_artifact_name_and_skips_javadoc(gradle_home: Path) -> None:
    r = run(FIND, "okhttp", cwd=gradle_home, env={"HOME": str(gradle_home)})
    assert r.stdout.count("\n") == 1
    assert "javadoc" not in r.stdout


@pytest.mark.skipif(shutil.which("fd") is None, reason="the fallback scan uses fd")
def test_find_artifact_falls_back_to_a_cache_scan(gradle_home: Path) -> None:
    touch(gradle_home / ".gradle/caches/transforms-3/x/lottie-6.0.aar")
    r = run(FIND, "lottie", cwd=gradle_home, env={"HOME": str(gradle_home)})
    assert "binary\t-\t-\t-\tlottie-6.0.aar\t" in r.stdout


def test_find_artifact_exits_1_without_a_cache(tmp_path: Path) -> None:
    r = run(FIND, "room", cwd=tmp_path, env={"HOME": str(tmp_path)})
    assert r.returncode == 1
