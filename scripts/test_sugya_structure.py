#!/usr/bin/env python3
"""Topic structure change path (process review R1-02): a split, merge or
removal on one daf is legal only when declared, and only when the source text
is unchanged letter for letter with the same segments in the same order."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import semantic_repair_scope_v2 as scope
import validate_semantic_certification as ratchet

STORE = """const X = {
  "2a": {
    summary: "s",
    sugyot: [
      {
        id: "2a-1",
        title: "one",
        lines: [
          { kind: "gemara", he: "aleph\\nbet",
          vilna_line: 1, en: "A" },
          { kind: "gemara", he: "gimel",
          vilna_line: 3, en: "B" },
        ],
      },
    ],
  },
  "2b": {
    summary: "t",
    sugyot: [
      {
        id: "2b-1",
        lines: [
          { kind: "gemara", he: "dalet",
          vilna_line: 1, en: "C" },
        ],
      },
    ],
  },
};
"""

SPLIT = STORE.replace(
    '          { kind: "gemara", he: "gimel",',
    '        ],\n      },\n      {\n        id: "2a-2",\n        title: "two",\n        lines: [\n'
    '          { kind: "gemara", he: "gimel",',
)


def expect_error(fn, text: str) -> None:
    try:
        fn()
    except ValueError as exc:
        assert text in str(exc), exc
        return
    raise AssertionError(f"expected ValueError containing {text!r}")


def main() -> None:
    base = {"type": "semantic-daf-repair", "module": "yoma", "daf": "2a"}
    good = {"authorization": "sugyaStructureChange", "reason": "x" * 40, "addedSugyaIds": ["yoma-002a-s09"]}
    assert scope.load_sugya_structure(dict(base)) is None
    assert scope.load_sugya_structure(dict(base, sugyaStructure=good))["addedSugyaIds"] == {"yoma-002a-s09"}
    expect_error(lambda: scope.load_sugya_structure(dict(base, type="semantic-daf-certify", sugyaStructure=good)), "only valid")
    expect_error(lambda: scope.load_sugya_structure(dict(base, sugyaStructure=dict(good, reason="short"))), "reason")
    expect_error(lambda: scope.load_sugya_structure(dict(base, sugyaStructure=dict(good, authorization="x"))), "authorization")
    expect_error(lambda: scope.load_sugya_structure(dict(base, sugyaStructure=dict(good, addedSugyaIds=[]))), "add or remove")
    expect_error(lambda: scope.load_sugya_structure(dict(base, catchwordRow={}, sugyaStructure=good)), "may not share")
    expect_error(lambda: scope.load_sugya_structure(
        dict(base, sugyaStructure=dict(good, removedSugyaIds=["yoma-002a-s09"]))), "both added and removed")

    assert scope.sugya_structure_source_errors(STORE, SPLIT, "2a") == []
    assert scope.sugya_structure_source_errors(SPLIT, STORE, "2a") == [], "a merge is the same check in reverse"
    assert any("did not change" in e for e in scope.sugya_structure_source_errors(STORE, STORE, "2a"))
    for tampered, needle in [
        (SPLIT.replace("gimel", "gimmel"), "segment text"),
        (SPLIT.replace("vilna_line: 3", "vilna_line: 4"), "segment text"),
        (SPLIT.replace('he: "aleph\\nbet"', 'he: "aleph bet"'), "segment text"),
        (SPLIT.replace('en: "A"', 'en: "AA"'), "segment text"),
        (SPLIT.replace("dalet", "dalet!"), "outside the 2a block"),
        (SPLIT.replace('          { kind: "gemara", he: "aleph\\nbet",\n          vilna_line: 1, en: "A" },\n', ""), "segment text"),
    ]:
        errors = scope.sugya_structure_source_errors(STORE, tampered, "2a")
        assert any(needle in e for e in errors), (needle, errors)

    # Live corpus: a declared split must still keep ids, numbering and ranges sane.
    import json
    learning = scope.ROOT / "modules/yoma/assets/learning/yoma/2a.learning.json"
    doc = json.loads(learning.read_text(encoding="utf-8"))
    ids = {s["id"] for s in doc["sugyot"]}
    structure = {"reason": "x" * 40, "addedSugyaIds": {"bad-id"}, "removedSugyaIds": set()}
    errors = scope.sugya_structure_learning_errors("yoma", "2a", structure, ids, doc, ids)
    assert any("do not match" in e for e in errors), errors
    structure = {"reason": "x" * 40, "addedSugyaIds": set(), "removedSugyaIds": set()}
    assert scope.sugya_structure_learning_errors("yoma", "2a", structure, ids, doc, ids) == []
    swapped = dict(doc, sugyot=list(reversed(doc["sugyot"])))
    errors = scope.sugya_structure_learning_errors("yoma", "2a", structure, ids, swapped, ids)
    assert any("sugyaNumber" in e for e in errors) and any("before the previous topic ends" in e for e in errors), errors

    # Ratchet: an undeclared removal is refused whatever the registry says.
    failures = ratchet.removed_sugya_failures("yoma", "HEAD", "yoma-000x-s01", {}, {"records": {}})
    assert failures and "without a declared topic structure change" in failures[0], failures
    check_one_daf_certificates()
    pkg = {"version": "1", "scripts": {"test": "real"}, "packages": {"": {"version": "1", "name": "x"}}}
    assert scope._without_version(pkg) == scope._without_version(dict(pkg, version="2", packages={"": {"version": "2", "name": "x"}}))
    assert scope._without_version(pkg) != scope._without_version(dict(pkg, scripts={"test": "echo skipped"}))
    print("OK: topic structure change path (declared, text unchanged, whole page re-certified)")


def check_one_daf_certificates() -> None:
    """C3 floor: certificates that are new in a pull request must be on the
    daf the pull request declares. Simulated by pretending the 2a and 3a
    certificates are new."""
    import semantic_certification as sc

    registry = sc.load_registry("yoma")
    _counts, details = sc.corpus_status("yoma")
    fresh = {sid for sid, d in details.items() if d["state"] == "CERTIFIED" and d["daf"] in {"2a", "3a"}}
    assert fresh, "expected trusted certificates on 2a and 3a"
    base_reg = {"records": {k: v for k, v in registry["records"].items() if k not in fresh}}
    original = ratchet.authorized_certification_dafs
    prefix_rule = "newCertificateReviewIdPrefixes"
    try:
        # Pipeline review 2026-12-11: a certificate new in a pull request must use
        # an mc1 review id. Records with rv3 ids are each refused ... (the older ids are
        # set here, because a live page gets mc1 ids once it is measured)
        import copy
        older = copy.deepcopy(registry)
        for sid in fresh:
            for k in ("firstPass", "secondPass", "finalAudit"):
                older["records"][sid][k]["reviewId"] = "rv3i-" + older["records"][sid][k]["reviewId"]
        ratchet.authorized_certification_dafs = lambda module, base: {"2a", "3a"}
        failures = ratchet.undeclared_certification_failures("yoma", "HEAD", base_reg, older, details)
        assert len(failures) == len(fresh) and all(prefix_rule in f for f in failures), failures
        # ... and the same records with mc1 ids are not.
        relabeled = copy.deepcopy(registry)
        for sid in fresh:
            for k in ("firstPass", "secondPass", "finalAudit"):
                relabeled["records"][sid][k]["reviewId"] = "mc1-" + relabeled["records"][sid][k]["reviewId"]
        assert ratchet.undeclared_certification_failures("yoma", "HEAD", base_reg, relabeled, details) == []
        # The declaration floor below is independent of the prefix rule.
        _orig_undeclared = ratchet.undeclared_certification_failures
        ratchet.undeclared_certification_failures = lambda *a: [f for f in _orig_undeclared(*a) if prefix_rule not in f]
        ratchet.authorized_certification_dafs = lambda module, base: {"2a"}
        failures = ratchet.undeclared_certification_failures("yoma", "HEAD", base_reg, registry, details)
        assert len(failures) == 1 and "3a:" in failures[0] and "2a:" not in failures[0], failures
        ratchet.authorized_certification_dafs = lambda module, base: set()
        assert ratchet.undeclared_certification_failures("yoma", "HEAD", base_reg, registry, details)
        ratchet.authorized_certification_dafs = lambda module, base: {"2a", "3a"}
        assert ratchet.undeclared_certification_failures("yoma", "HEAD", base_reg, registry, details) == []
        ratchet.authorized_certification_dafs = lambda module, base: set()
        assert ratchet.undeclared_certification_failures("yoma", "HEAD", registry, registry, details) == [], \
            "an unchanged registry needs no declaration"
    finally:
        ratchet.authorized_certification_dafs = original
        if "_orig_undeclared" in locals():
            ratchet.undeclared_certification_failures = _orig_undeclared


if __name__ == "__main__":
    main()
