#!/usr/bin/env python3
"""Fetch one pull request for /council-code-review, from GitHub or Bitbucket Cloud.

usage: fetch_pr.py <number|url> --out <dir> [--remote <git remote url>]

A bare number uses the host and repo of `git remote get-url origin`.
GitHub goes through an authenticated `gh`. Bitbucket goes through the REST API
with BITBUCKET_API_TOKEN (scopes read:pullrequest:bitbucket and
read:repository:bitbucket) and BITBUCKET_EMAIL (default: git config user.email).

Writes into <dir>:
  pr.json       {host, repo, number, title, body, url, base, head, head_sha}
  pr.diff       the unified diff
  checks.json   [{name, state, link}]
  threads.json  open inline review threads [{path, line, author, body}]
and prints KEY=PATH lines plus DIFF_LINES=<n>.

Exit: 0 ok, 1 fetch failed, 2 usage or unsupported host, 3 Bitbucket credentials missing.
"""
import argparse
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

BB_API = "https://api.bitbucket.org/2.0"
MAX_PAGES = 20
REMOTE_RE = re.compile(r"(github\.com|bitbucket\.org)(?::\d+)?[:/]+([^/]+)/([^/]+?)(?:\.git)?/?$")
URL_RE = re.compile(r"https?://(github\.com|bitbucket\.org)/([^/]+)/([^/]+)/(?:pull|pull-requests)/(\d+)")
HOSTS = {"github.com": "github", "bitbucket.org": "bitbucket"}


class Usage(Exception):
    pass


class NoCredentials(Exception):
    pass


def parse_ref(ref, remote):
    """Return (host, 'owner/repo', number) for a PR number or web URL."""
    m = URL_RE.match(ref.strip())
    if m:
        return HOSTS[m.group(1)], f"{m.group(2)}/{m.group(3)}", m.group(4)
    number = ref.strip().lstrip("#")
    if not number.isdigit():
        raise Usage(f"not a PR number or a GitHub/Bitbucket PR URL: {ref}")
    m = REMOTE_RE.search(remote.strip())
    if not m:
        raise Usage(f"origin is not on GitHub or Bitbucket Cloud: {remote or '(no remote)'}")
    return HOSTS[m.group(1)], f"{m.group(2)}/{m.group(3)}", number


def http_get(url, auth):
    req = urllib.request.Request(url)
    token = base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode()
    req.add_header("Authorization", f"Basic {token}")
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode("utf-8", errors="replace")


def bb_auth():
    token = os.environ.get("BITBUCKET_API_TOKEN", "")
    if not token:
        raise NoCredentials("BITBUCKET_API_TOKEN is not set. Create an Atlassian API token with "
                            "read:pullrequest:bitbucket and read:repository:bitbucket.")
    email = os.environ.get("BITBUCKET_EMAIL") or git("config", "user.email")
    if not email:
        raise NoCredentials("no Atlassian email: set BITBUCKET_EMAIL or git config user.email")
    return email, token


def bb_pages(url, auth):
    values = []
    for _ in range(MAX_PAGES):
        page = json.loads(http_get(url, auth))
        values += page.get("values", [])
        url = page.get("next")
        if not url:
            return values
    print(f"fetch_pr: stopped after {MAX_PAGES} pages; later entries are missing", file=sys.stderr)
    return values


