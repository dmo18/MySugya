#!/usr/bin/env python3
"""Whole-daf semantic repair scope guard.

This guard lets one semantic PR repair every affected authored field on one daf
without splitting the work into repeated field-specific repair loops. It does
not decide correctness. The source-first certification gate does that review
bookkeeping separately.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / ".semantic-repair-manifest.json"

SUPPORT_FILES = {
    ".semantic-repair-manifest.json",
    ".worker-manifest.json",
    "VERSION",
    "package.json",
    "package-lock.json",
    # Deterministic regeneration triggered by the VERSION bump above (via
    # generate_rashi_docs.py) and required by check:rashi-docs:yoma's
    # freshness gate in the same validate:offline:yoma chain this scope
    # guard also runs in. Content is version/commit stamps only.
    "docs/rashi-audit-backlog.md",
}


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(list(args), cwd=ROOT, text=True, capture_output=True)


SEGMENT_PLACEMENT_AUTHORIZATION = "ownerApprovedSegmentPlacement"
RASHI_INVENTORY = "docs/reports/data/rashi-translation-quality-inventory.json"
_DAF_HEADER_RE = re.compile(r'^  "(\d+[ab])": \{\s*$')
_VILNA_LINE_RE = re.compile(r"\bvilna_line\s*:\s*\d+")


def load_segment_placement(data: Dict[str, Any]) -> Dict[str, Any] | None:
    """Owner decision 2026-12-10: validate the optional segment placement block.

    The block opens exactly one extra door for a whole-daf semantic repair:
    Gemara segments of that daf may sit under a different topic, carry a
    different printed line number, and have different display line breaks in
    the source store. Not one letter of Hebrew or English may change; the
    checks in segment_placement_errors prove that mechanically.
    """
    block = data.get("segmentPlacement")
    if block is None:
        return None
    if not isinstance(block, dict):
        raise ValueError("segmentPlacement must be an object")
    if data["type"] != "semantic-daf-repair":
        raise ValueError("segmentPlacement is only valid on a semantic-daf-repair manifest")
    if "catchwordRow" in data:
        raise ValueError("segmentPlacement and catchwordRow may not share one pull request")
    if block.get("authorization") != SEGMENT_PLACEMENT_AUTHORIZATION:
        raise ValueError(f"segmentPlacement.authorization must be {SEGMENT_PLACEMENT_AUTHORIZATION}")
    approval = block.get("approval")
    if not isinstance(approval, str) or len(approval.strip()) < 20:
        raise ValueError("segmentPlacement.approval must say who approved the placement fix, when and where")
    changes = block.get("changes")
    if not isinstance(changes, list) or not changes or not all(isinstance(c, str) and c.strip() for c in changes):
        raise ValueError("segmentPlacement.changes must list each placement change in words")
    renames = block.get("lineIdRenames", {})
    if not isinstance(renames, dict) or not all(
        isinstance(k, str) and isinstance(v, str) and k and v and k != v for k, v in renames.items()
    ):
        raise ValueError("segmentPlacement.lineIdRenames must map old line ids to different new line ids")
    if len(set(renames.values())) != len(renames) or set(renames) & set(renames.values()):
        raise ValueError("segmentPlacement.lineIdRenames must be one to one, with no id both renamed and reused")
    return {"approval": approval, "changes": changes, "lineIdRenames": dict(renames)}


def _split_source_store(text: str, daf: str) -> tuple[str, list[str], str] | None:
    """Return (text before the daf block, the block's lines, text after)."""
    lines = text.split("\n")
    start = None
    end = None
    for i, line in enumerate(lines):
        m = _DAF_HEADER_RE.match(line)
        if not m:
            continue
        if start is None and m.group(1) == daf:
            start = i
        elif start is not None:
            end = i
            break
    if start is None:
        return None
    if end is None:
        end = len(lines)
    return "\n".join(lines[:start]), lines[start:end], "\n".join(lines[end:])


def _segment_and_skeleton(block: list[str]) -> tuple[list[str], list[str]]:
    """Split one daf block into its segment lines and everything else.

    A segment line is a physical line of a Gemara or Mishnah line object: the
    line that opens with `{ kind:` (or, in the older 2a shape, `{ id: ..., kind:`)
    and the continuation that opens with `vilna_line:`. The printed line number and the display breaks (a literal
    backslash-n inside the Hebrew) are masked, because those are the only
    things a placement fix may change. Everything else is compared verbatim.
    """
    segments: list[str] = []
    skeleton: list[str] = []
    for line in block:
        stripped = line.strip()
        if stripped.startswith("{ kind:") or stripped.startswith("vilna_line:") or (
            stripped.startswith("{ id:") and " kind: " in stripped and ' he: "' in stripped
        ):
            masked = _VILNA_LINE_RE.sub("vilna_line: #", stripped)
            masked = re.sub(r" *\\n *", " ", masked)
            segments.append(masked)
        else:
            skeleton.append(line)
    return segments, skeleton


def segment_placement_errors(old_text: str | None, new_text: str, daf: str) -> list[str]:
    """Prove a source store change is placement only, on one daf."""
    if old_text is None:
        return ["source store is missing at the base"]
    old = _split_source_store(old_text, daf)
    new = _split_source_store(new_text, daf)
    if old is None or new is None:
        return [f"cannot find the {daf} block in the source store"]
    errors: list[str] = []
    if old[0] != new[0] or old[2] != new[2]:
        errors.append(f"source store changed outside the {daf} block")
    old_seg, old_skel = _segment_and_skeleton(old[1])
    new_seg, new_skel = _segment_and_skeleton(new[1])
    if old_seg != new_seg:
        errors.append(
            "source store segment text or order changed; a placement fix may only move a segment "
            "between topics, renumber its printed line, or move a display line break"
        )
    if old_skel != new_skel:
        errors.append("source store topic headers, summary or glossary changed; a placement fix may not touch them")
    if old[1] == new[1]:
        errors.append("segmentPlacement is declared but the source store placement did not change")
    return errors


def rashi_rename_errors(old_rt: Any, new_rt: Any, renames: Dict[str, str]) -> list[str]:
    """Rashi entries may differ only by the declared line id renames in their links."""
    if not isinstance(old_rt, list) or not isinstance(new_rt, list) or len(old_rt) != len(new_rt):
        return ["rashiTranslations entry count changed"]
    errors: list[str] = []
    for i, (o, n) in enumerate(zip(old_rt, new_rt)):
        if o == n:
            continue
        expected = dict(o)
        links = o.get("linkedGemaraLineIds")
        if isinstance(links, list):
            expected["linkedGemaraLineIds"] = [renames.get(x, x) for x in links]
        if expected != n:
            errors.append(
                f"rashiTranslations[{i}] changed beyond the declared line id renames "
                "(only linkedGemaraLineIds may follow a renamed line id)"
            )
    return errors


def _apply_renames(value: Any, renames: Dict[str, str]) -> Any:
    if isinstance(value, dict):
        return {k: _apply_renames(v, renames) for k, v in value.items()}
    if isinstance(value, list):
        return [_apply_renames(v, renames) for v in value]
    if isinstance(value, str):
        return renames.get(value, value)
    return value


CATCHWORD_AUTHORIZATION = "ownerApprovedCatchwordRow"
CATCHWORD_ROW_LINE_1 = re.compile(r'^\s*\{ kind: "gemara", he: "[^"\\\n]{1,24}",$')


def catchword_row_errors(base: str, module: str, manifest: Dict[str, Any]) -> list[str]:
    """Owner decision 2026-12-10: a semantic repair PR may add the one printed
    catchword row a page is missing (the first word of the next amud, printed
    under the last line), so the page can be certified with its true last
    line. Nothing else in source_store.js may change: the diff must be exactly
    one added segment of the fixed two-line shape, with empty English, at the
    Vilna line the manifest names, and every sugya of the daf must be in the
    manifest because a line range changes."""
    row = manifest.get("catchwordRow")
    if not (isinstance(row, dict) and row.get("authorization") == CATCHWORD_AUTHORIZATION
            and isinstance(row.get("vilnaLine"), int) and isinstance(row.get("approval"), str)
            and len(row["approval"].strip()) >= 20):
        return ["catchwordRow needs vilnaLine, authorization ownerApprovedCatchwordRow and an approval note naming the owner's decision"]
    p = run("git", "diff", "--unified=0", f"{base}...HEAD", "--", f"modules/{module}/source_store.js")
    if p.returncode != 0:
        return ["could not diff source_store.js"]
    added = [line[1:] for line in p.stdout.splitlines() if line.startswith("+") and not line.startswith("+++")]
    removed = [line for line in p.stdout.splitlines() if line.startswith("-") and not line.startswith("---")]
    errors: list[str] = []
    if removed:
        errors.append("source_store.js: a catchword row PR may not remove or change any existing line")
    if len(added) != 2:
        errors.append(f"source_store.js: expected exactly the two lines of one catchword row, found {len(added)} added line(s)")
    else:
        if not CATCHWORD_ROW_LINE_1.match(added[0]):
            errors.append("source_store.js: first added line is not a single short gemara segment opening")
        if added[1].strip() != f'vilna_line: {row["vilnaLine"]}, en: "" }},':
            errors.append("source_store.js: second added line must be the manifest's vilna_line with empty English")
    return errors


def load_manifest(path: Path) -> Dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("schemaVersion", "type", "module", "daf", "sugyaIds", "firstReviewId"):
        if key not in data:
            raise ValueError(f"missing manifest key {key}")
    if data["schemaVersion"] != "1.0":
        raise ValueError("schemaVersion must be 1.0")
    if data["type"] not in {"semantic-daf-repair", "semantic-daf-certify"}:
        raise ValueError("unsupported semantic manifest type")
    if not isinstance(data["sugyaIds"], list) or not data["sugyaIds"]:
        raise ValueError("sugyaIds must be a nonempty array")
    if len(set(data["sugyaIds"])) != len(data["sugyaIds"]):
        raise ValueError("sugyaIds must be unique")
    if not isinstance(data["firstReviewId"], str) or not data["firstReviewId"].strip():
        raise ValueError("firstReviewId must be nonblank")
    return data


def git_json(ref: str, path: str) -> Any | None:
    p = run("git", "show", f"{ref}:{path}")
    if p.returncode != 0:
        return None
    try:
        return json.loads(p.stdout)
    except json.JSONDecodeError:
        return None


def changed_files(base: str) -> list[str]:
    # Three-dot: files changed on this branch since it left the base, not
    # everything that differs from the base tip. A two-dot diff blames the
    # PR for files other PRs landed on main after this branch was cut.
    p = run("git", "diff", "--name-only", f"{base}...HEAD")
    if p.returncode != 0:
        raise RuntimeError(p.stderr or "git diff failed")
    return [line.strip() for line in p.stdout.splitlines() if line.strip()]


def sugya_map(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {item.get("id"): item for item in doc.get("sugyot", []) if item.get("id")}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    args = parser.parse_args()

    try:
        manifest = load_manifest(Path(args.manifest))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"SEMANTIC SCOPE FAIL: {exc}")
        sys.exit(1)

    try:
        placement = load_segment_placement(manifest)
    except ValueError as exc:
        print(f"SEMANTIC SCOPE FAIL: {exc}")
        sys.exit(1)

    module = manifest["module"]
    daf = manifest["daf"]
    targets = set(manifest["sugyaIds"])
    learning = f"modules/{module}/assets/learning/{module}/{daf}.learning.json"
    registry = f"docs/reports/data/{module}-semantic-certifications.json"
    generated = {f"modules/{module}/learning_data.js", f"modules/{module}/coverage.json"}
    allowed_reports_prefix = "docs/reports/semantic-"
    allowed_data_prefix = "docs/reports/data/semantic-"

    files = changed_files(args.base)
    errors: list[str] = []

    for path in files:
        allowed = (
            path == learning
            or path == registry
            or path in generated
            or path in SUPPORT_FILES
            or path.startswith(allowed_reports_prefix)
            or path.startswith(allowed_data_prefix)
            or (path == f"modules/{module}/source_store.js" and "catchwordRow" in manifest)
            or (path == f"modules/{module}/source_store.js" and placement is not None)
            or (path == RASHI_INVENTORY and placement is not None and placement["lineIdRenames"])
        )
        if not allowed:
            errors.append(f"{path}: outside one-daf semantic scope")

    protected_prefixes = (
        f"modules/{module}/assets/talmuddev/",
        f"modules/{module}/assets/daftexts/",
        f"modules/{module}/assets/literal_en/",
        f"modules/{module}/source_store.js",
        ".github/workflows/",
        "githooks/",
        "shared/",
        "scripts/worker_",
    )
    source_store = f"modules/{module}/source_store.js"
    catchword_row = "catchwordRow" in manifest
    if catchword_row:
        if manifest["type"] != "semantic-daf-repair":
            errors.append("catchwordRow is only valid on a semantic-daf-repair manifest")
        if source_store not in files:
            errors.append("catchwordRow manifest but source_store.js did not change")
        errors.extend(catchword_row_errors(args.base, module, manifest))
    if placement is not None:
        if source_store not in files:
            errors.append("segmentPlacement is declared but the source store did not change")
        else:
            old_store = run("git", "show", f"{args.base}:{source_store}")
            new_store = (ROOT / source_store).read_text(encoding="utf-8")
            errors.extend(segment_placement_errors(
                old_store.stdout if old_store.returncode == 0 else None, new_store, daf))
        if RASHI_INVENTORY in files:
            old_inv = git_json(args.base, RASHI_INVENTORY)
            new_inv = json.loads((ROOT / RASHI_INVENTORY).read_text(encoding="utf-8"))
            if _apply_renames(old_inv, placement["lineIdRenames"]) != new_inv:
                errors.append(f"{RASHI_INVENTORY}: changed beyond the declared line id renames")
    for path in files:
        if path == source_store and (catchword_row or placement is not None):
            continue
        if path.startswith(protected_prefixes):
            errors.append(f"{path}: protected from semantic repair PRs")

    old_doc = git_json(args.base, learning)
    head_path = ROOT / learning

    if manifest["type"] == "semantic-daf-certify":
        if learning in files:
            errors.append("certification-only PR may not edit learning content")
    else:
        if not isinstance(old_doc, dict) or not head_path.exists():
            errors.append("repair PR requires the same daf learning file at base and head")
        else:
            new_doc = json.loads(head_path.read_text(encoding="utf-8"))
            if old_doc.get("daf") != new_doc.get("daf"):
                errors.append("top-level daf identity changed")
            if old_doc.get("canonicalRef") != new_doc.get("canonicalRef"):
                errors.append("canonicalRef changed")
            if old_doc.get("rashiTranslations") != new_doc.get("rashiTranslations"):
                if placement is not None and placement["lineIdRenames"]:
                    errors.extend(rashi_rename_errors(
                        old_doc.get("rashiTranslations"), new_doc.get("rashiTranslations"),
                        placement["lineIdRenames"]))
                else:
                    errors.append("rashiTranslations changed in semantic enrichment PR")
            if placement is not None and targets != set(sugya_map(new_doc)):
                errors.append("segment placement changed, so every sugya on the daf must be included in the manifest")

            old_map = sugya_map(old_doc)
            new_map = sugya_map(new_doc)
            old_ids = set(old_map)
            new_ids = set(new_map)
            if old_ids != new_ids:
                errors.append("sugya id set changed; use a dedicated structural escalation")
            unknown = targets - new_ids
            if unknown:
                errors.append(f"manifest names unknown sugya ids: {sorted(unknown)}")

            for sid in sorted(old_ids | new_ids):
                if sid not in targets and old_map.get(sid) != new_map.get(sid):
                    errors.append(f"{sid}: sibling changed but is absent from manifest")

            summary_changed = old_doc.get("summary") != new_doc.get("summary")
            if summary_changed and targets != new_ids:
                errors.append("daf summary changed, so every sugya on the daf must be included in the manifest")

            # Glossary is daf-level authored semantic content (schema 2.0
            # fingerprints it into every sugya's semanticFingerprint, see
            # semantic_certification.semantic_payload), so a repair may only
            # touch it under the same whole-daf scope as the summary: every
            # sugya on the daf named in the manifest. This replaces an
            # earlier unconditional "glossary changed" ban that blocked
            # legitimate same-daf glossary corrections found during the
            # campaign (e.g. stale 9a glossary content left behind by a
            # one-sugya-scoped repair).
            glossary_changed = old_doc.get("glossary") != new_doc.get("glossary")
            if glossary_changed and targets != new_ids:
                errors.append("daf glossary changed, so every sugya on the daf must be included in the manifest")

            coordinate_keys = ("lineRange", "lines", "sefariaRefs")
            boundary_changed = False
            for sid in targets & old_ids & new_ids:
                before = old_map[sid]
                after = new_map[sid]
                if any(before.get(key) != after.get(key) for key in coordinate_keys):
                    boundary_changed = True
                    break
            if "catchwordRow" in manifest and targets != new_ids:
                errors.append("a catchword row changes a line range, so every sugya on the daf must be included in the manifest")
            if boundary_changed and targets != new_ids:
                errors.append("source coordinates changed, so every sugya on the daf must be included in the manifest")

            # A repair that changes ONLY a daf-level semantic field (summary
            # or glossary) legitimately touches no individual sugya body;
            # summary_changed/glossary_changed already enforced the correct
            # full-daf scope for that case above, so it is exempted here
            # rather than forced to also fabricate an unrelated sugya edit.
            if (
                not summary_changed and not glossary_changed
                and not any(old_map.get(sid) != new_map.get(sid) for sid in targets)
            ):
                errors.append("repair manifest names no sugya whose authored content changed")

    if registry not in files:
        errors.append("semantic certification registry must change")
    if ".semantic-repair-manifest.json" not in files:
        errors.append("semantic repair manifest must change in this PR")

    if errors:
        print(f"SEMANTIC SCOPE FAIL ({daf})")
        for item in errors:
            print(f"  ERROR {item}")
        sys.exit(1)

    print(f"OK: semantic scope limited to {daf}, {len(targets)} target sugya(s)")
    if placement is not None:
        print("OK: owner-approved segment placement; source store Hebrew and English are unchanged letter for letter")
        for change in placement["changes"]:
            print(f"  placement: {change}")
    print("Meaning is not certified by this scope check. The semantic certification ratchet must pass separately.")


if __name__ == "__main__":
    main()
