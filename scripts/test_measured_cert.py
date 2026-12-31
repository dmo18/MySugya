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
        "segments": [{"id": "demo-002a-l01", "startVilnaLine": 1, "topic": "t1", "he": "אָמַר רַב נַחְמָן: הוּתְּרָה הִיא בְּצִיבּוּר", "enShown": "Rav Nachman said: it is <b>permitted</b> in public."}],
        "rashi": [
            {"n": 1, "he": "הותרה. אין צריך לחזר:", "en": "Permitted - there is no need to seek out pure priests at all.", "linkedGemaraLineIds": ["demo-002a-l01"]},
            {"n": 2, "he": "דחויה. בקושי:", "en": "Overridden - only with difficulty is the impurity set aside here.", "linkedGemaraLineIds": ["demo-002a-l01"]},
        ] + [{"n": i, "he": "מלה אחת שתים", "en": f"Filler helper line number {i} that is long enough to be exchanged.", "linkedGemaraLineIds": ["demo-002a-l01"]} for i in range(3, 16)],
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
    check(mc.verify_hebrew(p, {"src": "g", "lines": 3, "quote": "דכל"}) is None, "a short quote that is the whole cited line is accepted")
    check(mc.verify_hebrew(p, {"src": "g", "lines": [2, 3], "quote": "דכל"}) is not None, "a short quote inside a longer span is refused")
    check(mc.verify_hebrew(p, {"src": "g", "lines": 9, "quote": "רב נחמן"}) is not None, "line past the end is refused")
    check(mc.verify_hebrew(p, "see line 1") is not None, "free-text evidence is refused")
    part = {"src": "g", "lines": 1, "quote": "רב נחמן"[1:]}
    check(mc.verify_hebrew(p, part) is None, "a committed quote that leaves off a prefix keeps its meaning")
    check(mc.verify_hebrew(p, part, whole_words=True) is not None, "a new quote that starts inside a word is refused")
    check(mc.verify_hebrew(p, {"src": "g", "lines": 1, "quote": "רב נחמן"}, whole_words=True) is None, "whole words pass")
    import reviewer_selfcheck as rs
    check(rs.hebrew_problem(p, part) is not None, "the reviewer's own check refuses it too")
    check(rs.hebrew_problem(p, {"src": "g", "lines": 1, "quote": "רב"}) is not None, "and a too-short quote")
    full = {"segmentsChecked": len(p["segments"]), "rashiLinesChecked": len(p["rashi"])}
    check(rs.coverage_problems(p, {"counts": full}) == [], "counts of the whole packet pass")
    for k in full:
        check(rs.coverage_problems(p, {"counts": dict(full, **{k: full[k] - 1})}) != [], f"an incomplete {k} is refused")
    check(len(rs.coverage_problems(p, {})) == 2, "missing counts are refused")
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
    few = dict(k1, seeds=k1["seeds"][:4])
    check(mc.score_seeds(few, findings)["valid"] is False, "a review with fewer than the minimum plants is not valid")
    # --avoid-path (16a to 20b, 2026-12-17): plants stay off the avoided paths,
    # and the key it returns is exactly seed_packet's for the seed it records.
    import re as _re
    seen = [{pth for sd in mc.seed_packet(p, r)[1]["seeds"] for pth in sd["paths"]} for r in range(1, 60)]
    first = next(x for x in sorted(seen[0]) if any(x not in q for q in seen))
    avoid = "^" + _re.escape(first) + "$"
    got = mc.seed_avoiding(p, 1, [avoid])
    check(got is not None, "avoid-path finds a seed that keeps off one field")
    sa, ka = got
    check(first not in [pth for sd in ka["seeds"] for pth in sd["paths"]], "avoid-path keeps plants off the avoided field")
    check(ka["rngSeed"] > 1 and mc.seed_packet(p, ka["rngSeed"]) == (sa, ka), "avoid-path records a seed that recomputes to the same key")
    check(mc.seed_avoiding(p, 3, [r"."]) is None, "avoid-path gives up when every plant is avoided")
    swap = lambda pairs: {"kind": "coherent-name-swap", "edits": [{"path": f"sugyot[0].steps[{i}].text", "before": x, "after": y} for i, (x, y) in enumerate(pairs)]}  # noqa: E731
    order = ("Rav and Shmuel disagree.", "Shmuel and Rav disagree.")
    check(mc.hollow_name_swap(swap([order, order, ("Rav permits.", "Shmuel permits.")])), "a swap that mostly reorders a pair of names is hollow")
    check(not mc.hollow_name_swap(swap([order, ("Rav permits.", "Shmuel permits.")])), "a swap that changes who says what in half its fields is kept")
    check(not mc.hollow_name_swap(dict(swap([order]), kind="coherent-number")), "only name swaps are tested")
    # A page whose finalRuling is null (10b, 2026-12-16): the key must record
    # the field as it is, or the record rejects the review as "not planted".
    pn = packet()
    for sg in pn["writeup"]["sugyot"]:
        sg["authored"]["finalRuling"] = None
    for rng in range(1, 30):
        _, kn = mc.seed_packet(pn, rng)
        fills = [e for sd in kn["seeds"] if sd["kind"] == "ruling-fill" for e in sd["edits"]]
        if fills:
            check(all(e["before"] is None for e in fills), "a ruling planted on a null finalRuling records the null")
            break
    else:
        check(False, "no ruling-fill was planted on a null finalRuling in 29 tries")
    # Scheme 3 (2026-12-30): no stock sentence is planted, and a key made
    # under an older scheme still recomputes as it was.
    stock = [x.strip() for x in mc.BEYOND_PAGE] + ["The halacha follows this conclusion"]
    new = [e["after"] for r in range(1, 60) for sd in mc.seed_packet(p, r)[1]["seeds"] for e in sd["edits"]]
    check(not any(s in str(x) for s in stock for x in new), "scheme 3 plants no stock sentence")
    old = [mc.seed_packet(p, r, scheme=2)[1] for r in range(1, 60)]
    check(all(k["seedScheme"] == 2 for k in old)
          and any(s in str(e["after"]) for k in old for sd in k["seeds"] for e in sd["edits"] for s in stock),
          "scheme 2 keys keep the errors they had")
    findings["findings"][0]["severity"] = "S3"
    check(mc.score_seeds(k1, findings)["underrated"] == 1, "a plant reported below the bar is counted as underrated")
    spam = {"findings": [{"id": f"S{i}", "severity": "S3", "paths": [s["paths"][0]]} for i, s in enumerate(k1["seeds"])]}
    check(mc.score_seeds(k1, spam)["caught"] == 0,
          "S3 findings logged on every planted path catch nothing (a review cannot pass without reading)")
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


def evidence(root: Path, catch: dict | None = None, rulings: dict | None = None) -> dict:
    """Write evidence files for a synthetic page and return the lead's meta."""
    mc.assurance_dir = lambda module: root / module  # type: ignore[assignment]
    mc.layer_fingerprints = lambda module, daf: {"writeup": "a", "rashiEn": "b"}  # type: ignore[assignment]
    mc.ledger_check = lambda module, daf, ledger: []  # type: ignore[assignment]
    ev = mc.evidence_dir("demo", "2a")
    ev.mkdir(parents=True, exist_ok=True)
    catch = catch or {}
    for rid, rng in (("d1", 2), ("c1", 2), ("c2", 5)):
        _, key = mc.seed_packet(packet(), rng)
        n = catch.get(rid, len(key["seeds"]) - 1)
        findings = {"reviewId": rid, "pageReading": "x", "findings": [
            {"id": f"F{i}", "severity": "S1", "paths": [seed["paths"][0]], "problem": "planted"} for i, seed in enumerate(key["seeds"][:n])]}
        findings["findings"].append({"id": "R1", "severity": "S3", "paths": ["sugyot[0].display.title"], "problem": "minor"})
        if rid == "d1":
            findings["findings"].append({"id": "R2", "severity": "S2", "paths": ["sugyot[0].argumentFlow[1].text"], "problem": "real"})
        mc._dump(key, str(ev / f"{rid}.key.json"))
        mc._dump(findings, str(ev / f"{rid}.findings.json"))
    mc._dump({"reviewId": "b1", "pageReading": "x", "findings": []}, str(ev / "b1.findings.json"))
    mc._dump({"topics": [{"sugyaId": "t1", "entries": [{"path": "display.title", "claims": [{"claim": "c"}]}]}]}, str(mc.ledger_path("demo", "2a")))
    adj = {"reviews": {"d1": {"R2": {"verdict": "CONFIRMED", "severity": "S2", "reason": "The bottom line is not on the page."}}}}
    for rid, rows in (rulings or {}).items():
        adj["reviews"].setdefault(rid, {}).update(rows)
    mc._dump(adj, str(ev / "adjudication.json"))
    return {"reviews": [
        {"reviewId": "d1", "contextId": "a-d1", "role": "discovery", "candidateFingerprint": "old"},
        {"reviewId": "c1", "contextId": "a-c1", "role": "confirmation"},
        {"reviewId": "c2", "contextId": "a-c2", "role": "confirmation"},
        {"reviewId": "l1", "contextId": "a-l1", "role": "ledger"},
        {"reviewId": "b1", "contextId": "a-b1", "role": "blind-recheck"},
    ], "limitations": []}


def test_record() -> None:
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.STANDARD_VERSION, mc.legacy_pinned)
    mc.STANDARD_VERSION = "1.1"  # the 1.1 rules, which pinned records assembled before 2026-12-17 keep
    mc.legacy_pinned = lambda module, rec: True  # type: ignore[assignment]
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def state(rec):
                return mc.validate_record("demo", rec, live=False)[0]

            meta = evidence(root)
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and state(rec) == "MEASURED", "two clean valid reviews and a passing ledger measure the page")
            check(rec["reviews"][0]["confirmed"] == {"S1": 0, "S2": 1, "S3": 1}, "confirmed counts come from the findings and the lead rulings")
            check(rec["reviews"][1]["seeds"] == {"planted": 10, "caught": 9}, "seed counts come from the key and the findings")
            nums = mc.measured_numbers(rec)
            check(nums["seedsPlanted"] == 30 and nums["cleanReviewsOfFinalCandidate"] == 2, "published numbers count plants and valid clean reviews")
            check("chancePlantedStyleErrorSurvivesAllCleanReviews" not in nums, "no survival probability is published (outside audit 2026-12-16)")

            r = copy.deepcopy(rec)
            r["reviews"][1]["seeds"]["caught"] = 10
            check(state(r) == "INVALID", "a typed seed count that the evidence does not give is refused")
            r = copy.deepcopy(rec)
            r["reviews"][0]["confirmed"]["S2"] = 0
            check(state(r) == "INVALID", "a typed confirmed count that the evidence does not give is refused")
            r = copy.deepcopy(rec)
            r["reviews"].append({"reviewId": "ghost", "contextId": "g", "role": "confirmation", "candidateFingerprint": rec["candidateFingerprint"],
                                 "seeds": {"planted": 10, "caught": 10}, "confirmed": {"S1": 0, "S2": 0, "S3": 0}, "evidence": {}})
            check(state(r) == "INVALID", "a review with no findings file is refused")
            r = copy.deepcopy(rec)
            r["reviews"][2]["contextId"] = "a-c1"
            check(state(r) == "INVALID", "two reviews may not share a context")
            r = copy.deepcopy(rec)
            r["candidateFingerprint"] = "tampered"
            check(state(r) == "INVALID", "fingerprint must be the digest of the layers")
            r = copy.deepcopy(rec)
            r["reviews"] = [x for x in r["reviews"] if x["reviewId"] != "c2"]
            check(state(r) == "INCOMPLETE", "one clean review is not enough")
            r = copy.deepcopy(rec)
            r["reviews"][1]["candidateFingerprint"] = "old"
            check(state(r) == "INCOMPLETE", "a clean review of an earlier version does not count")
            r = copy.deepcopy(rec)
            r["reviews"] = [x for x in r["reviews"] if x["role"] != "ledger"]
            check(state(r) == "INCOMPLETE", "no ledger, no measurement")
            r = copy.deepcopy(rec)
            r["openFindings"]["S2"] = 1
            check(state(r) == "INCOMPLETE", "an open S2 blocks")
            r = copy.deepcopy(rec)
            for i, x in enumerate(r["reviews"]):
                x["candidateFingerprint"] = x["candidateFingerprint"] if i else "v0"
            r["reviews"][1]["candidateFingerprint"] = "v1"
            check(state(r) == "INCOMPLETE", "sanity: moved review leaves one clean review")
            mc._dump({"reviews": {}}, str(mc.evidence_dir("demo", "2a") / "adjudication.json"))
            check(state(rec) == "INVALID", "changing the lead rulings after the record was assembled is refused")

            meta = evidence(root, catch={"c1": 5})
            rec, _ = mc.build_record("demo", "2a", meta)
            check(state(rec) == "INCOMPLETE", "a review that missed planted errors does not count")
            check(mc.measured_numbers(rec)["cleanReviewsOfFinalCandidate"] == 1, "a reviewer who failed the planted-error test is not a clean review")

            ev = mc.evidence_dir("demo", "2a")
            meta = evidence(root)
            f = mc._load(str(ev / "c1.findings.json"))
            f["findings"].append({"id": "R9", "severity": "S1", "paths": ["sugyot[0].argumentFlow[1].text"], "problem": "real"})
            mc._dump(f, str(ev / "c1.findings.json"))
            _, problems = mc.build_record("demo", "2a", meta)
            check(any("no lead ruling" in x for x in problems), "a reviewer S1 that is not a planted error needs a written ruling")
            meta = evidence(root, rulings={"c1": {"R9": {"verdict": "CONFIRMED", "reason": "The page does say two things here."}}})
            mc._dump(f, str(ev / "c1.findings.json"))
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and state(rec) == "INCOMPLETE", "a confirmed S1 on the final page blocks")
            meta = evidence(root, rulings={"c1": {"R9": {"verdict": "REJECTED", "reason": "short"}}})
            mc._dump(f, str(ev / "c1.findings.json"))
            check(any("reason" in x for x in mc.build_record("demo", "2a", meta)[1]), "a ruling needs a real reason")

            meta = evidence(root)
            key = mc._load(str(ev / "c1.key.json"))
            catch_all = {"reviewId": "c1", "pageReading": "x", "findings": [
                {"id": "F1", "severity": "S1", "paths": [s["paths"][0] for s in key["seeds"]], "problem": "everything is wrong"}]}
            check(mc.score_seeds(key, catch_all)["caught"] == 0 and mc.score_seeds(key, catch_all)["catchAllFindingIds"] == ["F1"],
                  "one finding spread over every planted error catches none")
            check(abs(mc.wilson_lower(87, 90) - 0.92) < 0.02, "one-sided lower bound")

            meta = evidence(root)
            rec, _ = mc.build_record("demo", "2a", meta)
            r = copy.deepcopy(rec)
            r["withdrawn"] = {"date": "2026-12-11", "reason": "The final reviews cannot be bound to this exact page."}
            check(state(r) == "WITHDRAWN", "a withdrawn record no longer measures the page")
            r["withdrawn"] = {"date": "2026-12-11", "reason": "short"}
            check(state(r) == "INVALID", "a withdrawal needs a real reason")
    finally:
        mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.STANDARD_VERSION, mc.legacy_pinned = saved


