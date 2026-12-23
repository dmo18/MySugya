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
             With --key a few of its comments get a planted error, noted in the key
  record     score a reader's findings against that key and file the comments of
             the sheet as read; a reader who caught fewer than three in four
             planted errors files nothing. A comment whose planted error was
             missed stays open. One the reader reported stays open, whatever a
             later reader says, until an independent ruling is filed
  rule       file the rulings of the independent judge on reported comments:
             REJECTED or S3 closes the report; S1 or S2 needs a corrected text
  unread     list the comments of some pages that are still to be read
  validate   gate: on every page with a live assurance record, each comment with
             a negative was read by at least two different models in exactly
             the wording the page has now

A check belongs to the exact Hebrew and English of one comment. Changing
either makes that one comment unread again; the rest of the page stays read.
A reading dated from PLANTED_FROM counts only with its planted-error score. The
gate proves which text was filed as read and that score, not more than that.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

from measured_cert import assurance_dir, load_built_content
from semantic_certification import REPO, daf_sort_key

NEGATIVE = re.compile(
    r"(?<![א-ת])[ושדהכבמל]{0,3}(?:לא|אין|אינו|אינה|אינן|אינם|לאו|ליכא|לית|אלא|בלא|בלי|אל|כלום|אילו|אלמלא|חוץ|לבד|מדלא|אי)(?![א-ת])")
MIN_MODELS = 2
# Readings from this day on count only with a planted-error score. On 2026-12-23
# one reader of 176 comments in one sitting caught 3 of 6 planted errors; the
# same model caught 10 of 12 on two sheets of 88. So sheets are short as well.
PLANTED_FROM = "2026-12-24"
MIN_CAUGHT = 0.75
MIN_PLANTS = 5
MAX_SHEET = 90
PLANT = re.compile(r"\b(is|are|was|were|does|do|did|would|may|need|has|have|had|shall|will|can|could) not\b(?! only)")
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


def plant(cs: list, rng: random.Random) -> dict:
    """{position: English with its first "not" dropped} for MIN_PLANTS of the comments."""
    able = [i for i, c in enumerate(cs) if PLANT.search(c[-1]) and "?" not in c[-1]]
    if len(able) < MIN_PLANTS:
        raise SystemExit(f"only {len(able)} comment(s) can hold a planted error; put more pages on the sheet")
    return {i: PLANT.sub(r"\1", cs[i][-1], count=1) for i in rng.sample(able, MIN_PLANTS)}


def span(lines: str) -> tuple:
    n = [int(x) for x in re.findall(r"\d+", str(lines))]
    if not n:
        raise SystemExit(f"no line numbers in {lines!r}")
    return n[0], n[-1]


def score(key: dict, found: list) -> tuple:
    """(places whose planted error was caught, places missed, other S1/S2 places on
    the sheet). A finding answers for a comment when it names one of its lines."""
    hits = [(str(f.get("daf")), *span(f.get("lines"))) for f in found if f.get("severity") in ("S1", "S2")]
    on = lambda place: {h for h in hits if h[0] == place[0] and h[1] <= place[2] and h[2] >= place[1]}
    places = {(e["daf"], *span(e["lines"])): e for e in key["sheet"]}
    planted = {p for p, e in places.items() if e.get("planted")}
    caught = {p for p in planted if on(p)}
    # A report that reaches past the planted comment may mean the next one too.
    used = {h for h in hits for p in caught if h[0] == p[0] and p[1] <= h[1] and h[2] <= p[2]}
    return caught, planted - caught, {p for p in places if p not in planted and on(p) - used}


def counts(check: dict) -> bool:
    """A reading counts when it names its reader and, from PLANTED_FROM, when the
    reader caught enough of the errors planted in the sheet."""
    if not str(check.get("agentId") or "").strip() or not str(check.get("model") or "").strip():
        return False
    p = check.get("planted") or {}
    if not p and re.fullmatch(r"\d{4}-\d\d-\d\d", str(check.get("date") or "")) and check["date"] < PLANTED_FROM:
        return True
    return p.get("of", 0) >= MIN_PLANTS and p["of"] >= p.get("caught", 0) >= MIN_CAUGHT * p["of"]


def read_by(model: str, digest: str, doc: dict | None) -> bool:
    return any(c["model"] == model and digest in [*c["comments"], *(c.get("reported") or [])] for c in (doc or {}).get("checks") or [] if counts(c))


