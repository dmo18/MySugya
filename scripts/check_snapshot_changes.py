#!/usr/bin/env python3
"""CI gate: a pull request may change a stored Sefaria snapshot only to what Sefaria serves now.

The exact text gates (validate_source_exact.py, validate_commentary_witness.py)
compare the shipped text with snapshots under verification/<module>/sefaria*/.
The 2026-12-11 re-review proved that one pull request could change the data and
the snapshot together and pass every gate. This gate re-fetches every snapshot
file the pull request adds or changes and requires it to equal live Sefaria;
a deleted snapshot always fails.

Usage (CI, pull requests):
  python3 scripts/check_snapshot_changes.py --base <merge-base>
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import fetch_sefaria_snapshot as fss  # noqa: E402

PATH_RE = re.compile(r"^verification/([a-z0-9]+)/(sefaria|sefaria-rashi|sefaria-tosafot)/(\d+[ab])\.json$")
LAYER = {"sefaria": "gemara", "sefaria-rashi": "rashi", "sefaria-tosafot": "tosafot"}
KEYS = ("he", "en", "heVersionTitle", "enVersionTitle")


def changed(base: str) -> list[tuple[str, str]]:
    out = subprocess.run(["git", "diff", "--name-status", "--no-renames", base, "HEAD", "--", "verification/"],
                         cwd=REPO, capture_output=True, text=True, check=True).stdout
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if line.strip()]


def check(changes: list[tuple[str, str]], fetch=fss.fetch) -> list[str]:
    problems = []
    for status, path in changes:
        m = PATH_RE.match(path)
        if not m:
            continue
        module, sub, daf = m.groups()
        if status.startswith("D"):
            problems.append(f"{path}: a stored Sefaria snapshot may not be deleted")
            continue
        base = fss.TRACTATE[module][0]
        title = {"gemara": base, "rashi": f"Rashi on {base}", "tosafot": f"Tosafot on {base}"}[LAYER[sub]]
        stored = json.loads((REPO / path).read_text(encoding="utf-8"))
        live = fetch(title, daf)
        bad = [k for k in KEYS if stored.get(k) != live.get(k)]
        if bad:
            problems.append(f"{path}: {', '.join(bad)} differ from what Sefaria serves now")
        else:
            print(f"ok  {path} equals live Sefaria")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    a = ap.parse_args()
    problems = check(changed(a.base))
    for p in problems:
        print("ERROR", p)
    if problems:
        print("\nSNAPSHOT CHANGE GATE FAILED: stored Sefaria text must equal live Sefaria")
        return 1
    print("OK: every changed Sefaria snapshot equals live Sefaria")
    return 0


if __name__ == "__main__":
    sys.exit(main())