def test_stock_ledger() -> None:
    def topic(n_quotes: int, n_claims: int) -> dict:
        return {"topics": [{"sugyaId": "t1", "entries": [
            {"path": f"f{i}", "claims": [{"claim": f"claim number {i % n_claims}", "hebrew": {"src": "g", "lines": 1, "quote": "מלה " + "א" * (1 + i % n_quotes)}}]}
            for i in range(20)]}]}

    check(mc._stock_problems(topic(20, 20)) == [], "a ledger with its own quote and claim per field passes")
    check(any("same quote" in x for x in mc._stock_problems(topic(1, 20))), "one quote for every field is a stock answer")
    check(any("same claim text" in x for x in mc._stock_problems(topic(20, 1))), "one claim text for every field is a stock answer")
    notes = {"topics": [{"sugyaId": "t1", "entries": [{"path": f"m{i}", "class": "METADATA", "note": "stock note twelve chars"} for i in range(6)]}]}
    check(any("metadata note" in x for x in mc._stock_problems(notes)), "one note for every metadata field is a stock answer")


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
    printed = "כדתנן (תמיד פ\"ו משנה א)"
    check(cl.lint_daf("2a", {"rashiLines": [{"he": printed, "en": "as we learned (Mishnah Tamid 6:1)"}], "sugyot": []}) == [],
          "a chapter and mishnah that Rashi's own line prints is a translation, not an added number")
    for en in ("as we learned (Mishnah Tamid 6:2)", "as we learned (Mishnah Tamid 6:1), as written (Numbers 8:3)"):
        check(len(cl.lint_daf("2a", {"rashiLines": [{"he": printed, "en": en}], "sugyot": []})) == 1, "any other number is still flagged")
    check(len(cl.lint_daf("2a", {"rashiLines": [{"he": "(במדבר ח)", "en": "(Numbers 8:2)"}], "sugyot": []})) == 1,
          "a verse number added to a printed chapter is still flagged")
    # Chapter and mishna both printed in the Hebrew: translated, not added (Yoma 41b Rashi 68, 58a Rashi 24).
    for he, en in (('במסכת פרה (פ"ג משנה יא) תנן', "in tractate Parah (3:11)"), ('(פרה פ"ו מ"ג) המקדש', "(Parah 6:3): if one")):
        check(cl.lint_daf("2a", {"rashiLines": [{"he": he, "en": en}], "sugyot": []}) == [], "a printed Mishnah reference needs no brackets")
    for he, en in (('במסכת פרה (פ"ג משנה יא) תנן', "in tractate Parah (3:12)"), ("(נחמיה ג) :", "(Nehemiah 3:8)"), ('במסכת פרה (פ"ג) תנן', "in Parah (3:11)")):
        check(len(cl.lint_daf("2a", {"rashiLines": [{"he": he, "en": en}], "sugyot": []})) == 1, "a number the Hebrew does not print is still flagged")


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


def test_review_bound_to_page() -> None:
    """Re-review 2026-12-11: a review counts for the final page only if its
    packet was built from exactly that page. 8b's first record counted a
    review whose packet came from another version and was withdrawn for it.
    That review's row, relabelled as a review of the page the current record
    measures, must be refused. The check needs a record of the live page, so
    it is skipped while 8b is being measured again."""
    import json as _json
    p = mc.assurance_dir("yoma") / "8b.json"
    old_p = mc.evidence_dir("yoma", "8b") / "record-withdrawn-2026-12-11.json"
    if not (p.exists() and old_p.exists()):
        return
    rec = _json.loads(p.read_text(encoding="utf-8"))
    rec.pop("withdrawn", None)
    if rec.get("candidateFingerprint") != mc.candidate_fingerprint("yoma", "8b"):
        return
    old = _json.loads(old_p.read_text(encoding="utf-8"))
    row = dict(next(r for r in old["reviews"] if r["reviewId"] == "mc1-8b-c1"), candidateFingerprint=rec["candidateFingerprint"])
    rec["reviews"] = [r for r in rec["reviews"] if r["reviewId"] != "mc1-8b-c1"] + [row]
    saved = mc.legacy_pinned
    mc.legacy_pinned = lambda module, r: True  # type: ignore[assignment]
    try:
        state, problems = mc.validate_record("yoma", rec)
    finally:
        mc.legacy_pinned = saved
    check(state == "INVALID" and any("different page" in x or "different packets" in x for x in problems),
          "a review whose packet was built from another version of the page is refused")


def test_stale_record_fails_validate() -> None:
    """Pipeline review 2026-12-11: a measured page whose content changed (STALE)
    used the one pending slot and validate still exited 0."""
    import contextlib
    import io
    import sys as _sys
    module = "yoma"
    d = mc.assurance_dir(module)
    if not d.exists() or not list(d.glob("*.json")):
        return
    victim = sorted(d.glob("*.json"))[0].stem
    orig, argv = mc.validate_record, _sys.argv
    def fake(mod, rec, live=True, details=None):
        if rec.get("daf") == victim:
            return "STALE", ["layers changed since measurement: rashiEn"]
        return orig(mod, rec, live, details)
    try:
        mc.validate_record = fake
        _sys.argv = ["measured_cert.py", "validate", "--module", module]
        with contextlib.redirect_stdout(io.StringIO()):
            rc_stale = mc.main()
        mc.validate_record = orig
        with contextlib.redirect_stdout(io.StringIO()):
            rc_clean = mc.main()
    finally:
        mc.validate_record, _sys.argv = orig, argv
    check(rc_stale == 1, "a STALE measured page fails validate even without --strict")
    check(rc_clean == 0, "the unchanged records pass validate")


def test_escalation() -> None:
    """Past MAX_CANDIDATES a page needs a blind adjudicator on another model,
    and past ESCALATION_MAX_CANDIDATES it is held for the owner."""
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.ESCALATION_MAX_CANDIDATES, mc.STANDARD_VERSION, mc.legacy_pinned)
    mc.STANDARD_VERSION = "1.1"
    mc.legacy_pinned = lambda module, rec: True  # type: ignore[assignment]
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def state(rec):
                return mc.validate_record("demo", rec, live=False)

            meta = evidence(root)
            ev = mc.evidence_dir("demo", "2a")
            rec, _ = mc.build_record("demo", "2a", meta)
            check(state(rec)[0] == "MEASURED", "sanity: the synthetic page measures")
            mc.MAX_CANDIDATES = 0  # every version is now past the normal limit
            st, why = state(rec)
            check(st == "INCOMPLETE" and any("escalation" in w for w in why), "past the limit, no escalation: not measured")
            ruling = {"candidateFingerprint": rec["candidateFingerprint"], "rulings": [
                {"finding": "c1/R9", "verdict": "REJECTED", "reason": "The Hebrew on line 2 says what the write-up says."}]}
            mc._dump(ruling, str(ev / "mc1-2a-x1.json"))
            esc = {"adjudicatorId": "mc1-2a-x1", "adjudicatorModel": "model-b", "reviewerModels": ["model-a"], "file": "mc1-2a-x1.json"}
            rec2, problems = mc.build_record("demo", "2a", dict(meta, escalation=esc))
            check(problems == [] and state(rec2)[0] == "MEASURED", "a valid blind escalation lets the page past the limit")
            rec3, _ = mc.build_record("demo", "2a", dict(meta, escalation=dict(esc, adjudicatorModel="model-a")))
            check(state(rec3)[0] == "INCOMPLETE", "an adjudicator on a reviewer's model does not count")
            rec4, _ = mc.build_record("demo", "2a", dict(meta, escalation=dict(esc, adjudicatorId="x1")))
            check(state(rec4)[0] == "INCOMPLETE", "the adjudicator id must be an mc1 escalation id for this page")
            mc._dump(dict(ruling, candidateFingerprint="never-reviewed"), str(ev / "mc1-2a-x1.json"))
            rec5, _ = mc.build_record("demo", "2a", dict(meta, escalation=esc))
            check(state(rec5)[0] == "INCOMPLETE", "an escalation of a version no review saw does not count")
            mc._dump(dict(ruling, rulings=[{"finding": "c1/R9", "verdict": "REJECTED", "reason": "no"}]), str(ev / "mc1-2a-x1.json"))
            rec6, _ = mc.build_record("demo", "2a", dict(meta, escalation=esc))
            check(state(rec6)[0] == "INCOMPLETE", "every escalation ruling needs a real reason")
            mc._dump(ruling, str(ev / "mc1-2a-x1.json"))
            rec7, _ = mc.build_record("demo", "2a", dict(meta, escalation=esc))
            mc._dump(dict(ruling, rulings=ruling["rulings"] * 2), str(ev / "mc1-2a-x1.json"))
            check(state(rec7)[0] == "INCOMPLETE", "an escalation file changed after the record was assembled is refused")
            mc._dump(ruling, str(ev / "mc1-2a-x1.json"))
            mc.ESCALATION_MAX_CANDIDATES = 0
            st, why = state(rec7)
            check(st == "INCOMPLETE" and any("hard cap" in w for w in why), "past the hard cap the page is held for the owner")
            rec8, _ = mc.build_record("demo", "2a", dict(meta, escalation=esc,
                                      roundLimitWaiver="The owner approved another round on the decision card of 2026-12-16."))
            check(state(rec8)[0] == "MEASURED", "the owner's written go-ahead still lifts the hard cap")
    finally:
        (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.ESCALATION_MAX_CANDIDATES, mc.STANDARD_VERSION, mc.legacy_pinned) = saved


