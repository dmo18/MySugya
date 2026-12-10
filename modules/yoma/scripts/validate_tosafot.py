#!/usr/bin/env python3
"""
validate_tosafot.py - structure gate for the Tosafot page-view layer
(assets/tosafot/<daf>.json, written by fetch_tosafot.py).

Checks, for every page that has a Gemara line list in assets/talmuddev:
  - a Tosafot file exists (a page with no Tosafot has "lines": [])
  - every line is a non-empty list of [kind, text] runs, kind in "", "big", "dh"
  - no markup, no control characters, no Latin letters
  - a "big" run occurs only on a line marked "start" (a heading may wrap onto
    the next lines); a catchword is only ever the last line

With --compare <dir> it also compares the words with Sefaria's Tosafot on the
tractate (dir holds <daf>.json v3 API responses fetched beforehand) across the
whole tractate and prints the share of words that agree. That comparison is
evidence about the wording only; the line breaks come from one source.

If the assets/tosafot directory does not exist the layer is not installed and
the gate passes with a note.
"""
import argparse, difflib, json, re, sys
from pathlib import Path

DIR = Path("assets/tosafot")
SRC = Path("assets/talmuddev")
KINDS = {"", "big", "dh"}
BAD = re.compile(r'[<>A-Za-z\x00-\x1f]')


def daf_key(d):
    return (int(d[:-1]), d[-1])


def letters(w):
    return re.sub(r'[^א-ת]', '', w)


def words(text):
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', text)
    return [letters(w) for w in text.split() if letters(w)]


def flat(x):
    return ' '.join(flat(y) for y in x) if isinstance(x, list) else (x or '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare")
    o = ap.parse_args()
    if not DIR.exists():
        print("OK: no Tosafot layer installed (assets/tosafot absent).")
        return
    errors, n_lines, n_pages = [], 0, 0
    dafs = sorted((p.stem for p in SRC.glob("*.json")), key=daf_key)
    extra = sorted(set(p.stem for p in DIR.glob("*.json")) - set(dafs))
    for d in extra:
        errors.append(f"{d}: Tosafot file for a page that has no Gemara line list")
    ours = []
    for daf in dafs:
        f = DIR / f"{daf}.json"
        if not f.exists():
            errors.append(f"{daf}: missing Tosafot file")
            continue
        rec = json.loads(f.read_text(encoding="utf-8"))
        if rec.get("daf") != daf or not isinstance(rec.get("lines"), list) or not rec.get("source"):
            errors.append(f"{daf}: bad header")
            continue
        n_pages += 1
        for i, line in enumerate(rec["lines"], 1):
            n_lines += 1
            runs = line.get("runs")
            if not runs or any(len(r) != 2 or r[0] not in KINDS or not r[1].strip() for r in runs):
                errors.append(f"{daf} line {i}: malformed runs")
                continue
            text = "".join(t for _, t in runs)
            if BAD.search(text):
                errors.append(f"{daf} line {i}: markup, Latin or control characters")
            if any(k == "big" for k, _ in runs) and not line.get("start"):
                errors.append(f"{daf} line {i}: large opening word on a line that does not start a comment")
            if line.get("catchword") and i != len(rec["lines"]):
                errors.append(f"{daf} line {i}: catchword is not the last line")
            if set(line) - {"runs", "start", "catchword"}:
                errors.append(f"{daf} line {i}: unknown key")
            if not line.get("catchword"):
                ours += words(text)
    if errors:
        print("TOSAFOT LAYER CHECK FAILED:")
        for e in errors[:40]:
            print("  ERROR  " + e)
        sys.exit(1)
    print(f"OK: Tosafot layer, {n_pages} page file(s), {n_lines} printed line(s).")
    if o.compare:
        theirs = []
        for daf in dafs:
            p = Path(o.compare) / f"{daf}.json"
            if not p.exists():
                continue
            v = json.loads(p.read_text(encoding="utf-8")).get("versions") or []
            if v:
                theirs += words(flat(v[0].get("text")))
        sm = difflib.SequenceMatcher(None, ours, theirs, autojunk=False)
        ops = sm.get_opcodes()
        same = sum(i2 - i1 for t, i1, i2, _, _ in ops if t == 'equal')
        # a passage the two sources place in a different order shows up once as
        # a long deletion and once as a long insertion of the same words
        moved_a = [ours[i1:i2] for t, i1, i2, j1, j2 in ops if t != 'equal' and i2 - i1 >= 8]
        moved_b = [theirs[j1:j2] for t, i1, i2, j1, j2 in ops if t != 'equal' and j2 - j1 >= 8]
        pool = [w for seg in moved_b for w in seg]
        mv = difflib.SequenceMatcher(None, [w for seg in moved_a for w in seg], pool, autojunk=False)
        moved_same = sum(n for _, _, n in mv.get_matching_blocks())
        print(f"compare: {len(ours)} words here, {len(theirs)} in Sefaria; "
              f"{same} agree in place ({100 * same / len(ours):.2f}%), "
              f"{moved_same} more agree but sit in a different order "
              f"({100 * (same + moved_same) / len(ours):.2f}% in all); "
              f"{len(ours) - same - moved_same} word(s) here have no match.")


if __name__ == "__main__":
    main()
