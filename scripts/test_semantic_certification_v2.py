#!/usr/bin/env python3
"""Regression tests for the schema-2.0 mandatory final whole-record audit.

These reproduce, as generalized invariants (never hardcoded to a specific
daf), the exact failure classes an independent audit demonstrated: (1) Yoma
7a/7b certified while a daf ending mid-thought left stale completed-
conclusion prose in fields other than the one a repair touched, and (2) a
follow-up review of the schema-2.0 implementation itself found remaining
certification bypasses (a NONFACTUAL escape hatch for authored prose, a
hand-curated rather than exhaustive field enumerator, missing daf-level
glossary coverage, an unrestricted crossReference bypass, a conditional
boundary-leakage sweep, and incomplete reviewer-context distinctness). See
docs/semantic-self-heal.md.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from semantic_certification import (
    CERT_SCHEMA_VERSION,
    REPO,
    STALE_SWEEP_CATEGORIES,
    certificate_status,
    enumerate_semantic_paths,
    fingerprints,
    load_corpus,
    make_certified_record,
    raw_dir,
)
import validate_semantic_certification as vsc
from migrate_certification_schema_v2 import migrate
from validate_semantic_certification import (
    _migration_path_map,
    active_schema_migration,
    allowed_schema_migration_downgrade,
    schema_migration_equivalent,
)

MODULE = "yoma"
SID = "yoma-042a-s01"


def load_target():
    corpus = load_corpus(MODULE)
    daf, doc, sugya = corpus[SID]
    return daf, doc, sugya


def base_review(review_id: str, ctx: str, verdict: str, source_fp: str, semantic_fp: str) -> dict:
    return {
        "reviewId": review_id,
        "reviewerContextId": ctx,
        "sourceFirst": True,
        "verdict": verdict,
        "reviewedSourceFingerprint": source_fp,
        "reviewedSemanticFingerprint": semantic_fp,
        "evidence": "test evidence",
    }


def clean_audit(module, daf, doc, sugya, review_id="audit-C", ctx="agent-C", daf_end_state="COMPLETE") -> dict:
    """A mechanically-valid finalAudit: every SEMANTIC path is SUPPORTED with
    real, in-range supporting lines; STRUCTURAL paths use NONFACTUAL;
    METADATA paths (argumentFlow step type, takeaway type, difficulty, etc.)
    use REVIEWED with a justifying note. boundaryLeakageSweep is always
    populated (mandatory regardless of dafEndState) and covers SEMANTIC and
    METADATA paths alike; entries carry a `note` when dafEndState is not
    COMPLETE (the stricter open-ending evidentiary burden).
    """
    source_fp, semantic_fp = fingerprints(module, daf, doc, sugya)
    raw_lines = json.loads((raw_dir(module) / f"{daf}.json").read_text(encoding="utf-8")).get("lines") or []
    lr = sugya["lineRange"]

    entries = []
    swept_paths = []
    for path, cls in enumerate_semantic_paths(module, doc, sugya):
        if cls == "STRUCTURAL":
            entries.append({"path": path, "verdict": "NONFACTUAL", "boundarySafe": True, "crossReference": False})
            continue
        if cls == "METADATA":
            entries.append({
                "path": path, "verdict": "REVIEWED", "boundarySafe": True, "crossReference": False,
                "note": "test: classification independently re-derived from source and confirmed consistent",
            })
            swept_paths.append(path)
            continue
        swept_paths.append(path)
        if path.startswith("dafLevel."):
            lines = [{"daf": daf, "startVilnaLine": 1, "endVilnaLine": len(raw_lines)}]
        else:
            lines = [{"daf": daf, "startVilnaLine": lr["startVilnaLine"], "endVilnaLine": lr["endVilnaLine"]}]
        entries.append({
            "path": path, "verdict": "SUPPORTED", "boundarySafe": True,
            "crossReference": False, "supportingLines": lines,
        })

    sweep = []
    for p in swept_paths:
        e = {"path": p, "importsNextDafConclusion": False}
        if daf_end_state != "COMPLETE":
            e["note"] = "test: reviewed and does not import the next daf's conclusion"
        sweep.append(e)

    return {
        "reviewId": review_id,
        "auditorContextId": ctx,
        "auditedSourceFingerprint": source_fp,
        "auditedSemanticFingerprint": semantic_fp,
        "dafBoundary": {
            "rawLineCount": len(raw_lines),
            "finalRawLine": raw_lines[-1] if raw_lines else "",
            "dafEndState": daf_end_state,
        },
        "fieldInventory": entries,
        "boundaryLeakageSweep": sweep,
        "staleContentSweep": {"entries": [{"category": c, "found": False} for c in STALE_SWEEP_CATEGORIES]},
    }


def build_certified(module, daf, doc, sugya, audit=None) -> dict:
    source_fp, semantic_fp = fingerprints(module, daf, doc, sugya)
    audit = audit if audit is not None else clean_audit(module, daf, doc, sugya)
    return make_certified_record(
        module, daf, doc, sugya,
        base_review("pass-A", "agent-A", "VERIFIED", source_fp, semantic_fp),
        base_review("pass-B", "agent-B", "CONFIRMED", source_fp, semantic_fp),
        audit,
        "deadbeef",
    )


def test_1_semantic_prose_cannot_be_marked_nonfactual_to_bypass_support():
    """Item 1: a factual/interpretive semantic field cannot be classified
    NONFACTUAL to skip source-support validation, even though the same
    verdict is legal for a STRUCTURAL path."""
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya)
    idx = next(i for i, e in enumerate(audit["fieldInventory"]) if e["verdict"] == "SUPPORTED")
    path = audit["fieldInventory"][idx]["path"]
    audit["fieldInventory"][idx] = {"path": path, "verdict": "NONFACTUAL", "boundarySafe": True, "crossReference": False}
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("NONFACTUAL is not a legal verdict" in p for p in problems), problems


def test_2_unknown_new_semantic_field_automatically_inventoried():
    """Item 2: enumerate_semantic_paths recurses the whole payload, so a
    brand-new field the enumerator has never seen by name is still caught
    -- without any change to the enumerator itself."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    sugya2["totallyNewFieldNeverSeenByTheEnumerator"] = "a brand new authored claim about this sugya"

    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    assert "totallyNewFieldNeverSeenByTheEnumerator" in paths
    assert paths["totallyNewFieldNeverSeenByTheEnumerator"] == "SEMANTIC"

    # An audit that omits the new field from its inventory fails.
    audit = clean_audit(MODULE, daf, doc2, sugya2)
    audit["fieldInventory"] = [e for e in audit["fieldInventory"] if e["path"] != "totallyNewFieldNeverSeenByTheEnumerator"]
    audit["boundaryLeakageSweep"] = [e for e in audit["boundaryLeakageSweep"] if e["path"] != "totallyNewFieldNeverSeenByTheEnumerator"]
    rec = build_certified(MODULE, daf, doc2, sugya2, audit)
    state, problems = certificate_status(MODULE, daf, doc2, sugya2, rec)
    assert state != "CERTIFIED"
    assert any("omits" in p and "totallyNewFieldNeverSeenByTheEnumerator" in p for p in problems), problems

    # Including it (the normal clean_audit output) certifies.
    audit2 = clean_audit(MODULE, daf, doc2, sugya2)
    rec2 = build_certified(MODULE, daf, doc2, sugya2, audit2)
    state2, problems2 = certificate_status(MODULE, daf, doc2, sugya2, rec2)
    assert state2 == "CERTIFIED", problems2