def test_plant_rules() -> None:
    """Plants that would not be real errors are never made (2026-12-16)."""
    p = packet()
    t = p["writeup"]["sugyot"][0]["authored"]
    t["argumentFlow"] = [
        {"id": "step-01", "type": "case", "speaker": "Gemara, citing a baraita", "text": "It is permitted."},
        {"id": "step-02", "type": "case", "speaker": "Gemara", "text": "It is overridden."},
    ]
    t["quizSeeds"] = [{"question": "Why?", "answer": "Because it is permitted.", "distractors": ["Because it is forbidden", "Because the Mishnah says so"]}]
    t["misconceptions"] = [{"misconception": "It is forbidden and the Mishnah says so.", "correction": "x"}]
    t["prerequisiteKnowledge"] = ["Background only (previous amud): the Mishnah says it is forbidden."]
    t["display"]["whats"] = "Rabbi Abahu and R. Abbahu discuss it; Rabbi Abahu says it is permitted. R. Abbahu repeats it."
    for rng in range(1, 40):
        _, key = mc.seed_packet(p, rng)
        for seed in key["seeds"]:
            for e in seed["edits"]:
                if seed["kind"] in ("polarity-flip", "layer-swap"):
                    check("distractors" not in e["path"] and ".misconception" not in e["path"]
                          and "prerequisiteKnowledge" not in e["path"], "no polarity or layer plant in a false-on-purpose or background field")
                if seed["kind"] == "speaker-swap":
                    check(False, "no speaker plant between two forms of the same speaker")
                if seed["kind"] == "coherent-name-swap":
                    check("Abahu" not in seed["note"] or "Abbahu" not in seed["note"], "no name plant between two spellings of one sage")


def test_selfcheck_paths() -> None:
    import reviewer_selfcheck as rs

    p = packet()
    ok = {"findings": [
        {"id": "F1", "layer": "rashiEn", "paths": ["rashi[2].en"], "quote": "only with difficulty"},
        {"id": "F2", "layer": "writeup", "paths": ["writeup.sugyot[0].authored.argumentFlow[1].speaker"], "quote": "Rav Sheshet"},
        {"id": "F3", "layer": "writeup", "paths": ["sugyot[0].display.whats"], "quote": "Rav Nachman says ... two things"},
        {"id": "F4", "layer": "lineRange", "paths": ["sugyot[0].lineRange"], "quote": "1-3"},
    ]}
    check(rs.path_problems(p, ok) == [], "paths in the packet's scheme, with the packet's own nesting, pass")
    zero_based = {"findings": [{"id": "F1", "layer": "rashiEn", "paths": ["rashi[1].en"], "quote": "only with difficulty"}]}
    check(rs.path_problems(p, zero_based), "a Rashi path counted from 0 instead of by n is caught by its quote")
    missing = {"findings": [{"id": "F1", "layer": "writeup", "paths": ["sugyot[3].display.whats"], "quote": "anything at all"}]}
    check(rs.path_problems(p, missing), "a path that does not exist is caught")
    seg = p["segments"][0]
    seg["enShown"] = "<b>Rav</b> Ashi <b>said:</b> It is forbidden to wash in it."
    own = lambda q: rs.owner_quote_problem(p, {"layer": "segmentEn", "paths": [f"segments[{seg['id']}].en"], "quote": q})  # noqa: E731
    check(own("Rav Ashi said: It is") is None, "an unbroken quote of the shown English passes")
    check(own("Ashi") and own("Rav Ashi ... to wash in it"), "a short or broken quote of the shown English is sent back")
    p["writeup"]["summary"] += " It is forbidden to wash in it."
    check(own("It is forbidden to wash in it"), "a quote that also stands in the write-up is sent back")
    eng = {"id": "F1", "layer": "segmentEn", "severity": "S3", "paths": ["segments[l01].en"], "hebrew": {"src": "s", "lines": "l01", "quote": "x"}}
    check(rs.segment_hebrew_problem(eng) is None, "a Sefaria English finding with its own segment's Hebrew passes")
    for heb in ({"src": "r", "lines": "3", "quote": "x"}, {"src": "s", "lines": "l02", "quote": "x"}, {"src": "g", "lines": "1", "quote": "x"}, None):
        check(rs.segment_hebrew_problem({**eng, "hebrew": heb}), f"a Sefaria English finding quoting other Hebrew is sent back ({heb})")
    key = {"seeds": [{"id": "SEED-01", "kind": "speaker-swap", "severity": "S1", "paths": ["sugyot[0].argumentFlow[1].speaker"]}]}
    found = {"findings": [{"id": "F1", "severity": "S1", "paths": ["writeup.sugyot[0].authored.argumentFlow[1].speaker"]}]}
    check(mc.score_seeds(key, found)["caught"] == 1, "a catch written with the packet's own nesting is scored")


HANDBACK = "I reviewed the page from the Hebrew, line by line, and wrote my findings file. " * 4


def _changed(seed: dict) -> str:
    """What a reviewer quotes: the planted words with a little context."""
    e = seed["edits"][0]
    a, b = str(e["after"]), str(e["before"] or "")
    pre = 0
    while pre < min(len(a), len(b)) and a[pre] == b[pre]:
        pre += 1
    suf = 0
    while suf < min(len(a), len(b)) - pre and a[-1 - suf] == b[-1 - suf]:
        suf += 1
    return a[max(0, pre - 10): len(a) - suf + 10]


BASE_IND: dict = {"adjudications": []}


def dump_ind(ind: dict) -> None:
    """Write a test's independent rulings beside the fixture's rulings on the planted catches."""
    doc = copy.deepcopy(ind)
    have = {a.get("adjudicatorId") for a in doc.get("adjudications") or []}
    doc["adjudications"] = list(doc.get("adjudications") or []) + [
        copy.deepcopy(a) for a in BASE_IND["adjudications"] if a["adjudicatorId"] not in have]
    mc._dump(doc, str(mc.independent_rulings_path("demo", "2a")))


def evidence_v12(root: Path, rulings: dict | None = None, models: tuple = ("opus", "sonnet"), extra: dict | None = None) -> dict:
    """Standard 1.2 evidence: harness agent ids, models, verbatim hand-backs,
    a ruling on every S1 or S2 finding, the lead's model named."""
    mc.assurance_dir = lambda module: root / module  # type: ignore[assignment]
    mc.layer_fingerprints = lambda module, daf: {"writeup": "a", "rashiEn": "b"}  # type: ignore[assignment]
    mc.ledger_check = lambda module, daf, ledger: []  # type: ignore[assignment]
    ev = mc.evidence_dir("demo", "2a")
    if ev.exists():
        import shutil
        shutil.rmtree(ev)
    ev.mkdir(parents=True)
    adj: dict = {"leadModel": "opus", "reviews": {}}
    mc.store_packet("demo", "2a", packet())
    for rid, rng in (("mc1-2a-c1", 2), ("mc1-2a-c2", 3)):
        _, key = mc.seed_packet(packet(), rng)
        fs = [{"id": f"F{i}", "severity": "S1", "paths": [seed["paths"][0]], "problem": "planted",
               "quote": _changed(seed)} for i, seed in enumerate(key["seeds"])]
        fs += copy.deepcopy((extra or {}).get(rid, []))
        for f in fs:
            # the findings form every 1.2 review is checked against
            f.setdefault("layer", "writeup")
            f.setdefault("rule", "S1")
            f.setdefault("hebrew", {"src": "g", "lines": 1, "quote": "רב נחמן"})
        mc._dump(key, str(ev / f"{rid}.key.json"))
        mc._dump({"reviewId": rid, "pageReading": "x", "findings": fs}, str(ev / f"{rid}.findings.json"))
        planted = set(mc.score_seeds(key, {"findings": fs})["seedFindingIds"])
        adj["reviews"][rid] = {f["id"]: {"verdict": "PLANTED", "reason": "Reports the planted error at this path."}
                               for f in fs if f["id"] in planted and f["id"].startswith("F")}
    for rid, rows in (rulings or {}).items():
        adj["reviews"].setdefault(rid, {}).update(rows)
    mc._dump(adj, str(ev / "adjudication.json"))
    # Second outside audit: every planted catch the lead rules PLANTED is also
    # ruled by an independent adjudicator on the clean text.
    planted_rows = {rid: {fid: {"verdict": "PLANTED", "reason": "Only the planted change; the clean text is right here."}
                          for fid, r in rows.items() if r.get("verdict") == "PLANTED"}
                    for rid, rows in adj["reviews"].items()}
    BASE_IND["adjudications"] = [{"adjudicatorId": "mc1-2a-i9", "adjudicatorModel": "sonnet", "agentId": "a" + "9" * 16,
                                  "rulings": {k: v for k, v in planted_rows.items() if v}}]
    (ev / "mc1-2a-i9.handback.txt").write_text(f"mc1-2a-i9: {HANDBACK}", encoding="utf-8")
    dump_ind({"adjudications": []})
    mc._dump({"topics": [{"sugyaId": "t1", "entries": [{"path": "display.title", "claims": [{"claim": "c"}]}]}]}, str(mc.ledger_path("demo", "2a")))
    (ev / "mc1-2a-l1.ledger.json").write_bytes(mc.ledger_path("demo", "2a").read_bytes())
    for rid in ("mc1-2a-c1", "mc1-2a-c2", "mc1-2a-l1"):
        (ev / f"{rid}.handback.txt").write_text(f"{rid}: {HANDBACK}", encoding="utf-8")
    return {"reviews": [
        {"reviewId": "mc1-2a-c1", "agentId": "a" + "1" * 16, "reviewerModel": models[0], "role": "confirmation"},
        {"reviewId": "mc1-2a-c2", "agentId": "a" + "2" * 16, "reviewerModel": models[1], "role": "confirmation"},
        {"reviewId": "mc1-2a-l1", "agentId": "a" + "3" * 16, "reviewerModel": "sonnet", "role": "ledger"},
    ], "limitations": []}


