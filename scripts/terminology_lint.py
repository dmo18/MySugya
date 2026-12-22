#!/usr/bin/env python3
"""Common-terminology check for our own text, in every tractate.

Owner decision 2026-12-22: where a stiff translation word and a common term
name the same thing ("Paschal offering" and korban pesach), our own text uses
the common term. The list is scripts/terminology.json and holds for every
module, present and future. Sefaria's English is not ours and is not checked.

What is read: every string of every modules/<id>/assets/learning/<id>/<daf>.learning.json
(page summary, glossary, every topic field, topic tags, Rashi helper English).
Those files hold only text we wrote.

A stiff word in parentheses straight after the common term is a gloss
("karet (spiritual excision)") and is allowed.

Baseline and ratchet: hits that existed when the check was added are listed
in scripts/baselines/terminology_debt.json as "<daf>|<term id>". A page and
term that are not listed fail. The list may only shrink (CI compares it with
the base branch). A module that is not in the file has no allowance at all,
so a new tractate starts clean. The check reads form only: it cannot tell
whether a common term was used correctly.

  python3 scripts/terminology_lint.py                  # gate, every module
  python3 scripts/terminology_lint.py --module yoma    # gate, one module
  python3 scripts/terminology_lint.py --module yoma --daf 63b   # one page, no baseline
  python3 scripts/terminology_lint.py --report         # every hit with its place, for a sweep
  python3 scripts/terminology_lint.py --markdown       # the term list as docs/terminology.md
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Iterator, List, Tuple

REPO = Path(__file__).resolve().parent.parent
TERMS = REPO / "scripts" / "terminology.json"
BASELINE = REPO / "scripts" / "baselines" / "terminology_debt.json"
DOC = REPO / "docs" / "terminology.md"
GLOSS_REACH = 40  # characters before an opening parenthesis in which the common term makes the bracket a gloss


def load_terms(path: Path = TERMS) -> List[Dict[str, Any]]:
    terms = json.loads(path.read_text(encoding="utf-8"))["terms"]
    seen = set()
    for t in terms:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", t.get("id", "")) or t["id"] in seen:
            raise SystemExit(f"terminology.json: bad or repeated id {t.get('id')!r}")
        seen.add(t["id"])
        if not t.get("use") or not t.get("avoid") or not t.get("not"):
            raise SystemExit(f"terminology.json: {t['id']} needs 'use', 'not' and 'avoid'")
        alts = "|".join(f"(?:{a.replace(' ', '[ -]')})" for a in t["avoid"])
        t["_re"] = re.compile(rf"(?<![A-Za-z])(?:{alts})(?![A-Za-z])", re.I)
        t["_ok"] = [x.lower() for x in [t["use"], *(t.get("accept") or [])]]
    return terms


def strings(node: Any, path: str = "") -> Iterator[Tuple[str, str]]:
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from strings(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings(v, f"{path}[{i}]")


def is_gloss(text: str, start: int, end: int, ok: List[str]) -> bool:
    """True when the match stands inside ( ) that directly follow the common term."""
    opened = text.rfind("(", 0, start)
    if opened < 0 or ")" in text[opened:start] or ")" not in text[end:]:
        return False
    before = text[max(0, opened - GLOSS_REACH):opened].lower()
    return any(x in before for x in ok)


def lint_text(text: str, terms: List[Dict[str, Any]]) -> List[Tuple[str, str]]:
    """(term id, the words found) for every stiff term in one string."""
    out = []
    for t in terms:
        for m in t["_re"].finditer(text):
            if not is_gloss(text, m.start(), m.end(), t["_ok"]):
                out.append((t["id"], m.group(0)))
    return out


def learning_dir(module: str) -> Path:
    return REPO / "modules" / module / "assets" / "learning" / module


def modules() -> List[str]:
    root = REPO / "modules"
    return sorted(p.name for p in root.iterdir() if learning_dir(p.name).is_dir())


def daf_key(daf: str) -> Tuple[int, str]:
    m = re.fullmatch(r"(\d+)([ab])", daf)
    return (int(m.group(1)), m.group(2)) if m else (10 ** 6, daf)


def lint_doc(daf: str, doc: Any, terms: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    hits = []
    for path, text in strings(doc):
        for tid, found in lint_text(text, terms):
            hits.append({"key": f"{daf}|{tid}", "daf": daf, "term": tid, "path": path, "found": found, "text": text})
    return hits


def lint_module(module: str, terms: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    hits: List[Dict[str, str]] = []
    files = {f.name[: -len(".learning.json")]: f for f in learning_dir(module).glob("*.learning.json")}
    for daf in sorted(files, key=daf_key):
        hits.extend(lint_doc(daf, json.loads(files[daf].read_text(encoding="utf-8")), terms))
    return hits


def load_baseline(module: str, text: str | None = None) -> set:
    if text is None:
        if not BASELINE.exists():
            return set()
        text = BASELINE.read_text(encoding="utf-8")
    return set((json.loads(text).get(module) or {}).get("keys") or [])


def baseline_growth(module: str, base_ref: str | None, current: str | None = None) -> List[str]:
    """Keys the base branch's baseline does not have. Known debt only shrinks.

    `current` is the baseline text to judge (default: the file on disk)."""
    if not base_ref or (current is None and not BASELINE.exists()):
        return []
    ref = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{base_ref}^{{commit}}"],
                         cwd=REPO, capture_output=True, text=True)
    if ref.returncode != 0:
        raise SystemExit(f"ERROR: base ref {base_ref!r} cannot be resolved; fetch it before running the baseline growth check")
    proc = subprocess.run(["git", "show", f"{base_ref}:{BASELINE.relative_to(REPO)}"], cwd=REPO, capture_output=True, text=True)
    if proc.returncode != 0:
        return []  # the check is being introduced by this change
    return sorted(load_baseline(module, current) - load_baseline(module, proc.stdout))


def markdown(terms: List[Dict[str, Any]]) -> str:
    lines = [
        "# Common terminology",
        "",
        "Generated from `scripts/terminology.json` by `python3 scripts/terminology_lint.py --markdown`. Do not edit by hand.",
        "",
        "Owner decision, 2026-12-22: in our own text, in every tractate, use the term learners commonly use,",
        "not the stiff translation word. This covers the page summary, the glossary, every topic field, topic",
        "tags and the Rashi helper English. Sefaria's English keeps its own wording. A stiff word may follow the",
        "common term once in parentheses as a gloss. `npm run lint:terminology` checks it.",
        "",
        "The owner's test for any word: would a Modern Orthodox reader who is not a learned person clearly",
        "understand it? Church or old translation words fail (the list below). Plain English that such a reader",
        "knows passes and is not swapped for learned Hebrew: High Priest, priest, sin offering, burnt offering,",
        "bill of divorce, agent, betrothal, leper and deaf-mute stay, and so do Kohen Gadol, kohen, get,",
        "kiddushin and metzora where they are written. A Hebrew term that reader may not know (chatat, olah,",
        "shaliach, cheresh) takes a short gloss at its first use on the page.",
        "",
        "| Use | Not | Note |",
        "| --- | --- | --- |",
    ]
    for t in terms:
        lines.append(f"| {t['use']} | {t['not']} | {t.get('note', '')} |")
    lines += ["", "Plurals and hyphenated forms count too; the exact patterns are in `scripts/terminology.json`.",
              "A word that is not on the list but is stiff in the same way gets the same treatment: use the common",
              "term and add the word to the list in the same pull request.", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", help="one module; default every module under modules/")
    ap.add_argument("--daf", help="one page of --module, no baseline")
    ap.add_argument("--base", help="base ref for the baseline growth check (default on a pull request: origin/$GITHUB_BASE_REF)")
    ap.add_argument("--report", action="store_true", help="print every hit with its place and exit 0")
    ap.add_argument("--markdown", action="store_true", help="write docs/terminology.md")
    ap.add_argument("--check-markdown", action="store_true", help="fail when docs/terminology.md is not what --markdown writes")
    ap.add_argument("--write-baseline", action="store_true", help="first write only: list today's hits as known debt")
    ap.add_argument("--pending", action="append", default=[],
                    help="with --write-baseline and --module: a folder of finished page folders (<daf>/candidate.learning.json) "
                         "whose hits are also listed, so pages measured before the check existed can still land")
    args = ap.parse_args()
    terms = load_terms()
    if args.markdown or args.check_markdown:
        text = markdown(terms)
        if args.check_markdown:
            if not DOC.exists() or DOC.read_text(encoding="utf-8") != text:
                print("docs/terminology.md is stale: run python3 scripts/terminology_lint.py --markdown")
                return 1
            return 0
        DOC.write_text(text, encoding="utf-8")
        return 0
    mods = [args.module] if args.module else modules()
    if args.daf:
        if not args.module:
            raise SystemExit("--daf needs --module")
        mine = [h for h in lint_module(args.module, terms) if h["daf"] == args.daf]
        for h in mine:
            print(f"{h['daf']} {h['path']}: \"{h['found']}\" -> {next(t['use'] for t in terms if t['id'] == h['term'])}")
        print(f"{len(mine)} hit(s) on {args.daf}")
        return 1 if mine else 0
    if args.write_baseline:
        data = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
        for m in mods:
            keys = {h["key"] for h in lint_module(m, terms)}
            for folder in args.pending:
                for f in sorted(Path(folder).glob("*/candidate.learning.json")):
                    keys |= {h["key"] for h in lint_doc(f.parent.name, json.loads(f.read_text(encoding="utf-8")), terms)}
            old = set((data.get(m) or {}).get("keys") or [])
            if m in data and not keys <= old:
                print(f"{m}: refusing to add new debt to an existing baseline; fix the new hits instead", file=sys.stderr)
                return 1
            data[m] = {"keys": sorted(keys, key=lambda k: (daf_key(k.split("|")[0]), k))}
            print(f"{m}: baseline written, {len(keys)} key(s)")
        data["_comment"] = ("Known terminology debt (scripts/terminology_lint.py), as '<daf>|<term id>'. A page and term not "
                            "listed here fail. Entries may only be removed. A module without an entry has no allowance.")
        BASELINE.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        return 0
    base_ref = args.base or (f"origin/{os.environ['GITHUB_BASE_REF']}" if os.environ.get("GITHUB_BASE_REF") else None)
    use = {t["id"]: t["use"] for t in terms}
    bad = False
    for m in mods:
        hits = lint_module(m, terms)
        if args.report:
            for h in hits:
                print(f"{m} {h['daf']} {h['path']}: \"{h['found']}\" -> {use[h['term']]}")
            print(f"{m}: {len(hits)} hit(s) on {len({h['daf'] for h in hits})} page(s)")
            continue
        base = load_baseline(m)
        grown = baseline_growth(m, base_ref)
        for key in grown:
            print(f"BASELINE GREW {m} {key}: the list may only shrink; use the common term instead of listing the page")
        new = [h for h in hits if h["key"] not in base]
        fixed = sorted(base - {h["key"] for h in hits})
        print(f"{m}: {len(hits)} hit(s), {len(base)} page-and-term pair(s) in the baseline, {len(fixed)} of them already fixed, {len(new)} new")
        for h in new:
            print(f"NEW {m} {h['daf']} {h['path']}: \"{h['found']}\" -> use \"{use[h['term']]}\" (docs/terminology.md)")
        bad = bad or bool(new or grown)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
