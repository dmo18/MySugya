#!/usr/bin/env python3
"""Every Rashi comment with a negative in it is read whole by two models.

Why this exists: the Rashi helper English is written printed line by printed
line, so a sentence can match its Hebrew in each half and say the opposite
when the halves are read together. Yoma 51b printed "there was not there /
only one curtain" for "there was only one curtain". Two final reviewers passed
the page, because each line looked like its own Hebrew. The owner's spot-check
found it (2026-12-22), and reading every such comment whole then found four more.

  sheet      write the comments of some pages as a reading sheet for one reader
             (docs/rashi-negation-check.md is the reader's brief)
  record     file what a reader read; a comment ruled S1 or S2 is left out, so
             it stays open until its corrected text has been read again
  unread     list the comments of some pages that are still to be read
  validate   gate: on every page with a live assurance record, each comment with
             a negative was read by at least two different models in exactly
             the wording the page has now

A check belongs to the exact Hebrew and English of one comment. Changing
either makes that one comment unread again; the rest of the page stays read.
The gate proves which text was filed as read. It cannot prove that a reader
read it well.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from measured_cert import assurance_dir, load_built_content
from semantic_certification import REPO, daf_sort_key

NEGATIVE = re.compile(
    r"(?<![א-ת])[ושדהכבמל]{0,3}(?:לא|אין|אינו|אינה|אינן|אינם|לאו|ליכא|לית|אלא|בלא|בלי|אל|כלום|אילו|אלמלא|חוץ|לבד|מדלא|אי)(?![א-ת])")
MIN_MODELS = 2
# Comments of which the first readers were shown only some printed lines
# (2026-12-22). They are listed one by one, the list may only get shorter, and
# an entry goes when its comment has been read or its text changes.
BACKLOG = REPO / "scripts" / "baselines" / "rashi_negation_backlog.json"


def comments(rashi: list) -> list:
    """[(first line, last line, Hebrew, English)]: printed lines joined until
    one of them holds the colon that closes a comment. When the next comment
    opens on that same line, the line belongs to both."""
    out, cur = [], []
    for n, r in enumerate(rashi or [], 1):
        cur.append((n, r.get("he") or "", r.get("en") or ""))
        he = cur[-1][1].rstrip()
        if re.search(r":(?:\s|$)", he) or n == len(rashi):
            out.append((cur[0][0], n, " / ".join(c[1] for c in cur), " / ".join(c[2] for c in cur)))
            cur = [] if he.endswith(":") else cur[-1:]
    return out


def comment_digest(he: str, en: str) -> str:
    return hashlib.sha256(f"{he}\n{en}".encode("utf-8")).hexdigest()[:16]


def negatives(rashi: list) -> dict:
    """{digest: (first line, last line, Hebrew, English)} of the comments to read."""
    return {comment_digest(c[2], c[3]): c for c in comments(rashi) if NEGATIVE.search(c[2])}


def check_path(module: str, daf: str) -> Path:
    return assurance_dir(module) / "negation-checks" / f"{daf}.json"


def unread(rashi: list, doc: dict | None) -> list:
    """The comments that fewer than two models have read in their present wording."""
    readers: dict = {}
    for c in (doc or {}).get("checks") or []:
        if str(c.get("agentId") or "").strip() and str(c.get("model") or "").strip():
            for dg in c.get("comments") or []:
                readers.setdefault(dg, set()).add(c["model"])
    return [c for dg, c in negatives(rashi).items() if len(readers.get(dg, ())) < MIN_MODELS]


def load_backlog(text: str | None, module: str) -> set:
    """{(daf, digest)} still to be read whole."""
    pages = (json.loads(text).get(module) or {}) if text else {}
    return {(daf, dg) for daf, dgs in pages.items() for dg in dgs}


def backlog_growth(module: str, mine: set, base_ref: str | None) -> list:
    """Entries the base branch's list does not have; none once it has a list."""
    if not base_ref:
        return []
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{base_ref}^{{commit}}"], cwd=REPO, capture_output=True).returncode:
        raise SystemExit(f"ERROR: base ref {base_ref!r} cannot be resolved; fetch it before running this check")
    old = subprocess.run(["git", "show", f"{base_ref}:{BACKLOG.relative_to(REPO)}"], cwd=REPO, capture_output=True, text=True)
    return [] if old.returncode else sorted(mine - load_backlog(old.stdout, module))


