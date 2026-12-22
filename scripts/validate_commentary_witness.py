#!/usr/bin/env python3
"""Check the shipped Rashi and Tosafot Hebrew against Sefaria as an outside witness.

Before this gate the Rashi Hebrew in learning_data.js was compared only with the
talmud.dev file it was built from, so a changed letter or a deleted Rashi line
passed every gate, and the Tosafot validator checked structure only (pipeline
review, 2026-12-11).

Our text and Sefaria's are each reduced to one word stream for the whole
tractate (vowel points, punctuation, and bracketed or parenthesized editorial
notes removed; Rashi's page-end catchword dropped, since Sefaria does not repeat
it). Working on the whole tractate at once means a comment that runs onto the
next amud, which Sefaria files under the amud where it starts, still lines up.

The two streams are aligned word by word. Every place they differ is written
to verification/<module>/<layer>_differences.json with its position in our text
(daf and printed line) and both readings. That file is the reviewed record of
known differences: real print variants, passages in a different order, Hadran
lines and so on. The gate fails when the current differences are not exactly
the recorded ones, so any change to the Rashi or Tosafot Hebrew we ship (or to
the stored Sefaria snapshot) must be looked at and recorded in the same pull
request. It also reports the share of words that agree.

Usage:
  python3 scripts/validate_commentary_witness.py --module yoma --layer rashi
  python3 scripts/validate_commentary_witness.py --module yoma --layer tosafot
  python3 scripts/validate_commentary_witness.py --module yoma --layer rashi --write   # record current differences
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NIKUD = re.compile(r"[֑-ׇ]")

RASHI_JS = r"""
const fs = require('fs'), vm = require('vm');
const ctx = {window: {}}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8') + ';this.__c = DAF_CONTENT;', ctx);
const out = {};
for (const daf of Object.keys(ctx.__c)) out[daf] = (ctx.__c[daf].rashiLines || []).map(r => r.he);
process.stdout.write(JSON.stringify(out));
"""


def words(text: str) -> list[str]:
    text = re.sub(r"<[^>]+>", " ", text or "")
    # Bracketed text (verse citations, glosses) is compared like any other word: removing
    # it let a changed citation pass (re-review 2026-12-11).
    text = NIKUD.sub("", text)
    out = []
    for w in text.split():
        w = re.sub(r"[^א-ת]", "", w)
        if w:
            out.append(w)
    return out


def flat(x) -> str:
    if isinstance(x, list):
        return " ".join(flat(y) for y in x)
    return x or ""


def daf_key(d: str) -> tuple:
    return (int(d[:-1]), d[-1])


def our_lines(module: str, layer: str) -> dict[str, list[str]]:
    if layer == "rashi":
        data = REPO / "modules" / module / "learning_data.js"
        r = subprocess.run(["node", "-e", RASHI_JS, str(data)], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"ERROR: could not load {data}:\n{r.stderr}")
        shipped = json.loads(r.stdout)
        if not (REPO / "modules" / module / "assets" / "pages").is_dir():
            return shipped
        # A module whose pages arrive in groups stores the printed Rashi of the
        # whole tractate from the start. That is compared, so the recorded list
        # does not move with each group; a shipped page must equal it exactly.
        out = {}
        for p in (REPO / "modules" / module / "assets" / "talmuddev").glob("*.json"):
            out[p.stem] = [l for l in json.loads(p.read_text(encoding="utf-8")).get("rashi", []) if l and l.strip()]
        off = [d for d in shipped if shipped[d] != out.get(d)]
        if off:
            raise SystemExit(f"ERROR: the shipped Rashi is not the stored printed Rashi on: {', '.join(off)}")
        return out
    out = {}
    for p in (REPO / "modules" / module / "assets" / "tosafot").glob("*.json"):
        doc = json.loads(p.read_text(encoding="utf-8"))
        out[doc.get("daf", p.stem)] = ["".join(run[1] for run in line.get("runs", [])) for line in doc.get("lines", [])]
    return out


def streams(module: str, layer: str):
    ours_by_daf = our_lines(module, layer)
    snap_dir = REPO / "verification" / module / f"sefaria-{layer}"
    ours, oloc, theirs, tloc = [], [], [], []
    missing = []
    for daf in sorted(ours_by_daf, key=daf_key):
        lines = [l for l in ours_by_daf[daf] if l and l.strip()]
        if layer == "rashi" and lines and len(words(lines[-1])) == 1:
            lines = lines[:-1]  # printed catchword: first word of the next amud's Rashi
        for i, line in enumerate(lines, 1):
            for w in words(line):
                ours.append(w)
                oloc.append(f"{daf}:L{i}")
        p = snap_dir / f"{daf}.json"
        if not p.exists():
            missing.append(daf)
            continue
        for w in words(flat(json.loads(p.read_text(encoding="utf-8")).get("he"))):
            theirs.append(w)
            tloc.append(daf)
    return ours, oloc, theirs, tloc, missing


def differences(module: str, layer: str):
    ours, oloc, theirs, tloc, missing = streams(module, layer)
    sm = difflib.SequenceMatcher(None, ours, theirs, autojunk=False)
    diffs, equal = [], 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            equal += i2 - i1
            continue
        at = oloc[i1] if i1 < len(oloc) else (oloc[-1] + "+" if oloc else "end")
        end = oloc[i2 - 1] if i2 > i1 else at
        diffs.append({
            "at": at if end == at else f"{at}..{end}",
            "sefariaAt": tloc[j1] if j1 < len(tloc) else "end",
            "ours": " ".join(ours[i1:i2]),
            "sefaria": " ".join(theirs[j1:j2]),
        })
    return diffs, equal, len(ours), len(theirs), missing


def fingerprint(diffs: list) -> str:
    return hashlib.sha256(json.dumps(diffs, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--layer", choices=("rashi", "tosafot"), required=True)
    ap.add_argument("--write", action="store_true", help="record the current differences as reviewed")
    ap.add_argument("--show", type=int, default=40, help="how many new or vanished differences to print")
    a = ap.parse_args()
    rec_path = REPO / "verification" / a.module / f"{a.layer}_differences.json"
    diffs, equal, n_ours, n_theirs, missing = differences(a.module, a.layer)
    pct = 100.0 * equal / n_ours if n_ours else 0.0
    print(f"{a.module} {a.layer}: {n_ours} words ours, {n_theirs} words Sefaria, {equal} aligned "
          f"({pct:.2f}% of ours), {len(diffs)} difference(s)")
    if missing:
        print(f"  ERROR no Sefaria snapshot for: {', '.join(missing)}")
        return 1
    if a.write:
        rec_path.write_text(json.dumps({
            "_comment": (f"Every place where the shipped {a.layer} Hebrew differs from Sefaria's, word by word over "
                         "the whole tractate. Written only by scripts/validate_commentary_witness.py --write after "
                         "the differences were looked at; the gate fails when the live differences are not exactly "
                         "these. A difference here is a recorded fact, not a ruling that either text is right."),
            "fingerprint": fingerprint(diffs),
            "alignedWords": equal, "ourWords": n_ours, "sefariaWords": n_theirs,
            "differences": diffs,
        }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"recorded {len(diffs)} difference(s) in {rec_path.relative_to(REPO)}")
        return 0
    if not rec_path.exists():
        print(f"  ERROR no recorded differences at {rec_path.relative_to(REPO)}")
        return 1
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    if rec.get("fingerprint") != fingerprint(rec.get("differences", [])):
        print("  ERROR the recorded file was edited by hand (fingerprint does not match its differences)")
        return 1
    if rec["differences"] == diffs:
        print(f"OK: the {a.layer} Hebrew differs from Sefaria only in the {len(diffs)} recorded place(s).")
        return 0
    key = lambda d: json.dumps(d, ensure_ascii=False, sort_keys=True)
    old = {key(d) for d in rec["differences"]}
    new = {key(d) for d in diffs}
    added = [d for d in diffs if key(d) not in old]
    gone = [d for d in rec["differences"] if key(d) not in new]
    for d in added[: a.show]:
        print(f"  NEW      {d['at']}: ours '{d['ours'][:80]}' / Sefaria ({d['sefariaAt']}) '{d['sefaria'][:80]}'")
    for d in gone[: a.show]:
        print(f"  VANISHED {d['at']}: ours '{d['ours'][:80]}' / Sefaria ({d['sefariaAt']}) '{d['sefaria'][:80]}'")
    print(f"\nCOMMENTARY WITNESS GATE FAILED: {len(added)} new and {len(gone)} vanished difference(s) "
          f"against the recorded list. Review them, then record with --write in the same pull request.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
