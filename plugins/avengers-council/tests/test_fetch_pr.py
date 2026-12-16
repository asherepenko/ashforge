import importlib.util
import json
import os
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/council-code-review/scripts/fetch_pr.py"


def load():
    spec = importlib.util.spec_from_file_location("fetch_pr", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("ref,remote,want", [
    ("283", "git@bitbucket.org:acme/app.git", ("bitbucket", "acme/app", "283")),
    ("283", "https://andrew@bitbucket.org/acme/app.git", ("bitbucket", "acme/app", "283")),
    ("283", "ssh://git@bitbucket.org:22/acme/app", ("bitbucket", "acme/app", "283")),
    ("283", "git@ssh.bitbucket.org:acme/app.lib.git", ("bitbucket", "acme/app.lib", "283")),
    ("#12", "git@github.com:o/r.git", ("github", "o/r", "12")),
    ("https://bitbucket.org/acme/app/pull-requests/283/diff", "", ("bitbucket", "acme/app", "283")),
    ("https://github.com/o/r/pull/12/files", "git@bitbucket.org:x/y.git", ("github", "o/r", "12")),
])
def test_parse_ref(ref, remote, want):
    assert load().parse_ref(ref, remote) == want


@pytest.mark.parametrize("ref,remote", [
    ("283", "git@gitlab.com:o/r.git"),
    ("abc", "git@github.com:o/r.git"),
    ("https://gitlab.com/o/r/-/merge_requests/1", ""),
])
def test_parse_ref_rejects(ref, remote):
    mod = load()
    with pytest.raises(mod.Usage):
        mod.parse_ref(ref, remote)


BB = "https://api.bitbucket.org/2.0/repositories/acme/app"
PR = {
    "id": 283, "title": "Big change", "description": "Fixes the crash",
    "links": {"html": {"href": "https://bitbucket.org/acme/app/pull-requests/283"}},
    "destination": {"branch": {"name": "develop"}},
    "source": {"branch": {"name": "feat/x"}, "commit": {"hash": "abc123"}},
}


def fake_bb(pages):
    calls = []

    def get(url, auth):
        calls.append((url, auth))
        return pages[url]
    return get, calls


def test_bitbucket_writes_normalized_files(tmp_path, monkeypatch):
    mod = load()
    comments_p2 = BB + "/pullrequests/283/comments?page=2"
    get, calls = fake_bb({
        BB + "/pullrequests/283": json.dumps(PR),
        BB + "/pullrequests/283/diff": "diff --git a/a b/a\n+x\n",
        BB + "/commit/abc123/statuses?pagelen=100": json.dumps(
            {"values": [{"name": "CI", "state": "FAILED", "url": "u"}]}),
        BB + "/pullrequests/283/comments?pagelen=100": json.dumps({"values": [
            {"id": 1, "inline": {"path": "a", "to": 4}, "content": {"raw": "open"},
             "user": {"display_name": "Bo"}},
            {"id": 2, "inline": {"path": "a", "to": 5}, "content": {"raw": "done"},
             "user": {"display_name": "Bo"}, "resolution": {"type": "resolved"}},
        ], "next": comments_p2}),
        comments_p2: json.dumps({"values": [
            {"id": 3, "inline": {"path": "b", "from": 9}, "content": {"raw": "gone"}, "deleted": True},
            {"id": 4, "inline": {"path": "a", "to": 4}, "parent": {"id": 1}, "content": {"raw": "reply"}},
            {"id": 5, "content": {"raw": "general"}},
        ]}),
    })
    monkeypatch.setattr(mod, "http_get", get)
    monkeypatch.setenv("BITBUCKET_API_TOKEN", "tok")
    monkeypatch.setenv("BITBUCKET_EMAIL", "me@x")

    assert mod.main(["283", "--out", str(tmp_path), "--remote", "git@bitbucket.org:acme/app.git"]) == 0

    assert json.loads((tmp_path / "pr.json").read_text()) == {
        "host": "bitbucket", "repo": "acme/app", "number": "283", "title": "Big change",
        "body": "Fixes the crash", "url": "https://bitbucket.org/acme/app/pull-requests/283",
        "base": "develop", "head": "feat/x", "head_sha": "abc123",
    }
    assert (tmp_path / "pr.diff").read_text() == "diff --git a/a b/a\n+x\n"
    assert json.loads((tmp_path / "checks.json").read_text()) == [{"name": "CI", "state": "FAILED", "link": "u"}]
    assert json.loads((tmp_path / "threads.json").read_text()) == [
        {"path": "a", "line": 4, "author": "Bo", "body": "open"}]
    assert {auth for _, auth in calls} == {("me@x", "tok")}


def test_bitbucket_without_token_exits_3_before_network(tmp_path, monkeypatch, capsys):
    mod = load()
    monkeypatch.setattr(mod, "http_get", lambda *a: pytest.fail("network used"))
    monkeypatch.delenv("BITBUCKET_API_TOKEN", raising=False)
    assert mod.main(["283", "--out", str(tmp_path), "--remote", "git@bitbucket.org:acme/app.git"]) == 3
    assert "BITBUCKET_API_TOKEN" in capsys.readouterr().err


def write_fake_gh(bindir):
    gh = bindir / "gh"
    gh.write_text("""#!/usr/bin/env python3
import json, sys
a = sys.argv[1:]
if a[:2] == ["pr", "view"]:
    print(json.dumps({"number": 12, "title": "T", "body": "B", "url": "U",
                      "baseRefName": "main", "headRefName": "f", "headRefOid": "s1"}))
elif a[:2] == ["pr", "diff"]:
    sys.stdout.write("diff --git a/x b/x\\n")
elif a[:2] == ["pr", "checks"]:
    print("no checks reported on the 'f' branch", file=sys.stderr); sys.exit(1)
elif a[:2] == ["api", "graphql"]:
    print(json.dumps({"data": {"repository": {"pullRequest": {"reviewThreads": {"nodes": [
        {"isResolved": False, "path": "x", "line": 3, "comments": {"nodes": [{"author": {"login": "al"}, "body": "hm"}]}},
        {"isResolved": True, "path": "x", "line": 4, "comments": {"nodes": [{"author": {"login": "al"}, "body": "ok"}]}}]}}}}}))
else:
    sys.exit(9)
""")
    gh.chmod(gh.stat().st_mode | stat.S_IEXEC)


def test_github_cli_end_to_end(tmp_path):
    bindir = tmp_path / "bin"
    bindir.mkdir()
    write_fake_gh(bindir)
    out = tmp_path / "out"
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}"}
    r = subprocess.run(["python3", str(SCRIPT), "12", "--out", str(out), "--remote", "git@github.com:o/r.git"],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    assert f"PR_JSON={out / 'pr.json'}" in r.stdout
    assert "DIFF_LINES=1" in r.stdout
    pr = json.loads((out / "pr.json").read_text())
    assert (pr["host"], pr["base"], pr["head_sha"]) == ("github", "main", "s1")
    assert json.loads((out / "checks.json").read_text()) == []
    assert json.loads((out / "threads.json").read_text()) == [
        {"path": "x", "line": 3, "author": "al", "body": "hm"}]
