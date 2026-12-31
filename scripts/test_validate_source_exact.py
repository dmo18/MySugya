#!/usr/bin/env python3
"""Planted-defect tests for validate_source_exact.py.

Each case changes one thing in a copy of the shipped data and proves the gate
reports exactly that defect class. These are the defect classes the older
source validators could not see (pipeline review, 2026-12-11).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_source_exact as v  # noqa: E402

REPO = v.REPO
SNAP = REPO / "verification" / "yoma" / "sefaria"
BASE = v.load_data(REPO / "modules" / "yoma" / "learning_data.js")


def day(data, daf):
    return next(d for d in data["days"] if d["daf"] == daf)


def kinds(data, key=None):
    findings, _ = v.check("yoma", data, SNAP, True)
    return {k for k, kk, _ in findings if key is None or kk == key}


def baseline_keys():
    findings, _ = v.check("yoma", BASE, SNAP, True)
    return {(k, kk) for k, kk, _ in findings}


BASELINE = baseline_keys()


def new_findings(data):
    findings, _ = v.check("yoma", data, SNAP, True)
    return {(k, kk) for k, kk, _ in findings} - BASELINE


failures = 0


def case(name, mutate, expect):
    global failures
    data = copy.deepcopy(BASE)
    mutate(data)
    got = new_findings(data)
    ok = all(any(k == e for k, _ in got) for e in expect) if expect else not got
    print(("  ok   " if ok else "  FAIL ") + name + ("" if ok else f"  (got {sorted(got)})"))
    failures += 0 if ok else 1


def drop_line(data):
    d = day(data, "5a")
    d["lines"] = [l for l in d["lines"] if l["ref"] != "Yoma.5a.3"]


def swap_text(data):
    d = day(data, "5a")
    a = next(l for l in d["lines"] if l["ref"] == "Yoma.5a.4")
    b = next(l for l in d["lines"] if l["ref"] == "Yoma.5a.6")
    a["he"], b["he"] = b["he"], a["he"]


def truncate_he(data):
    l = next(l for l in day(data, "5a")["lines"] if l["ref"] == "Yoma.5a.8")
    l["he"] = " ".join(l["he"].split(" ")[:-2])


def one_letter(data):
    l = next(l for l in day(data, "20a")["lines"] if l["ref"] == "Yoma.20a.3")
    l["he"] = l["he"].replace("א", "ע", 1)


def empty_en(data):
    next(l for l in day(data, "5a")["lines"] if l["ref"] == "Yoma.5a.2")["en"] = ""


def cut_en(data):
    l = next(l for l in day(data, "5a")["lines"] if l["ref"] == "Yoma.5a.5")
    l["en"] = l["en"][: len(l["en"]) // 2]


def other_en(data):
    d = day(data, "5a")
    a = next(l for l in d["lines"] if l["ref"] == "Yoma.5a.4")
    b = next(l for l in d["lines"] if l["ref"] == "Yoma.5a.6")
    a["en"] = b["en"]


def dup_ref(data):
    d = day(data, "5a")
    a = next(l for l in d["lines"] if l["ref"] == "Yoma.5a.4")
    a["ref"] = "Yoma.5a.6"


def reorder(data):
    d = day(data, "5a")
    i = next(i for i, l in enumerate(d["lines"]) if l["ref"] == "Yoma.5a.4")
    d["lines"][i], d["lines"][i + 1] = d["lines"][i + 1], d["lines"][i]


def stray(data):
    d = day(data, "5a")
    d["lines"].insert(2, {"id": "yoma-005a-x", "ref": "", "he": "מילתא", "en": "", "sugya": "x"})


def bad_catchword(data):
    d = day(data, "2a")
    d["lines"][-1]["he"] = "שלום"


def drop_bold(data):
    l = next(l for l in day(data, "5a")["lines"] if l["ref"] == "Yoma.5a.2")
    l["en"] = l["en"].replace("<b>", "").replace("</b>", "")


def stale_correction(data):
    lid = next(iter(data["corrections"]))
    data["corrections"][lid]["sefariaEn"] = "something Sefaria never said"


def cut_lit(data):
    l = next(l for l in day(data, "5a")["lines"] if l["ref"] == "Yoma.5a.2")
    l["en_lit"] = " ".join(l["en_lit"].split(" ")[:-3])


def lose_lit(data):
    l = next(l for l in day(data, "30b")["lines"] if (l.get("en_lit") or "").strip())
    l["en_lit"] = None


def borrowed_lit(data):
    ls = [l for l in day(data, "5a")["lines"] if (l.get("en_lit") or "").strip()]
    ls[0]["en_lit"] = ls[1]["en_lit"]


print("validate_source_exact planted-defect tests")
case("unchanged data has no new finding", lambda d: None, [])
case("a deleted Gemara line is reported missing", drop_line, ["missing-segment"])
case("two lines' Hebrew swapped", swap_text, ["he-mismatch"])
case("last two words of a line dropped", truncate_he, ["he-mismatch"])
case("one Hebrew letter changed", one_letter, ["he-mismatch"])
case("empty English", empty_en, ["en-mismatch"])
case("English cut in half", cut_en, ["en-mismatch"])
case("English copied from another line", other_en, ["en-mismatch"])
case("two lines claim one segment", dup_ref, ["duplicate-segment"])
case("lines out of order", reorder, ["segment-order"])
case("extra line that is not a segment", stray, ["stray-line"])
case("wrong page-end catchword", bad_catchword, ["stray-line"])
for wrong in ("Kiddushin.2a.1", "Yoma.99b.9", "Yoma.3b.1"):
    case(f"page-end catchword that names {wrong}", lambda d, r=wrong: day(d, "2a")["lines"][-1].update(ref=r), ["catchword-ref"])
case("page-end catchword without a reference", lambda d: day(d, "2a")["lines"][-1].update(ref=""), [])
case("bold markup removed", drop_bold, ["markup-mismatch"])
case("en_lit cut short", cut_lit, ["en-lit-mismatch"])
case("en_lit missing", lose_lit, ["en-lit-mismatch"])
case("en_lit copied from another line", borrowed_lit, ["en-lit-mismatch"])
case("English correction no longer names Sefaria's text", stale_correction, ["correction-stale"])


def strong_words(data):
    l = next(l for l in day(data, "5a")["lines"] if l["ref"] == "Yoma.5a.2")
    words = l["en"].split(" ")
    i = next(i for i, w in enumerate(words) if w.isalpha() and "<" not in w and i > 3)
    words[i] = f"<strong>{words[i]}</strong>"
    l["en"] = " ".join(words)


def html_correction(data):
    lid = next(iter(data["corrections"]))
    data["corrections"][lid]["en"] = data["corrections"][lid]["en"] + ' <img src=x onerror="alert(1)">'


def added_break(data):
    c = next(c for c in data["corrections"].values() if "<br" not in c["sefariaEn"])
    c["en"] = c["en"] + "<br>"


def break_with_handler(data):
    lid = "yoma-007a-l12"
    en = next(l["en"] for d in data["days"] for l in d["lines"] if l["id"] == lid)
    data["corrections"][lid] = {"sefariaEn": en, "en": en.replace("<br>", "<br onclick=x>", 1)}


def sefaria_break_kept(data):
    lid = "yoma-007a-l12"
    en = next(l["en"] for d in data["days"] for l in d["lines"] if l["id"] == lid)
    assert "<br>" in en
    data["corrections"][lid] = {"sefariaEn": en, "en": en + " x"}


def add_heading(data):
    l = next(l for l in day(data, "39a")["lines"] if l["ref"] == "Yoma.39a.8")
    l["he"] = "מַתְנִי׳ " + l["he"]


def drop_daf(data):
    data["days"] = [d for d in data["days"] if d["daf"] != "44a"]


case("a Mishnah heading added to a Gemara line", add_heading, ["he-mismatch"])
case("a plain word wrapped in <strong> (shown as literal translation)", strong_words, ["markup-mismatch"])
case("HTML in a corrected English", html_correction, ["correction-markup"])
case("a line break Sefaria does not have in a corrected English", added_break, ["correction-markup"])
case("a line break with an attribute in a corrected English", break_with_handler, ["correction-markup"])
case("Sefaria's own line break kept in a corrected English", sefaria_break_kept, [])
case("a whole daf dropped", drop_daf, ["page-set"])

# Exceptions: bound to the exact value, and only some kinds may be listed.
EXC = json.loads((REPO / "verification" / "yoma" / "source_exceptions.json").read_text(encoding="utf-8"))


def judged(data, exc):
    findings, _ = v.check("yoma", data, SNAP, True)
    by_id = {l["id"]: l for d in data["days"] for l in d["lines"]}
    ev = {(k, key): v.evidence(key, by_id, msg) for k, key, msg in findings}
    return v.judge(findings, ev, exc, "exceptions")


def exc_case(name, mutate_data, mutate_exc, want):
    global failures
    data, exc = copy.deepcopy(BASE), copy.deepcopy(EXC)
    mutate_data(data)
    mutate_exc(exc)
    new, problems, _ = judged(data, exc)
    text = " | ".join(problems + [f"{k} {key}" for k, key, _ in new])
    ok = (want in text) if want else not text
    print(("  ok   " if ok else "  FAIL ") + name + ("" if ok else f"  (got {text[:300]})"))
    failures += 0 if ok else 1


def listed_english_difference_id():
    """Any line currently listed with an English difference (text or markup), so this
    test does not depend on one particular entry that a data fix will later remove.
    None when no such entry is left."""
    e = listed_english_entry()
    return e["key"] if e else None


def listed_english_entry():
    return next((e for e in EXC["exceptions"]
                 if e["kind"] in ("en-mismatch", "markup-mismatch") and e["key"].startswith("yoma-")), None)


def change_listed_value(data):
    target = listed_english_difference_id()
    l = next(l for d in data["days"] for l in d["lines"] if l["id"] == target)
    l["en"] = l["en"] + " And another invented sentence."


def no_snapshot_exc(exc):
    exc["exceptions"].append({"kind": "no-snapshot", "key": "39a", "reason": "switch the page off"})


exc_case("unchanged data and exceptions pass", lambda d: None, lambda e: None, "")
if listed_english_difference_id() is None:
    print("  skip a listed difference that changes to another wrong value (no English difference is listed any more)")
else:
    # a listed English difference gets one more invented sentence: a text difference reports the
    # bound value as changed, a markup-only difference stops occurring and a text difference appears
    exc_case("a listed difference that changes to another wrong value", change_listed_value, lambda e: None,
             "has changed" if listed_english_entry()["kind"] == "en-mismatch" else "no longer occurs")
exc_case("a page cannot be switched off by an exception", lambda d: None, no_snapshot_exc, "can never be listed")
exc_case("a missing segment cannot be listed as known", drop_line,
         lambda e: e["exceptions"].append({"kind": "missing-segment", "key": "Yoma.2a.1", "reason": "x"}), "can never be listed")

if failures:
    print(f"\n{failures} test(s) FAILED")
    sys.exit(1)
print("\nOK: all planted defects detected")
