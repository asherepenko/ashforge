#!/usr/bin/env python3
"""Decompile a JAR/AAR into readable source, or extract a source JAR.

Usage: decompile.py <artifact-path> <output-dir> [--fresh]

For source JARs: extracts directly (original source, highest quality)
For binary JARs/AARs: decompiles with jadx
For AARs: also extracts AndroidManifest.xml and res/
"""
import collections
import os
import shutil
import subprocess
import sys
import zipfile

USAGE = "Usage: decompile.py <artifact-path> <output-dir> [--fresh]"


def sources(d):
    out = []
    for root, _, files in os.walk(d):
        out += [os.path.join(root, f) for f in files if f.endswith((".java", ".kt"))]
    return out


def extract(artifact, dest, want):
    try:
        with zipfile.ZipFile(artifact) as z:
            for n in z.namelist():
                if want(n) and not n.endswith("/"):
                    z.extract(n, dest)
    except (zipfile.BadZipFile, OSError):
        pass


def main(argv):
    if len(argv) < 2:
        print(USAGE, file=sys.stderr)
        return 1
    artifact, out_dir = argv[0], argv[1]
    fresh = len(argv) > 2 and argv[2] == "--fresh"
    if not os.path.isfile(artifact):
        print(f"ERROR: Artifact not found: {artifact}", file=sys.stderr)
        return 1
    src = os.path.join(out_dir, "sources")
    if os.path.isdir(src) and not fresh:
        print(f"CACHED: {len(sources(src))} source files already at {src}")
        return 0
    os.makedirs(src, exist_ok=True)

    if artifact.endswith("-sources.jar"):
        print("Extracting source JAR...")
        extract(artifact, src, lambda n: n.endswith((".java", ".kt")))
        print("SOURCE_JAR")
    else:
        if not shutil.which("jadx"):
            print("ERROR: jadx not installed. Run: brew install jadx", file=sys.stderr)
            return 1
        print("Decompiling with jadx...", flush=True)
        subprocess.run(["jadx", "--quiet", "--deobf", "--show-bad-code", "-d", src, artifact],
                       stderr=subprocess.DEVNULL)
        print("DECOMPILED")

    if artifact.endswith(".aar"):
        extract(artifact, out_dir, lambda n: n == "AndroidManifest.xml" or n.startswith("res/"))

    with open(os.path.join(out_dir, "_artifact.path"), "w") as fh:
        fh.write(artifact + "\n")

    files = sources(src)
    print(f"FILES: {len(files)}")
    print(f"PATH: {src}")
    if files:
        print("PACKAGES:")
        dirs = collections.Counter(os.path.dirname(f) for f in files)
        for d, c in sorted(dirs.items(), key=lambda kv: (-kv[1], kv[0]))[:10]:
            pkg = os.path.relpath(d, src).replace(os.sep, ".")
            if pkg.startswith("sources."):
                pkg = pkg[len("sources."):]
            print(f"  {c} {pkg}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