def problems(module: str, content: dict, records: dict, docs: dict, backlog: set = frozenset()) -> list:
    out = []
    for daf, dg in sorted(backlog):
        # A page that is not in the reader yet keeps its entries until it is.
        if daf in content and dg not in {comment_digest(c[2], c[3]) for c in unread(content[daf].get("rashiLines") or [], docs.get(daf))}:
            out.append(f"{daf}: backlog entry {dg} is read or no longer on the page; remove it")
    for daf in sorted(content, key=daf_sort_key):
        rec = records.get(daf)
        if rec is None or rec.get("withdrawn") is not None:
            continue
        doc = docs.get(daf)
        if doc is not None and (doc.get("module"), doc.get("daf")) != (module, daf):
            out.append(f"{daf}: the check file names another page")
            continue
        out += [f"{daf}: Rashi {a}-{b} has a negative and was not read whole by {MIN_MODELS} models in this wording: {en[:110]}"
                for a, b, he, en in unread(content[daf].get("rashiLines") or [], doc)
                if (daf, comment_digest(he, en)) not in backlog]
    return out


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("sheet", "record", "unread", "validate"))
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--daf", action="append", default=[], help="page; repeat it for several")
    ap.add_argument("--out", type=Path, help="sheet: file to write; record: file to write instead of the page's own")
    ap.add_argument("--unread-only", action="store_true", help="sheet: only comments the page's file does not cover yet")
    ap.add_argument("--all", action="store_true", help="unread: also the comments on the backlog")
    ap.add_argument("--base", help="validate: base ref the backlog may not outgrow (default on a pull request: origin/$GITHUB_BASE_REF)")
    ap.add_argument("--agent-id", help="record: the reader's harness agent id")
    ap.add_argument("--model", help="record: the reader's model")
    ap.add_argument("--date", help="record: YYYY-MM-DD")
    ap.add_argument("--fault", action="append", default=[], metavar="FIRST-LAST",
                    help="record: lines of a comment ruled S1 or S2; it is not filed as read")
    a = ap.parse_args()
    content = load_built_content(a.module)["dc"]
    missing = [d for d in a.daf if d not in content]
    if missing:
        raise SystemExit(f"not in {a.module}: {', '.join(missing)}")

    if a.cmd == "sheet":
        if not a.out or not a.daf:
            raise SystemExit("sheet needs --daf and --out")
        rows = []
        for daf in a.daf:
            rashi = content[daf].get("rashiLines") or []
            cs = unread(rashi, _json(check_path(a.module, daf))) if a.unread_only else list(negatives(rashi).values())
            rows += [f"## {a.module} {daf} Rashi {f}-{l}\nHE: {he}\nEN: {en}\n" for f, l, he, en in cs]
        a.out.write_text("\n".join(rows), encoding="utf-8")
        print(f"{len(rows)} comment(s) written")
        return 0

    backlog = load_backlog(BACKLOG.read_text(encoding="utf-8") if BACKLOG.exists() else None, a.module)
    if a.cmd == "unread":
        for daf in a.daf:
            for f, l, he, en in unread(content[daf].get("rashiLines") or [], _json(check_path(a.module, daf))):
                if (daf, comment_digest(he, en)) in backlog and not a.all:
                    continue
                print(f"{daf} Rashi {f}-{l}: {en}")
        return 0

    if a.cmd == "record":
        if len(a.daf) != 1 or not (a.agent_id and a.model and re.fullmatch(r"\d{4}-\d\d-\d\d", a.date or "")):
            raise SystemExit("record needs one --daf, --agent-id, --model and --date")
        daf = a.daf[0]
        neg = negatives(content[daf].get("rashiLines") or [])
        spans = {f"{c[0]}-{c[1]}": dg for dg, c in neg.items()}
        wrong = [f for f in a.fault if f not in spans]
        if wrong:
            raise SystemExit(f"no comment with a negative at {', '.join(wrong)}; the page has {', '.join(spans)}")
        path = a.out or check_path(a.module, daf)
        doc = _json(path) or {"module": a.module, "daf": daf, "checks": []}
        doc["checks"].append({"agentId": a.agent_id, "model": a.model, "date": a.date,
                              "comments": sorted(set(neg) - {spans[f] for f in a.fault})})
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{daf}: {len(doc['checks'][-1]['comments'])} comment(s) filed as read by {a.model}")
        return 0

    records = {p.stem: _json(p) for p in assurance_dir(a.module).glob("*.json")}
    docs = {daf: _json(check_path(a.module, daf)) for daf in content}
    bad = problems(a.module, content, records, docs, backlog)
    base = a.base or (f"origin/{os.environ['GITHUB_BASE_REF']}" if os.environ.get("GITHUB_BASE_REF") else None)
    bad += [f"{daf}: backlog entry {dg} is new; the backlog may only get shorter" for daf, dg in backlog_growth(a.module, backlog, base)]
    for b in bad:
        print("FAIL " + b)
    print(f"{a.module}: {len(bad)} problem(s); {len(backlog)} comment(s) on the backlog still to be read whole")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
