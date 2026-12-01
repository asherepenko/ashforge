#!/usr/bin/env python3
"""Find Android library artifacts (JAR/AAR) in the Gradle cache.

Usage: find-artifact.py <query> [--sources-only]

Output: TSV lines — type\\tgroup\\tartifact\\tversion\\tfilename\\tpath
  type: "sources" (original source JAR) or "binary" (compiled JAR/AAR)
  Sources listed first (preferred), versions descending.

Strategy: walks Gradle's structured layout at
  modules-2/files-2.1/{group}/{artifact}/{version}/{hash}/{file}
only under groups whose name (or one of whose artifact names) matches.
Falls back to a full-cache scan when the structured search finds nothing.
"""
import os
import re
import sys

SKIP = ("-javadoc.jar", "-samples-sources.jar", ".pom", ".module")


def vkey(v):
    """Natural version order, like sort -V."""
    return [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", v) if p]


def ls(d):
    try:
        return sorted(os.listdir(d))
    except OSError:
        return []


def structured(files_dir, q, sources_only):
    rows = []
    for group in ls(files_dir):
        gdir = os.path.join(files_dir, group)
        if not os.path.isdir(gdir):
            continue
        group_match = q in group.lower()
        # Artifact-name matches only when the query has no dot (a dot means a group).
        if not group_match and ("." in q or not any(q in a.lower() for a in ls(gdir))):
            continue
        for art in ls(gdir):
            adir = os.path.join(gdir, art)
            if not os.path.isdir(adir) or not (group_match or q in art.lower()):
                continue
            for ver in ls(adir):
                vdir = os.path.join(adir, ver)
                if not os.path.isdir(vdir):
                    continue
                for h in ls(vdir):
                    for f in ls(os.path.join(vdir, h)):
                        p = os.path.join(vdir, h, f)
                        if not os.path.isfile(p):
                            continue
                        if f.endswith("-sources.jar") and not f.endswith("-samples-sources.jar"):
                            rows.append(("sources", group, art, ver, f, p))
                        elif f.endswith(SKIP):
                            continue
                        elif f.endswith((".jar", ".aar")) and not sources_only:
                            rows.append(("binary", group, art, ver, f, p))
    rows.sort(key=lambda r: vkey(r[3]), reverse=True)
    rows.sort(key=lambda r: r[2])
    rows.sort(key=lambda r: r[0], reverse=True)
    return rows


def fallback(cache_dir, q, sources_only):
    rows, seen = [], set()
    for root, _, files in os.walk(cache_dir):
        if "/wrapper/" in root + "/" or "/generated-gradle-jars/" in root + "/":
            continue
        for f in sorted(files):
            if q not in f.lower() or not f.endswith((".jar", ".aar")) or f.endswith("-javadoc.jar"):
                continue
            kind = "sources" if f.endswith("-sources.jar") else "binary"
            if (kind == "binary" and sources_only) or f in seen:
                continue
            seen.add(f)
            rows.append((kind, "-", "-", "-", f, os.path.join(root, f)))
    return rows


def main(argv):
    if not argv:
        print("Usage: find-artifact.py <query> [--sources-only]", file=sys.stderr)
        return 1
    q = argv[0].lower()
    sources_only = len(argv) > 1 and argv[1] == "--sources-only"
    cache_dir = os.path.join(os.path.expanduser("~"), ".gradle", "caches")
    if not os.path.isdir(cache_dir):
        print(f"ERROR: Gradle cache not found at {cache_dir}", file=sys.stderr)
        print("Build your project first: ./gradlew dependencies", file=sys.stderr)
        return 1
    rows = structured(os.path.join(cache_dir, "modules-2", "files-2.1"), q, sources_only)
    if not rows:
        print("# Structured search empty, scanning full cache...", file=sys.stderr)
        rows = fallback(cache_dir, q, sources_only)
    for r in rows:
        print("\t".join(r))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
