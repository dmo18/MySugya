#!/usr/bin/env python3
"""Rashi lemma gate: each Rashi comment's opening words must be in the Gemara it is linked to.

Written after the 2026-12-11 re-review proved that a Rashi comment linked to the
wrong Gemara line on the same daf passed every gate on every page without a
measured record (the link validators only check that the linked id exists).

Method, per daf, on the shipped learning_data.js read through Node:
  1. The printed Rashi lines are joined and cut into comments at each ':'.
  2. Each comment's lemma (dibur hamatchil) is its opening words up to the
     first '.', without a leading heading (מתני' / גמ'); at most three words.
  3. The comment belongs to the Rashi entry its first word is printed in, and
     is checked against the Gemara lines that entry links to, plus the line
     after the last one (a lemma can run over a line edge).
  4. Words are compared letters only, without vowels and without the letters
     vav and yod (the print and the vocalized text spell them differently).
     Words with an abbreviation mark are skipped.
  5. A single last word linked to the last Gemara line is the page-end
     catchword (standard P1, P14), not a comment, and is not checked.

Result for each comment:
  linked     the lemma is in the linked Gemara
  elsewhere  the lemma is NOT in the linked Gemara but IS in another line of the
             same daf: a finding (a likely wrong link)
  unmatched  the lemma is found nowhere on the daf (abbreviations, variants,
             a comment that started on the previous page): counted, not a finding

Known findings are listed one by one in verification/<module>/rashi_lemma_exceptions.json,
each bound to its exact finding text. The gate fails on any finding not listed,
on a listed finding that changed, and on one that no longer occurs. Being listed
says only that the finding was known when the gate was introduced; it is not a
ruling that the link is right.

Usage:
  python3 scripts/validate_rashi_lemma.py --module yoma [--verbose]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

DUMP_JS = r"""
const fs = require('fs'), vm = require('vm');
const ctx = {window: {}}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8') + ';this.__o = DAF_CONTENT;', ctx);
const out = [];
for (const [daf, d] of Object.entries(ctx.__o)) {
  const lines = [];
  for (const s of d.sugyot || []) for (const l of s.lines || []) lines.push({id: l.id, he: l.he});
  out.push({daf, lines, rashi: (d.rashiLines || []).map(r => ({id: r.id, he: r.he || '',
    links: r.linkedGemaraLineIds || []}))});
}
process.stdout.write(JSON.stringify(out));
"""

HEADINGS = {"מתני", "גמ", "מתניתין", "גמרא"}
NIKUD = re.compile(r"[֑-ׇ]")


def load(path: Path) -> list:
    r = subprocess.run(["node", "-e", DUMP_JS, str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ERROR: cannot read {path}:\n{r.stderr[-600:]}")
    return json.loads(r.stdout)


def norm_word(w: str) -> str:
    w = NIKUD.sub("", unicodedata.normalize("NFD", w))
    w = re.sub(r"[^א-ת]", "", w)
    w = w.replace("ך", "כ").replace("ם", "מ").replace("ן", "נ").replace("ף", "פ").replace("ץ", "צ")
    return w.replace("ו", "").replace("י", "")


def norm_text(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    return " " + " ".join(x for x in (norm_word(w) for w in s.split()) if x) + " "


def comments(rashi: list) -> list:
    """[(start entry index, lemma words, end entry index)] for each comment on this daf."""
    words = []  # (entry index, raw word)
    for i, r in enumerate(rashi):
        for w in (r["he"] or "").split():
            words.append((i, w))
    out, start = [], 0
    for k in range(len(words) + 1):
        if k == len(words) or words[k][1].endswith(":"):
            seg = words[start:k + 1] if k < len(words) else words[start:k]
            if seg:
                out.append(seg)
            start = k + 1
    res = []
    for seg in out:
        lemma, entry = [], None
        for i, w in seg:
            bare = re.sub(r"[^א-ת'\"]", "", NIKUD.sub("", w))
            if not lemma and norm_word(w) and re.sub(r"['\"]", "", bare) in HEADINGS:
                continue  # a heading before the lemma
            if entry is None:
                entry = i
            stop = w.endswith(".") or w.endswith(":")
            core = w.rstrip(".:,")
            if "'" in core or '"' in core:
                break  # an abbreviation: the lemma is compared up to here
            if norm_word(core):
                lemma.append(norm_word(core))
            if stop or len(lemma) == 3:
                break
        if entry is not None:
            res.append((entry, lemma, seg[-1][0]))
    return res


def check(module: str, days: list) -> tuple[list, dict]:
    findings, stats = [], {"continuations": 0, "comments": 0, "linked": 0, "elsewhere": 0, "unmatched": 0, "nolink": 0}
    for day in days:
        daf, lines, rashi = day["daf"], day["lines"], day["rashi"]
        pos = {l["id"]: i for i, l in enumerate(lines)}
        text = [norm_text(l["he"]) for l in lines]
        cms = comments(rashi)
        starts = {e for e, _, _ in cms}
        # A printed Rashi line that only continues a comment belongs with that
        # comment: it must share a linked Gemara line with the line the comment
        # starts on (a moved continuation line was invisible to every gate).
        for e0, _, e1 in cms:
            base = set(rashi[e0]["links"])
            for e in range(e0 + 1, e1 + 1):
                if e in starts or not base or not rashi[e]["links"]:
                    continue
                stats["continuations"] += 1
                if not base & set(rashi[e]["links"]):
                    findings.append(("continuation-link", rashi[e]["id"],
                                     f"{rashi[e]['id']} continues the comment that starts in {rashi[e0]['id']} "
                                     f"(linked {sorted(base)}) but is linked to {rashi[e]['links']}"))
        for n, (entry, lemma, _end) in enumerate(cms):
            if not lemma:
                continue
            stats["comments"] += 1
            links = [x for x in rashi[entry]["links"] if x in pos]
            if not links:
                stats["nolink"] += 1  # authorized boundary entries; checked elsewhere
                continue
            phrase = " " + " ".join(lemma) + " "
            if len(phrase.replace(" ", "")) < 3:
                stats["unmatched"] += 1
                continue
            if entry == len(rashi) - 1 and len(rashi[entry]["he"].split()) == 1 \
                    and ":" not in rashi[entry]["he"] and lines[-1]["id"] in links:
                # The page-end catchword (standard P1, P14): the next amud's first
                # word, not a comment. It belongs under the last Gemara line, so
                # the same word standing elsewhere on the daf is no finding
                # (Yoma 63b). A catchword linked anywhere else is still checked.
                stats["unmatched"] += 1
                continue
            idx = sorted(pos[x] for x in links)
            linked_text = norm_text(" ".join(lines[i]["he"] for i in idx))
            nxt = idx[-1] + 1
            # A lemma may run over the edge into the next segment, but a lemma
            # wholly inside the next segment belongs to that segment.
            spans_edge = nxt < len(lines) and phrase not in text[nxt] and \
                phrase in norm_text(lines[idx[-1]]["he"] + " " + lines[nxt]["he"])
            # The Gemara often attaches a one-letter prefix to the words Rashi quotes
            # without it (42b in Kiddushin: "de'ein shaliach", quoted "ein shaliach").
            prefixed = len(lemma) > 1 and any(f" {p}{phrase[1:]}" in linked_text for p in "דהשכלבמ")
            if phrase in linked_text or spans_edge or prefixed:
                stats["linked"] += 1
                continue
            window = set(idx)
            where = [lines[i]["id"] for i in range(len(lines))
                     if i not in window and (phrase in text[i] or (i + 1 < len(lines) and phrase in
                                             norm_text(lines[i]["he"] + " " + lines[i + 1]["he"])))]
            if where:
                stats["elsewhere"] += 1
                r = rashi[entry]
                findings.append(("lemma-elsewhere", f"{r['id']}#{n + 1}",
                                 f"{r['id']} comment {n + 1} lemma '{' '.join(lemma)}' is not in its linked line(s) "
                                 f"{links} but is in {where}"))
            else:
                stats["unmatched"] += 1
    return findings, stats


def judge(findings: list, exc: dict) -> tuple[list, list]:
    problems, listed = [], {}
    for e in exc.get("exceptions", []):
        key = (e.get("kind"), e.get("key"))
        if not e.get("reason") or not e.get("finding"):
            problems.append(f"exception {key}: finding and reason are required")
        if key in listed:
            problems.append(f"exception {key}: listed twice")
        listed[key] = e
    current = {(k, key): msg for k, key, msg in findings}
    new = [f for f in findings if (f[0], f[1]) not in listed]
    for key, e in listed.items():
        if key not in current:
            problems.append(f"exception {key} no longer occurs; remove it from the exceptions file")
        elif e.get("finding") != current[key]:
            problems.append(f"exception {key}: the listed finding has changed; listed: {e.get('finding')!r}; "
                            f"now: {current[key]!r}")
    return new, problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--data")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--write-exceptions", metavar="REASON",
                    help="record every current finding with this reason (initial listing only; review the diff)")
    a = ap.parse_args()
    days = load(Path(a.data) if a.data else REPO / "modules" / a.module / "learning_data.js")
    findings, stats = check(a.module, days)
    exc_path = REPO / "verification" / a.module / "rashi_lemma_exceptions.json"
    if a.write_exceptions:
        exc_path.parent.mkdir(parents=True, exist_ok=True)
        exc_path.write_text(json.dumps({
            "_comment": ("Rashi comments whose opening words are not in their linked Gemara line but are in another "
                         "line of the same daf (validate_rashi_lemma.py). Listed when the gate was introduced; a "
                         "listing is not a ruling that the link is right. Remove an entry in the PR that fixes it."),
            "exceptions": [{"kind": k, "key": key, "finding": msg, "reason": a.write_exceptions}
                           for k, key, msg in findings],
        }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"recorded {len(findings)} finding(s)")
        return 0
    exc = json.loads(exc_path.read_text(encoding="utf-8")) if exc_path.exists() else {"exceptions": []}
    new, problems = judge(findings, exc)
    print(f"{a.module}: {len(days)} daf, {stats['comments']} Rashi comments: {stats['linked']} lemma in the linked "
          f"Gemara, {stats['elsewhere']} only elsewhere on the daf, {stats['unmatched']} not matched by program, "
          f"{stats['nolink']} with no link; {stats['continuations']} continuation lines checked; "
          f"{len(new)} finding(s) not listed")
    if a.verbose:
        for k, key, msg in findings:
            print(f"  [{k}] {msg}")
    for k, key, msg in new:
        print(f"  ERROR [{k}] {msg}")
    for p in problems:
        print(f"  ERROR {p}")
    if new or problems:
        print("\nRASHI LEMMA GATE FAILED")
        return 1
    print("\nOK: every Rashi comment whose lemma is found on the daf is linked to the line that holds it "
          "(known findings listed).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
