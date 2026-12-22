#!/usr/bin/env python3
"""Planted-defect tests for scripts/validate_rashi_lemma.py.

Each case moves one Rashi link in a copy of the shipped data and requires a new
finding. The unchanged data must report nothing beyond the listed findings.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_rashi_lemma as v  # noqa: E402

BASE = v.load(v.REPO / "modules" / "yoma" / "learning_data.js")
EXC = json.loads((v.REPO / "verification" / "yoma" / "rashi_lemma_exceptions.json").read_text(encoding="utf-8"))
failures = 0


def entry(data, rid):
    daf = rid.split("-")[2].lstrip("0")
    return next(r for d in data if d["daf"] == daf for r in d["rashi"] if r["id"] == rid)


def case(name, mutate, expect_new):
    global failures
    data = copy.deepcopy(BASE)
    mutate(data)
    findings, _ = v.check("yoma", data)
    new, problems = v.judge(findings, EXC)
    got = bool(new or problems)
    ok = got == expect_new
    detail = "; ".join([m for _, _, m in new][:2] + problems[:2])
    print(("  ok   " if ok else "  FAIL ") + name + ("" if ok else f"  (got {detail or 'nothing'})"))
    failures += 0 if ok else 1


def relink(rid, target):
    return lambda d: entry(d, rid).__setitem__("links", [target])


case("unchanged data has no new finding", lambda d: None, False)
case("20a: a comment start moved to another line of the daf", relink("rashi-yoma-020a-012", "yoma-020a-l15"), True)
case("20a: a continuation line moved to another line of the daf", relink("rashi-yoma-020a-003", "yoma-020a-l15"), True)
case("2b: a comment start moved to another line", relink("rashi-yoma-002b-010", "yoma-002b-l30"), True)
case("41a: a comment start moved to another line", relink("rashi-yoma-041a-020", "yoma-041a-l02"), True)


def change_listed(d):
    e = entry(d, "rashi-yoma-067b-035")
    e["links"] = ["yoma-067b-l20"]


case("a listed wrong link moved to another wrong line", change_listed, True)
# Page-end catchword (standard P1): accepted only under the last Gemara line.
case("63b: the page-end catchword moved to a line without the word",
     relink("rashi-yoma-063b-056", "yoma-063b-l10"), True)



def synthetic(name, rashi, expect):
    """A small page: three Gemara lines, and Rashi lines given as (Hebrew, linked line)."""
    global failures
    lines = [{"id": "g1", "he": "אמר רבא מנין לדבר"}, {"id": "g2", "he": "מאי חזית דדרשת להו לקולא"},
             {"id": "g3", "he": "השתא אלפים לא הויין כיון"}]
    day = {"daf": "2a", "lines": lines,
           "rashi": [{"id": f"r{i}", "he": he, "links": [ln]} for i, (he, ln) in enumerate(rashi, 1)]}
    got = [k for k, _, _ in v.check("demo", [day])[0]]
    ok = got == expect
    print(("  ok   " if ok else "  FAIL ") + name + ("" if ok else f"  (got {got})"))
    failures += 0 if ok else 1


# A comment the print starts without ':' is its own comment, and only when its words prove it.
synthetic("a comment printed without ':' before it is not a wrong link",
          [("מנין לדבר. מקרא דכתיב ביה", "g1"), ("מאי חזית דדריש להו", "g2"), ("לקולא ולא לחומרא:", "g2")], [])
synthetic("a line moved to another line without quoting it still fails",
          [("מנין לדבר. מקרא דכתיב ביה", "g1"), ("ולא ידעינן מהיכא", "g2"), ("נפקא לן הכי:", "g1")], ["continuation-link"])
synthetic("a line after an unmarked comment is held to that comment",
          [("מנין לדבר. מקרא דכתיב ביה", "g1"), ("מאי חזית דדריש להו", "g2"), ("לקולא ולא לחומרא:", "g1")],
          ["continuation-link"])
synthetic("the catchword after an unclosed comment is not a continuation",
          [("מנין לדבר. מקרא דכתיב ביה", "g1"), ("כיון", "g3")], [])
synthetic("the line that closes a chapter does not swallow the next comment",
          [("הדרן עלך האומר", "g1"), ("מאי חזית. דדרשת להו:", "g2")], [])
synthetic("after a chapter's closing line a wrong link still fails",
          [("הדרן עלך האומר", "g1"), ("מאי חזית. דדרשת להו:", "g1")], ["lemma-elsewhere"])
synthetic("the same letters spaced differently are the same words",
          [("השתאאלפים לא. כדאמרן:", "g3")], [])
synthetic("that catchword under any other line still fails",
          [("מנין לדבר. מקרא דכתיב ביה", "g1"), ("כיון", "g2")], ["continuation-link"])

lines_51 = [{"id": "g1", "he": "שאני מעשר דאיתיה לחצאים הא קטנות בכלל"}, {"id": "g2", "he": "שאני מעשר בהמה דאיתיה בטעות"},
            {"id": "g3", "he": "חוץ מקטנה שבקטנות אסורות"}]


def on_51(name, he, link, expect):
    global failures
    day = {"daf": "2a", "lines": lines_51, "rashi": [{"id": "r1", "he": he, "links": [link]},
                                                       {"id": "r2", "he": "סוף דבר:", "links": [link]}]}
    got = [k for k, _, _ in v.check("demo", [day])[0]]
    ok = got == expect
    print(("  ok   " if ok else "  FAIL ") + name + ("" if ok else f"  (got {got})"))
    failures += 0 if ok else 1


on_51("a quotation that leaves out one word is found", "שאני מעשר דאיתיה בטעות. אם טעה", "g2", [])
on_51("the same quotation under the line that has only its first words fails", "שאני מעשר דאיתיה לחצאים. אם טעה", "g2", ["lemma-elsewhere"])
on_51("the same quotation under a line without it fails", "שאני מעשר דאיתיה. אם טעה", "g3", ["lemma-elsewhere"])
on_51("one quoted word under a two-letter prefix is found", "קטנות. בנות השניה", "g3", [])
on_51("that word under a line without it fails", "קטנות. בנות השניה", "g2", ["lemma-elsewhere"])
lines_75 = [{"id": "g1", "he": "גרים הם אצלנו"}, {"id": "g2", "he": "כיון דחזייה אמר לה"}, {"id": "g3", "he": "סוף הענין"}]


def on_75(name, he, link, expect):
    global failures
    day = {"daf": "2a", "lines": lines_75, "rashi": [{"id": "r1", "he": he, "links": [link]},
                                                       {"id": "r2", "he": "סוף דבר:", "links": [link]}]}
    got = [k for k, _, _ in v.check("demo", [day])[0]]
    ok = got == expect
    print(("  ok   " if ok else "  FAIL ") + name + ("" if ok else f"  (got {got})"))
    failures += 0 if ok else 1


on_75("hen quoted for hem is the same word", "גרים הן. ככותים", "g1", [])
on_75("those words under a line without them fail", "גרים הן. ככותים", "g3", ["lemma-elsewhere"])
on_75("a three-letter word under the prefix dalet is found", "חזייה. ראה אותה", "g2", [])
lines_75.append({"id": "g4", "he": "חזייה לאותו האיש"})
on_75("that word under a line without it fails", "חזייה. ראה אותה", "g3", ["lemma-elsewhere"])

if failures:
    print(f"\nFAIL: {failures} case(s)")
    sys.exit(1)
print("\nOK: all planted defects detected")