def test_3_legacy_visualizable_description_key_inventoried():
    """Item 2 coverage check: a legacy visualizableElements shape using a
    'description' key (rather than the current 'item') is still caught by
    generic recursion, not only the specific keys the schema names today."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    sugya2.setdefault("visualizableElements", []).append({"description": "a legacy-shaped visualization description"})
    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    matches = [p for p in paths if p.startswith("visualizableElements") and p.endswith(".description")]
    assert matches, sorted(paths)
    assert paths[matches[0]] == "SEMANTIC"


def test_4_quiz_distractors_inventoried():
    """Item 2 coverage check: quiz distractors, not named in any hardcoded
    list, are still caught by generic recursion."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    sugya2.setdefault("quizSeeds", []).append({"question": "q", "answer": "a", "distractors": ["wrong1", "wrong2"]})
    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    matches = [p for p in paths if "distractors" in p]
    assert matches, sorted(paths)
    assert all(paths[p] == "SEMANTIC" for p in matches)


def test_5_daf_glossary_missing_from_inventory_fails():
    """Item 3: daf-level glossary is part of the audited inventory; omitting
    it fails certification."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    doc2["glossary"] = list(doc2.get("glossary") or []) + [{"he": "test", "translit": "test", "en": "a glossary definition"}]
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)

    audit = clean_audit(MODULE, daf, doc2, sugya2)
    audit["fieldInventory"] = [e for e in audit["fieldInventory"] if not e["path"].startswith("dafLevel.glossary")]
    audit["boundaryLeakageSweep"] = [e for e in audit["boundaryLeakageSweep"] if not e["path"].startswith("dafLevel.glossary")]
    rec = build_certified(MODULE, daf, doc2, sugya2, audit)
    state, problems = certificate_status(MODULE, daf, doc2, sugya2, rec)
    assert state != "CERTIFIED"
    assert any("dafLevel.glossary" in p for p in problems), problems


def test_6_glossary_edit_after_certification_makes_certificate_stale():
    """Item 3: a change to the daf-level glossary invalidates every sugya
    certificate on the daf, exactly like the daf summary."""
    daf, doc, sugya = load_target()
    rec = build_certified(MODULE, daf, doc, sugya)
    state, _ = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state == "CERTIFIED"

    edited_doc = copy.deepcopy(doc)
    edited_doc["glossary"] = list(edited_doc.get("glossary") or []) + [
        {"he": "x", "translit": "x", "en": "a definition that was never certified"}
    ]
    edited_sugya = next(s for s in edited_doc["sugyot"] if s["id"] == SID)
    state2, problems2 = certificate_status(MODULE, daf, edited_doc, edited_sugya, rec)
    assert state2 != "CERTIFIED"
    assert any("semanticFingerprint is stale" in p for p in problems2), problems2


def test_7_illegal_crossreference_on_local_field_fails():
    """Item 4: a local semantic claim (display/learning/argumentFlow/etc.)
    can never escape same-daf source support merely by setting
    crossReference true."""
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya)
    idx = next(i for i, e in enumerate(audit["fieldInventory"]) if e["path"].startswith("learning."))
    entry = audit["fieldInventory"][idx]
    entry["crossReference"] = True
    entry["supportingLines"] = [{"daf": "88a", "startVilnaLine": 1, "endVilnaLine": 1}]
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("crossReference is not permitted" in p for p in problems), problems


def test_8_legitimate_crossreference_validated_against_real_target():
    """Item 4: relatedSugyot prose IS allowed to cite another daf, but the
    cited daf/range must actually exist -- a legitimate crossReference is
    not trusted blindly."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    sugya2["relatedSugyot"] = [{"id": "yoma-002a-s01", "reason": "parallel discussion elsewhere in the tractate"}]
    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    reason_path = next(p for p in paths if p.startswith("relatedSugyot") and p.endswith(".reason"))
    assert paths[reason_path] == "SEMANTIC"

    real_2a_lines = json.loads((raw_dir(MODULE) / "2a.json").read_text(encoding="utf-8")).get("lines") or []

    # Valid: real daf, real in-range lines -> certifies.
    audit = clean_audit(MODULE, daf, doc2, sugya2)
    idx = next(i for i, e in enumerate(audit["fieldInventory"]) if e["path"] == reason_path)
    audit["fieldInventory"][idx] = {
        "path": reason_path, "verdict": "SUPPORTED", "boundarySafe": True, "crossReference": True,
        "supportingLines": [{"daf": "2a", "startVilnaLine": 1, "endVilnaLine": min(2, len(real_2a_lines))}],
    }
    audit["boundaryLeakageSweep"] = [e for e in audit["boundaryLeakageSweep"] if e["path"] != reason_path] + [
        {"path": reason_path, "importsNextDafConclusion": False}
    ]
    rec = build_certified(MODULE, daf, doc2, sugya2, audit)
    state, problems = certificate_status(MODULE, daf, doc2, sugya2, rec)
    assert state == "CERTIFIED", problems

    # Invalid: line range past the real target daf's actual line count.
    audit2 = clean_audit(MODULE, daf, doc2, sugya2)
    idx2 = next(i for i, e in enumerate(audit2["fieldInventory"]) if e["path"] == reason_path)
    audit2["fieldInventory"][idx2] = {
        "path": reason_path, "verdict": "SUPPORTED", "boundarySafe": True, "crossReference": True,
        "supportingLines": [{"daf": "2a", "startVilnaLine": 1, "endVilnaLine": len(real_2a_lines) + 500}],
    }
    rec2 = build_certified(MODULE, daf, doc2, sugya2, audit2)
    state2, problems2 = certificate_status(MODULE, daf, doc2, sugya2, rec2)
    assert state2 != "CERTIFIED"


def test_9_complete_cannot_skip_boundary_leakage_sweep():
    """Item 5: the boundary-leakage sweep is mandatory for EVERY daf,
    including one honestly (or dishonestly) declared COMPLETE."""
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya, daf_end_state="COMPLETE")
    del audit["boundaryLeakageSweep"]
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("boundaryLeakageSweep" in p for p in problems), problems


def test_10_sweep_flag_true_blocks_regardless_of_declared_end_state():
    """Item 5: importsNextDafConclusion=True blocks certification whether
    the reviewer declared COMPLETE or an open state -- dafEndState is
    evidence, never a gate on whether the sweep is honored."""
    daf, doc, sugya = load_target()
    for end_state in ("COMPLETE", "MID_ARGUMENT"):
        audit = clean_audit(MODULE, daf, doc, sugya, daf_end_state=end_state)
        audit["boundaryLeakageSweep"][0]["importsNextDafConclusion"] = True
        rec = build_certified(MODULE, daf, doc, sugya, audit)
        state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
        assert state != "CERTIFIED", end_state
        assert any("importing the next daf's conclusion" in p for p in problems), (end_state, problems)


def test_11_open_ending_sweep_requires_nonblank_note():
    """Item 5 (stricter mode): an open dafEndState raises the evidentiary
    burden -- every sweep entry needs an explicit justification, not just
    the same boolean required for a COMPLETE daf."""
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya, daf_end_state="MID_ARGUMENT")
    for e in audit["boundaryLeakageSweep"]:
        e.pop("note", None)
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("requires a nonblank note" in p for p in problems), problems


def test_12_stale_content_sweep_finding_blocks_certification():
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya)
    audit["staleContentSweep"]["entries"] = [
        {"category": c, "found": (c == "old_conclusion_in_secondary_field")}
        for c in STALE_SWEEP_CATEGORIES
    ]
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("old_conclusion_in_secondary_field" in p and "unresolved" in p for p in problems), problems


def test_13_missing_field_from_inventory_fails():
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya)
    assert len(audit["fieldInventory"]) > 1
    dropped = audit["fieldInventory"][0]["path"]
    audit["fieldInventory"] = audit["fieldInventory"][1:]
    audit["boundaryLeakageSweep"] = [e for e in audit["boundaryLeakageSweep"] if e["path"] != dropped]
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("omits" in p and "expected path" in p for p in problems), problems


def test_14_stale_final_audit_fingerprint_fails():
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya)
    audit["auditedSemanticFingerprint"] = "0" * 64
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("auditedSemanticFingerprint" in p for p in problems), problems