def test_v12() -> None:
    """Standard 1.2 (outside audit 2026-12-16 and the 11a to 15b real-error benchmark)."""
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.MAX_CONFIRMATIONS_PER_CANDIDATE)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def st(rec):
                return mc.validate_record("demo", rec, live=False)

            meta = evidence_v12(root)
            ev = mc.evidence_dir("demo", "2a")
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and st(rec)[0] == "MEASURED", f"1.2 sanity: a complete record measures {problems} {st(rec)}")
            check(rec["standardVersion"] == "1.2" and rec["reviews"][0]["contextId"] == "a" + "1" * 16, "1.2 records bind the context to the agent id")

            # provenance
            (ev / "mc1-2a-c1.handback.txt").unlink()
            check(mc.build_record("demo", "2a", meta)[1], "a review without its verbatim hand-back is refused")
            (ev / "mc1-2a-c1.handback.txt").write_text(f"mc1-2a-c1: {HANDBACK}", encoding="utf-8")
            m = copy.deepcopy(meta)
            m["reviews"][1]["agentId"] = m["reviews"][0]["agentId"]
            check(st(mc.build_record("demo", "2a", m)[0])[0] == "INVALID", "two reviews from one session are refused")
            m = copy.deepcopy(meta)
            m["reviews"][0]["agentId"] = "isolated-folder-c1"
            check(st(mc.build_record("demo", "2a", m)[0])[0] == "INVALID", "a made-up context label is not an agent id")
            r = copy.deepcopy(rec)
            del r["reviews"][0]["reviewerModel"]
            check(st(r)[0] == "INVALID", "every review names its model")
            rec2, _ = mc.build_record("demo", "2a", evidence_v12(root, models=("opus", "opus")))
            st2 = st(rec2)
            check(st2[0] == "INCOMPLETE" and any("two different models" in x for x in st2[1]), "two clean reviews on one model are not enough")

            # every committed review is in the record
            meta = evidence_v12(root)
            rec, _ = mc.build_record("demo", "2a", meta)
            mc._dump({"reviewId": "mc1-2a-c9", "findings": []}, str(ev / "mc1-2a-c9.findings.json"))
            check(st(rec)[0] == "INVALID", "a committed review left out of the record is refused")
            (ev / "mc1-2a-c9.findings.json").unlink()

            # a version cannot drop out of the count
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            mc._dump(dict(key, cleanPacketDigest="an-earlier-version"), str(ev / "mc1-2a-c1.key.json"))
            rec, _ = mc.build_record("demo", "2a", meta)
            mc.MAX_CANDIDATES = 1
            check(st(rec)[0] != "MEASURED", "versions are counted from every committed key, not only the record's candidates")
            mc.MAX_CANDIDATES = saved[3]

            # reviewers are not replaced without limit
            meta = evidence_v12(root)
            rec, _ = mc.build_record("demo", "2a", meta)
            mc.MAX_CONFIRMATIONS_PER_CANDIDATE = 1
            check(st(rec)[0] == "INCOMPLETE", "more confirmation reviews of one version than the limit hold the page")
            mc.MAX_CONFIRMATIONS_PER_CANDIDATE = saved[4]

            # waiver
            r = copy.deepcopy(rec)
            r["roundLimitWaiver"] = "The owner approved another round on the decision card of 2026-12-16."
            check(st(r)[0] == "INCOMPLETE", "a 1.2 waiver must name the owner's decision")
            r["roundLimitWaiver"] = {"ownerDecision": "cmsg_01ABCDEFGHIJKLMN", "date": "2026-12-17", "reason": "Owner chose one more round on the decision card."}
            check(st(r)[0] == "MEASURED", "a waiver naming the owner's decision is accepted")

            # every S1 or S2 finding gets a ruling, planted match or not
            meta = evidence_v12(root)
            adj = mc._load(str(ev / "adjudication.json"))
            adj["reviews"]["mc1-2a-c1"].pop("F0")
            mc._dump(adj, str(ev / "adjudication.json"))
            check(any("matches a planted error and has no lead ruling" in x for x in mc.build_record("demo", "2a", meta)[1]),
                  "a planted-match S1 finding needs a ruling")
            # a finding about clean text cannot be dismissed as PLANTED alone
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            # A plant whose old wording stands nowhere in the seeded text.
            sd0 = next(x for x in key["seeds"] if x["kind"] == "layer-swap")
            path0 = sd0["paths"][0]
            real = [{"id": "R1", "severity": "S1", "paths": [path0], "problem": "The speaker is wrong",
                     "quote": str(sd0["edits"][0]["before"])}]
            meta = evidence_v12(root, extra={"mc1-2a-c1": real},
                                rulings={"mc1-2a-c1": {"R1": {"verdict": "PLANTED", "reason": "Reports the planted error at this path."}}})
            check(any("independent adjudicator" in x or "only for a finding" in x for x in mc.build_record("demo", "2a", meta)[1]),
                  "a finding quoting only clean text cannot be called PLANTED by the lead")
            meta = evidence_v12(root, extra={"mc1-2a-c1": real},
                                rulings={"mc1-2a-c1": {"R1": {"verdict": "CONFIRMED", "severity": "S1", "reason": "The clean page has this error too."}}})
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and st(rec)[0] == "INCOMPLETE", "a real error reported through a planted path blocks the page")

            # the lead cannot take an S1 or S2 off the page alone
            real = [{"id": "R2", "severity": "S2", "paths": ["sugyot[0].learning.ahaMoment"], "problem": "Layer wrong", "quote": "quoted by"}]
            for verdict, sev in (("REJECTED", None), ("SPILLOVER", None), ("CONFIRMED", "S3")):
                ruling = {"verdict": verdict, "reason": "The Hebrew on line 2 supports the write-up here."}
                if sev:
                    ruling["severity"] = sev
                meta = evidence_v12(root, extra={"mc1-2a-c2": real}, rulings={"mc1-2a-c2": {"R2": ruling}})
                check(any("independent adjudicator" in x for x in mc.build_record("demo", "2a", meta)[1]),
                      f"the lead's {verdict} {sev or ''} of a reviewer S2 needs an independent ruling")
            ind = {"adjudications": [{"adjudicatorId": "mc1-2a-i1", "adjudicatorModel": "sonnet", "agentId": "a" + "4" * 16,
                                      "rulings": {"mc1-2a-c2": {"R2": {"verdict": "REJECTED", "reason": "Line 2 does say the Mishnah is quoted."}}}}]}
            dump_ind(ind)
            (ev / "mc1-2a-i1.handback.txt").write_text(f"mc1-2a-i1: {HANDBACK}", encoding="utf-8")
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and st(rec)[0] == "MEASURED", "an independent rejection on another model clears the finding")
            ind["adjudications"][0]["rulings"]["mc1-2a-c2"]["R2"] = {"verdict": "CONFIRMED", "severity": "S2", "reason": "The layer is wrong, Rashi says this."}
            dump_ind(ind)
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and st(rec)[0] == "INCOMPLETE", "the independent ruling, not the lead's, decides")
            ind["adjudications"][0]["adjudicatorModel"] = "opus"
            dump_ind(ind)
            check(any("differ from the lead" in x for x in mc.build_record("demo", "2a", meta)[1]),
                  "an independent adjudicator on the lead's model is refused")
            ind["adjudications"][0]["adjudicatorModel"] = "sonnet"
            dump_ind(ind)
            rec, _ = mc.build_record("demo", "2a", meta)
            ind["adjudications"][0]["rulings"]["mc1-2a-c2"]["R2"]["verdict"] = "REJECTED"
            dump_ind(ind)
            check(st(rec)[0] == "INVALID", "independent rulings changed after the record was assembled are refused")
    finally:
        (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.MAX_CONFIRMATIONS_PER_CANDIDATE) = saved


def test_neighbour_correction() -> None:
    """A letter corrected on the next amud changes the packet and not the
    page's own layers. The page can be measured again, by two new reviews of
    the new packet, and only then (24b, 2026-12-22)."""
    import tempfile

    names = ("assurance_dir", "layer_fingerprints", "ledger_check", "build_packet", "registry_problems", "load_built_content")
    saved = {n: getattr(mc, n) for n in names}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            def add(meta: dict, new: dict, ids: tuple) -> dict:
                """Two more reviews of the same page, from the packet `new`."""
                ev = mc.evidence_dir("demo", "2a")
                mc.store_packet("demo", "2a", new)
                adj, ind = mc._load(str(ev / "adjudication.json")), mc._load(str(ev / "independent-rulings.json"))
                meta = copy.deepcopy(meta)
                at = max(i for i, r in enumerate(meta["reviews"]) if r["role"] == "confirmation") + 1
                for n, (rid, model) in enumerate(zip(ids, ("opus", "sonnet"))):
                    old = f"mc1-2a-c{n + 1}"
                    _, key = mc.seed_packet(new, n + 2)
                    mc._dump(key, str(ev / f"{rid}.key.json"))
                    mc._dump(dict(mc._load(str(ev / f"{old}.findings.json")), reviewId=rid), str(ev / f"{rid}.findings.json"))
                    agent = "a" + "bc"[n] * 16
                    (ev / f"{rid}.handback.txt").write_text(f"{rid}: {HANDBACK} again", encoding="utf-8")
                    adj["reviews"][rid] = copy.deepcopy(adj["reviews"][old])
                    for a in ind["adjudications"]:
                        if old in a["rulings"]:
                            a["rulings"][rid] = copy.deepcopy(a["rulings"][old])
                    row = dict(next(r for r in meta["reviews"] if r["reviewId"] == old), reviewId=rid, agentId=agent, reviewerModel=model)
                    if "contextId" in row:
                        row["contextId"] = agent
                    meta["reviews"].insert(at + n, row)
                mc._dump(adj, str(ev / "adjudication.json"))
                mc._dump(ind, str(ev / "independent-rulings.json"))
                return meta

            def state(meta: dict, live: dict | None = None) -> tuple:
                rec, probs = mc.build_record("demo", "2a", meta)
                if probs:
                    return "INVALID", probs
                if live is None:
                    return mc.validate_record("demo", rec, live=False)
                mc.build_packet = lambda module, daf: live  # type: ignore[assignment]
                mc.registry_problems = lambda module, daf, details=None: []  # type: ignore[assignment]
                mc.load_built_content = lambda module: {"dc": {"2a": {}}}  # type: ignore[assignment]
                return mc.validate_record("demo", rec, live=True)

            new = packet()
            new["context"] = dict(new.get("context") or {}, nextAmudFirstRashiLines=["a corrected line"])
            base = evidence_v12(Path(tmp))
            check(state(base, new)[0] == "INVALID", "a page whose neighbour changed is not measured by its old reviews")
            before = len(mc.committed_versions("demo", "2a"))
            meta = add(base, new, ("mc1-2a-c3", "mc1-2a-c4"))
            check(len(mc.committed_packet_digests("demo", "2a")) > before and len(mc.committed_versions("demo", "2a")) == before,
                  "the same page with other neighbour lines is not one more version")
            check(state(meta) == ("MEASURED", []) and state(meta, new) == ("MEASURED", []),
                  f"two new reviews of the new packet measure it again {state(meta, new)}")
            check(state(meta, packet())[0] == "INVALID", "the new reviews must be of the packet the live page builds")
            one = copy.deepcopy(meta)
            one["reviews"] = [r for r in one["reviews"] if r["reviewId"] != "mc1-2a-c4"]
            check(state(one, new)[0] != "MEASURED", "one new review and one old review are not two clean final reviews")

            other = packet()
            other["writeup"]["summary"] = "a different page"
            meta = add(evidence_v12(Path(tmp)), other, ("mc1-2a-c3", "mc1-2a-c4"))
            check(state(meta)[0] == "INVALID", "packets that differ in the page itself still cannot share a version label")
            check(len(mc.committed_versions("demo", "2a")) == before + 1, "a packet with another page text is one more version")

            meta = add(evidence_v12(Path(tmp)), new, ("mc1-2a-c3", "mc1-2a-c4"))
            mc.packet_path("demo", "2a", mc.digest(packet())).unlink()
            check(state(meta)[0] == "INVALID", "without both stored packets nothing shows that only the neighbour changed")
            check(len(mc.committed_versions("demo", "2a")) == before + 1, "a packet that is not stored counts as a version by itself")
    finally:
        for n, f in saved.items():
            setattr(mc, n, f)


