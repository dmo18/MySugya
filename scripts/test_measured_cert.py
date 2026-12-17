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
    for rid, rng in (("d1", 2), ("c1", 2), ("c2", 3)):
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

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check)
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
            check(0 < nums["chancePlantedStyleErrorSurvivesAllCleanReviews"] < 0.2, "published survival bound is computed")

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
        mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check = saved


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
    That record is kept beside the evidence; its review row, added to the
    current record of the same page, must be refused."""
    import json as _json
    p = mc.assurance_dir("yoma") / "8b.json"
    old_p = mc.evidence_dir("yoma", "8b") / "record-withdrawn-2026-12-11.json"
    if not p.exists():
        return
    rec = _json.loads(p.read_text(encoding="utf-8"))
    rec.pop("withdrawn", None)
    if old_p.exists():
        old = _json.loads(old_p.read_text(encoding="utf-8"))
        check(old["candidateFingerprint"] == rec["candidateFingerprint"], "the withdrawn 8b record describes the same page as the current one")
        have = {r["reviewId"] for r in rec["reviews"]}
        rec["reviews"] = rec["reviews"] + [r for r in old["reviews"] if r["reviewId"] == "mc1-8b-c1" and r["reviewId"] not in have]
    state, problems = mc.validate_record("yoma", rec)
    check(state == "INVALID" and any("different page" in x for x in problems),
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
    def fake(mod, rec, live=True):
        if rec.get("daf") == victim:
            return "STALE", ["layers changed since measurement: rashiEn"]
        return orig(mod, rec, live)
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

    saved = (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.ESCALATION_MAX_CANDIDATES)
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
        (mc.assurance_dir, mc.layer_fingerprints, mc.ledger_check, mc.MAX_CANDIDATES, mc.ESCALATION_MAX_CANDIDATES) = saved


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
    key = {"seeds": [{"id": "SEED-01", "kind": "speaker-swap", "severity": "S1", "paths": ["sugyot[0].argumentFlow[1].speaker"]}]}
    found = {"findings": [{"id": "F1", "severity": "S1", "paths": ["writeup.sugyot[0].authored.argumentFlow[1].speaker"]}]}
    check(mc.score_seeds(key, found)["caught"] == 1, "a catch written with the packet's own nesting is scored")


if __name__ == "__main__":
    for fn in (test_hebrew, test_seeds, test_findings_format, test_record, test_stock_ledger, test_lints, test_live_smoke,
               test_stale_record_fails_validate, test_review_bound_to_page, test_escalation, test_plant_rules,
               test_selfcheck_paths):
        fn()
    print(f"measured certification tests: {PASSED} checks passed")