def test_15_semantic_edit_after_final_audit_makes_certificate_stale():
    daf, doc, sugya = load_target()
    rec = build_certified(MODULE, daf, doc, sugya)
    state, _ = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state == "CERTIFIED"

    edited_doc = copy.deepcopy(doc)
    edited_sugya = next(s for s in edited_doc["sugyot"] if s["id"] == SID)
    edited_sugya.setdefault("display", {})["title"] = edited_sugya.get("display", {}).get("title", "") + " EDITED"
    state2, problems2 = certificate_status(MODULE, daf, edited_doc, edited_sugya, rec)
    assert state2 != "CERTIFIED"
    assert any("stale" in p.lower() for p in problems2), problems2


def test_16_source_support_outside_authorized_range_fails():
    """Source-support lines outside the authorized daf/sugya range fail,
    even when boundarySafe is falsely declared true. dafLevel.* paths are
    exempt from per-sugya containment (a shared page claim may cite any
    line on the current daf), so this targets an ordinary sugya-scoped
    SEMANTIC field instead."""
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya)
    lr = sugya["lineRange"]
    target_index = next(
        i for i, e in enumerate(audit["fieldInventory"])
        if e["verdict"] == "SUPPORTED" and not e["path"].startswith("dafLevel.")
    )
    target_path = audit["fieldInventory"][target_index]["path"]
    out_of_range_entry = {
        "path": target_path,
        "verdict": "SUPPORTED",
        "boundarySafe": True,  # falsely declared safe
        "crossReference": False,
        "supportingLines": [{"daf": daf, "startVilnaLine": lr["endVilnaLine"] + 5, "endVilnaLine": lr["endVilnaLine"] + 6}],
    }
    audit["fieldInventory"][target_index] = out_of_range_entry
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("outside the authorized" in p or "does not match the mechanically" in p for p in problems), problems

    # Citing a DIFFERENT daf without crossReference is the same failure mode.
    next_daf_entry = dict(out_of_range_entry)
    next_daf_entry["supportingLines"] = [{"daf": "differentdaf", "startVilnaLine": 1, "endVilnaLine": 1}]
    audit2 = clean_audit(MODULE, daf, doc, sugya)
    audit2["fieldInventory"][target_index] = next_daf_entry
    rec2 = build_certified(MODULE, daf, doc, sugya, audit2)
    state2, _ = certificate_status(MODULE, daf, doc, sugya, rec2)
    assert state2 != "CERTIFIED"


def test_17_reused_reviewer_context_fails():
    """Reusing the same actual reviewer context for the supposedly
    independent pass fails, even with different reviewId strings."""
    daf, doc, sugya = load_target()
    source_fp, semantic_fp = fingerprints(MODULE, daf, doc, sugya)
    audit = clean_audit(MODULE, daf, doc, sugya)
    rec = make_certified_record(
        MODULE, daf, doc, sugya,
        base_review("pass-A", "same-context", "VERIFIED", source_fp, semantic_fp),
        base_review("pass-B", "same-context", "CONFIRMED", source_fp, semantic_fp),
        audit,
        "deadbeef",
    )
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("reviewer contexts" in p for p in problems), problems


def test_18_final_auditor_context_same_as_second_reviewer_fails():
    """Item 6: the final auditor context must differ from BOTH the first
    and second pass reviewer contexts, not only the first."""
    daf, doc, sugya = load_target()
    rec = build_certified(MODULE, daf, doc, sugya)
    tampered = copy.deepcopy(rec)
    tampered["finalAudit"]["auditorContextId"] = tampered["secondPass"]["reviewerContextId"]
    state, problems = certificate_status(MODULE, daf, doc, sugya, tampered)
    assert state != "CERTIFIED"
    assert any("auditorContextId must differ from secondPass" in p for p in problems), problems


def test_19_final_audit_reviewid_must_differ_from_first_and_second():
    daf, doc, sugya = load_target()
    rec = build_certified(MODULE, daf, doc, sugya)
    tampered = copy.deepcopy(rec)
    tampered["finalAudit"]["reviewId"] = tampered["firstPass"]["reviewId"]
    state, problems = certificate_status(MODULE, daf, doc, sugya, tampered)
    assert state != "CERTIFIED"
    assert any("finalAudit.reviewId must differ from firstPass" in p for p in problems), problems

    tampered2 = copy.deepcopy(rec)
    tampered2["finalAudit"]["reviewId"] = tampered2["secondPass"]["reviewId"]
    state2, problems2 = certificate_status(MODULE, daf, doc, sugya, tampered2)
    assert state2 != "CERTIFIED"
    assert any("finalAudit.reviewId must differ from secondPass" in p for p in problems2), problems2


def test_migration_is_one_time_and_preserves_evidence():
    data = {
        "schemaVersion": "1.0",
        "module": MODULE,
        "strictMode": False,
        "records": {
            "x": {
                "sugyaId": "x", "daf": "2a", "state": "CERTIFIED",
                "sourceFingerprint": "src-a", "semanticFingerprint": "sem-a",
                "firstPass": {"reviewId": "r1", "verdict": "VERIFIED"},
                "secondPass": {"reviewId": "r2", "verdict": "CONFIRMED"},
                "certifiedAtCommit": "deadbeef",
            },
            "y": {"sugyaId": "y", "daf": "2a", "state": "REPAIR_REQUIRED", "firstPass": {}},
        },
    }
    migrated, count = migrate(data, "commit123")
    assert count == 1
    assert migrated["schemaVersion"] == CERT_SCHEMA_VERSION
    assert migrated["records"]["x"]["state"] == "REVALIDATION_REQUIRED"
    assert migrated["records"]["x"]["sourceFingerprint"] == "src-a"
    assert migrated["records"]["x"]["semanticFingerprint"] == "sem-a"
    assert migrated["records"]["x"]["certifiedAtCommit"] == "deadbeef"
    assert migrated["records"]["x"]["migration"]["fromSchemaVersion"] == "1.0"
    assert migrated["records"]["y"] == data["records"]["y"]

    try:
        migrate(migrated, "commit456")
        raise AssertionError("migrating an already-2.0 registry must be refused")
    except ValueError:
        pass


def test_ratchet_carveout_is_narrow_and_self_disabling():
    old_record = {"state": "CERTIFIED", "sourceFingerprint": "s1", "semanticFingerprint": "m1"}
    good_new_record = {
        "state": "REVALIDATION_REQUIRED",
        "sourceFingerprint": "s1", "semanticFingerprint": "m1",
        "migration": {"fromSchemaVersion": "1.0"},
    }
    assert allowed_schema_migration_downgrade("1.0", CERT_SCHEMA_VERSION, old_record, good_new_record) is True
    assert allowed_schema_migration_downgrade(CERT_SCHEMA_VERSION, CERT_SCHEMA_VERSION, old_record, good_new_record) is False
    unmarked = dict(good_new_record)
    del unmarked["migration"]
    assert allowed_schema_migration_downgrade("1.0", CERT_SCHEMA_VERSION, old_record, unmarked) is False
    smuggled = dict(good_new_record)
    smuggled["semanticFingerprint"] = "TAMPERED"
    assert allowed_schema_migration_downgrade("1.0", CERT_SCHEMA_VERSION, old_record, smuggled) is False
    assert allowed_schema_migration_downgrade("1.0", CERT_SCHEMA_VERSION, old_record, None) is False