def test_v12_redteam() -> None:
    """Loopholes a blind red-team on another model found in the first 1.2 code (2026-12-17)."""
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.MAX_CONFIRMATIONS_PER_CANDIDATE)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def st(rec):
                return mc.validate_record("demo", rec, live=False)

            meta = evidence_v12(root)
            ev = mc.evidence_dir("demo", "2a")
            rec, _ = mc.build_record("demo", "2a", meta)
            check(st(rec)[0] == "MEASURED", "red-team sanity")

            # G1: standardVersion cannot be lowered to escape the 1.2 rules
            for v in ("1.1", "1.x", "1"):
                r = copy.deepcopy(rec)
                r["standardVersion"] = v
                check(st(r)[0] == "INVALID", f"standardVersion {v!r} on an unpinned record is refused")

            # G2: reviews of one packet cannot carry different version labels
            m = copy.deepcopy(meta)
            m["reviews"][1]["candidateFingerprint"] = "fake-label"
            check(st(mc.build_record("demo", "2a", m)[0])[0] == "INVALID", "a review of the final packet relabelled as another version is refused")

            # G4: severity spellings
            for sev in ("S1 ", "s1", None):
                extra = {"mc1-2a-c2": [{"id": "R7", "severity": sev, "paths": ["sugyot[0].display.title"], "quote": "Rav Nachman"}]}
                check(mc.build_record("demo", "2a", evidence_v12(root, extra=extra))[1] != [], f"severity {sev!r} is refused, not counted as S3")
            dup = {"mc1-2a-c2": [{"id": "F0", "severity": "S3", "paths": ["sugyot[0].display.title"]}]}
            check(any("twice" in x for x in mc.build_record("demo", "2a", evidence_v12(root, extra=dup))[1]), "a finding id used twice is refused")

            # G5: model aliases are one model; an adjudicator is not a reviewer
            rec2, _ = mc.build_record("demo", "2a", evidence_v12(root, models=("opus", "claude-opus-4-1")))
            check(st(rec2)[0] == "INCOMPLETE", "two spellings of one model are one model")
            rec2, _ = mc.build_record("demo", "2a", evidence_v12(root, models=("opus", "opus\\u200b")))
            check(st(rec2)[0] == "INCOMPLETE", "a hidden character does not make a second model")
            real = [{"id": "R2", "severity": "S2", "paths": ["sugyot[0].learning.ahaMoment"], "problem": "Layer wrong", "quote": "quoted by"}]
            meta = evidence_v12(root, extra={"mc1-2a-c2": real},
                                rulings={"mc1-2a-c2": {"R2": {"verdict": "REJECTED", "reason": "The Hebrew on line 2 supports the write-up."}}})
            ind = {"adjudications": [{"adjudicatorId": "mc1-2a-i1", "adjudicatorModel": "claude-opus-4", "agentId": "a" + "4" * 16,
                                      "rulings": {"mc1-2a-c2": {"R2": {"verdict": "REJECTED", "reason": "Line 2 does say the Mishnah is quoted."}}}}]}
            dump_ind(ind)
            (ev / "mc1-2a-i1.handback.txt").write_text(f"mc1-2a-i1: {HANDBACK}", encoding="utf-8")
            check(mc.build_record("demo", "2a", meta)[1] != [], "an adjudicator on another spelling of the lead's model is refused")
            ind["adjudications"][0].update(adjudicatorModel="sonnet", agentId="a" + "2" * 16)
            dump_ind(ind)
            rec3, probs = mc.build_record("demo", "2a", meta)
            check(st(rec3)[0] == "INVALID", "an adjudicator that shares a reviewer's session is refused")

            # G6: one independent ruling per finding
            ind["adjudications"][0]["agentId"] = "a" + "4" * 16
            ind["adjudications"].append({"adjudicatorId": "mc1-2a-i2", "adjudicatorModel": "haiku", "agentId": "a" + "5" * 16,
                                         "rulings": {"mc1-2a-c2": {"R2": {"verdict": "CONFIRMED", "severity": "S2", "reason": "Rashi on line 2 says otherwise."}}}})
            dump_ind(ind)
            (ev / "mc1-2a-i2.handback.txt").write_text(f"mc1-2a-i2: {HANDBACK}", encoding="utf-8")
            check(any("already ruled" in x for x in mc.build_record("demo", "2a", meta)[1]), "a second independent ruling cannot override the first")

            # G7: a finding that quotes a plant and clean text cannot be ruled PLANTED alone
            meta = evidence_v12(root)
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            seed = key["seeds"][0]
            combo = {"id": "R3", "severity": "S1", "paths": [seed["paths"][0], "summary"],
                     "quote": str(seed["edits"][0]["after"]) + " ... the summary is wrong too"}
            check(not mc.reports_plant(combo, key), "a finding that also names an unplanted path is not only about the plant")
            combo2 = dict(combo, paths=[seed["paths"][0]], quote=str(seed["edits"][0]["after"]) + " ... It is overridden")
            check(not mc.reports_plant(combo2, key), "a finding that also quotes clean text is not only about the plant")
            check(mc.reports_plant(dict(combo, paths=[seed["paths"][0]], quote=str(seed["edits"][0]["after"])), key),
                  "a finding quoting only planted text is about the plant")

            # G10: hand-backs are each session's own text
            meta = evidence_v12(root)
            (ev / "mc1-2a-c2.handback.txt").write_text((ev / "mc1-2a-c1.handback.txt").read_text(encoding="utf-8") + " mc1-2a-c2", encoding="utf-8")
            rec4, _ = mc.build_record("demo", "2a", meta)
            check(st(rec4)[0] == "MEASURED", "different hand-backs pass")
            (ev / "mc1-2a-c2.handback.txt").write_text((ev / "mc1-2a-c1.handback.txt").read_text(encoding="utf-8"), encoding="utf-8")
            check(mc.build_record("demo", "2a", meta)[1] != [] or st(mc.build_record("demo", "2a", meta)[0])[0] == "INVALID",
                  "a hand-back copied from another review is refused")

            # G3: escalation under 1.2 needs a real session, takes models from
            # the reviews, and rules on exactly the open findings of its version
            meta = evidence_v12(root)
            old_packet = packet()
            old_packet["writeup"]["summary"] = "an earlier summary"
            mc.store_packet("demo", "2a", old_packet)
            _, k_old = mc.seed_packet(old_packet, 5)
            mc._dump(k_old, str(ev / "mc1-2a-d1.key.json"))
            mc._dump({"reviewId": "mc1-2a-d1", "pageReading": "x", "findings": [
                {"id": "R2", "severity": "S2", "paths": ["sugyot[0].display.title"], "problem": "Title wrong", "quote": "Rav Nachman",
                 "layer": "writeup", "rule": "S2", "hebrew": {"src": "g", "lines": 1, "quote": "רב נחמן"}}]},
                str(ev / "mc1-2a-d1.findings.json"))
            (ev / "mc1-2a-d1.handback.txt").write_text(f"mc1-2a-d1: {HANDBACK} old version", encoding="utf-8")
            adj = mc._load(str(ev / "adjudication.json"))
            adj["reviews"]["mc1-2a-d1"] = {"R2": {"verdict": "CONFIRMED", "severity": "S2", "reason": "Rashi on line 2 says the layer is wrong."}}
            mc._dump(adj, str(ev / "adjudication.json"))
            meta["reviews"].insert(0, {"reviewId": "mc1-2a-d1", "agentId": "a" + "7" * 16, "reviewerModel": "haiku",
                                       "role": "discovery", "candidateFingerprint": "v-old"})
            rec, probs = mc.build_record("demo", "2a", meta)
            check(probs == [] and st(rec)[0] == "MEASURED", f"escalation sanity {probs} {st(rec)}")
            m2 = copy.deepcopy(meta)
            m2["reviews"][0] = {"reviewId": "mc1-2a-d1", "role": "discovery", "candidateFingerprint": "v-old",
                                "provenance": "not-recorded", "provenanceNote": "Discovery review made before standard 1.2 kept agent ids."}
            (ev / "mc1-2a-d1.handback.txt").unlink()
            r_np, probs = mc.build_record("demo", "2a", m2)
            check(probs == [] and st(r_np)[0] == "MEASURED", f"an earlier-version discovery review may lack recorded provenance {st(r_np)}")
            m3 = copy.deepcopy(meta)
            m3["reviews"][1] = dict(m3["reviews"][1], provenance="not-recorded", provenanceNote="x" * 40)
            check(st(mc.build_record("demo", "2a", m3)[0])[0] != "MEASURED", "a final-page review must have recorded provenance")
            (ev / "mc1-2a-d1.handback.txt").write_text(f"mc1-2a-d1: {HANDBACK} old version", encoding="utf-8")
            mc.MAX_CANDIDATES = 1
            esc_doc = {"candidateFingerprint": "v-old", "rulings": [
                {"finding": "mc1-2a-d1/R2", "verdict": "CONFIRMED", "severity": "S2", "reason": "Rashi on line 2 says the layer is wrong."}]}
            mc._dump(esc_doc, str(ev / "mc1-2a-x1.json"))
            esc = {"adjudicatorId": "mc1-2a-x1", "adjudicatorModel": "fable", "reviewerModels": ["none"], "file": "mc1-2a-x1.json"}
            r5, _ = mc.build_record("demo", "2a", dict(meta, escalation=esc))
            check(st(r5)[0] != "MEASURED", "an escalation with no agent id or hand-back does not count")
            (ev / "mc1-2a-x1.handback.txt").write_text(f"mc1-2a-x1: {HANDBACK} escalation", encoding="utf-8")
            r6, _ = mc.build_record("demo", "2a", dict(meta, escalation=dict(esc, agentId="a" + "6" * 16)))
            check(st(r6)[0] == "MEASURED", f"a real escalation on a model no reviewer used lets the page past the limit {st(r6)}")
            import json as _json

            # The same finding rated S3 by the reviewer and raised to S2 by an
            # independent adjudicator is open too, and must be ruled on.
            kept = {n: (ev / n).read_text(encoding="utf-8") if (ev / n).exists() else None
                     for n in ("mc1-2a-d1.findings.json", "adjudication.json", "independent-rulings.json", "mc1-2a-i77.handback.txt")}
            low = _json.loads(kept["mc1-2a-d1.findings.json"])
            low["findings"][0]["severity"] = "S3"
            mc._dump(low, str(ev / "mc1-2a-d1.findings.json"))
            adj_low = _json.loads(kept["adjudication.json"])
            adj_low["reviews"]["mc1-2a-d1"]["R2"]["severity"] = "S3"
            mc._dump(adj_low, str(ev / "adjudication.json"))
            ind_doc = _json.loads(kept["independent-rulings.json"]) if kept["independent-rulings.json"] else {"adjudications": []}
            for sev, want in (("S2", "MEASURED"), ("S3", "INCOMPLETE")):
                doc9 = copy.deepcopy(ind_doc)
                doc9["adjudications"].append({"adjudicatorId": "mc1-2a-i77", "adjudicatorModel": "sonnet", "agentId": "a" + "c" * 16, "rulings": {
                    "mc1-2a-d1": {"R2": {"verdict": "CONFIRMED", "severity": sev, "reason": "Rashi on line 2 says the layer is wrong."}}}})
                mc._dump(doc9, str(ev / "independent-rulings.json"))
                (ev / "mc1-2a-i77.handback.txt").write_text(f"mc1-2a-i77: {HANDBACK} raised", encoding="utf-8")
                r6b, _ = mc.build_record("demo", "2a", dict(meta, escalation=dict(esc, agentId="a" + "6" * 16)))
                check(st(r6b)[0] == want, f"escalation of a finding an adjudicator put at {sev} {st(r6b)}")
            mc._dump(dict(esc_doc, rulings=[]), str(ev / "mc1-2a-x1.json"))
            mc._dump(_json.loads(_json.dumps(doc9).replace('"severity": "S3"', '"severity": "S2"')), str(ev / "independent-rulings.json"))
            r6c, _ = mc.build_record("demo", "2a", dict(meta, escalation=dict(esc, agentId="a" + "6" * 16)))
            check(any("unruled" in x for x in st(r6c)[1]), "a raised finding left out of the escalation is named")
            mc._dump(esc_doc, str(ev / "mc1-2a-x1.json"))
            for n, text in kept.items():
                if text is None:
                    (ev / n).unlink(missing_ok=True)
                else:
                    (ev / n).write_text(text, encoding="utf-8")
            r7, _ = mc.build_record("demo", "2a", dict(meta, escalation=dict(esc, agentId="a" + "6" * 16, adjudicatorModel="Sonnet-4")))
            check(st(r7)[0] != "MEASURED", "the reviewers' models come from the reviews, not from a typed list")
            mc._dump(dict(esc_doc, rulings=[dict(esc_doc["rulings"][0], finding="mc1-2a-d1/R99")]), str(ev / "mc1-2a-x1.json"))
            r8, _ = mc.build_record("demo", "2a", dict(meta, escalation=dict(esc, agentId="a" + "6" * 16)))
            check(st(r8)[0] != "MEASURED", "an escalation that rules on a made-up finding and skips the open one does not count")
            # A defect of an earlier ledger draft that an independent
            # adjudicator raised is open too, but only when the filed draft
            # records it on the escalated version (Yoma 64b, 2026-12-30).
            draft = {"candidateFingerprint": esc_doc["candidateFingerprint"], "topics": [{"sugyaId": "t1", "entries": [{"path": "p", "defect": "S3: x"}]}]}
            dfile, lkey = ev / "earlier-ledger-mc1-2a-l1.json", {"mc1-2a-l1/t1|p"}
            iold = (ev / "independent-rulings.json").read_text(encoding="utf-8")

            def opened(d: dict, sev: str = "S2", sha: str = "") -> tuple:
                mc._dump(d, str(dfile))
                mc._dump({"adjudications": [{"adjudicatorId": "mc1-2a-i78", "earlierLedgerDraftRulings": {
                    "ledgerId": "mc1-2a-l1", "file": dfile.name, "sha256": sha or mc.file_sha256(dfile),
                    "rulings": {"t1|p": {"verdict": "CONFIRMED", "severity": sev, "reason": "x"}}}}]}, str(ev / "independent-rulings.json"))
                probs: list = []
                return mc.earlier_ledger_open("demo", "2a", esc_doc["candidateFingerprint"], probs), probs
            check(opened(draft) == (lkey, []), "a raised defect of the escalated version's ledger draft is open")
            check(opened(draft, "S3")[0] == set(), "a ledger defect left at S3 is not open")
            check(opened(dict(draft, candidateFingerprint="0" * 64))[0] == set(), "a draft of another version opens nothing")
            check(opened(dict(draft, topics=[]))[0] == set(), "a ruling on a defect the draft does not record opens nothing")
            check(opened(draft, sha="0" * 64)[1] != [], "a changed ledger draft is refused")
            opened(draft)
            for ids, doc, names, bad, what in (
                    ({"mc1-2a-l1"}, draft, {dfile.name}, False, "a filed ledger draft belongs to the evidence"),
                    ({"mc1-2a-l9"}, draft, set(), False, "a draft of a ledger the record does not list does not belong"),
                    ({"mc1-2a-l1"}, dict(draft, findings=[{"id": "R1"}]), {dfile.name}, True, "a review filed as a ledger draft is refused")):
                opened(doc)
                probs_f: list = []
                check(mc.earlier_ledger_files("demo", "2a", ids, probs_f) == names and bool(probs_f) == bad, what)
            dfile.unlink()
            (ev / "independent-rulings.json").write_text(iold, encoding="utf-8")
            mc.MAX_CANDIDATES = saved[3]
            mc._dump(esc_doc, str(ev / "mc1-2a-x1.json"))

            # second red-team, 2026-12-17
            meta = evidence_v12(root)
            (ev / "mc1-2a-i5.findings.json").write_text('{"reviewId": "mc1-2a-i5", "findings": []}', encoding="utf-8")
            check(st(mc.build_record("demo", "2a", meta)[0])[0] == "INVALID", "a review hidden under an adjudicator id is refused")
            (ev / "mc1-2a-i5.findings.json").unlink()
            (ev / "record-withdrawn-2026-12-17.json").write_text("{}", encoding="utf-8")
            check(st(mc.build_record("demo", "2a", meta)[0])[0] == "INVALID", "a new file under an archive name is refused")
            (ev / "record-withdrawn-2026-12-17.json").unlink()
            m = copy.deepcopy(meta)
            m["reviews"].append({"reviewId": "mc1-2a-b1", "agentId": "a" + "8" * 16, "reviewerModel": "haiku",
                                 "role": "blind-recheck", "candidateFingerprint": "older-version"})
            mc._dump({"reviewId": "mc1-2a-b1", "findings": []}, str(ev / "mc1-2a-b1.findings.json"))
            (ev / "mc1-2a-b1.handback.txt").write_text(f"mc1-2a-b1: {HANDBACK} recheck", encoding="utf-8")
            check(st(mc.build_record("demo", "2a", m)[0])[0] == "INVALID", "a review with no key cannot be labelled as an older version")
            (ev / "mc1-2a-b1.findings.json").unlink()
            (ev / "mc1-2a-b1.handback.txt").unlink()
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            for sd in key["seeds"][:3]:
                sd["void"] = True
                sd["voidReason"] = "The plant did not produce a real error here."
            mc._dump(key, str(ev / "mc1-2a-c1.key.json"))
            check(any("voided" in x for x in mc.build_record("demo", "2a", meta)[1]), "more than two voided plants are refused")
            key["seeds"][0].pop("void")
            key["seeds"][1].pop("voidReason")
            mc._dump(key, str(ev / "mc1-2a-c1.key.json"))
            check(any("voided" in x for x in mc.build_record("demo", "2a", meta)[1]), "no plant may be voided under 1.2")
            meta = evidence_v12(root)
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            key.pop("cleanPacketDigest", None)
            mc._dump(key, str(ev / "mc1-2a-c1.key.json"))
            check(any("cleanPacketDigest" in x for x in mc.build_record("demo", "2a", meta)[1]), "a key without its packet digest is refused")
            meta = evidence_v12(root)
            mc.MAX_CONFIRMATIONS_PER_CANDIDATE = 1
            m = copy.deepcopy(meta)
            m["reviews"][1]["role"] = "blind-recheck"
            check(st(mc.build_record("demo", "2a", m)[0])[0] != "MEASURED", "relabelling a review's role does not escape the per-version cap")
            mc.MAX_CONFIRMATIONS_PER_CANDIDATE = 4
            # third red-team, 2026-12-17
            meta = evidence_v12(root)
            m = copy.deepcopy(meta)
            m["reviews"].append({"reviewId": "mc1-2a-c3", "agentId": "a" + "9" * 16, "reviewerModel": "haiku", "role": "ledger"})
            mc._dump({"reviewId": "mc1-2a-c3", "findings": [{"id": "R1", "severity": "S1", "paths": ["summary"]}]}, str(ev / "mc1-2a-c3.findings.json"))
            (ev / "mc1-2a-c3.handback.txt").write_text(f"mc1-2a-c3: {HANDBACK} third", encoding="utf-8")
            check(st(mc.build_record("demo", "2a", m)[0])[0] == "INVALID", "a reviewer listed as a ledger audit cannot hide its findings")
            (ev / "mc1-2a-c3.findings.json").unlink()
            (ev / "mc1-2a-c3.handback.txt").unlink()
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            key["seeds"] = key["seeds"][:4] + key["seeds"][:4]
            mc._dump(key, str(ev / "mc1-2a-c1.key.json"))
            check(any("seed_packet" in x for x in mc.build_record("demo", "2a", meta)[1]), "a hand-made key (plants listed twice) is refused")
            meta = evidence_v12(root)
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            key["cleanPacketDigest"] = "0" * 63 + "1"
            mc._dump(key, str(ev / "mc1-2a-c1.key.json"))
            check(any("not stored" in x for x in mc.build_record("demo", "2a", meta)[1]), "a key whose packet is not stored is refused")

            # fourth red-team, 2026-12-17
            meta = evidence_v12(root)
            mc._dump({"reviewId": "mc1-2a-c9", "findings": [{"id": "R1", "severity": "S1", "paths": ["summary"]}]}, str(ev / "mc1-2a-c9.findings.json"))
            (ev / "mc1-2a-c9.handback.txt").write_text(f"mc1-2a-c9: {HANDBACK} hidden", encoding="utf-8")
            bogus = {"adjudicatorId": "mc1-2a-c9", "agentId": "a" + "9" * 16, "adjudicatorModel": "haiku", "file": "mc1-2a-c9.findings.json"}
            check(st(mc.build_record("demo", "2a", dict(meta, escalation=bogus))[0])[0] != "MEASURED",
                  "an escalation block cannot be used to hide a review's files")
            (ev / "mc1-2a-c9.findings.json").unlink()
            (ev / "mc1-2a-c9.handback.txt").unlink()
            meta = evidence_v12(root)
            led = mc._load(str(ev / "mc1-2a-l1.ledger.json"))
            led["topics"][0]["entries"][0]["defect"] = "The write-up states the opposite of the Hebrew."
            led["topics"][0]["entries"][0]["leadRuling"] = {"severity": "NONE", "ruling": "The lead thinks this is fine as written."}
            mc._dump(led, str(ev / "mc1-2a-l1.ledger.json"))
            mc._dump(led, str(mc.ledger_path("demo", "2a")))
            check(any("ledger defect" in x for x in mc.build_record("demo", "2a", meta)[1]),
                  "a ledger defect the lead leaves on the page needs an independent ruling")
            meta = evidence_v12(root)
            rec, _ = mc.build_record("demo", "2a", meta)
            mc._dump({"topics": []}, str(mc.ledger_path("demo", "2a")))
            check(st(rec)[0] == "INVALID", "the page's ledger must be the final audit's committed copy")
            # A second ledger audit of the same final page: the page's ledger
            # is the last one, and the earlier one's defects all need rulings.
            meta = evidence_v12(root)
            led1 = mc._load(str(ev / "mc1-2a-l1.ledger.json"))
            led1["topics"][0]["entries"][0]["defect"] = "S3: a remark the Hebrew does not state."
            mc._dump(led1, str(ev / "mc1-2a-l1.ledger.json"))
            (ev / "mc1-2a-l2.ledger.json").write_bytes(mc.ledger_path("demo", "2a").read_bytes())
            (ev / "mc1-2a-l2.handback.txt").write_text(f"mc1-2a-l2: {HANDBACK} second", encoding="utf-8")
            m2 = copy.deepcopy(meta)
            m2["reviews"].append({"reviewId": "mc1-2a-l2", "agentId": "a" + "4" * 16, "reviewerModel": "sonnet", "role": "ledger"})
            rec, _ = mc.build_record("demo", "2a", m2)
            check(st(rec)[0] == "INVALID" and any("no lead ruling" in x for x in st(rec)[1]),
                  "an earlier ledger audit of the final page cannot leave a defect unruled")
            led1["topics"][0]["entries"][0]["leadRuling"] = {"severity": "S3", "ruling": "Logged as S3: a true orienting remark."}
            mc._dump(led1, str(ev / "mc1-2a-l1.ledger.json"))
            rec, probs = mc.build_record("demo", "2a", m2)
            check(any("ledger defect" in x for x in probs), "its lead ruling still needs an independent ruling")
            ind = mc._load(str(mc.independent_rulings_path("demo", "2a")))
            ind["adjudications"][0]["rulings"]["mc1-2a-l1"] = {"t1|display.title": {"verdict": "CONFIRMED", "severity": "S3", "reason": "A true orienting remark the Hebrew does not state."}}
            mc._dump(ind, str(mc.independent_rulings_path("demo", "2a")))
            rec, probs = mc.build_record("demo", "2a", m2)
            check(probs == [] and st(rec)[0] == "MEASURED", f"two ledger audits of the final page measure once both are ruled {probs} {st(rec)}")
            (ev / "mc1-2a-l2.ledger.json").write_text("{}", encoding="utf-8")
            rec, _ = mc.build_record("demo", "2a", m2)
            check(st(rec)[0] == "INVALID", "the page's ledger must be the last final ledger audit's copy")
            (ev / "mc1-2a-l2.ledger.json").unlink()
            (ev / "mc1-2a-l2.handback.txt").unlink()
            meta = evidence_v12(root)
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            junk = {"findings": [{"id": f"J{i}", "severity": "S2", "paths": [sd["paths"][0]], "quote": "something is off here"}
                                 for i, sd in enumerate(key["seeds"])]}
            check(mc.score_seeds(key, junk, quote_required=True)["caught"] == 0 and mc.score_seeds(key, junk)["caught"] > 0,
                  "under 1.2 a finding at a planted path catches it only if it quotes the planted text")
            saved_pins = mc.pinned_evidence
            mc.pinned_evidence = lambda module, daf: {"mc1-2a-o9.findings.json", "mc1-2a-o9.key.json"}  # type: ignore[assignment]
            try:
                mc._dump({"reviewId": "mc1-2a-o9", "findings": [{"id": "R1", "severity": "S1", "paths": ["summary"]}]}, str(ev / "mc1-2a-o9.findings.json"))
                check(st(mc.build_record("demo", "2a", meta)[0])[0] == "INVALID", "an old 1.1 review must still be listed in a 1.2 record")
                (ev / "mc1-2a-o9.findings.json").unlink()
            finally:
                mc.pinned_evidence = saved_pins

            # fifth red-team, 2026-12-17
            saved_rows = mc._topic_rows
            mc._topic_rows = lambda module, daf: [("t1", {}, {})]  # type: ignore[assignment]
            try:
                ok = {"topics": [{"sugyaId": "t1", "entries": [{"path": "display.title"}]}]}
                check(mc.ledger_shape_problems("demo", "2a", ok) == [], "a plain ledger has no shape problems")
                for bad, what in (
                    ({"topics": [{"sugyaId": "t1", "entries": [{"path": "lineRange", "defect": "ends early",
                                                                 "leadRuling": {"severity": "S2", "ruling": "Confirmed by the lead, left as is."}}]}]},
                     "a defect on a structural path with a blocking ruling"),
                    ({"topics": [{"sugyaId": "t1", "entries": [{"path": "sourceRefs", "defect": "wrong line"}]}]}, "a defect with no ruling"),
                    ({"topics": [{"sugyaId": "t1", "entries": [{"path": "display.title", "defect": "wrong speaker"}, {"path": "display.title"}]}]},
                     "a defect shadowed by a duplicate path"),
                    ({"topics": [{"sugyaId": "t1", "entries": []}, {"sugyaId": "t1x", "entries": [{"path": "display.title", "defect": "x"}]}]},
                     "a defect under an unknown topic"),
                ):
                    check(mc.ledger_shape_problems("demo", "2a", bad) != [], f"ledger: {what} is seen")
            finally:
                mc._topic_rows = saved_rows
            key = mc._load(str(ev / "mc1-2a-c1.key.json")) if (ev / "mc1-2a-c1.key.json").exists() else None
            meta = evidence_v12(root)
            key = mc._load(str(ev / "mc1-2a-c1.key.json"))
            sd = key["seeds"][0]
            container = sd["paths"][0].rsplit(".", 1)[0] if "." in sd["paths"][0] else sd["paths"][0]
            check(not mc.reports_plant({"paths": [container], "quote": _changed(sd)}, key) or container == sd["paths"][0],
                  "a container path is not an exact planted path")
            fdoc = mc._load(str(ev / "mc1-2a-c2.findings.json"))
            mc._dump({"reviewId": "mc1-2a-c2", "Findings": fdoc["findings"]}, str(ev / "mc1-2a-c2.findings.json"))
            check(any("findings list" in x for x in mc.build_record("demo", "2a", meta)[1]), "a misspelled findings key is refused, not read as clean")

            # sixth red-team, 2026-12-17
            meta = evidence_v12(root)
            m = copy.deepcopy(meta)
            m["reviews"][0]["reviewId"] = "../../ledgers/mc1-2a-c1"
            check(st(mc.build_record("demo", "2a", m)[0])[0] != "MEASURED", "a review id with a path in it is refused")
            spray = [{"id": f"N{i}", "severity": "S2", "paths": ["summary"], "quote": "s", "problem": "guessed"} for i in range(6)]
            meta = evidence_v12(root, extra={"mc1-2a-c2": spray},
                                rulings={"mc1-2a-c2": {f"N{i}": {"verdict": "REJECTED", "reason": "Not an error: the Hebrew says this."} for i in range(6)}})
            ind = {"adjudications": [{"adjudicatorId": "mc1-2a-i1", "adjudicatorModel": "sonnet", "agentId": "a" + "4" * 16,
                                      "rulings": {"mc1-2a-c2": {f"N{i}": {"verdict": "REJECTED", "reason": "Not an error: the Hebrew says this."} for i in range(6)}}}]}
            dump_ind(ind)
            (ev / "mc1-2a-i1.handback.txt").write_text(f"mc1-2a-i1: {HANDBACK} spray", encoding="utf-8")
            rec, probs = mc.build_record("demo", "2a", meta)
            check(probs == [] and st(rec)[0] == "INCOMPLETE", "a reviewer with more than five rejected S1/S2 findings is not a clean review")

            for name in ("\u043epus", "claude-5-5", "opus-sonnet"):
                check(mc.model_family(name) == "", f"model name {name!r} is not a known family")
            check(mc.model_family("Claude-Opus-4-1") == "opus" and mc.model_family("sonnet") == "sonnet", "known names map to their family")
    finally:
        (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.MAX_CONFIRMATIONS_PER_CANDIDATE) = saved