def fetch_bitbucket(repo, number):
    auth = bb_auth()
    base = f"{BB_API}/repositories/{repo}"
    pr = json.loads(http_get(f"{base}/pullrequests/{number}", auth))
    head_sha = (pr.get("source", {}).get("commit") or {}).get("hash", "")
    meta = {
        "host": "bitbucket", "repo": repo, "number": number,
        "title": pr.get("title", ""), "body": pr.get("description", ""),
        "url": pr.get("links", {}).get("html", {}).get("href", ""),
        "base": pr.get("destination", {}).get("branch", {}).get("name", ""),
        "head": pr.get("source", {}).get("branch", {}).get("name", ""),
        "head_sha": head_sha,
    }
    diff = http_get(f"{base}/pullrequests/{number}/diff", auth)
    checks = []
    if head_sha:
        for s in bb_pages(f"{base}/commit/{head_sha}/statuses?pagelen=100", auth):
            checks.append({"name": s.get("name") or s.get("key", ""), "state": s.get("state", ""),
                           "link": s.get("url", "")})
    threads = []
    for c in bb_pages(f"{base}/pullrequests/{number}/comments?pagelen=100", auth):
        inline = c.get("inline")
        if not inline or c.get("deleted") or c.get("parent") or c.get("resolution"):
            continue
        threads.append({"path": inline.get("path", ""), "line": inline.get("to") or inline.get("from"),
                        "author": (c.get("user") or {}).get("display_name", ""),
                        "body": (c.get("content") or {}).get("raw", "")})
    return meta, diff, checks, threads


THREADS_QUERY = """query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){
reviewThreads(first:100){nodes{isResolved path line comments(first:1){nodes{author{login} body}}}}}}}"""


def gh(*args, ok_stderr=None):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        if ok_stderr and ok_stderr in r.stderr:
            return None
        raise RuntimeError(f"gh {' '.join(args[:2])} failed: {r.stderr.strip()}")
    return r.stdout


def fetch_github(repo, number):
    flag = ["-R", repo]
    pr = json.loads(gh("pr", "view", number, *flag, "--json",
                       "number,title,body,url,baseRefName,headRefName,headRefOid"))
    meta = {
        "host": "github", "repo": repo, "number": number,
        "title": pr.get("title", ""), "body": pr.get("body", ""), "url": pr.get("url", ""),
        "base": pr.get("baseRefName", ""), "head": pr.get("headRefName", ""),
        "head_sha": pr.get("headRefOid", ""),
    }
    diff = gh("pr", "diff", number, *flag)
    raw = gh("pr", "checks", number, *flag, "--json", "name,state,link", ok_stderr="no checks reported")
    checks = json.loads(raw) if raw else []
    owner, name = repo.split("/", 1)
    data = json.loads(gh("api", "graphql", "-f", f"query={THREADS_QUERY}",
                         "-F", f"o={owner}", "-F", f"r={name}", "-F", f"n={number}"))
    nodes = data["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]
    threads = []
    for t in nodes:
        if t.get("isResolved"):
            continue
        first = (t.get("comments", {}).get("nodes") or [{}])[0]
        threads.append({"path": t.get("path", ""), "line": t.get("line"),
                        "author": (first.get("author") or {}).get("login", ""),
                        "body": first.get("body", "")})
    return meta, diff, checks, threads


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def main(argv=None):
    p = argparse.ArgumentParser(description="Fetch one PR (GitHub or Bitbucket Cloud) for a council review.")
    p.add_argument("ref", help="PR number or web URL")
    p.add_argument("--out", required=True, help="directory for pr.json, pr.diff, checks.json, threads.json")
    p.add_argument("--remote", help="git remote URL (default: git remote get-url origin)")
    a = p.parse_args(argv)
    try:
        remote = a.remote if a.remote is not None else git("remote", "get-url", "origin")
        host, repo, number = parse_ref(a.ref, remote)
        fetch = fetch_bitbucket if host == "bitbucket" else fetch_github
        meta, diff, checks, threads = fetch(repo, number)
    except Usage as e:
        print(f"fetch_pr: {e}", file=sys.stderr)
        return 2
    except NoCredentials as e:
        print(f"fetch_pr: {e}", file=sys.stderr)
        return 3
    except (RuntimeError, OSError, ValueError, KeyError, urllib.error.URLError) as e:
        print(f"fetch_pr: {e}", file=sys.stderr)
        return 1
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = {"PR_JSON": ("pr.json", json.dumps(meta, indent=2)), "DIFF": ("pr.diff", diff),
             "CHECKS": ("checks.json", json.dumps(checks, indent=2)),
             "THREADS": ("threads.json", json.dumps(threads, indent=2))}
    for key, (name, text) in files.items():
        (out / name).write_text(text)
        print(f"{key}={out / name}")
    print(f"DIFF_LINES={diff.count(chr(10))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