def test_enrichment_schema_equivalence_is_lossless_and_narrow():
    known = {"yoma-002a-s01", "yoma-002a-s02"}
    kinds = {"requires-understanding", "visualizable-elements", "difficulty"}
    old_sugya = {
        "id": "yoma-002a-s01",
        "requiresUnderstanding": ["Background wording", "yoma-002a-s02"],
        "visualizableElements": [
            "bare wording",
            {"description": "full wording", "label": "short", "type": "diagram"},
            {"label": "label-only wording", "type": "text"},
        ],
        "difficulty": "introductory",
    }
    new_sugya = {
        "id": "yoma-002a-s01",
        "requiresUnderstanding": ["yoma-002a-s02"],
        "prerequisiteKnowledge": ["Background wording"],
        "visualizableElements": [
            {"item": "bare wording"},
            {"item": "full wording", "label": "short", "type": "diagram"},
            {"item": "label-only wording", "type": "text"},
        ],
        "difficulty": "intro",
    }
    old_doc, new_doc = {"sugyot": [old_sugya]}, {"sugyot": [new_sugya]}
    assert schema_migration_equivalent(old_doc, old_sugya, new_doc, new_sugya, known, kinds)
    paths = _migration_path_map(old_sugya, known, kinds)
    assert paths["requiresUnderstanding[0]"] == "prerequisiteKnowledge[0]"
    assert paths["requiresUnderstanding[1]"] == "requiresUnderstanding[0]"
    assert paths["visualizableElements[0]"] == "visualizableElements[0].item"
    assert paths["visualizableElements[1].description"] == "visualizableElements[1].item"
    assert paths["visualizableElements[2].label"] == "visualizableElements[2].item"

    for mutate in (
        lambda s: s["prerequisiteKnowledge"].__setitem__(0, "Changed wording"),
        lambda s: s["requiresUnderstanding"].clear(),
        lambda s: s["visualizableElements"][1].__setitem__("type", "timeline"),
        lambda s: s.__setitem__("difficulty", "advanced"),
    ):
        tampered = copy.deepcopy(new_sugya)
        mutate(tampered)
        assert not schema_migration_equivalent(
            old_doc, old_sugya, {"sugyot": [tampered]}, tampered, known, kinds
        )

    # An undeclared kind is never silently normalized.
    assert not schema_migration_equivalent(
        old_doc, old_sugya, new_doc, new_sugya, known, {"difficulty"}
    )


def test_related_sugyot_migration_is_representation_only():
    known = {"yoma-002a-s01", "yoma-002a-s02", "yoma-003b-s01"}
    kinds = {"related-sugyot"}
    old_sugya = {"id": "yoma-002a-s01",
                 "relatedSugyot": ["yoma-003b-s01", {"daf": "2a", "sugyaId": "yoma-002a-s02", "reason": "Same case."}]}
    new_sugya = {"id": "yoma-002a-s01",
                 "relatedSugyot": [{"daf": "3b", "sugyaId": "yoma-003b-s01"},
                                   {"daf": "2a", "sugyaId": "yoma-002a-s02", "reason": "Same case."}]}
    old_doc, new_doc = {"sugyot": [old_sugya]}, {"sugyot": [new_sugya]}
    assert schema_migration_equivalent(old_doc, old_sugya, new_doc, new_sugya, known, kinds)
    paths = _migration_path_map(old_sugya, known, kinds)
    assert sorted(paths["relatedSugyot[0]"]) == ["relatedSugyot[0].daf", "relatedSugyot[0].sugyaId"]
    for mutate in (
        lambda s: s["relatedSugyot"][0].__setitem__("sugyaId", "yoma-002a-s02"),
        lambda s: s["relatedSugyot"][0].__setitem__("reason", "Invented reason."),
        lambda s: s["relatedSugyot"].pop(),
    ):
        tampered = copy.deepcopy(new_sugya)
        mutate(tampered)
        assert not schema_migration_equivalent(
            old_doc, old_sugya, {"sugyot": [tampered]}, tampered, known, kinds)
    # Undeclared kind is never silently normalized.
    assert not schema_migration_equivalent(old_doc, old_sugya, new_doc, new_sugya, known, {"difficulty"})


def _git(args, cwd):
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)