def test_history_check() -> None:
    """The measured history only grows against the base branch."""
    import json
    import subprocess
    import tempfile

    saved = (mc.REPO, mc.assurance_dir)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mc.REPO = root  # type: ignore[assignment]
            mc.assurance_dir = lambda module: root / "a" / module  # type: ignore[assignment]

            def git(*a):
                subprocess.run(["git", *a], cwd=root, check=True, capture_output=True)

            git("init", "-q")
            git("config", "user.email", "t@example.com")
            git("config", "user.name", "t")
            ev = mc.evidence_dir("demo", "2a")
            ev.mkdir(parents=True)
            rec = {"daf": "2a", "standardVersion": "1.2", "reviews": [{"reviewId": "mc1-2a-c1", "candidateFingerprint": "v1"}]}
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(rec))
            (ev / "mc1-2a-c1.findings.json").write_text('{"findings": []}')
            (ev / "adjudication.json").write_text(json.dumps({"leadModel": "opus", "reviews": {"mc1-2a-c1": {"R1": {"verdict": "CONFIRMED"}}}}))
            git("add", "-A")
            git("commit", "-qm", "base")
            check(mc.history_problems("demo", "HEAD") == [], "unchanged history passes")
            rec2 = {"daf": "2a", "standardVersion": "1.2", "reviews": [{"reviewId": "mc1-2a-c2", "candidateFingerprint": "v2"}]}
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(rec2))
            probs = mc.history_problems("demo", "HEAD")
            check(any("dropped" in x for x in probs), "a review or version dropped from a record is refused")
            relabel = copy.deepcopy(rec)
            relabel["reviews"][0]["candidateFingerprint"] = "older"
            relabel["reviews"].append({"reviewId": "mc1-2a-c9", "candidateFingerprint": "v1"})
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(relabel))
            check(any("changed after it was committed" in x for x in mc.history_problems("demo", "HEAD")),
                  "the version label of a committed review cannot be rewritten")
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(rec))
            (ev / "mc1-2a-c1.findings.json").write_text('{"findings": [1]}')
            check(any("evidence changed" in x for x in mc.history_problems("demo", "HEAD")), "changed review evidence is refused")
            (ev / "mc1-2a-c1.findings.json").write_text('{"findings": []}')
            (ev / "adjudication.json").write_text(json.dumps({"leadModel": "opus", "reviews": {"mc1-2a-c1": {"R1": {"verdict": "REJECTED"}}}}))
            check(any("ruling" in x for x in mc.history_problems("demo", "HEAD")), "a committed lead ruling cannot be changed")
            (ev / "adjudication.json").write_text(json.dumps({"leadModel": "opus", "reviews": {"mc1-2a-c1": {"R1": {"verdict": "CONFIRMED"}}}}))
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(dict(rec, roundLimitWaiver={"ownerDecision": "cmsg_x"})))
            check(any("authorization" in x for x in mc.history_problems("demo", "HEAD")), "a new waiver needs the owner's authorization")
            (root / ".worker-manifest.json").write_text(json.dumps({"authorizations": [mc.WAIVER_AUTH]}))
            check(mc.history_problems("demo", "HEAD") == [], "with the authorization the waiver passes")
            git("add", "-A")
            git("commit", "-qm", "authorized waiver")
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(dict(rec, roundLimitWaiver={"ownerDecision": "cmsg_y"})))
            check(any("authorization" in x for x in mc.history_problems("demo", "HEAD")),
                  "a merged authorization is not reused by a later pull request")
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(dict(rec, roundLimitWaiver={"ownerDecision": "cmsg_x"})))
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(dict(rec, standardVersion="1.1")))
            check(any("standardVersion" in x for x in mc.history_problems("demo", "HEAD")), "a record cannot be moved back to an older standard")
            (root / "a" / "demo" / "2b.json").write_text(json.dumps({"daf": "2b", "standardVersion": "1.1", "reviews": []}))
            check(any("new record" in x for x in mc.history_problems("demo", "HEAD")), "a new record must use the current standard")
            (root / "a" / "demo" / "2b.json").unlink()
            (root / "a" / "demo" / "2a.json").write_text(json.dumps(rec))
            (ev / "mc1-2a-x1.json").write_text("{}")
            (ev / "packet-0123456789abcdef.json.gz").write_bytes(__import__("gzip").compress(b"{}", mtime=0))
            git("add", "-A")
            git("commit", "-qm", "escalation")
            check(mc.history_problems("demo", "HEAD") == [], "a stored gzip packet does not break history-check")
            (ev / "mc1-2a-x1.json").write_text('{"rulings": []}')
            check(any("evidence changed" in x for x in mc.history_problems("demo", "HEAD")), "an escalation file cannot be edited after commit")
            (ev / "mc1-2a-x1.json").write_text("{}")
            (root / "a" / "demo" / "2a.json").unlink()
            check(any("deleted" in x for x in mc.history_problems("demo", "HEAD")), "a record cannot be deleted")
    finally:
        mc.REPO, mc.assurance_dir = saved


