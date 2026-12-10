#!/usr/bin/env python3
"""Owner trust policy: certificates from an untrusted run never count as CERTIFIED."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import semantic_certification as sc
from semantic_self_heal import action_for


def main() -> None:
    policy = sc.load_trust_policy("yoma")
    assert policy and policy["trustedReviewIdPrefixes"], "yoma must carry an owner trust policy"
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


if __name__ == "__main__":
    main()
