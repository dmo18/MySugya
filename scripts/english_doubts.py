#!/usr/bin/env python3
"""Which Gemara English lines still carry an open serious doubt.

A page review can confirm an S1 or S2 in Sefaria's own English. That never
blocks the page (docs/certification-standard.md), so until 2026-12-27 the
reader saw nothing of it. The owner decided that day: label such lines, hide
nothing. A flagged line is open unless it was corrected, or an outside-source
ruling settled it in verification/<module>/english_rulings.json. A ruling
binds to the exact English, so an unknown or changed line is labelled.

  english_doubts.py list --module yoma      JSON list of line ids, for the build
  english_doubts.py validate                every module; fails on a bad ruling
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

REPO = Path(__file__).resolve().parent.parent
SEGMENT = re.compile(r"segments\[([a-z0-9-]+)\]")


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def flagged_lines(module: str, repo: Path = REPO) -> Set[str]:
    """Lines named by a finding that a record lists under ownerFlaggedFindings."""
    base = repo / "docs/reports/data/semantic-assurance" / module
    out: Set[str] = set()
    for path in sorted(base.glob("*.json")):
        rec = _load(path)
        for ref in rec.get("ownerFlaggedFindings") or []:
            review, finding = ref.split()[:2]
            doc = _load(base / "evidence" / path.stem / f"{review}.findings.json")
            rows = doc["findings"] if isinstance(doc, dict) else doc
            row = next((r for r in rows if r.get("id") == finding), None)
            lines = SEGMENT.findall(json.dumps((row or {}).get("paths") or []))
            if not lines:
                raise ValueError(f"{module} {path.stem}: {ref} names no Gemara line")
            out.update(lines)
    return out


def shown_english(module: str, repo: Path = REPO) -> Dict[str, str]:
    """Sefaria's English of every line, by line id, from the stored daf data."""
    script = ("import { readFileSync } from 'node:fs'; import { readModuleData } from './scripts/split_module_data.mjs';"
              "process.stdout.write(JSON.stringify(readModuleData(readFileSync(process.argv[1], 'utf8')).dafContent));")
    run = subprocess.run(["node", "--input-type=module", "-e", script, f"modules/{module}/learning_data.js"],
                         cwd=repo, capture_output=True, text=True, check=True)
    content = json.loads(run.stdout)
    return {ln["id"]: ln.get("en") or "" for daf in content.values() for s in daf["sugyot"] for ln in s["lines"]}


def open_doubts(flagged: Set[str], corrected: Set[str], settled: List[Dict[str, str]],
                english: Dict[str, str], repo: Path = REPO) -> Tuple[List[str], List[str]]:
    """(open line ids, problems with the rulings)."""
    problems: List[str] = []
    closed: Set[str] = set()
    for row in settled:
        line = row.get("lineId", "")
        if line not in flagged:
            problems.append(f"{line}: ruled, but no review flagged it")
        elif line in closed:
            problems.append(f"{line}: ruled twice")
        elif digest(english.get(line, "")) != row.get("en"):
            problems.append(f"{line}: its English changed after the ruling")
        elif not row.get("evidence") or not (repo / row["evidence"]).is_file():
            problems.append(f"{line}: the ruling's evidence file does not exist")
        else:
            closed.add(line)
    lost = sorted(flagged - set(english))
    problems += [f"{line}: flagged, but not a line of this tractate" for line in lost]
    return sorted(flagged - corrected - closed - set(lost)), problems


def compute(module: str) -> Tuple[List[str], List[str]]:
    corrections = REPO / "modules" / module / "assets/en_corrections.json"
    rulings = REPO / "verification" / module / "english_rulings.json"
    corrected = {c["lineId"] for c in _load(corrections)["corrections"]} if corrections.exists() else set()
    settled = _load(rulings)["settled"] if rulings.exists() else []
    flagged = flagged_lines(module)
    return open_doubts(flagged, corrected, settled, shown_english(module) if flagged else {})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("list", "validate"))
    ap.add_argument("--module")
    args = ap.parse_args()
    if args.cmd == "list":
        # A bad ruling settles nothing, so its line is simply labelled here;
        # validate is what fails.
        print(json.dumps(compute(args.module)[0]))
        return 0
    bad = 0
    for module in [args.module] if args.module else sorted(p.parent.name for p in REPO.glob("modules/*/module.json")):
        doubts, problems = compute(module)
        for x in problems:
            print("PROBLEM:", module, x)
        bad += len(problems)
        print(f"{module}: {len(doubts)} English line(s) labelled as an open doubt")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
