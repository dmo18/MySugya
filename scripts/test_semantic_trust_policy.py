#!/usr/bin/env python3
"""Owner trust policy: certificates from an untrusted run never count as CERTIFIED."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import semantic_certification as sc
from semantic_self_heal import action_for


def check_policy_fails_closed() -> None:
    """A malformed or unreadable policy is an error, never 'trust everything'."""
    import json
    import tempfile
    real = sc.TRUST_POLICY_PATH
    cases = {
        "not json": "{ broken",
        "modules not an object": json.dumps({"modules": []}),
        "prefixes empty": json.dumps({"modules": {"yoma": {"trustedReviewIdPrefixes": []}}}),
        "prefixes missing": json.dumps({"modules": {"yoma": {}}}),
    }
    try:
        for name, text in cases.items():
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
                fh.write(text)
            sc.TRUST_POLICY_PATH = Path(fh.name)
            try:
                sc.load_trust_policy("yoma")
            except SystemExit:
                continue
            raise AssertionError(f"a malformed trust policy ({name}) did not fail closed")
    finally:
        sc.TRUST_POLICY_PATH = real


def main() -> None:
    policy = sc.load_trust_policy("yoma")
    assert policy and policy["trustedReviewIdPrefixes"], "yoma must carry an owner trust policy"
    # Pinned on purpose (process review R4-04): a new trusted prefix is an
    # owner decision, so adding one must also change this line and be seen.
    assert policy["trustedReviewIdPrefixes"] == ["rv3", "mc1"], "trusted prefixes changed: this needs an owner decision"
    # Also pinned: only measured-certification ids may write new certificates.
    assert policy.get("newCertificateReviewIdPrefixes") == ["mc1"], \
        "new-certificate prefixes changed: this needs an owner decision"
    kiddushin = sc.load_trust_policy("kiddushin")
    assert kiddushin and kiddushin["trustedReviewIdPrefixes"] == ["mc1"] and \
        kiddushin.get("newCertificateReviewIdPrefixes") == ["mc1"], \
        "kiddushin trusts measured certificates only: a change needs an owner decision"
    assert sc.certificate_trusted("kiddushin", {
        k: {"reviewId": "rv3-a"} for k in ("firstPass", "secondPass", "finalAudit")}) is False
    check_policy_fails_closed()
    assert sc.load_trust_policy("no-such-module") is None
    assert sc.certificate_trusted("no-such-module", {}) is True, "a module without a policy keeps the old behaviour"

    def rec(a: str, b: str, c: str) -> dict:
        return {"firstPass": {"reviewId": a}, "secondPass": {"reviewId": b}, "finalAudit": {"reviewId": c}}

    assert sc.certificate_trusted("yoma", rec("rv3-a", "rv3-b", "rv3-c")) is True
    assert sc.certificate_trusted("yoma", rec("rv3-a", "rv3-b", "old-c")) is False
    assert sc.certificate_trusted("yoma", rec("yoma-11a-first", "x", "y")) is False
    assert sc.certificate_trusted("yoma", {"firstPass": {"reviewId": "rv3-a"}}) is False
    assert sc.certificate_trusted("yoma", None) is False

    registry = sc.load_registry("yoma")
    counts, details = sc.corpus_status("yoma")
    corpus = sc.load_corpus("yoma")
    for sid, d in details.items():
        record = registry["records"].get(sid)
        if d["state"] == "CERTIFIED":
            assert sc.certificate_trusted("yoma", record), f"{sid}: counted CERTIFIED but its run is not trusted"
        if d["state"] == sc.LEGACY_UNTRUSTED_STATE:
            daf, doc, sugya = corpus[sid]
            raw, _ = sc.certificate_status("yoma", daf, doc, sugya, record)
            assert raw == "CERTIFIED", f"{sid}: only a fingerprint-valid certificate may read as legacy"
            assert not sc.certificate_trusted("yoma", record)
    assert sum(v for k, v in counts.items() if k != "ORPHANED_RECORD") == len(corpus)
    assert action_for(sc.LEGACY_UNTRUSTED_STATE) == "AUDIT"
    print("OK: semantic trust policy")
    check_range_past_page_end()
    # Wired here so CI runs it without a workflow change.
    import test_sugya_structure
    test_sugya_structure.main()


def check_range_past_page_end() -> None:
    """R1-01: a lineRange past the end of the page must be reviewable as a
    defect (tools must not crash) and must never compute as anything better
    than REPAIR_REQUIRED or BLOCKED."""
    import copy

    corpus = sc.load_corpus("yoma")
    daf, doc, good = corpus["yoma-002a-s01"]
    assert sc.line_range_defect("yoma", daf, good) is None
    bad = copy.deepcopy(good)
    bad["lineRange"]["endVilnaLine"] = 999
    defect = sc.line_range_defect("yoma", daf, bad)
    assert defect and "exceeds raw" in defect
    payload = sc.source_payload("yoma", daf, bad)
    assert payload["rawHebrew"]["invalidRange"] is True
    src, sem = sc.fingerprints("yoma", daf, doc, bad)
    assert src != sc.fingerprints("yoma", daf, doc, good)[0], "fixing the range must change the source fingerprint"
    first = {
        "reviewId": "rv3-range-test", "reviewerContextId": "ctx", "sourceFirst": True,
        "verdict": "REPAIR_REQUIRED", "reviewedSourceFingerprint": src, "reviewedSemanticFingerprint": sem,
    }
    record = {"sugyaId": bad["id"], "daf": daf, "state": "REPAIR_REQUIRED", "firstPass": first}
    state, problems = sc.certificate_status("yoma", daf, doc, bad, record)
    assert state == "REPAIR_REQUIRED", (state, problems)
    for forbidden in sorted(set(sc.CERT_STATES) - {"REPAIR_REQUIRED", "BLOCKED"}):
        state, problems = sc.certificate_status("yoma", daf, doc, bad, dict(record, state=forbidden))
        assert state == "INVALID", f"{forbidden} on a range past the page end computed as {state}"
    print("OK: range past the page end is reviewable and never certifiable")


if __name__ == "__main__":
    main()