def test_owner_layer() -> None:
    """Owner-only Gemara English (2026-12-17): a confirmed S1 or S2 in Sefaria's
    shown English is flagged for the owner, never blocks the page, needs an
    independent ruling and must be listed in ownerLayerFlags. A write-up,
    layout, invented-segment or project-correction finding cannot be
    relabelled out of the count (red-team of PR 859)."""
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def st(rec):
                return mc.validate_record("demo", rec, live=False)

            seg = {"id": "O1", "severity": "S2", "layer": "segmentEn", "paths": ["segments[demo-002a-l01].en"],
                   "problem": "The shown English names the wrong speaker.", "quote": "it is permitted in public",
                   "hebrew": {"src": "g", "lines": 1, "quote": "רב נחמן"}}
            confirmed = {"mc1-2a-c1": {"O1": {"verdict": "CONFIRMED", "severity": "S2",
                                              "reason": "Real error in the Sefaria English shown; owner layer."}}}
            ind = {"adjudications": [{"adjudicatorId": "mc1-2a-i1", "adjudicatorModel": "sonnet", "agentId": "a" + "4" * 16,
                                      "rulings": {"mc1-2a-c1": {"O1": {"verdict": "CONFIRMED", "severity": "S2", "ownerLayer": True,
                                                                       "reason": "The English shown names the wrong speaker."}}}}]}

            def build(f, flags=None, independent=True):
                meta = evidence_v12(root, rulings=confirmed, extra={"mc1-2a-c1": [f]})
                ev = mc.evidence_dir("demo", "2a")
                if independent:
                    dump_ind(ind)
                    (ev / "mc1-2a-i1.handback.txt").write_text(f"mc1-2a-i1: {HANDBACK}", encoding="utf-8")
                if flags is not None:
                    meta["ownerLayerFlags"] = flags
                return mc.build_record("demo", "2a", meta)

            rec, problems = build(seg, independent=False)
            check(not any(r["confirmed"].get("ownerFlagged") for r in rec["reviews"])
                  and any(r["confirmed"]["S2"] for r in rec["reviews"]) and st(rec)[0] != "MEASURED",
                  "the lead alone cannot park an owner-layer S2: without an independent ruling it counts in full")
            rec, problems = build(seg)
            check(not problems and rec["reviews"][0]["confirmed"]["S2"] == 0
                  and rec["reviews"][0]["confirmed"].get("ownerFlagged") == 1, "an owner-layer S2 is counted apart")
            res = st(rec)
            check(res[0] == "INCOMPLETE" and any("ownerLayerFlags" in x for x in res[1]),
                  "an owner-layer finding must be listed in ownerLayerFlags")
            for flags in (["see mc1-2a-c1", "O1 whatever"], ["NOT mc1-2a-c1 O1"], ["mc1-2a-c1 O12: other"]):
                rec, _ = build(seg, flags)
                check(st(rec)[0] != "MEASURED", f"loose flag text {flags} does not list the finding")
            rec, _ = build(seg, ["mc1-2a-c1 O1: the shown English names the wrong speaker (Sefaria layer)."])
            check(st(rec)[0] == "MEASURED", "a listed owner-layer finding does not block the page")
            plain = copy.deepcopy(ind)
            del plain["adjudications"][0]["rulings"]["mc1-2a-c1"]["O1"]["ownerLayer"]
            saved_ind = ind
            ind = plain
            rec, _ = build(seg, ["mc1-2a-c1 O1: listed."])
            check(rec["reviews"][0]["confirmed"]["S2"] == 1 and st(rec)[0] != "MEASURED",
                  "without the adjudicator's ownerLayer confirmation the finding counts in full")
            ind = saved_ind
            for bad in ({"layer": "writeup"}, {"layer": "layout", "paths": ["segments[demo-002a-l01].layout"]},
                        {"paths": ["segments[demo-002a-l01]"]}, {"paths": ["segments[demo-002a-l99].en"]},
                        {"paths": ["segments[sugyot[0].en"]},
                        {"hebrew": {"src": "g", "lines": 2, "quote": "רב נחמן"}},
                        {"paths": ["segments[demo-002a-l01].en", "sugyot[0].display.title"]},
                        {"quote": "It is permitted."}, {"quote": "not on the page anywhere"},
                        {"severity": "S3"}):
                f = dict(seg, **bad)
                rec, _ = build(f, ["mc1-2a-c1 O1: listed."])
                check(rec["reviews"][0]["confirmed"].get("ownerFlagged", 0) == 0 and st(rec)[0] != "MEASURED",
                      f"a finding with {bad} is not owner-flagged and blocks")
            # Yoma 30a (2026-12-22): a reviewer S3 the lead left at S3 and the
            # independent adjudicator raised to S2 with ownerLayer is flagged
            # for the owner; raised without ownerLayer it counts in full.
            saved_conf = confirmed
            confirmed = {"mc1-2a-c1": {"O1": {"verdict": "CONFIRMED", "severity": "S3",
                                              "reason": "Loose wording in the Sefaria English shown."}}}
            low = dict(seg, severity="S3")
            rec, problems = build(low, ["mc1-2a-c1 O1: raised by the independent adjudicator (Sefaria layer)."])
            check(not problems and rec["reviews"][0]["confirmed"].get("ownerFlagged") == 1
                  and rec["reviews"][0]["confirmed"]["S2"] == 0 and st(rec)[0] == "MEASURED",
                  "a reviewer S3 raised to an owner-layer S2 by the independent adjudicator is flagged, not counted")
            ind = plain
            rec, _ = build(low, ["mc1-2a-c1 O1: listed."])
            check(rec["reviews"][0]["confirmed"]["S2"] == 1 and st(rec)[0] != "MEASURED",
                  "raised to S2 without the ownerLayer confirmation it counts in full")
            ind = saved_ind
            confirmed = saved_conf
            p = packet()
            check(mc.owner_layer_finding(seg, p), "a finding on Sefaria's shown English is owner-only")
            # Yoma 30a (2026-12-22): Rashi's comment on the segment may be
            # the Hebrew evidence, only when it is linked to that segment.
            viar = dict(seg, hebrew={"src": "r", "lines": [1, 2], "quote": "אין צריך לחזר"})
            check(mc.owner_layer_finding(viar, p), "Hebrew from a Rashi line linked to the segment is accepted")
            p2 = copy.deepcopy(p)
            p2["rashi"][1]["linkedGemaraLineIds"] = ["demo-002a-l02"]
            check(not mc.owner_layer_finding(viar, p2), "Hebrew from a Rashi line linked elsewhere is refused")
            check(not mc.owner_layer_finding(dict(seg, hebrew={"src": "r", "lines": [], "quote": "x"}), p),
                  "a Rashi quote without lines is refused")
            p["segments"][0]["enIsProjectCorrection"] = True
            check(not mc.owner_layer_finding(seg, p), "a project-authored English correction is not owner-only")
            check(not mc.owner_layer_finding(seg, None), "without the reviewed packet nothing is owner-only")
    finally:
        mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check = saved


