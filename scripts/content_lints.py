#!/usr/bin/env python3
"""Regression lints for defect classes that certified pages were found to carry.

Each rule is a mechanical form of a defect an independent audit found on
pages that had already been certified (docs/reports/certification-root-cause-2026-12.md).
The rules check form only, so a clean run proves nothing about meaning. Their
job is narrower: once a class of defect has been fixed, it cannot come back
unnoticed.

Baseline and ratchet: debt that existed when a rule was added is listed in
scripts/baselines/content_lint_debt.json. A hit that is not in the baseline
fails. A page with an assurance record must have no hits at all, baseline or
not (enforced by measured_cert.py validate).

  python3 scripts/content_lints.py --module yoma            # gate
  python3 scripts/content_lints.py --module yoma --daf 6b   # one page, no baseline
  python3 scripts/content_lints.py --module yoma --write-baseline
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

from semantic_certification import REPO, daf_sort_key

BASELINE = REPO / "scripts" / "baselines" / "content_lint_debt.json"

BREAKS_OFF = re.compile(r"breaks off|continues on the next", re.I)
UNRESOLVED = re.compile(r"\bunresolved\b|\bnot (?:decided|resolved)\b|\bleft open\b|\bbreaks off\b|\bcut off\b", re.I)
VERSE_NO = re.compile(r"\b\d{1,3}:\d{1,3}\b")
BRACKETED = re.compile(r"\[[^\]]*\]")
# A Mishnah reference as Rashi's page prints it: chapter, then mishna, with
# "mishna" spelled out or shortened (Yoma 41b Rashi 68, 58a Rashi 24).
PRINTED_MISHNAH = re.compile("פ[\"״]([א-ת]{1,3})\\s+(?:משנה\\s+|מ[\"״])([א-ת]{1,3})(?![א-ת])")
OBJECTION_TYPES = {"objection", "counter_objection", "challenge", "question"}

RULES = {
    "catchword-breaks-off": "Rashi helper English says a comment breaks off at the page-foot catchword although the previous Rashi line is closed (standard P1)",
    "ruling-on-unresolved": "finalRuling is filled although the topic's resolution says the discussion is unresolved or cut off (standard P3)",
    "alternative-typed-objection": "an argument step labelled as an alternative answer is typed as an objection (standard P4)",
    "rashi-unbracketed-verse": "Rashi helper English adds a chapter:verse number outside square brackets (standard P7)",
    "range-overlap": "a topic's line range runs past the start of the next topic (standard P11)",
    "segment-continuity": "a Gemara segment's start line does not follow from the previous segment's line breaks (layout layer, owner only)",
}


def printed_mishnah_refs(he: str) -> set:
    """Every "chapter:mishna" the printed Hebrew of a Rashi line itself gives.

    The verse rule is about numbers the English adds. A tractate reference
    whose chapter and mishna both stand in the Hebrew is translated, not
    added, so it needs no brackets."""
    letters = dict(zip("אבגדהוזחטיכלמנסעפצקרשת", [*range(1, 10), *range(10, 100, 10), 100, 200, 300, 400]))
    return {":".join(str(sum(letters[c] for c in part)) for part in m.groups())
            for m in PRINTED_MISHNAH.finditer(he) if all(c in letters for c in "".join(m.groups()))}


def lint_daf(daf: str, record: Dict[str, Any]) -> List[Dict[str, str]]:
    """`record` is one DAF_CONTENT entry of the built learning data."""
    hits: List[Dict[str, str]] = []

    def hit(rule: str, where: str, detail: str) -> None:
        hits.append({"rule": rule, "key": f"{daf}|{rule}|{where}", "detail": detail})

    rashi = record.get("rashiLines") or []
    if len(rashi) >= 2:
        last, prev = rashi[-1], rashi[-2]
        if BREAKS_OFF.search(last.get("en") or "") and (prev.get("he") or "").rstrip().endswith(":"):
            hit("catchword-breaks-off", f"rashi[{len(rashi)}]", last.get("en") or "")
    for i, r in enumerate(rashi, 1):
        en = BRACKETED.sub("", r.get("en") or "")
        if set(VERSE_NO.findall(en)) - printed_mishnah_refs(r.get("he") or ""):
            hit("rashi-unbracketed-verse", f"rashi[{i}]", r.get("en") or "")

    topics = record.get("sugyot") or []
    for a, b in zip(topics, topics[1:]):
        ea = (a.get("lineRange") or {}).get("endVilnaLine")
        sb = (b.get("lineRange") or {}).get("startVilnaLine")
        if isinstance(ea, int) and isinstance(sb, int) and ea > sb:
            hit("range-overlap", a.get("id", "?"), f"ends at line {ea}, next topic starts at line {sb}")
    segments, seen = [], set()
    for t in topics:
        if (t.get("finalRuling") or "").strip() and UNRESOLVED.search(str((t.get("learning") or {}).get("resolution") or "")):
            hit("ruling-on-unresolved", t.get("id", "?"), t["finalRuling"])
        for step in t.get("argumentFlow") or []:
            if re.search(r"\balternative\b", step.get("label") or "", re.I) and step.get("type") in OBJECTION_TYPES:
                hit("alternative-typed-objection", f"{t.get('id', '?')}.{step.get('id', '?')}", f"{step.get('type')}: {step.get('label')}")
        for ln in t.get("lines") or []:
            if ln.get("id") not in seen:
                seen.add(ln.get("id"))
                segments.append(ln)
    for a, b in zip(segments, segments[1:]):
        va, vb = a.get("vilna_line"), b.get("vilna_line")
        if not isinstance(va, int) or not isinstance(vb, int):
            continue
        end = va + (a.get("he") or "").count("\n")
        if end not in (vb, vb - 1):
            hit("segment-continuity", b.get("id", "?"), f"previous segment {a.get('id')} ends on line {end}, this one is labelled line {vb}")
    return hits


def lint_module(module: str) -> List[Dict[str, str]]:
    from measured_cert import load_built_content

    dc = load_built_content(module)["dc"]
    out: List[Dict[str, str]] = []
    for daf in sorted(dc, key=daf_sort_key):
        out.extend(lint_daf(daf, dc[daf]))
    return out


def load_baseline(module: str) -> set:
    if not BASELINE.exists():
        return set()
    return set((json.loads(BASELINE.read_text(encoding="utf-8")).get(module) or {}).get("keys") or [])


def baseline_growth(module: str, base_ref: str | None) -> List[str]:
    """Keys in the baseline that the base branch's baseline does not have.

    The baseline is known debt and may only shrink. Without this check a pull
    request could hide a new hit by adding its key to the file."""
    if not base_ref or not BASELINE.exists():
        return []
    import subprocess

    # An unresolvable base ref used to switch this check off silently
    # (pipeline review 2026-12-11). Only a base that exists but has no
    # baseline file yet may pass.
    ref = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{base_ref}^{{commit}}"],
                         cwd=REPO, capture_output=True, text=True)
    if ref.returncode != 0:
        raise SystemExit(f"ERROR: base ref {base_ref!r} cannot be resolved; fetch it before running the "
                         "baseline growth check")
    rel = str(BASELINE.relative_to(REPO))
    proc = subprocess.run(["git", "show", f"{base_ref}:{rel}"], cwd=REPO, capture_output=True, text=True)
    if proc.returncode != 0:
        return []  # the base branch has no baseline yet
    old = set((json.loads(proc.stdout).get(module) or {}).get("keys") or [])
    return sorted(load_baseline(module) - old)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", help="base ref; the baseline may not hold a key that the base ref's baseline lacks "
                                   "(default on a pull request: origin/$GITHUB_BASE_REF)")
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--daf")
    ap.add_argument("--write-baseline", action="store_true")
    args = ap.parse_args()
    hits = lint_module(args.module)
    if args.daf:
        mine = [h for h in hits if h["key"].startswith(args.daf + "|")]
        for h in mine:
            print(f"{h['key']}: {RULES[h['rule']]}\n    {h['detail']}")
        print(f"{len(mine)} hit(s) on {args.daf}")
        return 1 if mine else 0
    keys = sorted(h["key"] for h in hits)
    if args.write_baseline:
        data = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
        old = set((data.get(args.module) or {}).get("keys") or [])
        if old and not set(keys) <= old:
            print("refusing to add new debt to an existing baseline; fix the new hits instead", file=sys.stderr)
            return 1
        data["_comment"] = "Known content-lint debt (scripts/content_lints.py). New hits fail. Entries may only be removed."
        data[args.module] = {"keys": keys}
        BASELINE.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"baseline written: {len(keys)} key(s)")
        return 0
    base = load_baseline(args.module)
    base_ref = args.base or (f"origin/{os.environ['GITHUB_BASE_REF']}" if os.environ.get("GITHUB_BASE_REF") else None)
    grown = baseline_growth(args.module, base_ref)
    for key in grown:
        print(f"BASELINE GREW {key}: the baseline may only shrink; fix the hit instead of listing it")
    new = [h for h in hits if h["key"] not in base]
    counts: Dict[str, int] = {}
    for h in hits:
        counts[h["rule"]] = counts.get(h["rule"], 0) + 1
    for rule in RULES:
        print(f"{rule:<30} {counts.get(rule, 0)}")
    fixed = sorted(base - set(keys))
    print(f"{len(hits)} hit(s), {len(base)} in baseline, {len(fixed)} baseline entr(ies) already fixed, {len(new)} new")
    for h in new:
        print(f"NEW {h['key']}: {RULES[h['rule']]}\n    {h['detail']}")
    return 1 if new or grown else 0


if __name__ == "__main__":
    raise SystemExit(main())