def _make_repo_copy_fixture():
    """A disposable tar+git-init copy of the real repo, exactly the pattern
    used by test_worker_pipeline_integration.py, so semantic_repair_scope_v2.py
    (which resolves its own repo root from __file__) operates on a throwaway
    copy instead of the real working tree."""
    tmp = Path(tempfile.mkdtemp(prefix="mysugya-glossary-scope-fixture-"))
    dest = tmp / "repo"
    dest.mkdir()
    r = subprocess.run(
        "tar --exclude=.git --exclude=node_modules --exclude=dist --exclude=__pycache__ "
        "-cf - . | tar -xf - -C %s" % dest,
        shell=True, cwd=str(REPO), capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stderr
    _git(["init", "-q"], dest)
    _git(["config", "core.hooksPath", "githooks"], dest)
    hook = dest / "githooks" / "pre-commit"
    hook.write_text("#!/bin/sh\nexit 0\n")
    hook.chmod(0o755)
    _git(["add", "-A", "-f"], dest)
    _git(["-c", "user.email=t@t.local", "-c", "user.name=t", "commit", "-q", "-m", "base"], dest)
    base_sha = _git(["rev-parse", "HEAD"], dest).stdout.strip()
    return dest, base_sha


def test_20_glossary_repair_scope_requires_full_daf_target():
    """Item 3: a same-daf glossary correction is permitted only when every
    sugya on that daf is named in the manifest, exactly like a summary edit;
    a partial-scope glossary edit still fails."""
    dest, base_sha = _make_repo_copy_fixture()
    try:
        learn_path = dest / "modules/yoma/assets/learning/yoma/2a.learning.json"
        doc = json.loads(learn_path.read_text(encoding="utf-8"))
        sugya_ids = [s["id"] for s in doc["sugyot"]]
        assert len(sugya_ids) >= 2, "2a fixture must have multiple sugyot for this test"
        doc["glossary"] = list(doc.get("glossary") or []) + [{"he": "test", "translit": "test", "en": "new definition"}]
        learn_path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

        registry_path = dest / "docs/reports/data/yoma-semantic-certifications.json"
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        registry["_testTouch"] = True
        registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

        manifest_path = dest / ".semantic-repair-manifest.json"

        # Partial scope: only one sugya named -> FAIL.
        manifest_path.write_text(json.dumps({
            "schemaVersion": "1.0", "type": "semantic-daf-repair", "module": "yoma",
            "daf": "2a", "sugyaIds": [sugya_ids[0]], "firstReviewId": "test-review",
        }), encoding="utf-8")
        _git(["add", "-A"], dest)
        _git(["-c", "user.email=t@t.local", "-c", "user.name=t", "commit", "-q", "-m", "partial glossary edit"], dest)
        r = subprocess.run(
            ["python3", "scripts/semantic_repair_scope_v2.py", "--base", base_sha],
            cwd=str(dest), capture_output=True, text=True,
        )
        assert r.returncode != 0 and "glossary" in (r.stdout + r.stderr), (r.stdout, r.stderr)

        # Full scope: every sugya on the daf named -> PASS.
        manifest_path.write_text(json.dumps({
            "schemaVersion": "1.0", "type": "semantic-daf-repair", "module": "yoma",
            "daf": "2a", "sugyaIds": sugya_ids, "firstReviewId": "test-review",
        }), encoding="utf-8")
        _git(["add", "-A"], dest)
        _git(["-c", "user.email=t@t.local", "-c", "user.name=t", "commit", "-q", "-m", "full-daf glossary edit"], dest)
        r2 = subprocess.run(
            ["python3", "scripts/semantic_repair_scope_v2.py", "--base", base_sha],
            cwd=str(dest), capture_output=True, text=True,
        )
        assert r2.returncode == 0, (r2.stdout, r2.stderr)
    finally:
        shutil.rmtree(dest.parent, ignore_errors=True)


def test_21_requires_understanding_legacy_prose_is_semantic():
    """Round-3 item 1: requiresUnderstanding scalar values are STRUCTURAL
    only when they actually resolve to a real sugya id. Legacy prose --
    the real shape currently in Yoma 7a's requiresUnderstanding, e.g. "The
    hutrah/dchuya framework from 6b" -- is SEMANTIC and must be source-
    supported, never NONFACTUAL, regardless of its container key."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    sugya2["requiresUnderstanding"] = [
        "The hutrah/dchuya framework from 6b",
        "What makes an offering 'communal' and what makes it 'fixed time'",
    ]
    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    ru_paths = [p for p in paths if p.startswith("requiresUnderstanding[")]
    assert ru_paths, sorted(paths)
    assert all(paths[p] == "SEMANTIC" for p in ru_paths), paths

    # The old escape (NONFACTUAL under cover of the container key) still fails.
    audit = clean_audit(MODULE, daf, doc2, sugya2)
    idx = next(i for i, e in enumerate(audit["fieldInventory"]) if e["path"] == ru_paths[0])
    audit["fieldInventory"][idx] = {"path": ru_paths[0], "verdict": "NONFACTUAL", "boundarySafe": True, "crossReference": False}
    rec = build_certified(MODULE, daf, doc2, sugya2, audit)
    state, problems = certificate_status(MODULE, daf, doc2, sugya2, rec)
    assert state != "CERTIFIED"
    assert any("NONFACTUAL is not a legal verdict" in p for p in problems), problems


def test_22_requires_understanding_valid_sugya_id_is_structural():
    """Round-3 item 1: a requiresUnderstanding value that actually resolves
    to a real sugya id in the live corpus is legitimately STRUCTURAL."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    real_other_id = "yoma-002a-s01"
    sugya2["requiresUnderstanding"] = [real_other_id]
    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    ru_path = next(p for p in paths if p.startswith("requiresUnderstanding["))
    assert paths[ru_path] == "STRUCTURAL", paths

    audit = clean_audit(MODULE, daf, doc2, sugya2)
    rec = build_certified(MODULE, daf, doc2, sugya2, audit)
    state, problems = certificate_status(MODULE, daf, doc2, sugya2, rec)
    assert state == "CERTIFIED", problems


def test_23_unknown_field_named_type_does_not_become_structural():
    """Round-3 item 2: classification is PATH-based, not key-name-based, for
    controlled metadata. A brand-new, unrelated field literally named "type"
    that does not match any known METADATA path defaults to SEMANTIC -- it
    never silently inherits STRUCTURAL from the generic key name."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    sugya2["totallyHypotheticalFutureField"] = {"type": "a made-up classification asserting something about this sugya"}
    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    type_path = "totallyHypotheticalFutureField.type"
    assert type_path in paths
    assert paths[type_path] == "SEMANTIC", paths


def test_24_known_metadata_paths_require_explicit_verdict():
    """Round-3 item 2: known METADATA paths (argumentFlow step type,
    learning.takeaway.type, difficulty, etc.) must appear in the inventory
    with an explicit verdict. NONFACTUAL is illegal for them (they are
    meaningful editorial content, unlike a bare STRUCTURAL id/coordinate),
    and REVIEWED requires a nonblank justifying note -- a bare boolean would
    be exactly the kind of unfalsifiable claim schema 2.0 rejects."""
    daf, doc, sugya = load_target()
    paths = dict(enumerate_semantic_paths(MODULE, doc, sugya))
    metadata_paths = [p for p, cls in paths.items() if cls == "METADATA"]
    assert metadata_paths, "expected at least one METADATA path (e.g. argumentFlow[*].type/learning.takeaway.type)"

    audit = clean_audit(MODULE, daf, doc, sugya)
    idx = next(i for i, e in enumerate(audit["fieldInventory"]) if e["path"] == metadata_paths[0])
    audit["fieldInventory"][idx] = {"path": metadata_paths[0], "verdict": "NONFACTUAL", "boundarySafe": True, "crossReference": False}
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("not a legal verdict" in p for p in problems), problems

    audit2 = clean_audit(MODULE, daf, doc, sugya)
    idx2 = next(i for i, e in enumerate(audit2["fieldInventory"]) if e["path"] == metadata_paths[0])
    audit2["fieldInventory"][idx2] = {"path": metadata_paths[0], "verdict": "REVIEWED", "boundarySafe": True, "crossReference": False}
    rec2 = build_certified(MODULE, daf, doc, sugya, audit2)
    state2, problems2 = certificate_status(MODULE, daf, doc, sugya, rec2)
    assert state2 != "CERTIFIED"
    assert any("REVIEWED entries require a nonblank note" in p for p in problems2), problems2


def test_25_new_daf_level_field_automatically_fingerprinted_and_inventoried():
    """Round-3 item 3: daf-level enumeration is exhaustive, not limited to
    summary and glossary. A brand-new top-level daf field is automatically
    part of both semanticFingerprint and the audited fieldInventory, and
    editing it after certification makes the certificate stale."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    doc2["totallyNewDafLevelField"] = "a brand new authored claim about the whole daf"
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)

    paths = dict(enumerate_semantic_paths(MODULE, doc2, sugya2))
    assert "dafLevel.totallyNewDafLevelField" in paths
    assert paths["dafLevel.totallyNewDafLevelField"] == "SEMANTIC"

    rec = build_certified(MODULE, daf, doc2, sugya2)
    state, problems = certificate_status(MODULE, daf, doc2, sugya2, rec)
    assert state == "CERTIFIED", problems

    edited_doc = copy.deepcopy(doc2)
    edited_doc["totallyNewDafLevelField"] = "an edit that was never certified"
    edited_sugya = next(s for s in edited_doc["sugyot"] if s["id"] == SID)
    state2, problems2 = certificate_status(MODULE, daf, edited_doc, edited_sugya, rec)
    assert state2 != "CERTIFIED"
    assert any("semanticFingerprint is stale" in p for p in problems2), problems2


def test_26_duplicate_stale_sweep_category_fails():
    """Round-3 item 4: each staleContentSweep category must appear exactly
    once; a duplicate (even with conflicting found values) fails
    certification rather than silently picking a winner."""
    daf, doc, sugya = load_target()
    audit = clean_audit(MODULE, daf, doc, sugya)
    entries = [{"category": c, "found": False} for c in STALE_SWEEP_CATEGORIES]
    entries.append({"category": STALE_SWEEP_CATEGORIES[0], "found": True})  # conflicting duplicate
    audit["staleContentSweep"]["entries"] = entries
    rec = build_certified(MODULE, daf, doc, sugya, audit)
    state, problems = certificate_status(MODULE, daf, doc, sugya, rec)
    assert state != "CERTIFIED"
    assert any("duplicate category" in p for p in problems), problems


def _with_worker_manifest(head_manifest, base_manifest_by_ref):
    """Monkeypatch REPO (for the head manifest file) and load_json_at (for
    the base-ref manifest lookup) so active_schema_migration can be tested
    without a real git history. Returns a context manager-like pair of
    (setup, teardown) via try/finally in the caller.
    """
    tmp = tempfile.mkdtemp()
    tmp_path = Path(tmp)
    if head_manifest is not None:
        (tmp_path / ".worker-manifest.json").write_text(json.dumps(head_manifest), encoding="utf-8")
    original_repo = vsc.REPO
    original_load_json_at = vsc.load_json_at

    def fake_load_json_at(ref, rel):
        assert rel == ".worker-manifest.json"
        return base_manifest_by_ref.get(ref)

    vsc.REPO = tmp_path
    vsc.load_json_at = fake_load_json_at
    return tmp, original_repo, original_load_json_at


def _restore_worker_manifest(tmp, original_repo, original_load_json_at):
    vsc.REPO = original_repo
    vsc.load_json_at = original_load_json_at
    shutil.rmtree(tmp, ignore_errors=True)


VALID_MANIFEST = {
    "type": "enrichment-schema-migration",
    "module": MODULE,
    "authorizations": ["authorizeMigration"],
    "migrationKinds": ["difficulty"],
}


