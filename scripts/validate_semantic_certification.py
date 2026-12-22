#!/usr/bin/env python3
"""Validate MySugya source-first semantic certification.

Modes:

  --report
      Report effective certification state. Never treats review:"reviewed"
      as certification.

  --strict
      Fail unless every sugya is currently CERTIFIED and fresh.

  --ratchet --base <git-ref>
      PR gate used during bootstrap. Existing uncertified corpus is allowed to
      remain temporarily, but any sugya whose source or semantic payload changes
      versus the merge base MUST be fresh CERTIFIED on the PR head. A previously
      certified sugya may never silently become stale or uncertified.

Once the bootstrap campaign reaches 100%, set strictMode true in the registry.
Then the default invocation also behaves as --strict.
"""
from __future__ import annotations

import argparse
import copy
import re
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Tuple

import semantic_certification as sc
from semantic_certification import (
    CERT_SCHEMA_VERSION,
    REPO,
    canonical_json,
    certificate_status,
    corpus_status,
    digest,
    learning_dir,
    load_corpus,
    load_registry,
    raw_dir,
    semantic_payload,
)
from semantic_repair_scope_v2 import page_manifests

CERT_REGISTRY_REL = "docs/reports/data/{module}-semantic-certifications.json"
SCHEMA_MIGRATION_KINDS = {"requires-understanding", "visualizable-elements", "difficulty", "related-sugyot"}

_SUGYA_ID_DAF = re.compile(r"^[a-z0-9]+-(\d+)([ab])-s\d+$")


def _daf_of_sugya_id(sid: str) -> str | None:
    """The daf a canonical sugya id names (yoma-008a-s02 -> 8a)."""
    m = _SUGYA_ID_DAF.match(sid) if isinstance(sid, str) else None
    return f"{int(m.group(1))}{m.group(2)}" if m else None


def _canonical_related(value: Any, known_ids: set[str]) -> Any:
    """Legacy bare id string -> canonical { daf, sugyaId } object. Only a
    resolving id is converted; anything else is left exactly as it is."""
    if isinstance(value, str) and value in known_ids and _daf_of_sugya_id(value):
        return {"daf": _daf_of_sugya_id(value), "sugyaId": value}
    return value


