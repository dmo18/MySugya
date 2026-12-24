#!/usr/bin/env python3
"""Tests for offline_gates.py and for the "expand" rows of print_placements.json."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offline_gates as og  # noqa: E402
import vilna_break_audit as vba  # noqa: E402

failures = 0


def check(cond, name):
    global failures
    print(("  ok   " if cond else "  FAIL ") + name)
    failures += 0 if cond else 1


def stops(f, *args):
    try:
        f(*args)
    except SystemExit:
        return True
    return False


def module(tmp, page, learning, manifest):
    root = Path(tmp)
    base = root / "modules" / "demo"
    (base / "assets" / "pages").mkdir(parents=True)
    (base / "assets" / "learning" / "demo").mkdir(parents=True)
    (base / "module.json").write_text("{}")
    (base / "assets" / "pages" / ".gitkeep").write_text("")
    if page:
        (base / "assets" / "pages" / "2a.json").write_text("{}")
    if learning:
        (base / "assets" / "learning" / "demo" / "2a.learning.json").write_text("{}")
    (root / "manifest.js").write_text('id: "demo"' if manifest else "")
    return root


print("which gates run")
for signs in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]:
    with tempfile.TemporaryDirectory() as tmp:
        root = module(tmp, *signs)
        if len(set(signs)) == 1:
            check(og.has_pages("demo", root) is bool(signs[0]), f"{'every gate' if signs[0] else 'the stored text only'} for {signs}")
        else:
            check(stops(og.has_pages, "demo", root), f"a half added module fails: page, learning, manifest {signs}")
with tempfile.TemporaryDirectory() as tmp:
    check(stops(og.has_pages, "nope", module(tmp, 0, 0, 0)), "an unknown module fails")

print("a printed abbreviation spelled out")
# The page has the phrase twice; only the first copy is abbreviated.
printed = ["אבג ע\"י ד\"א אבל", "הוז ע\"י דבר אחר אבל", "חטי"]
words = "אבג על ידי דבר אחר אבל הוז על ידי דבר אחר אבל חטי"
row = {"daf": "2a", "expand": "ע\"י ד\"א", "line": 1, "words": "על ידי דבר אחר", "reason": "r"}
segs = [{"id": "1", "he": words, "vl": 1}]
changes, flags = vba.audit_daf("2a", segs, printed, settled=[row])
check(not flags and changes and changes[0][1].split("\n") == [
    "אבג על ידי דבר אחר אבל", "הוז על ידי דבר אחר אבל", "חטי"], "places every word on its line")
check(stops(vba.audit_daf, "2a", segs, printed, False, [dict(row, line=2)]), "a row for words that are not on its line stops")
check(vba.audit_daf("2b", segs, printed, settled=[row]) == vba.audit_daf("2b", segs, printed), "a row counts for its own page only")

if failures:
    print(f"\n{failures} FAILED")
    sys.exit(1)
print("OK: offline_gates")