def test_27_unchanged_migration_manifest_vs_base_is_inactive():
    """A merged migration manifest that is byte-identical between base and
    head must not keep granting the representation-only ratchet exception on
    later ordinary PRs -- only the manifest's own introduction/change should."""
    ctx = _with_worker_manifest(VALID_MANIFEST, {"origin/main": VALID_MANIFEST})
    try:
        assert active_schema_migration(MODULE, "origin/main") == set()
    finally:
        _restore_worker_manifest(*ctx)


def test_28_newly_introduced_migration_manifest_vs_base_is_active():
    """The actual migration PR, where base has no manifest yet, must still
    receive the representation-only comparison."""
    ctx = _with_worker_manifest(VALID_MANIFEST, {"origin/main": None})
    try:
        assert active_schema_migration(MODULE, "origin/main") == {"difficulty"}
    finally:
        _restore_worker_manifest(*ctx)


def test_29_changed_migration_manifest_vs_base_is_active():
    """A manifest whose declared kinds changed relative to base (e.g. widened
    or narrowed mid-migration) is treated as active, not stale."""
    old_manifest = dict(VALID_MANIFEST, migrationKinds=["visualizable-elements"])
    ctx = _with_worker_manifest(VALID_MANIFEST, {"origin/main": old_manifest})
    try:
        assert active_schema_migration(MODULE, "origin/main") == {"difficulty"}
    finally:
        _restore_worker_manifest(*ctx)


def test_30_migration_manifest_without_base_preserves_helper_behavior():
    """scripts/migrate_enrichment_schema_certifications.py calls
    active_schema_migration with no base argument and must keep working
    unconditionally on a real migration branch, even once the manifest is
    identical to some ref (base comparison is opt-in via the base argument)."""
    ctx = _with_worker_manifest(VALID_MANIFEST, {"some-ref": VALID_MANIFEST})
    try:
        assert active_schema_migration(MODULE) == {"difficulty"}
        assert active_schema_migration(MODULE, "some-ref") == set()
    finally:
        _restore_worker_manifest(*ctx)


def test_31_invalid_migration_manifest_is_never_active():
    """An unauthorized or malformed manifest stays inactive regardless of
    base, protecting the ordinary ratchet from an unauthorized carve-out."""
    unauthorized = dict(VALID_MANIFEST, authorizations=[])
    ctx = _with_worker_manifest(unauthorized, {"origin/main": None})
    try:
        assert active_schema_migration(MODULE, "origin/main") == set()
        assert active_schema_migration(MODULE) == set()
    finally:
        _restore_worker_manifest(*ctx)


GOOD_CONTINUITY = {"continuesFromPreviousAmud": True, "previousAmud": "41b", "startVilnaLine": 1, "endVilnaLine": 3,
                   "justification": "the dispute on 41b continues: 42a line 1 answers the question asked there"}


def _context_case(path_pick, cite_daf, note, start=None, continuity="default", role="auto", lines=(1, 2), extra_line=None,
                  background_only=True):
    """Build a 42a-s01 audit where one field cites another amud as continuation context."""
    daf, doc, sugya = load_target()
    doc2 = copy.deepcopy(doc)
    sugya2 = next(s for s in doc2["sugyot"] if s["id"] == SID)
    if start is not None:
        sugya2["lineRange"] = dict(sugya2["lineRange"], startVilnaLine=start)
    audit = clean_audit(MODULE, daf, doc2, sugya2)
    if continuity == "default":
        audit["continuity"] = dict(GOOD_CONTINUITY)
    elif continuity is not None:
        audit["continuity"] = continuity
    idx = next(i for i, e in enumerate(audit["fieldInventory"]) if path_pick(e["path"]) and e["verdict"] == "SUPPORTED")
    path = audit["fieldInventory"][idx]["path"]
    sl = [{"daf": cite_daf, "startVilnaLine": lines[0], "endVilnaLine": lines[1]}]
    if extra_line:
        sl.append(extra_line)
    entry = {"path": path, "verdict": "SUPPORTED", "boundarySafe": True, "crossReference": True, "supportingLines": sl}
    if role == "auto":
        entry["supportRole"] = "speaker" if path.endswith(".speaker") else "background"
        if not path.endswith(".speaker") and background_only is not None:
            entry["backgroundOnly"] = background_only
    elif role is not None:
        entry["supportRole"] = role
    if note is not None:
        entry["note"] = note
    audit["fieldInventory"][idx] = entry
    rec = build_certified(MODULE, daf, doc2, sugya2, audit)
    return certificate_status(MODULE, daf, doc2, sugya2, rec)


SPEAKER = lambda p: p.startswith("argumentFlow[") and p.endswith(".speaker")
PREREQ = lambda p: p.startswith("prerequisiteKnowledge[")


def test_32_context_crossreference_speaker_and_prerequisite_from_previous_amud():
    """Owner-approved narrow rule: with a reviewed continuity determination, a line-1 sugya may cite the
    immediately preceding amud for a step speaker or a background prerequisite."""
    for pick in (SPEAKER, PREREQ):
        state, problems = _context_case(pick, "41b", "the speaker is named on 41b where the argument begins")
        assert state == "CERTIFIED", problems


def test_33_context_crossreference_refused_for_other_fields():
    """Conclusions and other local claims never get the context rule, even with a continuity determination."""
    for pick in (lambda p: p.startswith("learning."), lambda p: p == "finalRuling" or p.startswith("display.")):
        state, problems = _context_case(pick, "41b", "continuity note", role="background")
        assert state != "CERTIFIED" and any("crossReference is not permitted" in p for p in problems), problems


def test_34_context_crossreference_only_immediately_preceding_amud():
    for d in ("41a", "42b"):
        state, problems = _context_case(PREREQ, d, "continuity note")
        assert state != "CERTIFIED", problems


def test_35_context_crossreference_requires_note_role_and_continuity():
    for note in (None, "", "   "):
        assert _context_case(PREREQ, "41b", note)[0] != "CERTIFIED"
    # a line-1 sugya WITHOUT an established continuity determination cannot use the rule
    assert _context_case(PREREQ, "41b", "continuity note", continuity=None)[0] != "CERTIFIED"
    # an irrelevant or weak justification, a false flag, or the wrong amud invalidates it
    for bad in (dict(GOOD_CONTINUITY, justification="x"), dict(GOOD_CONTINUITY, continuesFromPreviousAmud=False),
                dict(GOOD_CONTINUITY, previousAmud="41a"), dict(GOOD_CONTINUITY, endVilnaLine=999)):
        assert _context_case(PREREQ, "41b", "continuity note", continuity=bad)[0] != "CERTIFIED", bad
    # the role must be declared and must match the field kind; 'conclusion' is never a context role
    for role in (None, "conclusion", "speaker"):
        assert _context_case(PREREQ, "41b", "continuity note", role=role)[0] != "CERTIFIED", role
    assert _context_case(SPEAKER, "41b", "continuity note", role="background")[0] != "CERTIFIED"


def test_38_mixed_prerequisite_cannot_use_the_context_rule():
    """A prerequisite that is not attested background-only (e.g. it also asserts a conclusion about this sugya)
    cannot be supported by the previous amud alone: it must be split and the claim supported locally."""
    for bo in (None, False, "yes"):
        assert _context_case(PREREQ, "41b", "continuity note", background_only=bo)[0] != "CERTIFIED", bo


def test_36_context_crossreference_requires_sugya_starting_at_line_1():
    state, problems = _context_case(PREREQ, "41b", "continuity note", start=2)
    assert state != "CERTIFIED", problems


def test_37_context_crossreference_lines_must_exist_and_lie_in_the_continuity_range():
    # outside the declared continuity lines
    assert _context_case(PREREQ, "41b", "continuity note", lines=(5, 6))[0] != "CERTIFIED"
    # nonexistent lines on the preceding amud
    assert _context_case(PREREQ, "41b", "continuity note", lines=(500, 501),
                         continuity=dict(GOOD_CONTINUITY, endVilnaLine=3))[0] != "CERTIFIED"
    # mixed references: one context line plus a line on another amud
    assert _context_case(PREREQ, "41b", "continuity note",
                         extra_line={"daf": "40a", "startVilnaLine": 1, "endVilnaLine": 1})[0] != "CERTIFIED"


