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
     A plural ending written in the Gemara and not in Rashi's quotation is the
     same word (Kiddushin 12a: "la havu" for "la havyan").
  5. The print sometimes leaves out the ':' before a new comment (Kiddushin
     20a, "mai chazit"). A printed line whose first two words stand in its own
     linked Gemara, and not in the Gemara linked by the comment before it, opens
     a comment of its own; the lines after it continue that one.
     A line that closes a chapter is a comment of its own.
  6. A single last word linked to the last Gemara line is the page-end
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

CHAPTER_CLOSE = " הדרנ עלכ "  # "hadran alach", as norm_text writes it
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
    w = w.replace("ו", "").replace("י", "")
    # "this", masculine or feminine: the print and the vocalized text swap them
    # (Kiddushin 8a: "bemaneh zo" quoted for "bemaneh zeh").
    # "They", hem or hen, swap in the same way (Kiddushin 75b: "hen" quoted for "hem").
    return {"זה": "ז", "המ": "הנ"}.get(w, w)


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
    # The line that closes a chapter ("hadran alach") is printed without ':' and
    # stands alone: the next printed line opens the new chapter's comments.
    closing = {i for i, r in enumerate(rashi) if norm_text(r["he"]).startswith(CHAPTER_CLOSE)}
    for k in range(len(words) + 1):
        if k == len(words) or words[k][1].endswith(":") or \
                (words[k][0] in closing and (k + 1 == len(words) or words[k + 1][0] != words[k][0])):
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


def quotation(rashi: list, entry: int, lemma: list) -> list:
    """All the words Rashi quotes at the head of a comment, up to the '.' that ends the quotation."""
    words = [w for r in rashi[entry:entry + 2] for w in (r["he"] or "").split()]
    for k in range(len(words)):
        out = []
        for w in words[k:k + 10]:
            if "'" in w or '"' in w or w.endswith(":"):
                break
            if norm_word(w):
                out.append(norm_word(w))
            if w.endswith("."):
                if out[:len(lemma)] == lemma:
                    return out
                break
    return []


def skips_one_word(quoted: list, text: str) -> bool:
    """True when the quoted words stand in the text in order with exactly one word left out inside them."""
    words = text.split()
    for k in range(len(words) - len(quoted)):
        run = words[k:k + len(quoted) + 1]
        if any(run[:j] + run[j + 1:] == quoted for j in range(1, len(quoted))):
            return True
    return False


def is_catchword(rashi: list, entry: int, last_line_id: str) -> bool:
    """The page-end catchword (standard P1, P14), under the last Gemara line."""
    he = rashi[entry]["he"]
    return entry == len(rashi) - 1 and len(he.split()) == 1 and ":" not in he and last_line_id in rashi[entry]["links"]


def opens_unmarked_comment(entry: dict, base: set, pos: dict, text: list) -> bool:
    """True when a printed line opens a new comment that the print did not mark with ':'."""
    first = (entry["he"] or "").split()[:2]
    phrase = norm_text(" ".join(first))
    if len(first) < 2 or any(w[-1] in ".:'\"" or "'" in w or '"' in w for w in first) or len(phrase.split()) < 2:
        return False
    if len(phrase.replace(" ", "")) < 5:
        return False  # too short to say where the words come from
    own = any(phrase in text[pos[x]] for x in entry["links"] if x in pos)
    return own and not any(phrase in text[pos[x]] for x in base if x in pos)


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
            declared = sorted(base)
            for e in range(e0 + 1, e1 + 1):
                if e in starts or not base or not rashi[e]["links"]:
                    continue
                if is_catchword(rashi, e, lines[-1]["id"]):
                    continue
                if not base & set(rashi[e]["links"]) and opens_unmarked_comment(rashi[e], base, pos, text):
                    base = set(rashi[e]["links"])
                    continue
                stats["continuations"] += 1
                if not base & set(rashi[e]["links"]):
                    findings.append(("continuation-link", rashi[e]["id"],
                                     f"{rashi[e]['id']} continues the comment that starts in {rashi[e0]['id']} "
                                     f"(linked {declared}) but is linked to {rashi[e]['links']}"))
        n = -1
        for entry, lemma, _end in cms:
            # A chapter's closing line takes no number, so the comments after it
            # keep the numbers under which findings are listed.
            n += 0 if norm_text(rashi[entry]["he"]).startswith(CHAPTER_CLOSE) else 1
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
            if is_catchword(rashi, entry, lines[-1]["id"]):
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
            plural = len(lemma) > 1 and f"{phrase[:-1]}נ " in linked_text
            # The same letters with the space elsewhere (Kiddushin 72a: "veha'amar"
            # for "veha amar"); six letters or more, so chance does not decide.
            joined = phrase.replace(" ", "")
            respaced = len(joined) >= 6 and joined in linked_text.replace(" ", "")
            # One quoted word of four letters or more under a prefix of one or two letters
            # (Kiddushin 51b: "shebaketanot", quoted "ketanot"; "kshehukeru", quoted "shehukeru").
            # Three letters are enough under the one letter dalet, "that" (81b: "dechazyeih", quoted "chazyeih").
            single = len(lemma) == 1 and (
                (len(lemma[0]) >= 4 and re.search(rf" [דהשכלבמ]{{1,2}}{lemma[0]} ", linked_text) is not None) or
                (len(lemma[0]) == 3 and f" ד{lemma[0]} " in linked_text))
            # Rashi leaves out one word of a quotation of four words or more (Kiddushin 51a:
            # "shani ma'aser [behemah] de'itei beta'ut"), and no other line has the whole quotation.
            full = quotation(rashi, entry, lemma)
            skipped = len(full) >= 4 and skips_one_word(full, linked_text) and \
                not any(" " + " ".join(full) + " " in t for t in text)
            if phrase in linked_text or spans_edge or prefixed or plural or respaced or single or skipped:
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
