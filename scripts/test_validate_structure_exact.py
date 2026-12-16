#!/usr/bin/env python3
"""Planted-defect tests for scripts/validate_structure_exact.py.

Each case changes one thing in a copy of the shipped Yoma data and requires the
gate to report a new finding of the expected kind. The unchanged data must
report nothing beyond the listed exceptions.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import validate_structure_exact as v  # noqa: E402

BASE = v.load(REPO / "modules" / "yoma" / "learning_data.js")
BASELINE = {(k, key) for k, key, _ in v.check("yoma", BASE)}
failures = 0


def day(data, daf):
    return next(d for d in data["days"] if d["daf"] == daf)


def case(name, mutate, expect):
    global failures
    data = copy.deepcopy(BASE)
    mutate(data)
    got = {(k, key) for k, key, _ in v.check("yoma", data)} - BASELINE
    ok = all(any(k == e for k, _ in got) for e in expect) if expect else not got
    print(("  ok   " if ok else "  FAIL ") + name + ("" if ok else f"  (got {sorted(got)[:6]})"))
    failures += 0 if ok else 1


def drop_daf(data):
    data["days"] = [d for d in data["days"] if d["daf"] != "50a"]


def shift_label(data):
    lines = [l for s in day(data, "5a")["sugyot"] for l in s["lines"]]
    lines[3]["vl"] += 2


def drop_middle_line(data):
    s = next(s for s in day(data, "5a")["sugyot"] if len(s["lines"]) >= 3)
    del s["lines"][1]


def move_break(data):
    for l in [l for s in day(data, "5a")["sugyot"] for l in s["lines"]]:
        if "\n" in l["he"]:
            a, b = l["he"].split("\n", 1)
            w = b.split(" ")
            l["he"] = a + " " + w[0] + "\n" + " ".join(w[1:])
            return


def bad_range(data):
    s = day(data, "5a")["sugyot"][0]
    s["lineRange"] = dict(s["lineRange"], startVilnaLine=s["lineRange"]["startVilnaLine"] + 3)


def bad_range_end(data):
    s = day(data, "5a")["sugyot"][0]
    s["lineRange"] = dict(s["lineRange"], endVilnaLine=s["lineRange"]["endVilnaLine"] + 4)


def renumber_rashi(data):
    r = day(data, "5a")["rashi"]
    r[2]["vl"], r[3]["vl"] = r[3]["vl"], r[2]["vl"]


def rashi_text(data):
    r = day(data, "5a")["rashi"][4]
    r["he"] = r["he"] + " ז"


def rashi_link_elsewhere(data):
    day(data, "5a")["rashi"][0]["links"] = ["yoma-005b-l01"]


def catchword_says_cut(data):
    for d in data["days"]:
        r = d["rashi"]
        if len(r) > 1 and r[-2]["he"].rstrip().endswith(":") and len(v.vba.letters(r[-1]["he"]).split()) == 1 \
                and not v.CUT_OFF.search(r[-1]["en"] or "") and ("catchword-wording", r[-1]["id"]) not in BASELINE:
            r[-1]["en"] = "The comment breaks off here and continues on the next page."
            return
    raise SystemExit("no clean catchword to plant on")


def index_drops_daf(data):
    data["index"] = [d for d in data["index"] if d != "30b"]


print("validate_structure_exact planted-defect tests")
case("unchanged data has no new finding", lambda d: None, [])
case("a whole daf dropped from the built data", drop_daf, ["page-set"])
case("DAF_INDEX misses a daf", index_drops_daf, ["page-set"])
case("a Gemara line's printed-line label shifted", shift_label, ["label"])
case("a Gemara line deleted leaves a printed line uncovered", drop_middle_line, ["uncovered-line"])
case("a printed-line break moved by one word", move_break, ["break"])
case("topic lineRange start wrong", bad_range, ["range"])
case("topic lineRange end past its last line", bad_range_end, ["range"])
case("two Rashi entries renumbered", renumber_rashi, ["rashi-numbering"])
case("Rashi Hebrew differs from the print", rashi_text, ["rashi-numbering"])
case("Rashi linked to a line on another daf", rashi_link_elsewhere, ["rashi-numbering"])
case("page-end catchword English says the comment is cut off", catchword_says_cut, ["catchword-wording"])

# Listed findings are bound to their exact text.
EXC = json.loads((v.REPO / "verification" / "yoma" / "structure_exceptions.json").read_text(encoding="utf-8"))


def judged_case(name, mutate):
    global failures
    data = copy.deepcopy(BASE)
    mutate(data)
    new, problems = v.judge(v.check("yoma", data), EXC)
    ok = bool(new or problems)
    print(("  ok   " if ok else "  FAIL ") + name)
    failures += 0 if ok else 1


def move_listed_range(data):
    s = next(s for s in day(data, "20a")["sugyot"] if s["id"] == "yoma-020a-s03")
    s["lineRange"] = dict(s["lineRange"], endVilnaLine=13)


def listed_label_line(data):
    """A Gemara line that has both a listed label finding and a listed break
    finding. Taken from the live list, not named here, so that fixing one
    listed label does not break this test."""
    listed = EXC if isinstance(EXC, list) else EXC["exceptions"]
    labels = {e["key"] for e in listed if e.get("kind") == "label"}
    breaks = {e["key"] for e in listed if e.get("kind") == "break"}
    for d in data["days"]:
        for s in d["sugyot"]:
            for l in s["lines"]:
                if l.get("id") in labels & breaks and "\n" in l["he"] and " " in l["he"].split("\n", 1)[1]:
                    return l
    raise AssertionError("no listed label finding with a listed break is left to test against")


def move_break_in_labelled(data):
    l = listed_label_line(data)
    a, b = l["he"].split("\n", 1)
    w = b.split(" ")
    l["he"] = a + " " + w[0] + "\n" + " ".join(w[1:])


judged_case("a listed line range that moves to another wrong value", move_listed_range)
judged_case("a moved break in a segment with a listed label finding", move_break_in_labelled)

# authored-markup reads the learning files from disk: plant in a copy of one.
import tempfile  # noqa: E402

src = v.REPO / "modules" / "yoma" / "assets" / "learning" / "yoma" / "45a.learning.json"
clean = v.authored_markup([src])
doc = json.loads(src.read_text(encoding="utf-8"))
doc["sugyot"][0]["display"]["hint"] = 'Why? <img src=x onerror="alert(1)">'
with tempfile.TemporaryDirectory() as tmp:
    bad = Path(tmp) / "45a.learning.json"
    bad.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    planted = v.authored_markup([bad])
ok = not clean and planted and planted[0][0] == "authored-markup"
print(("  ok   " if ok else "  FAIL ") + "HTML planted in an authored hint")
failures += 0 if ok else 1
exc_new, exc_problems = v.judge([], {"exceptions": [{"kind": "authored-markup", "key": "x", "finding": "x", "reason": "x"}]})
ok = any("can never be listed" in p for p in exc_problems)
print(("  ok   " if ok else "  FAIL ") + "authored-markup cannot be listed as known")
failures += 0 if ok else 1

if failures:
    print(f"\nFAIL: {failures} planted defect(s) not detected")
    sys.exit(1)
print("\nOK: all planted defects detected")