def unread(rashi: list, doc: dict | None) -> list:
    """The comments that fewer than two models have read in their present wording,
    and those a reader reported that no independent ruling has closed."""
    readers: dict = {}
    closed = {x["digest"] for x in (doc or {}).get("rulings") or [] if x.get("agentId") and x.get("reason") and
              (x.get("verdict") == "REJECTED" or (x.get("verdict") == "CONFIRMED" and x.get("severity") == "S3"))}
    for c in (doc or {}).get("checks") or []:
        if counts(c):
            for dg in [*(c.get("comments") or []), *(c.get("reported") or [])]:
                readers.setdefault(dg, set()).add(c["model"])
    waiting = {dg for c in (doc or {}).get("checks") or [] for dg in c.get("reported") or []} - closed
    return [c for dg, c in negatives(rashi).items() if len(readers.get(dg, ())) < MIN_MODELS or dg in waiting]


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


def trim_backlog(module: str, content: dict, pages) -> None:
    """Take the comments that are read by now off the backlog."""
    late = json.loads(BACKLOG.read_text(encoding="utf-8"))
    mine = late.get(module, {})
    for daf in set(pages) & mine.keys():
        still = {comment_digest(c[2], c[3])
                 for c in unread(content[daf].get("rashiLines") or [], _json(check_path(module, daf)))}
        mine[daf] = [dg for dg in mine[daf] if dg in still]
        if not mine[daf]:
            del mine[daf]
    BACKLOG.write_text(json.dumps(late, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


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
    ap.add_argument("cmd", choices=("sheet", "record", "rule", "unread", "validate"))
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--daf", action="append", default=[], help="page; repeat it for several")
    ap.add_argument("--out", type=Path, help="sheet: file to write")
    ap.add_argument("--unread-only", action="store_true", help="sheet: only comments the page's file does not cover yet")
    ap.add_argument("--all", action="store_true", help="unread: also the comments on the backlog")
    ap.add_argument("--base", help="validate: base ref the backlog may not outgrow (default on a pull request: origin/$GITHUB_BASE_REF)")
    ap.add_argument("--agent-id", help="record: the reader's harness agent id")
    ap.add_argument("--model", help="record: the reader's model; sheet: leave out what this model has read")
    ap.add_argument("--date", help="record: YYYY-MM-DD")
    ap.add_argument("--backlog", type=int, metavar="N", help="sheet: the next N comments of the backlog instead of --daf")
    ap.add_argument("--key", type=Path, help="sheet: write the planted errors here, outside the reader's folder; record: that file")
    ap.add_argument("--findings", type=Path, help="record: the reader's findings.json")
    ap.add_argument("--work", type=Path, help="record: file into WORK/<daf>/negation-check.json")
    ap.add_argument("--rulings", type=Path, help="rule: the judge's rulings.json, a list of {daf, lines, verdict, severity, reason}")
    a = ap.parse_args()
    content = load_built_content(_json(a.key)["module"] if a.cmd == "record" and a.key else a.module)["dc"]
    missing = [d for d in a.daf if d not in content]
    if missing:
        raise SystemExit(f"not in {a.module}: {', '.join(missing)}")

    if a.cmd == "sheet":
        if not a.out or not (a.daf or a.backlog):
            raise SystemExit("sheet needs --out and --daf or --backlog")
        rows = []
        if a.backlog:
            late = load_backlog(BACKLOG.read_text(encoding="utf-8"), a.module)
            for daf in sorted({d for d, _ in late}, key=daf_sort_key):
                neg = negatives((content.get(daf) or {}).get("rashiLines") or [])
                rows += [(daf, dg, *neg[dg]) for dg in neg if (daf, dg) in late]
        for daf in a.daf:
            rashi = content[daf].get("rashiLines") or []
            cs = unread(rashi, _json(check_path(a.module, daf))) if a.unread_only else list(negatives(rashi).values())
            rows += [(daf, comment_digest(c[2], c[3]), *c) for c in cs]
        if a.model:
            rows = [r for r in rows if not read_by(a.model, r[1], _json(check_path(a.module, r[0])))]
        if a.backlog:
            rows = rows[:a.backlog]
        if a.key and len(rows) > MAX_SHEET:
            raise SystemExit(f"{len(rows)} comments; a reader gets at most {MAX_SHEET} at a time")
        planted = plant(rows, random.SystemRandom()) if a.key else {}
        a.out.write_text("\n".join(
            f"## {a.module} {daf} Rashi {f}-{l}\nHE: {he}\nEN: {planted.get(i, en)}\n"
            for i, (daf, _, f, l, he, en) in enumerate(rows)), encoding="utf-8")
        if a.key:
            a.key.write_text(json.dumps({"module": a.module, "sheet": [
                {"daf": daf, "lines": f"{f}-{l}", "digest": dg, **({"planted": planted[i]} if i in planted else {})}
                for i, (daf, dg, f, l, _, _) in enumerate(rows)]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{len(rows)} comment(s) written, {len(planted)} with a planted error")
        return 0

    backlog = load_backlog(BACKLOG.read_text(encoding="utf-8") if BACKLOG.exists() else None, a.module)
    if a.cmd == "unread":
        for daf in a.daf:
            for f, l, he, en in unread(content[daf].get("rashiLines") or [], _json(check_path(a.module, daf))):
                if (daf, comment_digest(he, en)) in backlog and not a.all:
                    continue
                print(f"{daf} Rashi {f}-{l}: {en}")
        return 0

    if a.cmd == "rule":
        if not (a.rulings and a.agent_id and a.model):
            raise SystemExit("rule needs --rulings, --agent-id and --model")
        done = set()
        for x in _json(a.rulings):
            daf, (f, l) = x["daf"], span(x["lines"])
            path = a.work / daf / "negation-check.json" if a.work else check_path(a.module, daf)
            doc = _json(path) or {}
            waiting = {dg for c in doc.get("checks") or [] for dg in c.get("reported") or []}
            hit = [dg for dg, c in negatives(content[daf].get("rashiLines") or []).items() if dg in waiting and c[0] <= l and c[1] >= f]
            if not hit:
                print(f"no open report at {daf} Rashi {f}-{l}")
                continue
            doc.setdefault("rulings", []).extend(
                {"digest": dg, "agentId": a.agent_id, "model": a.model, "verdict": x["verdict"],
                 "severity": x.get("severity"), "reason": x["reason"]} for dg in hit)
            path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            done.add(daf)
            print(f"{daf} Rashi {f}-{l}: {x['verdict']} {x.get('severity') or ''} filed for {len(hit)} comment(s)")
        if not a.work:
            trim_backlog(a.module, content, done)
        return 0
    if a.cmd == "record":
        if not (a.key and a.findings and a.agent_id and a.model and re.fullmatch(r"\d{4}-\d\d-\d\d", a.date or "")):
            raise SystemExit("record needs --key, --findings, --agent-id, --model and --date")
        key = _json(a.key)
        caught, missed, reported = score(key, _json(a.findings)["findings"])
        print(f"planted errors caught: {len(caught)} of {len(caught) + len(missed)}")
        for name, places in (("missed, stays open", missed), ("reported, waits for a ruling", reported)):
            for daf, f, l in sorted(places):
                print(f"  {name}: {daf} Rashi {f}-{l}")
        planted = {"caught": len(caught), "of": len(caught) + len(missed)}
        if planted["of"] < MIN_PLANTS or planted["caught"] < MIN_CAUGHT * planted["of"]:
            raise SystemExit("too few planted errors caught: nothing filed, give the sheet to a fresh reader")
        read: dict = {}
        for e in key["sheet"]:
            place = (e["daf"], *span(e["lines"]))
            if place not in missed:
                read.setdefault(e["daf"], ([], []))[place in reported].append(e["digest"])
        for daf, (dgs, open_) in read.items():
            path = a.work / daf / "negation-check.json" if a.work else check_path(key["module"], daf)
            doc = _json(path) or {"module": key["module"], "daf": daf, "checks": []}
            doc["checks"].append({"agentId": a.agent_id, "model": a.model, "date": a.date, "planted": planted,
                                  "comments": sorted(dgs), **({"reported": sorted(open_)} if open_ else {})})
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        if not a.work:
            trim_backlog(key["module"], content, read)
        print(f"{sum(len(v[0]) for v in read.values())} comment(s) on {len(read)} page(s) filed as read by {a.model}")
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
