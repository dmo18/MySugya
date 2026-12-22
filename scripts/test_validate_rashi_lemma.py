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

if failures:
    print(f"\nFAIL: {failures} case(s)")
    sys.exit(1)
print("\nOK: all planted defects detected")