def test_38_catchword_row_is_the_only_source_store_change_a_semantic_pr_may_make():
    """Owner decision 2026-12-10: a semantic repair PR may add the one printed
    catchword row a page is missing, and nothing else in source_store.js."""
    dest, base_sha = _make_repo_copy_fixture()
    try:
        store = dest / "modules/yoma/source_store.js"
        original = store.read_text(encoding="utf-8")
        lines = original.split("\n")
        # After the last segment of the first daf block: find the first "        ]," that closes a lines array.
        at = next(i for i, line in enumerate(lines) if line == "        ],")
        row = ['          { kind: "gemara", he: "\u05d3\u05db\u05dc",', '          vilna_line: 99, en: "" },']
        learn_path = dest / "modules/yoma/assets/learning/yoma/2a.learning.json"
        doc = json.loads(learn_path.read_text(encoding="utf-8"))
        ids = [x["id"] for x in doc["sugyot"]]
        doc["sugyot"][-1]["lineRange"]["endVilnaLine"] += 1
        learn_path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        registry_path = dest / "docs/reports/data/yoma-semantic-certifications.json"
        registry_path.write_text(registry_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        manifest_path = dest / ".semantic-repair-manifest.json"
        approval = "Owner approved the row on a decision card, 2026-12-10."

        def attempt(store_lines, manifest_extra, sugya_ids=ids):
            store.write_text("\n".join(store_lines), encoding="utf-8")
            manifest = {"schemaVersion": "1.0", "type": "semantic-daf-repair", "module": "yoma", "daf": "2a",
                        "sugyaIds": sugya_ids, "firstReviewId": "test-review"}
            manifest.update(manifest_extra)
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            _git(["add", "-A"], dest)
            _git(["-c", "user.email=t@t.local", "-c", "user.name=t", "commit", "-q", "-m", "attempt"], dest)
            r = subprocess.run(["python3", "scripts/semantic_repair_scope_v2.py", "--base", base_sha],
                               cwd=str(dest), capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr

        good_store = lines[:at] + row + lines[at:]
        good = {"catchwordRow": {"vilnaLine": 99, "authorization": "ownerApprovedCatchwordRow", "approval": approval}}
        code, out = attempt(good_store, {})
        assert code != 0 and "protected" in out, out
        code, out = attempt(good_store, good)
        assert code == 0, out
        code, out = attempt(good_store, {"catchwordRow": {"vilnaLine": 99, "authorization": "self", "approval": approval}})
        assert code != 0, out
        code, out = attempt(good_store, {"catchwordRow": dict(good["catchwordRow"], vilnaLine=98)})
        assert code != 0 and "vilna_line" in out, out
        code, out = attempt(good_store, good, sugya_ids=ids[:1])
        assert code != 0 and "every sugya" in out, out
        edited = list(good_store)
        target = next(i for i, line in enumerate(edited) if "vilna_line: 1," in line)
        edited[target] = edited[target].replace("vilna_line: 1,", "vilna_line: 1 ,")
        code, out = attempt(edited, good)
        assert code != 0 and "may not remove or change" in out, out
        long_row = ['          { kind: "gemara", he: "' + "\u05d0" * 40 + '",', row[1]]
        code, out = attempt(lines[:at] + long_row + lines[at:], good)
        assert code != 0 and "short gemara segment" in out, out
        code, out = attempt(lines[:at] + row + row + lines[at:], good)
        assert code != 0 and "exactly the two lines" in out, out
    finally:
        shutil.rmtree(dest.parent, ignore_errors=True)


def test_38b_missing_segment_adds_exactly_the_stored_sefaria_segment():
    import semantic_repair_scope_v2 as scope
    block = ['  "48a": {', '          { kind: "gemara", he: "\u05d0",', '          vilna_line: 1, en: "a" },', "        ],"]
    after = ['  "48b": {', "  },"]
    old = "\n".join(block + after)
    row = ['          { kind: "gemara", he: "\u05d1 \u05d2\\n\u05d3",', '          vilna_line: 32, en: "<b>b</b> \\"q\\"" },']
    snap = {"he": ["\u05d0", "\u05d1 \u05d2 \u05d3"], "en": ["a", '<b>b</b> "q"']}
    listed = {"exceptions": [{"kind": "missing-segment", "key": "Yoma.48a.2"}]}
    good = {"sefariaRef": "Yoma.48a.2", "vilnaLine": 32, "authorization": "ownerApprovedMissingSegment",
            "approval": "Owner approved on a decision card, 2026-12-27."}
    keep = scope.ROOT, scope.run, scope.git_json
    root = Path(tempfile.mkdtemp())
    try:
        (root / "modules/yoma").mkdir(parents=True)
        (root / "verification/yoma").mkdir(parents=True)
        scope.ROOT = root
        scope.run = lambda *a: subprocess.CompletedProcess(a, 0, old, "")

        def errors(rows=row, block_=block, after_=after, base=listed, head=None, **change):
            scope.git_json = lambda ref, path: snap if "/sefaria/" in path else base
            (root / "verification/yoma/source_exceptions.json").write_text(json.dumps(head or {"exceptions": []}), encoding="utf-8")
            (root / "modules/yoma/source_store.js").write_text("\n".join(block_[:3] + rows + block_[3:] + after_), encoding="utf-8")
            return " ".join(scope.missing_segment_errors("base", "yoma", {"daf": "48a", "missingSegment": dict(good, **change)}))

        assert errors() == "", errors()
        assert "needs sefariaRef" in errors(authorization="self")
        assert "not a segment of 48a" in errors(sefariaRef="Yoma.48b.2")
        assert "not listed as missing" in errors(base={"exceptions": []})
        assert "remove Yoma.48a.2" in errors(head=listed)
        assert "vilnaLine" in errors(vilnaLine=31)
        # The same letters with two vowel marks stored in the other order pass; another mark does not.
        snap["he"][1] = "\u05d1\u05bc\u05b8 \u05d2 \u05d3"
        assert errors(rows=[row[0].replace("\u05d1", "\u05d1\u05b8\u05bc"), row[1]]) == ""
        assert "Hebrew is not" in errors(rows=[row[0].replace("\u05d1", "\u05d1\u05b7\u05bc"), row[1]])
        snap["he"][1] = "\u05d1 \u05d2 \u05d3"
        assert "Hebrew is not" in errors(rows=[row[0].replace("\u05d3", "\u05d4"), row[1]])
        assert "English is not" in errors(rows=[row[0], row[1].replace("<b>b", "<b>c")])
        assert "two-line shape" in errors(rows=[row[0], row[1] + " { x: 1 },"])
        assert "changes nothing else" in errors(rows=row + row)
        assert "changes nothing else" in errors(block_=[*block[:2], block[2].replace('"a"', '"z"'), block[3]])
        assert "outside the 48a block" in errors(after_=[after[0], "  x,"])
    finally:
        scope.ROOT, scope.run, scope.git_json = keep
        shutil.rmtree(root, ignore_errors=True)


def test_38c_only_the_page_end_rashi_catchword_follows_a_missing_segment():
    import semantic_repair_scope_v2 as scope
    page = {"sugyot": [{"lines": [{"vilnaLine": 1}, {"vilnaLine": 30}]}],
            "rashiTranslations": [{"en": "a", "linkedGemaraLineIds": ["yoma-048a-l30"]}, {"en": "b", "linkedGemaraLineIds": ["yoma-048a-l30"]}]}
    follow = lambda doc, line=32, daf="48a": scope.catchword_follows_missing_segment(doc, "yoma", {"daf": daf, "missingSegment": {"vilnaLine": line}})
    out = follow(page)
    assert out[1] == {"en": "b", "linkedGemaraLineIds": ["yoma-048a-l32"]} and out[0] == page["rashiTranslations"][0], out
    assert page["rashiTranslations"][1]["linkedGemaraLineIds"] == ["yoma-048a-l30"], "the input is not changed"
    assert follow(page, 20) == page["rashiTranslations"], "only a new last line moves the catchword"
    two = json.loads(json.dumps(page))
    two["rashiTranslations"][1]["linkedGemaraLineIds"] = ["yoma-048a-l01", "yoma-048a-l30"]
    assert follow(two) == two["rashiTranslations"], "an entry with another link stays"
    assert scope.catchword_follows_missing_segment(page, "yoma", {"daf": "48a"}) == page["rashiTranslations"], "no missing segment, no change"


def test_39_segment_placement_may_move_a_segment_but_never_a_letter():
    """Owner decision 2026-12-10: with ownerApprovedSegmentPlacement a semantic
    repair PR may move a segment between topics, renumber its printed line or
    move a display break in source_store.js. Hebrew and English must stay
    letter for letter, other daf may not change, and Rashi entries may only
    follow a declared line id rename."""
    dest, base_sha = _make_repo_copy_fixture()
    try:
        store = dest / "modules/yoma/source_store.js"
        lines = store.read_text(encoding="utf-8").split("\n")
        start = next(i for i, line in enumerate(lines) if line.startswith('  "2a": {'))
        end = next(i for i, line in enumerate(lines) if line.startswith('  "2b": {'))
        vl = [i for i in range(start, end) if lines[i].lstrip().startswith("vilna_line:")]
        assert len(vl) >= 3
        learn_path = dest / "modules/yoma/assets/learning/yoma/2a.learning.json"
        base_doc = json.loads(learn_path.read_text(encoding="utf-8"))
        ids = [x["id"] for x in base_doc["sugyot"]]
        registry_path = dest / "docs/reports/data/yoma-semantic-certifications.json"
        registry_path.write_text(registry_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        manifest_path = dest / ".semantic-repair-manifest.json"
        approval = "Owner approved the placement fix on a decision card, 2026-12-10."
        old_id = base_doc["rashiTranslations"][0]["linkedGemaraLineIds"][0]
        good = {"segmentPlacement": {"authorization": "ownerApprovedSegmentPlacement", "approval": approval,
                                     "changes": ["a segment is renumbered"], "lineIdRenames": {old_id: old_id + "x"}}}

        cohort_path = dest / "docs/reports/data/rashi-pilot-cohort.json"
        cohort_base = cohort_path.read_text(encoding="utf-8")
        assert '"%s"' % old_id in cohort_base, "the pilot cohort must name the renamed 2a line for this test"

        def attempt(store_lines, manifest_extra, sugya_ids=ids, rashi=None, cohort=None):
            store.write_text("\n".join(store_lines), encoding="utf-8")
            cohort_path.write_text(cohort(cohort_base) if cohort else cohort_base, encoding="utf-8")
            doc = json.loads(json.dumps(base_doc))
            doc["sugyot"][-1]["lineRange"]["endVilnaLine"] += 1
            if rashi:
                rashi(doc["rashiTranslations"])
            learn_path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            manifest = {"schemaVersion": "1.0", "type": "semantic-daf-repair", "module": "yoma", "daf": "2a",
                        "sugyaIds": sugya_ids, "firstReviewId": "test-review"}
            manifest.update(manifest_extra)
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            _git(["add", "-A"], dest)
            _git(["-c", "user.email=t@t.local", "-c", "user.name=t", "commit", "-q", "-m", "attempt"], dest)
            r = subprocess.run(["python3", "scripts/semantic_repair_scope_v2.py", "--base", base_sha],
                               cwd=str(dest), capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr

        # Renumber one printed line and move that segment (both physical lines) one segment later.
        moved = list(lines)
        moved[vl[1]] = re.sub(r"vilna_line: \d+", "vilna_line: 77", moved[vl[1]], count=1)
        code, out = attempt(moved, {})
        assert code != 0 and "protected" in out, out
        code, out = attempt(moved, good)
        assert code == 0 and "letter for letter" in out, out
        code, out = attempt(moved, {"segmentPlacement": dict(good["segmentPlacement"], authorization="self")})
        assert code != 0, out
        code, out = attempt(moved, {"segmentPlacement": dict(good["segmentPlacement"], approval="ok")})
        assert code != 0, out
        code, out = attempt(moved, good, sugya_ids=ids[:1])
        assert code != 0 and "every sugya" in out, out
        code, out = attempt(lines, good)
        assert code != 0 and "did not change" in out, out

        # A display break may move; a letter may not.
        he_line = vl[1] - 1
        assert 'he: "' in moved[he_line]
        letter = list(moved)
        letter[he_line] = letter[he_line].replace('he: "', 'he: "\u05d0', 1)
        code, out = attempt(letter, good)
        assert code != 0 and "segment text or order changed" in out, out
        english = list(moved)
        english[vl[1]] = english[vl[1]].replace('en: "', 'en: "X', 1)
        code, out = attempt(english, good)
        assert code != 0 and "segment text or order changed" in out, out

        # Another daf may not change, and topic headers may not change.
        other = list(moved)
        far = next(i for i in range(end, len(other)) if other[i].lstrip().startswith("vilna_line:"))
        other[far] = re.sub(r"vilna_line: \d+", "vilna_line: 78", other[far], count=1)
        code, out = attempt(other, good)
        assert code != 0 and "outside the 2a block" in out, out
        header = list(moved)
        title = next(i for i in range(start, end) if header[i].lstrip().startswith("title:"))
        header[title] = header[title].replace('title: "', 'title: "X', 1)
        code, out = attempt(header, good)
        assert code != 0 and "topic headers" in out, out

        # Rashi links may follow the declared rename and nothing else.
        def rename_ok(rt):
            rt[0]["linkedGemaraLineIds"] = [old_id + "x" if x == old_id else x for x in rt[0]["linkedGemaraLineIds"]]

        def rename_bad(rt):
            rt[0]["linkedGemaraLineIds"] = ["yoma-002a-l99"]

        def english_edit(rt):
            rt[0]["en"] = rt[0]["en"] + " changed"

        code, out = attempt(moved, good, rashi=rename_ok)
        assert code == 0, out
        code, out = attempt(moved, good, rashi=rename_bad)
        assert code != 0 and "declared line id renames" in out, out
        code, out = attempt(moved, good, rashi=english_edit)
        assert code != 0 and "declared line id renames" in out, out

        # The frozen Rashi pilot cohort also stores line ids. It may follow the
        # declared rename, only with a placement declaration, and nothing else.
        def cohort_ok(text):
            return text.replace('"%s"' % old_id, '"%sx"' % old_id)

        def cohort_bad(text):
            return cohort_ok(text).replace('"yoma-002a-l04"', '"yoma-002a-l99"')

        assert cohort_bad(cohort_base) != cohort_ok(cohort_base)
        code, out = attempt(moved, good, rashi=rename_ok, cohort=cohort_ok)
        assert code == 0, out
        code, out = attempt(moved, good, rashi=rename_ok, cohort=cohort_bad)
        assert code != 0 and "rashi-pilot-cohort.json: changed beyond the declared line id renames" in out, out
        no_renames = {"segmentPlacement": dict(good["segmentPlacement"], lineIdRenames={})}
        code, out = attempt(moved, no_renames, cohort=cohort_ok)
        assert code != 0 and "rashi-pilot-cohort.json: outside one-daf semantic scope" in out, out
        code, out = attempt(moved, {}, cohort=cohort_ok)
        assert code != 0 and "rashi-pilot-cohort.json: outside one-daf semantic scope" in out, out
    finally:
        shutil.rmtree(dest.parent, ignore_errors=True)


def main() -> None:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        t()
        print(f"OK: {t.__name__}")
    print(f"OK: {len(tests)} schema-2.0 final-audit regression tests passed")


if __name__ == "__main__":
    main()