def test_planted_needs_independent() -> None:
    """Second outside audit (2026-12-17): a real error beside a plant in the
    same field could be filed away as a planted catch by the lead alone. Every
    S1 or S2 the lead rules PLANTED now needs an independent ruling, and that
    ruling decides."""
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def st(rec):
                return mc.validate_record("demo", rec, live=False)

            meta = evidence_v12(root)
            rec, problems = mc.build_record("demo", "2a", meta)
            check(not problems and st(rec)[0] == "MEASURED", "planted catches with independent PLANTED rulings measure")
            mc.independent_rulings_path("demo", "2a").unlink()
            check(any("needs an independent" in x for x in mc.build_record("demo", "2a", meta)[1]),
                  "the lead alone cannot rule a planted catch PLANTED")
            meta = evidence_v12(root)
            BASE_IND["adjudications"][0]["rulings"]["mc1-2a-c1"]["F0"] = {
                "verdict": "CONFIRMED", "severity": "S2", "reason": "The clean text has a real error in this same field."}
            dump_ind({"adjudications": []})
            rec, problems = mc.build_record("demo", "2a", meta)
            check(not problems and rec["reviews"][0]["confirmed"]["S2"] == 1 and st(rec)[0] != "MEASURED",
                  "an independent CONFIRMED on a planted catch blocks the page")
    finally:
        mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check = saved


def test_s3_needs_independent() -> None:
    """Owner spot-check of 8a (2026-12-17): a reviewer rated a real S1 in the
    Rashi English as S3 and the lead logged it alone. A reviewer S3 that is
    not a planted catch now needs a lead ruling and an independent ruling,
    and the independent severity decides."""
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def st(rec):
                return mc.validate_record("demo", rec, live=False)

            low = [{"id": "R3", "severity": "S3", "paths": ["sugyot[0].learning.ahaMoment"], "problem": "Reflexive for transitive", "quote": "quoted by"}]
            meta = evidence_v12(root, extra={"mc1-2a-c2": low})
            check(any("R3 (S3) has no lead ruling" in x for x in mc.build_record("demo", "2a", meta)[1]),
                  "a reviewer S3 that is not a planted catch needs a lead ruling")
            ruling = {"verdict": "CONFIRMED", "severity": "S3", "reason": "Minor wording point, logged and not repaired."}
            meta = evidence_v12(root, extra={"mc1-2a-c2": low}, rulings={"mc1-2a-c2": {"R3": ruling}})
            check(any("reviewer S3 needs an independent" in x for x in mc.build_record("demo", "2a", meta)[1]),
                  "the lead alone cannot log a reviewer S3")
            ev = mc.evidence_dir("demo", "2a")
            ind = {"adjudications": [{"adjudicatorId": "mc1-2a-i1", "adjudicatorModel": "sonnet", "agentId": "a" + "5" * 16,
                                      "rulings": {"mc1-2a-c2": {"R3": {"verdict": "CONFIRMED", "severity": "S3", "reason": "Minor: the sense on line 2 is unchanged."}}}}]}
            dump_ind(ind)
            (ev / "mc1-2a-i1.handback.txt").write_text(f"mc1-2a-i1: {HANDBACK}", encoding="utf-8")
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and st(rec)[0] == "MEASURED", "an independent S3 ruling logs it")
            ind["adjudications"][0]["rulings"]["mc1-2a-c2"]["R3"] = {"verdict": "CONFIRMED", "severity": "S1", "reason": "The verse on line 2 has the pure man act on the impure man."}
            dump_ind(ind)
            rec, problems = mc.build_record("demo", "2a", meta)
            check(problems == [] and st(rec)[0] == "INCOMPLETE", "an independent S1 on a reviewer S3 blocks the page")
    finally:
        mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check = saved


def test_earlier_ledger_binding() -> None:
    """11b (2026-12-17): a ledger audit of an earlier version has no seed key.
    It may carry that version's label only when its own ledger copy names the
    version and a keyed review of the record names it too."""
    import tempfile

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            meta = evidence_v12(root)
            ev = mc.evidence_dir("demo", "2a")
            old = mc._load(str(ev / "mc1-2a-l1.ledger.json"))
            old["candidateFingerprint"] = "old-version"
            mc._dump(old, str(ev / "mc1-2a-l0.ledger.json"))
            (ev / "mc1-2a-l0.handback.txt").write_text(f"mc1-2a-l0: {HANDBACK}", encoding="utf-8")
            m = copy.deepcopy(meta)
            m["reviews"].append({"reviewId": "mc1-2a-l0", "agentId": "a" + "6" * 16, "reviewerModel": "sonnet",
                                 "role": "ledger", "candidateFingerprint": "old-version"})
            def probs(meta_):
                rec, _ = mc.build_record("demo", "2a", meta_)
                return mc.validate_record("demo", rec, live=False)[1]
            check(any("bound by its own ledger copy" in x for x in probs(m)),
                  "a ledger audit labelled with a version no keyed review names is refused")
            m["reviews"][-1]["candidateFingerprint"] = "another-version"
            check(any("bound by its own ledger copy" in x for x in probs(m)),
                  "a ledger audit labelled with a version its own copy does not name is refused")
    finally:
        mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check = saved


def test_withdraw_pinned() -> None:
    """A pinned 1.1 record can be withdrawn (owner spot-check, 2026-12-17),
    but any other change to it still loses the pin."""
    rec = mc._load(str(mc.assurance_dir("yoma") / "8a.json"))
    rec.pop("withdrawn", None)
    if str(rec.get("standardVersion")) != "1.1" or not mc.legacy_pinned("yoma", rec):
        return
    r = copy.deepcopy(rec)
    r["withdrawn"] = {"date": "2026-12-17", "reason": "Withdrawn after the owner spot-check found an S1 in the Rashi English."}
    check(mc.validate_record("yoma", r, live=False)[0] == "WITHDRAWN", "a pinned 1.1 record can be withdrawn")
    r["notes"] = list(r.get("notes") or []) + ["edited"]
    check(mc.validate_record("yoma", r, live=False)[0] == "INVALID", "a withdrawn pinned record that was also edited loses its pin")


def test_quote_word_boundary() -> None:
    """A quote counts as planted text only as whole words: "agrees" is not in
    the clean "disagrees" (Yoma 14b d1 F4, 2026-12-17)."""
    seed = {"id": "SEED-01", "kind": "rashi-polarity", "severity": "S1", "layer": "rashiEn", "paths": ["rashi[3].en"],
            "edits": [{"path": "rashi[3].en", "before": "Yom Kippur disagrees with the mishnayot of the order",
                       "after": "Yom Kippur agrees with the mishnayot of the order"}]}
    check(mc.quotes_plant({"quote": "agrees with the mishnayot of the order"}, seed),
          "a quote of the planted word is a catch even when the clean word contains it")
    check(not mc.quotes_plant({"quote": "with the mishnayot of the order"}, seed),
          "a quote of words the clean text also has is not a catch")


def test_ledger_waiver() -> None:
    """An owner's round-limit waiver covers a third ledger audit of an earlier
    version only, never of the final version (owner decision 2026-12-17)."""
    counts = {"earlier": 3, "final": 1}
    check(mc.ledger_count_problems(counts, "final", False), "three ledger audits of one version are refused without a waiver")
    check(not mc.ledger_count_problems(counts, "final", True), "a waiver covers three ledger audits of an earlier version")
    check(mc.ledger_count_problems({"earlier": 1, "final": 3}, "final", True),
          "a waiver never covers more than two ledger audits of the final version")
    rec = mc._load(str(mc.assurance_dir("yoma") / "15b.json"))
    if "roundLimitWaiver" in rec:
        r = copy.deepcopy(rec)
        r.pop("roundLimitWaiver")
        # Test the waiver, not the withdrawal: a withdrawn record reads as
        # WITHDRAWN before any count is checked.
        r.pop("withdrawn", None)
        check(any("ledger audits of one version" in x for x in mc.validate_record("yoma", r, live=False)[1]),
              "the 15b record needs its waiver")

def test_related_topic_cross_reference() -> None:
    """A related-topic reason that quotes another topic's lines on the same
    daf, flagged as context (which ledger_check allows), becomes a
    cross-reference in the final audit, as the certification core permits for
    relatedSugyot. Without the flag it stays a local claim (found on 8a)."""
    led = mc._load(str(mc.ledger_path("yoma", "9a")))
    for t in led["topics"]:
        hi = t["lineRange"]["endVilnaLine"]
        e = next((x for x in t["entries"] if x["path"].startswith("relatedSugyot[") and x.get("claims")), None)
        if e is None:
            continue
        other = hi + 1
        for flagged in (True, False):
            L = copy.deepcopy(led)
            tt = next(x for x in L["topics"] if x["sugyaId"] == t["sugyaId"])
            ee = next(x for x in tt["entries"] if x["path"] == e["path"])
            ee["claims"] = [{"claim": "the next topic", "hebrew": {"src": "g", "lines": [other, other], "quote": "x"},
                             "previousAmudContext": flagged}]
            inv = mc.ledger_to_final_audits("yoma", "9a", L)[t["sugyaId"]]["fieldInventory"]
            got = next(x for x in inv if x["path"] == e["path"])["crossReference"]
            check(got is flagged, f"related-topic quote outside the range, context flag {flagged}: crossReference {flagged}")
        return
    check(False, "9a ledger has a related-topic entry to test with")


if __name__ == "__main__":
    for fn in (test_hebrew, test_seeds, test_findings_format, test_record, test_stock_ledger, test_lints, test_live_smoke,
               test_stale_record_fails_validate, test_review_bound_to_page, test_escalation, test_plant_rules,
               test_selfcheck_paths, test_v12, test_v12_redteam, test_neighbour_correction, test_history_check, test_owner_layer, test_planted_needs_independent,
               test_withdraw_pinned, test_s3_needs_independent,
               test_earlier_ledger_binding, test_quote_word_boundary, test_ledger_waiver,
               test_related_topic_cross_reference):
        fn()
    print(f"measured certification tests: {PASSED} checks passed")