def _worker_manifest_at(ref: str | None) -> Any:
    if ref is None:
        try:
            return json.loads((REPO / ".worker-manifest.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
    return load_json_at(ref, ".worker-manifest.json")


def active_schema_migration(module: str, base: str | None = None) -> set[str]:
    """Return declared representation-only migrations, or the empty set.

    Without `base`, this only checks that the committed manifest is a
    well-formed authorization for `module` (used by the local migration
    helper, which is run on the migration branch itself and has no PR-base
    comparison to make). With `base`, the manifest exception is additionally
    only "active" -- eligible for the representation-only ratchet comparison
    -- when the manifest is new or changed relative to `base`. Once a
    migration PR merges, the manifest on main is identical at both base and
    head for every later ordinary PR, so it must not keep granting the
    exception forever.
    """
    manifest = _worker_manifest_at(None)
    if not isinstance(manifest, dict):
        return set()
    kinds = manifest.get("migrationKinds")
    if (manifest.get("type") != "enrichment-schema-migration"
            or manifest.get("module") != module
            or "authorizeMigration" not in set(manifest.get("authorizations") or [])
            or not isinstance(kinds, list) or not kinds
            or not set(kinds).issubset(SCHEMA_MIGRATION_KINDS)):
        return set()
    if base is not None and _worker_manifest_at(base) == manifest:
        return set()
    return set(kinds)


def _canonical_visual(value: Any) -> Any:
    if isinstance(value, str):
        return {"item": value}
    if not isinstance(value, dict) or "item" in value:
        return value
    source = next((k for k in ("name", "description", "desc", "label") if k in value), None)
    if source is None:
        return value
    out = {k: copy.deepcopy(v) for k, v in value.items() if k not in {"name", "description", "desc"}}
    if source == "label":
        out.pop("label", None)
    out["item"] = copy.deepcopy(value[source])
    return out


def migration_semantic_payload(daf_doc: Dict[str, Any], sugya: Dict[str, Any],
                               known_ids: set[str], kinds: set[str]) -> Dict[str, Any]:
    """Canonical PR-comparison view; stored fingerprints remain exact."""
    payload = copy.deepcopy(semantic_payload(daf_doc, sugya))
    authored = payload.get("sugya") or {}
    if "requires-understanding" in kinds:
        requires = authored.get("requiresUnderstanding")
        if isinstance(requires, list):
            ids = [v for v in requires if isinstance(v, str) and v in known_ids]
            prose = [v for v in requires if not (isinstance(v, str) and v in known_ids)]
            authored["requiresUnderstanding"] = ids
            existing = authored.get("prerequisiteKnowledge", [])
            if prose and isinstance(existing, list):
                authored["prerequisiteKnowledge"] = existing + prose
    if "visualizable-elements" in kinds and isinstance(authored.get("visualizableElements"), list):
        authored["visualizableElements"] = [_canonical_visual(v) for v in authored["visualizableElements"]]
    if "difficulty" in kinds and authored.get("difficulty") == "introductory":
        authored["difficulty"] = "intro"
    if "related-sugyot" in kinds and isinstance(authored.get("relatedSugyot"), list):
        authored["relatedSugyot"] = [_canonical_related(v, known_ids) for v in authored["relatedSugyot"]]
    return payload


def schema_migration_equivalent(old_doc: Dict[str, Any], old_sugya: Dict[str, Any],
                                new_doc: Dict[str, Any], new_sugya: Dict[str, Any],
                                known_ids: set[str], kinds: set[str]) -> bool:
    return digest(migration_semantic_payload(old_doc, old_sugya, known_ids, kinds)) == digest(
        migration_semantic_payload(new_doc, new_sugya, known_ids, kinds))


def _migration_path_map(old_sugya: Dict[str, Any], known_ids: set[str], kinds: set[str]) -> Dict[str, Any]:
    """Old audit path -> new path, or -> a list of new paths when one legacy
    leaf becomes several canonical leaves (a bare related-sugya id becomes
    its .daf and .sugyaId pointers, both STRUCTURAL, carrying the same
    reviewed verdict: the daf is derived from the id, never new content)."""
    out: Dict[str, Any] = {}
    if "related-sugyot" in kinds:
        related = old_sugya.get("relatedSugyot")
        if isinstance(related, list):
            for i, value in enumerate(related):
                if _canonical_related(value, known_ids) is not value:
                    base = f"relatedSugyot[{i}]"
                    out[base] = [base + ".daf", base + ".sugyaId"]
    if "requires-understanding" in kinds:
        old_req = old_sugya.get("requiresUnderstanding")
        old_pk = old_sugya.get("prerequisiteKnowledge", [])
        if isinstance(old_req, list) and isinstance(old_pk, list):
            id_pos = prose_pos = 0
            for i, value in enumerate(old_req):
                if isinstance(value, str) and value in known_ids:
                    out[f"requiresUnderstanding[{i}]"] = f"requiresUnderstanding[{id_pos}]"
                    id_pos += 1
                else:
                    out[f"requiresUnderstanding[{i}]"] = f"prerequisiteKnowledge[{len(old_pk) + prose_pos}]"
                    prose_pos += 1
    if "visualizable-elements" in kinds:
        visuals = old_sugya.get("visualizableElements")
        if isinstance(visuals, list):
            for i, value in enumerate(visuals):
                base = f"visualizableElements[{i}]"
                if isinstance(value, str):
                    out[base] = base + ".item"
                elif isinstance(value, dict) and "item" not in value:
                    source = next((k for k in ("name", "description", "desc", "label") if k in value), None)
                    if source:
                        out[f"{base}.{source}"] = base + ".item"
    return out


def expected_schema_migration_registry(module: str, base: str, kinds: set[str]) -> Dict[str, Any] | None:
    """Derive the only legal registry result for a representation migration."""
    old_registry = load_json_at(base, CERT_REGISTRY_REL.format(module=module))
    if not isinstance(old_registry, dict):
        return None
    expected = copy.deepcopy(old_registry)
    current, old = load_corpus(module), base_sugya_map(module, base)
    known_ids = set(current) | set(old)
    for sid, record in (expected.get("records") or {}).items():
        if sid not in current or sid not in old or not isinstance(record, dict):
            continue
        _daf, new_doc, new_sugya = current[sid]
        _old_daf, old_doc, old_sugya = old[sid]
        if not schema_migration_equivalent(old_doc, old_sugya, new_doc, new_sugya, known_ids, kinds):
            continue
        old_fp = digest(semantic_payload(old_doc, old_sugya))
        new_fp = digest(semantic_payload(new_doc, new_sugya))
        path_map = _migration_path_map(old_sugya, known_ids, kinds)

        def rebind(value: Any) -> Any:
            if isinstance(value, dict):
                rebound = {k: rebind(v) for k, v in value.items()}
                if isinstance(rebound.get("path"), str):
                    target = path_map.get(rebound["path"], rebound["path"])
                    if isinstance(target, str):
                        rebound["path"] = target
                return rebound
            if isinstance(value, list):
                out_list = []
                for v in value:
                    target = path_map.get(v.get("path")) if isinstance(v, dict) and isinstance(v.get("path"), str) else None
                    if isinstance(target, list):
                        # One legacy entry becomes one entry per new path.
                        for new_path in target:
                            clone = rebind(v)
                            clone["path"] = new_path
                            out_list.append(clone)
                    else:
                        out_list.append(rebind(v))
                return out_list
            return new_fp if value == old_fp else value

        expected["records"][sid] = rebind(record)
    return expected


def allowed_schema_migration_downgrade(
    base_schema: Any,
    head_schema: Any,
    old_record: Dict[str, Any],
    new_record: Any,
) -> bool:
    """Narrow, self-disabling ratchet exception for the one-time semantic
    certification schema 1.0 -> 2.0 migration (see
    scripts/migrate_certification_schema_v2.py).

    The ordinary ratchet forbids a base-CERTIFIED record from reading as
    anything but CERTIFIED at head -- that is what stops a real content
    regression from hiding behind a relabeled certificate. This function
    carves out exactly one legitimate case: the migration script downgrading
    a schema-1.0 CERTIFIED record to REVALIDATION_REQUIRED because schema
    1.0 lacked the mandatory final whole-record audit, with no content
    change hiding underneath the relabel.

    All of the following must hold, or this returns False and the ordinary
    ratchet failure stands:

    - the transition is exactly base schema "1.0" -> head schema
      CERT_SCHEMA_VERSION (today "2.0"); once this migration merges to main,
      main's schemaVersion is permanently >= 2.0, so base can never again be
      "1.0" and this condition can never be true again in this repository's
      history
    - the head record carries the migration script's own `migration`
      provenance marker (never hand-authorable through the ordinary review
      workflow, which only ever writes REPAIR_REQUIRED / PENDING_FINAL_AUDIT
      / CERTIFIED / BLOCKED)
    - the head record's sourceFingerprint/semanticFingerprint are byte-
      identical to what they were at base, proving the underlying candidate
      did not change -- only its certification label did
    """
    if base_schema != "1.0" or head_schema != CERT_SCHEMA_VERSION:
        return False
    if not isinstance(new_record, dict) or new_record.get("state") != "REVALIDATION_REQUIRED":
        return False
    migration = new_record.get("migration")
    if not isinstance(migration, dict) or migration.get("fromSchemaVersion") != "1.0":
        return False
    if new_record.get("sourceFingerprint") != old_record.get("sourceFingerprint"):
        return False
    if new_record.get("semanticFingerprint") != old_record.get("semanticFingerprint"):
        return False
    return True


def git_show(ref: str, rel: str) -> str | None:
    p = subprocess.run(
        ["git", "show", f"{ref}:{rel}"],
        cwd=REPO,
        text=True,
        capture_output=True,
    )
    return p.stdout if p.returncode == 0 else None


def load_json_at(ref: str, rel: str) -> Any | None:
    text = git_show(ref, rel)
    if text is None:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def base_sugya_map(module: str, ref: str) -> Dict[str, Tuple[str, Dict[str, Any], Dict[str, Any]]]:
    """Build the base-ref corpus only from files that still exist at ref."""
    current_dafs = [p.name.replace(".learning.json", "") for p in learning_dir(module).glob("*.learning.json")]
    out: Dict[str, Tuple[str, Dict[str, Any], Dict[str, Any]]] = {}
    rel_dir = f"modules/{module}/assets/learning/{module}"
    for daf in current_dafs:
        doc = load_json_at(ref, f"{rel_dir}/{daf}.learning.json")
        if not isinstance(doc, dict):
            continue
        for sugya in doc.get("sugyot", []):
            sid = sugya.get("id")
            if sid:
                out[sid] = (daf, doc, sugya)
    return out


def source_payload_or_invalid(module: str, daf: str, sugya: Dict[str, Any], lines: list) -> Dict[str, Any]:
    """Build a comparable source payload even when lineRange is out of bounds.

    A sugya can carry an out-of-bounds lineRange in the corpus (a real
    boundary defect to be fixed through the semantic campaign, not silently
    patched here). That must not be conflated with "no comparable payload":
    the full raw daf is embedded so a genuine edit to the underlying source
    text is still detected as a payload change, while two invalid ranges
    that differ only in which sugya/daf they belong to, or that are byte
    identical between base and head, still compare correctly as unchanged.
    """
    lr = sugya.get("lineRange") or {}
    start, end = lr.get("startVilnaLine"), lr.get("endVilnaLine")
    payload = {
        "module": module,
        "daf": daf,
        "sugyaId": sugya.get("id"),
        "lineRange": lr,
        "lineMap": sugya.get("lines") or [],
        "sefariaRefs": sugya.get("sefariaRefs") or [],
    }
    if isinstance(start, int) and isinstance(end, int) and 1 <= start <= end <= len(lines):
        payload["rawHebrew"] = lines[start - 1 : end]
    else:
        payload["rawHebrew"] = {"invalidRange": True, "rawLineCount": len(lines), "rawLines": lines}
    return payload


def base_source_payload(module: str, ref: str, daf: str, sugya: Dict[str, Any]) -> Dict[str, Any] | None:
    raw = load_json_at(ref, f"modules/{module}/assets/talmuddev/{daf}.json")
    if not isinstance(raw, dict):
        return None
    return source_payload_or_invalid(module, daf, sugya, raw.get("lines") or [])


def changed_semantic_sugyot(module: str, base: str, migration_kinds: set[str] | None = None) -> list[tuple[str, str]]:
    current = load_corpus(module)
    old = base_sugya_map(module, base)
    changed: list[tuple[str, str]] = []
    migration_kinds = migration_kinds or set()
    known_ids = set(current) | set(old)
    for sid in sorted(set(current) | set(old)):
        if sid not in current:
            changed.append((sid, "sugya removed"))
            continue
        if sid not in old:
            changed.append((sid, "sugya added"))
            continue
        daf, doc, sugya = current[sid]
        old_daf, old_doc, old_sugya = old[sid]
        raw_now = json.loads((raw_dir(module) / f"{daf}.json").read_text(encoding="utf-8"))
        current_source = source_payload_or_invalid(module, daf, sugya, raw_now.get("lines") or [])
        old_source = base_source_payload(module, base, old_daf, old_sugya)
        if old_source is None or digest(current_source) != digest(old_source):
            changed.append((sid, "source payload changed"))
            continue
        if digest(semantic_payload(doc, sugya)) != digest(semantic_payload(old_doc, old_sugya)):
            if migration_kinds and schema_migration_equivalent(
                    old_doc, old_sugya, doc, sugya, known_ids, migration_kinds):
                continue
            changed.append((sid, "semantic payload changed"))
    return changed


def active_manifest(base: str, name: str) -> Dict[str, Any] | None:
    """A manifest file that this branch added or changed relative to base.

    A manifest left on main by an earlier pull request is identical at base
    and head and must not keep authorizing anything."""
    path = sc.REPO / name
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or data == load_json_at(base, name):
        return None
    return data


def declared_structure_change(base: str) -> Dict[str, Any] | None:
    """The sugyaStructure block of this branch's semantic repair manifest, if any.

    A measured batch may hold at most one page that changes the source store
    (semantic_repair_scope_v2.py enforces it), so there is at most one block."""
    for data in page_manifests(active_manifest(base, ".semantic-repair-manifest.json")):
        block = data.get("sugyaStructure")
        if isinstance(block, dict):
            return {"module": data.get("module"), "daf": data.get("daf"),
                    "removed": set(block.get("removedSugyaIds") or [])}
    return None


def authorized_certification_dafs(module: str, base: str) -> set[str]:
    """The daf this pull request declares it is certifying or repairing: one,
    or the pages a measured-batch manifest lists. semantic_repair_scope_v2.py
    refuses a batch page whose assurance record is not MEASURED."""
    out: set[str] = set()
    for semantic in page_manifests(active_manifest(base, ".semantic-repair-manifest.json")):
        if semantic.get("module") == module and isinstance(semantic.get("daf"), str):
            out.add(semantic["daf"])
    worker = active_manifest(base, ".worker-manifest.json")
    if worker and worker.get("module") == module:
        out.update(t for t in (worker.get("targets") or []) if isinstance(t, str))
    return out


def undeclared_certification_failures(module: str, base: str, base_reg: Any, registry: Dict[str, Any],
                                      details: Dict[str, Dict[str, Any]]) -> list[str]:
    """Process review C3 (self-attested certificates), cheap floor only.

    A certificate that is new or rewritten in this pull request and computes
    as CERTIFIED must belong to a daf the pull request declares in its own
    manifest. This stops certificates for many pages (or for a page the pull
    request says nothing about) from riding along with every gate green. It
    does NOT prove that a review took place; nothing in this repository can.
    """
    old_records = (base_reg.get("records") or {}) if isinstance(base_reg, dict) else {}
    allowed = authorized_certification_dafs(module, base)
    stray: Dict[str, list[str]] = {}
    for sid, record in (registry.get("records") or {}).items():
        if record == old_records.get(sid):
            continue
        d = details.get(sid) or {}
        if d.get("state") == "CERTIFIED" and d.get("daf") not in allowed:
            stray.setdefault(str(d.get("daf")), []).append(sid)
    out: list[str] = []
    # Pipeline review 2026-12-11: renaming an untrusted certificate's review ids
    # to a trusted prefix made it trusted, and an rv3 id escaped the measured
    # requirement. Since measured certification became mandatory (2026-12-10),
    # every certificate that is new or rewritten in a pull request and computes
    # as CERTIFIED must carry review ids with a prefix the trust policy lists
    # for NEW certificates (mc1), so measured_cert.py then requires its page's
    # MEASURED record. Records unchanged from the base are not affected.
    policy = sc.load_trust_policy(module) or {}
    new_prefixes = tuple(policy.get("newCertificateReviewIdPrefixes") or ())
    if new_prefixes:
        for sid, record in (registry.get("records") or {}).items():
            if record == old_records.get(sid) or (details.get(sid) or {}).get("state") != "CERTIFIED":
                continue
            ids = [str((record.get(k) or {}).get("reviewId", "")) for k in ("firstPass", "secondPass", "finalAudit")]
            if not all(i.startswith(new_prefixes) for i in ids):
                out.append(
                    f"{sid}: new or rewritten certificate uses review ids {ids}; a certificate issued since measured "
                    f"certification became mandatory must use {list(new_prefixes)} ids "
                    "(scripts/semantic_trust_policy.json, newCertificateReviewIdPrefixes)"
                )
    if not stray:
        return out
    listing = "; ".join(f"{daf}: {len(ids)}" for daf, ids in sorted(stray.items()))
    return out + [
        "new or rewritten certificates compute as CERTIFIED on pages this pull request does not declare "
        f"({listing}). A pull request may certify only the daf its own semantic repair manifest names "
        f"(or worker manifest targets); declared here: {sorted(allowed) or 'none'}"
    ]


def removed_sugya_failures(module: str, base: str, sid: str, current: Dict[str, Any], registry: Dict[str, Any]) -> list[str]:
    """A sugya may leave the corpus only through a declared topic structure
    change on its own daf, with its registry record retired and every topic
    that remains on that daf freshly CERTIFIED in the same pull request
    (process review R1-02). semantic_repair_scope_v2.py proves separately
    that the source text is unchanged."""
    declared = declared_structure_change(base)
    old = base_sugya_map(module, base).get(sid)
    old_daf = old[0] if old else None
    if not (declared and declared["module"] == module and sid in declared["removed"] and declared["daf"] == old_daf):
        return [
            f"{sid}: sugya removed without a declared topic structure change; use "
            "make_semantic_repair_manifest.py --structure-change (docs/operator-recipes.md)"
        ]
    out: list[str] = []
    if sid in (registry.get("records") or {}):
        out.append(f"{sid}: removed from the corpus but its registry record remains; run semantic_review_state.py retire --sugya {sid}")
    remaining = [(s, v) for s, v in current.items() if v[0] == old_daf]
    if not remaining:
        out.append(f"{sid}: removing it would leave {old_daf} with no topic")
    for other, (daf, doc, sugya) in remaining:
        effective, problems = certificate_status(module, daf, doc, sugya, registry["records"].get(other))
        if effective != "CERTIFIED":
            out.append(
                f"{other}: the topic set of {daf} changed, so every topic on it must carry a fresh certificate, "
                f"but this one is {effective} ({'; '.join(problems)})"
            )
    return out


def print_status(module: str) -> tuple[Dict[str, int], Dict[str, Dict[str, Any]]]:
    counts, details = corpus_status(module)
    total = sum(v for k, v in counts.items() if k != "ORPHANED_RECORD")
    print(f"Semantic certification status for {module}: {total} corpus sugyot")
    for key in sorted(counts):
        print(f"  {key:24s} {counts[key]}")
    return counts, details


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--ratchet", action="store_true")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list-certified", action="store_true",
                    help="print a JSON array of the sugya ids that compute as CERTIFIED and exit")
    ap.add_argument("--normalize-registry", action="store_true",
                    help="rewrite the registry file in its one canonical form and exit")
    args = ap.parse_args()

    if args.list_certified:
        # Machine-readable list of sugya ids whose LIVE computed state is
        # CERTIFIED under the trust policy. Used by scripts/build.mjs to tell
        # the app which sections to label "Not yet checked".
        _counts, _details = corpus_status(args.module)
        print(json.dumps(sorted(sid for sid, d in _details.items() if d["state"] == "CERTIFIED")))
        return

    if args.normalize_registry:
        sc.write_registry(args.module, load_registry(args.module))
        print(f"OK: {sc.cert_path(args.module).relative_to(sc.REPO)} written in canonical form")
        return

    if not sc.registry_is_canonical(args.module):
        print("SEMANTIC CERTIFICATION INVALID: the registry file is not in its canonical "
              "form (one key per line, sorted keys). Do not hand-format or re-dump it. Fix:\n"
              f"  python3 scripts/validate_semantic_certification.py --module {args.module} --normalize-registry")
        sys.exit(1)

    try:
        registry = load_registry(args.module)
        counts, details = corpus_status(args.module)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"SEMANTIC CERTIFICATION INVALID: {exc}")
        sys.exit(1)

    strict = args.strict or bool(registry.get("strictMode"))
    failures: list[str] = []

    if strict:
        for sid, d in details.items():
            if d["state"] != "CERTIFIED":
                failures.append(f"{sid}: {d['state']} ({'; '.join(d['problems'])})")

    changed: list[tuple[str, str]] = []
    if args.ratchet:
        migration_kinds = active_schema_migration(args.module, args.base)
        changed = changed_semantic_sugyot(args.module, args.base, migration_kinds)
        if migration_kinds:
            expected_registry = expected_schema_migration_registry(args.module, args.base, migration_kinds)
            if expected_registry is None or registry != expected_registry:
                failures.append(
                    "enrichment schema migration must apply the exact deterministic semantic-certification "
                    "fingerprint/path rebinding; run migrate_enrichment_schema_certifications.py"
                )
        current = load_corpus(args.module)
        for sid, why in changed:
            if sid not in current:
                failures.extend(removed_sugya_failures(args.module, args.base, sid, current, registry))
                continue
            if why == "sugya added":
                # A new topic changes how its page is divided, so the whole
                # page is re-certified, not only the new topic.
                for other, (o_daf, o_doc, o_sugya) in current.items():
                    if o_daf != current[sid][0] or other == sid:
                        continue
                    o_state, o_problems = certificate_status(args.module, o_daf, o_doc, o_sugya, registry["records"].get(other))
                    message = (
                        f"{other}: the topic set of {o_daf} changed, so every topic on it must carry a fresh "
                        f"certificate, but this one is {o_state} ({'; '.join(o_problems)})"
                    )
                    if o_state != "CERTIFIED" and message not in failures:
                        failures.append(message)
            daf, doc, sugya = current[sid]
            effective, problems = certificate_status(
                args.module, daf, doc, sugya, registry["records"].get(sid)
            )
            if effective != "CERTIFIED":
                failures.append(
                    f"{sid}: {why}, but head is {effective}; every changed semantic/source payload "
                    f"must carry a fresh two-pass source-first certificate ({'; '.join(problems)})"
                )

        # A base CERTIFIED record must not be weakened even if no learning
        # payload changed, for example by deleting only its registry entry.
        base_reg = load_json_at(args.base, f"docs/reports/data/{args.module}-semantic-certifications.json")
        if not migration_kinds:
            failures.extend(undeclared_certification_failures(args.module, args.base, base_reg, registry, details))
        if isinstance(base_reg, dict):
            current_corpus = load_corpus(args.module)
            for sid, old_record in (base_reg.get("records") or {}).items():
                if old_record.get("state") != "CERTIFIED" or sid not in current_corpus:
                    continue
                daf, doc, sugya = current_corpus[sid]
                effective, problems = certificate_status(
                    args.module, daf, doc, sugya, registry["records"].get(sid)
                )
                if effective != "CERTIFIED":
                    if allowed_schema_migration_downgrade(
                        base_reg.get("schemaVersion"),
                        registry.get("schemaVersion"),
                        old_record,
                        registry["records"].get(sid),
                    ):
                        continue
                    failures.append(
                        f"{sid}: was CERTIFIED at base but is now {effective} "
                        f"({'; '.join(problems)}); certification may only stay fresh or be replaced by a fresh certificate"
                    )

    if args.json:
        print(canonical_json({
            "module": args.module,
            "strict": strict,
            "counts": counts,
            "changed": [{"sugyaId": sid, "reason": why} for sid, why in changed],
            "failures": failures,
        }))
    else:
        print_status(args.module)
        if args.ratchet:
            print(f"  changed source/semantic payloads vs {args.base}: {len(changed)}")
            for sid, why in changed[:30]:
                print(f"    {sid}: {why}")
            if len(changed) > 30:
                print(f"    ... {len(changed) - 30} more")

    if failures:
        print("\nSEMANTIC CERTIFICATION GATE FAILED:")
        for msg in failures[:80]:
            print(f"  ERROR {msg}")
        if len(failures) > 80:
            print(f"  ... {len(failures) - 80} more")
        sys.exit(1)

    if strict:
        print("\nOK: every sugya is freshly source-first CERTIFIED.")
    elif args.ratchet:
        print("\nOK: semantic certification ratchet passed. Existing bootstrap debt did not grow.")
    else:
        print("\nREPORT ONLY: bootstrap debt is visible but not treated as certified.")


if __name__ == "__main__":
    main()
