#!/usr/bin/env python3
"""Sort the places `vilna_scan.py read` listed, so that only real candidates are looked at.

  triage.py --work WORK --out OUT.json

WORK holds one folder per run of `read`, named archive-<n> or sefaria-<n>.

A place is kept when a second witness supports the scan against our word:
  both     two copies of the print were read the same way
  sefaria  Sefaria's text of the page has the scan's word in the same setting
Every other place is counted, never listed as checked by eye. OUT gets
the kept places. To see one, read its page again and use `vilna_scan.py sheet`.
"""
import argparse
import difflib
import json
import re
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def letters(text):
    """Hebrew letters only, as words; final letters count as themselves."""
    text = re.sub(r"[\u0591-\u05bd\u05bf-\u05c7\"'\u05f3\u05f4]", "", text)
    return re.sub(r"[^\u05d0-\u05ea]+", " ", text).split()


def changes(ours, read):
    """Changed words as (place, our words, scan words, word before, word after); spacing-only changes stay."""
    a, b = letters(ours), letters(read)
    found = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            found.append((i1, " ".join(a[i1:i2]), " ".join(b[j1:j2]),
                          a[i1 - 1] if i1 else "", a[i2] if i2 < len(a) else ""))
    return found


def load(folders):
    total, flags = Counter(), {}
    module = None
    unread = []
    failed = []
    for folder in folders:
        data = json.loads((Path(folder) / "flags.json").read_text(encoding="utf-8"))
        module = data["module"]
        total.update(pages=data["pages"], lines=data["lines"], spots=len(data["flags"]))
        unread += data["unread"]
        failed += data["failed"]
        for flag in data["flags"]:
            flags.setdefault((flag["daf"], flag["column"], flag["line"]), []).append(flag)
    return module, total, flags, unread, failed


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key != "en":
                yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def sefaria_text(module, daf, column):
    folder = "sefaria" if column == "g" else "sefaria-rashi"
    path = REPO / "verification" / module / folder / f"{daf}.json"
    if not path.exists():
        return ""
    return " " + " ".join(w for s in strings(json.loads(path.read_text(encoding="utf-8"))) for w in letters(s)) + " "


def sefaria_agrees(text, change):
    """True when the page has the scan's words beside a neighbour of ours, and not our words there."""
    _, ours, scan, before, after = change
    if not scan or not text:
        return False
    def there(words):
        return bool((before and f" {before} {words} " in text) or (after and f" {words} {after} " in text))
    return there(scan) and not (ours and there(ours))


def judge(copies, text_of):
    """copies: one {(daf, column, line): [flag, ...]} per copy of the print."""
    kept, counts = {}, Counter()
    for number, copy in enumerate(copies):
        others = [c for n, c in enumerate(copies) if n != number]
        for key, flags in sorted(copy.items()):
            read_there = {(c[1], c[2]) for other in others for f in other.get(key, [])[:1] for c in changes(f["text"], f["read"])}
            for change in changes(flags[0]["text"], flags[0]["read"]):
                spot = (*key, *change[:3])
                if spot in kept:
                    continue
                why = []
                if (change[1], change[2]) in read_there:
                    why.append("both")
                if sefaria_agrees(text_of(key[0], key[1]), change):
                    why.append("sefaria")
                counts["+".join(why) or "one scan only"] += 1
                if why:
                    kept[spot] = {"daf": key[0], "column": key[1], "line": key[2], "text": flags[0]["text"],
                                  "read": flags[0]["read"], "ours": change[1], "scan": change[2], "why": why}
    return [kept[spot] for spot in sorted(kept)], counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    copies, totals, module = [], {}, None
    for name in ("archive", "sefaria"):
        folders = sorted(p.parent for p in args.work.glob(f"{name}-*/flags.json"))
        if folders:
            module, total, flags, unread, failed = load(folders)
            copies.append(flags)
            totals[name] = {**total, "unread": unread, "failed": failed}
    if not copies:
        raise SystemExit(f"nothing was read under {args.work}")
    expected = len(list((REPO / "modules" / module / "assets" / "talmuddev").glob("*.json")))
    cache = {}

    def text_of(daf, column):
        if (daf, column) not in cache:
            cache[daf, column] = sefaria_text(module, daf, column)
        return cache[daf, column]

    kept, counts = judge(copies, text_of)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    report = {"module": module, "pagesExpected": expected, "copies": totals, "changes": dict(counts), "kept": kept}
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for name, total in totals.items():
        print(f"{name}: {total['pages']} of {expected} pages, {total['lines']} lines, {total['spots']} spots, "
              f"{len(total['unread'])} lines not found: {', '.join(map(str, total['unread'])) or 'none'}; pages not read: {', '.join(total['failed']) or 'none'}")
    print("word changes by support:", dict(counts))
    for f in kept:
        print(f"{f['daf']} {'Gemara' if f['column'] == 'g' else 'Rashi'} {f['line']}: {f['ours'] or '(nothing)'} | "
              f"{f['scan'] or '(nothing)'} [{'+'.join(f['why'])}] {f['text']}")


if __name__ == "__main__":
    main()
