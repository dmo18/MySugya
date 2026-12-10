#!/usr/bin/env python3
"""Tests for scripts/measured_cert.py and scripts/content_lints.py.

Synthetic data only, plus one smoke check that every live page builds a
packet and that planting is deterministic.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content_lints as cl  # noqa: E402
import measured_cert as mc  # noqa: E402

PASSED = 0


def check(cond: bool, name: str) -> None:
    global PASSED
    if not cond:
        raise SystemExit(f"FAIL: {name}")
    PASSED += 1


def packet() -> dict:
    return {
        "module": "demo", "daf": "2a",
        "vilnaLines": [{"n": 1, "he": 'אמר רב נחמן הותרה היא בציבור'}, {"n": 2, "he": 'ורב ששת אמר דחויה היא'}, {"n": 3, "he": "דכל"}],
        "segments": [{"id": "demo-002a-l01", "startVilnaLine": 1, "topic": "t1", "he": "אָמַר רַב נַחְמָן: הוּתְּרָה הִיא בְּצִיבּוּר", "enShown": "x"}],
        "rashi": [
            {"n": 1, "he": "הותרה. אין צריך לחזר:", "en": "Permitted - there is no need to seek out pure priests at all.", "linkedGemaraLineIds": ["demo-002a-l01"]},
            {"n": 2, "he": "דחויה. בקושי:", "en": "Overridden - only with difficulty is the impurity set aside here.", "linkedGemaraLineIds": ["demo-002a-l01"]},
        ] + [{"n": i, "he": "מלה אחת שתים", "en": f"Filler helper line number {i} that is long enough to be exchanged.", "linkedGemaraLineIds": ["demo-002a-l01"]} for i in range(3, 10)],
        "writeup": {"summary": "s", "glossary": [], "sugyot": [{
            "index": 0, "id": "t1", "lineRange": {"startVilnaLine": 1, "endVilnaLine": 3},
            "authored": {
                "display": {"title": "Rav Nachman and Rav Sheshet", "whats": "Rav Nachman says it is permitted. Rav Sheshet says two things."},
                "learning": {"takeaway": {"text": "Rav Nachman: permitted. Rav Sheshet: overridden."}, "ahaMoment": "The Mishnah is quoted by Rav Sheshet."},
                "argumentFlow": [
                    {"id": "step-01", "type": "case", "speaker": "Rav Nachman", "text": "It is permitted."},
                    {"id": "step-02", "type": "case", "speaker": "Rav Sheshet", "text": "It is overridden."},
                ],
                "finalRuling": "",
            },
        }]},
    }


def test_hebrew() -> None:
    p = packet()
    check(mc.verify_hebrew(p, {"src": "g", "lines": [1, 2], "quote": "בציבור ורב ששת"}) is None, "quote across two lines")
    check(mc.verify_hebrew(p, {"src": "g", "lines": 1, "quote": "רב נחמן"}) is None, "single line number")
    check(mc.verify_hebrew(p, {"src": "g", "lines": [1], "quote": "רב נחמן"}) is None, "one-element line list")
    check(mc.verify_hebrew(p, {"src": "s", "lines": "demo-002a-l01", "quote": "הוּתְּרָה הִיא"}) is None, "pointed segment quote")
    check(mc.verify_hebrew(p, {"src": "r", "lines": 2, "quote": "דחויה בקושי"}) is None, "rashi quote ignores punctuation")
    check(mc.verify_hebrew(p, {"src": "g", "lines": 2, "quote": "רב נחמן"}) is not None, "quote on the wrong line is refused")
    check(mc.verify_hebrew(p, {"src": "g", "lines": 1, "quote": "רב הונא אמר"}) is not None, "invented quote is refused")
    check(mc.verify_hebrew(p, {"src": "g", "lines": 1, "quote": "רב"}) is not None, "too-short quote is refused")
    check(mc.verify_hebrew(p, {"src": "g", "lines": 9, "quote": "רב נחמן"}) is not None, "line past the end is refused")
    check(mc.verify_hebrew(p, "see line 1") is not None, "free-text evidence is refused")
    check(mc.verify_hebrew(p, {"src": "p", "lines": 1, "quote": "רב נחמן"}) is not None, "previous-amud quote is refused when the packet has no such line")
    p["context"] = {"previousAmudLines": [{"n": 1, "he": "תנו רבנן מפרישין כהן גדול"}]}
    check(mc.verify_hebrew(p, {"src": "p", "lines": 1, "quote": "מפרישין כהן גדול"}) is None, "previous-amud quote by its own line number")
    check(mc.verify_hebrew(p, {"src": "p", "lines": 1, "quote": "רב נחמן"}) is not None, "this amud's words are not on the previous amud")
    check(mc.PREVIOUS_AMUD_PATH.search("prerequisiteKnowledge[0]") is not None and mc.PREVIOUS_AMUD_PATH.search("display.whats") is None,
          "only background fields may rest on the previous amud")


def test_seeds() -> None:
    p = packet()
    s1, k1 = mc.seed_packet(p, 7)
    s2, k2 = mc.seed_packet(p, 7)
    check(k1 == k2 and s1 == s2, "planting is deterministic for one rng value")
    check(mc.digest(p) == k1["cleanPacketDigest"] and p == packet(), "planting never changes the clean packet")
    check(len(k1["seeds"]) >= 3, "several errors planted on a small page")
    for seed in k1["seeds"]:
        for e in seed["edits"]:
            check(e["before"] != e["after"], f"{seed['id']} changes its field")
    paths = [e["path"] for s in k1["seeds"] for e in s["edits"]]
    check(len(paths) == len(set(paths)), "no two plants touch the same field")
    findings = {"findings": [{"id": f"F{i}", "severity": "S1", "paths": [s["paths"][0]]} for i, s in enumerate(k1["seeds"][:-1])]}
    sc = mc.score_seeds(k1, findings)
    check(sc["caught"] == sc["planted"] - 1, "score counts caught plants")
    check(sc["valid"] is False, "a review with fewer than the minimum plants is not valid")
    findings["findings"][0]["severity"] = "S3"
    check(mc.score_seeds(k1, findings)["underrated"] == 1, "a plant reported below the bar is counted as underrated")
    k3 = copy.deepcopy(k1)
    k3["seeds"][-1]["void"] = True
    check(mc.score_seeds(k3, findings)["planted"] == sc["planted"] - 1, "a voided plant counts for nobody")


def test_findings_format() -> None:
    p = packet()
    good = {"reviewId": "r", "pageReading": "x", "findings": [{
        "id": "F1", "layer": "writeup", "paths": ["sugyot[0].display.whats"], "severity": "S1", "rule": "S1", "problem": "wrong",
        "hebrew": {"src": "g", "lines": 2, "quote": "ורב ששת אמר"}}]}
    check(mc.check_findings(p, good) == [], "well-formed finding passes")
    bad = copy.deepcopy(good)
    bad["findings"][0]["hebrew"]["quote"] = "רב הונא אמר"
    check(mc.check_findings(p, bad), "blocking finding with an invented Hebrew quote is refused")
    s3 = copy.deepcopy(good)
    s3["findings"][0].update(severity="S3", hebrew=None)
    check(mc.check_findings(p, s3) == [], "S3 finding needs no Hebrew quote")


def record() -> dict:
    layers = {"writeup": "a", "rashiEn": "b"}
    fp = mc.digest(layers)

    def review(rid: str, role: str, **kw) -> dict:
        base = {"reviewId": rid, "contextId": rid, "role": role, "candidateFingerprint": fp,
                "seeds": {"planted": 10, "caught": 9}, "confirmed": {"S1": 0, "S2": 0, "S3": 1}}
        base.update(kw)
        return base

    return {"schemaVersion": mc.RECORD_SCHEMA, "standardVersion": mc.STANDARD_VERSION, "module": "demo", "daf": "2a",
            "candidateFingerprint": fp, "layerFingerprints": layers,
            "reviews": [review("d1", "discovery", candidateFingerprint="old", confirmed={"S1": 1, "S2": 2, "S3": 0}),
                        review("c1", "confirmation"), review("c2", "ledger", ledgerCheck="PASS")],
            "openFindings": {"S1": 0, "S2": 0, "S3": 1}, "limitations": []}


def test_record() -> None:
    rec = record()
    check(mc.validate_record("demo", rec, live=False)[0] == "MEASURED", "two clean valid reviews and a ledger measure the page")
    r = copy.deepcopy(rec)
    r["reviews"][2]["seeds"] = {"planted": 0, "caught": 0}
    check(mc.measured_numbers(r)["cleanReviewsOfFinalCandidate"] == 1, "an unseeded ledger does not count as a measured clean review")
    r = copy.deepcopy(rec)
    r["reviews"] = r["reviews"][:2]
    check(mc.validate_record("demo", r, live=False)[0] == "INCOMPLETE", "one clean review is not enough")
    r = copy.deepcopy(rec)
    r["reviews"][1]["seeds"]["caught"] = 5
    check(mc.validate_record("demo", r, live=False)[0] == "INCOMPLETE", "a review that missed planted errors does not count")
    r = copy.deepcopy(rec)
    r["reviews"][1]["candidateFingerprint"] = "old"
    check(mc.validate_record("demo", r, live=False)[0] == "INCOMPLETE", "a clean review of an earlier version does not count")
    r = copy.deepcopy(rec)
    r["reviews"][1]["confirmed"]["S2"] = 1
    check(mc.validate_record("demo", r, live=False)[0] == "INCOMPLETE", "a confirmed S2 blocks")
    r = copy.deepcopy(rec)
    r["reviews"][2]["contextId"] = "c1"
    check(mc.validate_record("demo", r, live=False)[0] == "INVALID", "two reviews may not share a context")
    r = copy.deepcopy(rec)
    r["reviews"].append({"reviewId": "b1", "contextId": "b1", "role": "blind-recheck", "candidateFingerprint": rec["candidateFingerprint"],
                         "seeds": {"planted": 0, "caught": 0}, "confirmed": {"S1": 1, "S2": 0, "S3": 0}})
    check(mc.validate_record("demo", r, live=False)[0] == "INCOMPLETE", "a blind recheck that confirms an S1 reopens the page")
    r = copy.deepcopy(rec)
    r["openFindings"]["S2"] = 1
    check(mc.validate_record("demo", r, live=False)[0] == "INCOMPLETE", "an open S2 blocks")
    r = copy.deepcopy(rec)
    r["candidateFingerprint"] = "tampered"
    check(mc.validate_record("demo", r, live=False)[0] == "INVALID", "fingerprint must be the digest of the layers")
    nums = mc.measured_numbers(rec)
    check(nums["seedsPlanted"] == 30 and nums["cleanReviewsOfFinalCandidate"] == 2, "published numbers count plants and clean reviews")
    check(0 < nums["chancePlantedStyleErrorSurvivesAllCleanReviews"] < 0.2, "published survival bound is computed")
    check(abs(mc.wilson_lower(87, 90) - 0.92) < 0.02, "one-sided lower bound")


def test_lints() -> None:
    rec = {
        "rashiLines": [{"he": "סוף דבר:", "en": "end"}, {"he": "כל", "en": "'All' - the comment breaks off here."}],
        "sugyot": [
            {"id": "t1", "lineRange": {"startVilnaLine": 1, "endVilnaLine": 6}, "finalRuling": "The Mishnah rules x.",
             "learning": {"resolution": "Unresolved on this amud."},
             "argumentFlow": [{"id": "step-01", "type": "counter_objection", "label": "Ravina: an alternative answer"}],
             "lines": [{"id": "a", "vilna_line": 1, "he": "א\nב\nג"}, {"id": "b", "vilna_line": 2, "he": "ד"}]},
            {"id": "t2", "lineRange": {"startVilnaLine": 5, "endVilnaLine": 9}, "finalRuling": "", "learning": {}, "argumentFlow": [], "lines": []},
        ],
    }
    rules = {h["rule"] for h in cl.lint_daf("2a", rec)}
    check(rules == {"catchword-breaks-off", "ruling-on-unresolved", "alternative-typed-objection", "range-overlap", "segment-continuity"}, f"every rule fires on its defect ({sorted(rules)})")
    rec["rashiLines"] = [{"he": "סוף דבר", "en": "end"}, {"he": "כל", "en": "'All' - the comment breaks off here."}]
    check("catchword-breaks-off" not in {h["rule"] for h in cl.lint_daf("2a", rec)}, "an open previous Rashi line is not flagged")
    check(cl.lint_daf("2a", {"rashiLines": [{"he": "x", "en": "as written (Leviticus 15:24) there"}], "sugyot": []})[0]["rule"] == "rashi-unbracketed-verse", "unbracketed verse number")
    check(cl.lint_daf("2a", {"rashiLines": [{"he": "x", "en": "as written [Leviticus 15:24] there"}], "sugyot": []}) == [], "bracketed verse number is allowed")


def test_live_smoke() -> None:
    module = "yoma"
    if not (mc.REPO / "modules" / module / "learning_data.js").exists():
        return
    p = mc.build_packet(module, "2a")
    check(len(p["vilnaLines"]) > 10 and len(p["rashi"]) > 10 and p["writeup"]["sugyot"], "live packet has every layer")
    check("effectiveCertificationState" not in str(p) and "review" not in p["writeup"]["sugyot"][0]["authored"], "packet carries no review state")
    seeded, key = mc.seed_packet(p, 1)
    check(len(key["seeds"]) >= mc.MIN_SEEDS, "a live page takes at least the minimum number of plants")
    check(seeded["vilnaLines"] == p["vilnaLines"] and [s["he"] for s in seeded["segments"]] == [s["he"] for s in p["segments"]], "planting never touches the Hebrew")
    t = mc.ledger_template(module, "2a")
    check(all(e["class"] != "STRUCTURAL" for topic in t["topics"] for e in topic["entries"]), "ledger template lists only fields that carry claims")
    check(set(mc.layer_fingerprints(module, "2a")) >= {"writeup", "rashiEn", "rashiLink", "segmentEn", "layout"}, "every layer is fingerprinted")


if __name__ == "__main__":
    for fn in (test_hebrew, test_seeds, test_findings_format, test_record, test_lints, test_live_smoke):
        fn()
    print(f"measured certification tests: {PASSED} checks passed")
