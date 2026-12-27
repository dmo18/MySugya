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
import unicodedata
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
# The frozen Rashi pilot cohort stores each entry's linkedGemaraLineIds, and its
# test resolves them against the live data. A printed line renumbering renames
# a line id, so the cohort must follow, by the declared renames and nothing else.
RASHI_PILOT_COHORT = "docs/reports/data/rashi-pilot-cohort.json"
RENAME_FOLLOWERS = (RASHI_INVENTORY, RASHI_PILOT_COHORT)


def rename_followers(module: str) -> tuple[str, ...]:
    """Every file that stores Gemara line ids and must follow a declared rename.

    The English corrections name their line by id and the build refuses an id
    that is not on the page, so without this a page whose corrected line is
    renumbered has no legal path (Yoma 81a, 2026-12-22)."""
    return (*RENAME_FOLLOWERS, f"modules/{module}/assets/en_corrections.json")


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


SUGYA_STRUCTURE_AUTHORIZATION = "sugyaStructureChange"


def load_sugya_structure(data: Dict[str, Any]) -> Dict[str, Any] | None:
    """Validate the optional sugyaStructure block (process review R1-02).

    A whole-daf review may find that the page should be divided into
    different topics: one topic split in two, two merged, one removed. This
    block is the one legal door for that. The topic set of ONE daf may
    change; every topic on the daf is then re-certified in the same pull
    request. Not one letter of Hebrew or English may change and no segment
    may move, appear or disappear; sugya_structure_errors proves that.
    """
    block = data.get("sugyaStructure")
    if block is None:
        return None
    if not isinstance(block, dict):
        raise ValueError("sugyaStructure must be an object")
    if data["type"] != "semantic-daf-repair":
        raise ValueError("sugyaStructure is only valid on a semantic-daf-repair manifest")
    if "catchwordRow" in data or "segmentPlacement" in data:
        raise ValueError("sugyaStructure may not share a pull request with catchwordRow or segmentPlacement")
    if block.get("authorization") != SUGYA_STRUCTURE_AUTHORIZATION:
        raise ValueError(f"sugyaStructure.authorization must be {SUGYA_STRUCTURE_AUTHORIZATION}")
    reason = block.get("reason")
    if not isinstance(reason, str) or len(reason.strip()) < 40:
        raise ValueError("sugyaStructure.reason must explain from the source why the topic division changes (40+ characters)")
    out = {"reason": reason.strip()}
    for key in ("addedSugyaIds", "removedSugyaIds"):
        ids = block.get(key, [])
        if not isinstance(ids, list) or not all(isinstance(i, str) and i for i in ids) or len(set(ids)) != len(ids):
            raise ValueError(f"sugyaStructure.{key} must be a list of unique sugya ids")
        out[key] = set(ids)
    if not out["addedSugyaIds"] and not out["removedSugyaIds"]:
        raise ValueError("sugyaStructure must add or remove at least one sugya id")
    if out["addedSugyaIds"] & out["removedSugyaIds"]:
        raise ValueError("a sugya id may not be both added and removed")
    return out


def _segment_lines_verbatim(block: list[str]) -> list[str]:
    out: list[str] = []
    for line in block:
        stripped = line.strip()
        if stripped.startswith("{ kind:") or stripped.startswith("vilna_line:") or (
            stripped.startswith("{ id:") and " kind: " in stripped and ' he: "' in stripped
        ):
            out.append(stripped)
    return out


def sugya_structure_source_errors(old_text: str | None, new_text: str, daf: str) -> list[str]:
    """Prove a source store change only regroups one daf's segments into topics."""
    if old_text is None:
        return ["source store is missing at the base"]
    old = _split_source_store(old_text, daf)
    new = _split_source_store(new_text, daf)
    if old is None or new is None:
        return [f"cannot find the {daf} block in the source store"]
    errors: list[str] = []
    if old[0] != new[0] or old[2] != new[2]:
        errors.append(f"source store changed outside the {daf} block")
    if _segment_lines_verbatim(old[1]) != _segment_lines_verbatim(new[1]):
        errors.append(
            "source store segment text, printed line numbers, display breaks or order changed; a structure "
            "change may only regroup the same segments under a different set of topic headers"
        )
    if old[1] == new[1]:
        errors.append("sugyaStructure is declared but the source store topic grouping did not change")
    return errors


def sugya_structure_learning_errors(module: str, daf: str, structure: Dict[str, Any], old_ids: set, new_doc: Dict[str, Any],
                                    targets: set) -> list[str]:
    """Check the learning file after a declared topic set change."""
    errors: list[str] = []
    sugyot = [s for s in new_doc.get("sugyot", []) if isinstance(s, dict)]
    new_ids = {s.get("id") for s in sugyot}
    if new_ids - old_ids != structure["addedSugyaIds"]:
        errors.append(f"added sugya ids {sorted(new_ids - old_ids)} do not match sugyaStructure.addedSugyaIds {sorted(structure['addedSugyaIds'])}")
    if old_ids - new_ids != structure["removedSugyaIds"]:
        errors.append(f"removed sugya ids {sorted(old_ids - new_ids)} do not match sugyaStructure.removedSugyaIds {sorted(structure['removedSugyaIds'])}")
    if targets != new_ids:
        errors.append("the topic set changed, so every sugya on the daf must be included in the manifest")
    prefixes = {i.rsplit("-s", 1)[0] for i in old_ids if "-s" in i}
    for sid in sorted(structure["addedSugyaIds"]):
        if len(prefixes) == 1 and not re.fullmatch(re.escape(next(iter(prefixes))) + r"-s\d{2}", sid):
            errors.append(f"{sid}: a new sugya id must follow this daf's pattern {next(iter(prefixes))}-sNN")
    numbers = [s.get("sugyaNumber") for s in sugyot]
    if numbers != list(range(1, len(sugyot) + 1)):
        errors.append(f"sugyaNumber must run 1..{len(sugyot)} in order, got {numbers}")
    raw_path = ROOT / "modules" / module / "assets" / "talmuddev" / f"{daf}.json"
    page_lines = len(json.loads(raw_path.read_text(encoding="utf-8")).get("lines") or []) if raw_path.exists() else 0
    previous_end = 0
    for s in sugyot:
        lr = s.get("lineRange") or {}
        start, end = lr.get("startVilnaLine"), lr.get("endVilnaLine")
        if not (isinstance(start, int) and isinstance(end, int) and 1 <= start <= end <= page_lines):
            errors.append(f"{s.get('id')}: lineRange {lr} is not inside the page (1..{page_lines})")
            continue
        if start < previous_end:
            errors.append(f"{s.get('id')}: lineRange starts at {start}, before the previous topic ends ({previous_end})")
        previous_end = end
    # A removed id must not be left dangling anywhere else in the module.
    assets = ROOT / "modules" / module / "assets"
    own = assets / "learning" / module / f"{daf}.learning.json"
    for sid in sorted(structure["removedSugyaIds"]):
        needle = f'"{sid}"'
        for path in sorted(assets.rglob("*.json")):
            if path == own:
                continue
            try:
                if needle in path.read_text(encoding="utf-8"):
                    errors.append(
                        f"{sid}: removed, but still referenced in {path.relative_to(ROOT)}; keep this id for the "
                        "surviving topic, or clear that reference first in its own pull request"
                    )
            except OSError:
                continue
    return errors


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


def with_blocks_from(old_text: str | None, new_text: str, dafs: Any) -> str | None:
    """The base's source store with the blocks of `dafs` as they are now.

    In a batch several pages may each carry a placement change. Every one of
    them proves its own block letter for letter, so when one page is checked
    the blocks of the others are taken as they are now; what then still
    differs outside its own block is a change nobody declared."""
    for daf in dafs:
        old = _split_source_store(old_text, daf) if old_text is not None else None
        new = _split_source_store(new_text, daf)
        if old is None or new is None:
            return old_text  # the page's own check reports it
        old_text = "\n".join([*([old[0]] if old[0] else []), *new[1], *([old[2]] if old[2] else [])])
    return old_text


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


def catchword_follows_missing_segment(old_doc: Any, module: str, manifest: Dict[str, Any]) -> Any:
    """The page's Rashi entries once the page-end catchword follows a new last line.

    A page-end Rashi catchword stands under the page's last Gemara line
    (standard P1, P14). When the missing segment becomes the last line, that
    one entry, the last of the page and linked to the old last line alone, may
    move its link to the new one. Nothing else in the entries may differ."""
    rows = json.loads(json.dumps((old_doc or {}).get("rashiTranslations")))
    vilna = [ln.get("vilnaLine", 0) for sg in (old_doc or {}).get("sugyot", []) for ln in sg.get("lines", [])]
    new = (manifest.get("missingSegment") or {}).get("vilnaLine")
    if rows and vilna and isinstance(new, int) and new > max(vilna):
        daf = manifest["daf"]
        stem = f"{module}-{int(daf[:-1]):03d}{daf[-1]}-l"
        if rows[-1].get("linkedGemaraLineIds") == [f"{stem}{max(vilna):02d}"]:
            rows[-1]["linkedGemaraLineIds"] = [f"{stem}{new:02d}"]
    return rows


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


MISSING_SEGMENT_AUTHORIZATION = "ownerApprovedMissingSegment"


def missing_segment_errors(base: str, module: str, manifest: Dict[str, Any]) -> list[str]:
    """Owner decision 2026-12-27 (Yoma 48a): a semantic repair PR may add the
    one Sefaria segment that no line of its page carries. The added lines must
    be exactly that segment: the stored Sefaria Hebrew letter for letter
    (display line breaks aside), its English unchanged, at the printed line the
    manifest names, inside this page's block. The segment must be a
    missing-segment finding at the base, and its listing must go."""
    row = manifest.get("missingSegment")
    if not (isinstance(row, dict) and row.get("authorization") == MISSING_SEGMENT_AUTHORIZATION
            and isinstance(row.get("vilnaLine"), int) and isinstance(row.get("sefariaRef"), str)
            and isinstance(row.get("approval"), str) and len(row["approval"].strip()) >= 20):
        return ["missingSegment needs sefariaRef, vilnaLine, authorization ownerApprovedMissingSegment and an approval note naming the owner's decision"]
    daf = manifest["daf"]
    m = re.fullmatch(r"[A-Za-z_]+\.(\d+[ab])\.(\d+)", row["sefariaRef"])
    if not m or m.group(1) != daf:
        return [f"missingSegment: {row['sefariaRef']} is not a segment of {daf}"]
    listing = f"verification/{module}/source_exceptions.json"

    def listed(doc: Any) -> bool:
        return any(e.get("kind") == "missing-segment" and e.get("key") == row["sefariaRef"] for e in (doc or {}).get("exceptions", []))

    errors: list[str] = []
    if not listed(git_json(base, listing)):
        errors.append(f"missingSegment: {row['sefariaRef']} is not listed as missing at the base")
    if listed(json.loads((ROOT / listing).read_text(encoding="utf-8"))):
        errors.append(f"missingSegment: remove {row['sefariaRef']} from {listing}")
    # The witness is read from the base, so a pull request cannot bring its own.
    snap = git_json(base, f"verification/{module}/sefaria/{daf}.json") or {}
    k = int(m.group(2)) - 1
    he, en = snap.get("he") or [], snap.get("en") or []
    if not (0 <= k < len(he) and k < len(en) and he[k].strip() and en[k].strip()):
        return [*errors, f"missingSegment: the stored Sefaria page has no Hebrew and English for {row['sefariaRef']}"]
    path = f"modules/{module}/source_store.js"
    before = run("git", "show", f"{base}:{path}")
    old = _split_source_store(before.stdout, daf) if before.returncode == 0 else None
    new = _split_source_store((ROOT / path).read_text(encoding="utf-8"), daf)
    if old is None or new is None:
        return [*errors, f"cannot find the {daf} block in the source store"]
    if old[0] != new[0] or old[2] != new[2]:
        errors.append(f"source store changed outside the {daf} block")
    at = next((i for i, (a, b) in enumerate(zip(old[1], new[1])) if a != b), len(old[1]))
    added = new[1][at:at + len(new[1]) - len(old[1])]
    if len(added) != 2 or new[1][:at] + new[1][at + 2:] != old[1]:
        return [*errors, "source_store.js: a missing segment adds exactly its two lines and changes nothing else"]
    # Read as the two lines of one object, so nothing can ride along on them.
    one = re.fullmatch(r'\s*\{ kind: "(?:gemara|mishna)", he: ("(?:[^"\\]|\\.)*"),', added[0])
    two = re.fullmatch(r'\s*vilna_line: (\d+), en: ("(?:[^"\\]|\\.)*") \},', added[1])
    if not one or not two:
        return [*errors, "source_store.js: the added lines are not one Gemara segment in the usual two-line shape"]
    # The source store keeps vowel marks in Unicode's own order, Sefaria does not.
    if unicodedata.normalize("NFC", re.sub(r"\s+", " ", json.loads(one.group(1)))) != unicodedata.normalize("NFC", he[k]):
        errors.append("missingSegment: the added Hebrew is not the stored Sefaria segment")
    if json.loads(two.group(2)) != en[k]:
        errors.append("missingSegment: the added English is not the stored Sefaria segment")
    if int(two.group(1)) != row["vilnaLine"]:
        errors.append("missingSegment: the added line does not stand at the manifest's vilnaLine")
    return errors


BATCH_TYPE = "measured-batch"
# The blocks that let a page's pull request change the source store.
SOURCE_BLOCKS = ("catchwordRow", "segmentPlacement", "sugyaStructure", "missingSegment")


def page_manifests(data: Any) -> list[Dict[str, Any]]:
    """The one-daf manifests a semantic manifest carries.

    A measured-batch manifest is a list of ordinary one-daf manifests; every
    other semantic manifest is its own single page. Each gate that reads the
    manifest goes through this function, so a page in a batch gets exactly the
    rules it would get alone."""
    if not isinstance(data, dict):
        return []
    if data.get("type") != BATCH_TYPE:
        return [data]
    pages = data.get("pages")
    if not isinstance(pages, list):
        return []
    return [p for p in pages if isinstance(p, dict) and p.get("module") == data.get("module")]


def load_manifests(path: Path) -> tuple[bool, list[Dict[str, Any]]]:
    """(is a batch, validated one-daf manifests)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("type") != BATCH_TYPE:
        return False, [validate_manifest(data)]
    if data.get("schemaVersion") != "1.0" or not isinstance(data.get("module"), str):
        raise ValueError("a measured-batch manifest needs schemaVersion 1.0 and a module")
    raw = data.get("pages")
    if not isinstance(raw, list) or not raw:
        raise ValueError("a measured-batch manifest needs a nonempty pages list")
    pages = [validate_manifest(p) for p in raw]
    if any(p["module"] != data["module"] for p in pages):
        raise ValueError("every page of a measured batch must belong to the batch's module")
    dafs = [p["daf"] for p in pages]
    if len(set(dafs)) != len(dafs):
        raise ValueError("a daf may appear only once in a measured batch")
    moving = [p["daf"] for p in pages if any(b in p for b in SOURCE_BLOCKS)]
    placed = [p["daf"] for p in pages if [b for b in SOURCE_BLOCKS if b in p] == ["segmentPlacement"]]
    if len(moving) > 1 and moving != placed:
        raise ValueError(f"only one page of a batch may change the source store by a catchword row, a missing segment or a topic change, "
                         f"found {moving}; several pages may do so only when each is a segmentPlacement")
    return True, pages


def validate_manifest(data: Any) -> Dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("a semantic manifest must be an object")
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
    if "missingSegment" in data and any(b in data for b in SOURCE_BLOCKS if b != "missingSegment"):
        raise ValueError("missingSegment may not share a page with another source store change")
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


def _without_version(data: Any) -> Any:
    if not isinstance(data, dict):
        return data
    out = {k: v for k, v in data.items() if k != "version"}
    packages = out.get("packages")
    if isinstance(packages, dict) and isinstance(packages.get(""), dict):
        out["packages"] = dict(packages, **{"": {k: v for k, v in packages[""].items() if k != "version"}})
    return out


def sugya_map(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {item.get("id"): item for item in doc.get("sugyot", []) if item.get("id")}


def path_allowed(path: str, manifest: Dict[str, Any], placement: Dict[str, Any] | None,
                 structure: Dict[str, Any] | None) -> bool:
    """Whether one page's manifest lets the pull request touch this file."""
    module, daf = manifest["module"], manifest["daf"]
    learning = f"modules/{module}/assets/learning/{module}/{daf}.learning.json"
    registry = f"docs/reports/data/{module}-semantic-certifications.json"
    generated = {f"modules/{module}/learning_data.js", f"modules/{module}/coverage.json"}
    allowed_reports_prefix = "docs/reports/semantic-"
    allowed_data_prefix = "docs/reports/data/semantic-"
    return bool(
        path == learning
        or path == registry
        or path in generated
        or path in SUPPORT_FILES
        # Known-finding lists of the exact gates: a repair removes the entries it fixes.
        or path in {f"verification/{module}/{name}" for name in (
            "source_exceptions.json", "structure_exceptions.json", "rashi_lemma_exceptions.json",
            "rashi_differences.json", "tosafot_differences.json")}
        or path.startswith(allowed_reports_prefix)
        or path.startswith(allowed_data_prefix)
        or (path == f"modules/{module}/source_store.js" and ("catchwordRow" in manifest or "missingSegment" in manifest))
        or (path == f"modules/{module}/source_store.js" and placement is not None)
        or (path == f"modules/{module}/source_store.js" and structure is not None)
        or (path in rename_followers(module) and placement is not None and placement["lineIdRenames"])
    )


def page_errors(base: str, files: list[str], manifest: Dict[str, Any], placement: Dict[str, Any] | None,
                structure: Dict[str, Any] | None, placements: Dict[str, Dict[str, Any]] | None = None) -> list[str]:
    """Every rule for one page. `placements` holds the placement change of
    every page of a batch that has one, by daf. Which files the pull request may touch at all
    is checked separately (path_allowed), because in a batch that depends on
    all its pages."""
    module = manifest["module"]
    daf = manifest["daf"]
    targets = set(manifest["sugyaIds"])
    learning = f"modules/{module}/assets/learning/{module}/{daf}.learning.json"
    registry = f"docs/reports/data/{module}-semantic-certifications.json"

    errors: list[str] = []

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
        errors.extend(catchword_row_errors(base, module, manifest))
    missing_segment = "missingSegment" in manifest
    if missing_segment:
        if manifest["type"] != "semantic-daf-repair":
            errors.append("missingSegment is only valid on a semantic-daf-repair manifest")
        errors.extend(missing_segment_errors(base, module, manifest))
    if placement is not None:
        if source_store not in files:
            errors.append("segmentPlacement is declared but the source store did not change")
        else:
            old_store = run("git", "show", f"{base}:{source_store}")
            new_store = (ROOT / source_store).read_text(encoding="utf-8")
            others = [d for d in placements or {} if d != daf]
            errors.extend(segment_placement_errors(
                with_blocks_from(old_store.stdout if old_store.returncode == 0 else None, new_store, others),
                new_store, daf))
        renames = {k: v for p in [placement, *(placements or {}).values()] for k, v in p["lineIdRenames"].items()}
        for follower in rename_followers(module):
            if follower not in files:
                continue
            old_doc = git_json(base, follower)
            new_doc = json.loads((ROOT / follower).read_text(encoding="utf-8"))
            if _apply_renames(old_doc, renames) != new_doc:
                errors.append(f"{follower}: changed beyond the declared line id renames")
    if structure is not None:
        if source_store not in files:
            errors.append("sugyaStructure is declared but the source store did not change")
        else:
            old_store = run("git", "show", f"{base}:{source_store}")
            new_store = (ROOT / source_store).read_text(encoding="utf-8")
            errors.extend(sugya_structure_source_errors(
                old_store.stdout if old_store.returncode == 0 else None, new_store, daf))
    for path in files:
        if path == source_store and (catchword_row or missing_segment or placement is not None or structure is not None):
            continue
        if path.startswith(protected_prefixes):
            errors.append(f"{path}: protected from semantic repair PRs")

    # A content pull request bumps the version and nothing else in the npm
    # files: it may not redefine the scripts that CI runs (process review
    # R4-03).
    for npm_file in ("package.json", "package-lock.json"):
        if npm_file in files:
            before = git_json(base, npm_file)
            after = json.loads((ROOT / npm_file).read_text(encoding="utf-8"))
            if _without_version(before) != _without_version(after):
                errors.append(f"{npm_file}: only the version may change in a semantic repair PR")

    old_doc = git_json(base, learning)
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
                elif new_doc.get("rashiTranslations") != catchword_follows_missing_segment(old_doc, module, manifest):
                    errors.append("rashiTranslations changed in semantic enrichment PR")
            if placement is not None and targets != set(sugya_map(new_doc)):
                errors.append("segment placement changed, so every sugya on the daf must be included in the manifest")

            old_map = sugya_map(old_doc)
            new_map = sugya_map(new_doc)
            old_ids = set(old_map)
            new_ids = set(new_map)
            if structure is not None:
                errors.extend(sugya_structure_learning_errors(module, daf, structure, old_ids, new_doc, targets))
            elif old_ids != new_ids:
                errors.append(
                    "sugya id set changed; a split, merge or removal needs a sugyaStructure block "
                    "(make_semantic_repair_manifest.py --structure-change, see docs/operator-recipes.md)"
                )
            unknown = targets - new_ids
            if unknown:
                errors.append(f"manifest names unknown sugya ids: {sorted(unknown)}")

            declared_removed = structure["removedSugyaIds"] if structure is not None else set()
            for sid in sorted((old_ids | new_ids) - declared_removed):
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
            if missing_segment and targets != new_ids:
                errors.append("a new segment changes the page, so every sugya on the daf must be included in the manifest")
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
    return errors


def batch_errors(base: str, files: list[str], pages: list[Dict[str, Any]]) -> list[str]:
    """Extra rules for a pull request that carries several measured pages.

    A batch is one pull request, not a lighter check: every page must arrive
    complete, with every topic re-certified and its assurance record
    validating as MEASURED, and nothing may ride along for a page the
    manifest does not name."""
    from worker_pipeline import known_findings_growth

    errors = [f"{path}: {len(rows)} known finding(s) added or changed; in a batch the list may only shrink"
              for path, rows in known_findings_growth(base, files).items()]
    return errors + measured_page_errors(files, pages)


def measured_page_errors(files: list[str], pages: list[Dict[str, Any]]) -> list[str]:
    """Every named page is MEASURED with every topic on it, its record is part
    of this pull request, and no assurance file belongs to another page.
    Also used by check_module_pages.py for pages that are new."""
    import measured_cert as mc

    errors: list[str] = []
    module = pages[0]["module"]
    dafs = {p["daf"] for p in pages}
    root = "docs/reports/data/semantic-assurance/"
    for path in files:
        if path.startswith(root):
            m = re.fullmatch(re.escape(f"{root}{module}/") + r"(?:evidence/([^/]+)/[^/]+|(?:(?:ledgers|negation-checks)/)?([^/]+)\.json)", path)
            if not m or (m.group(1) or m.group(2)) not in dafs:
                errors.append(f"{path}: assurance file of a page this batch does not name")
    _, details = mc.corpus_status(module)
    for page in pages:
        daf = page["daf"]
        on_page = {s.get("id") for s in mc.learning_doc(module, daf).get("sugyot") or []}
        if set(page["sugyaIds"]) != on_page:
            errors.append(f"{daf}: a batch page must name every sugya on the daf")
        rel = f"{root}{module}/{daf}.json"
        path = ROOT / rel
        if not path.exists():
            errors.append(f"{daf}: no assurance record ({rel}); a page may join a batch only when it is measured")
            continue
        if rel not in files:
            errors.append(f"{daf}: the batch does not write this page's assurance record")
        state, problems = mc.validate_record(module, json.loads(path.read_text(encoding="utf-8")), details=details)
        if state != "MEASURED":
            errors.append(f"{daf}: assurance record is {state}, not MEASURED: {'; '.join(problems)[:600]}")
        if json.loads(path.read_text(encoding="utf-8")).get("daf") != daf:
            errors.append(f"{daf}: {rel} records another page")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    args = parser.parse_args()

    try:
        is_batch, manifests = load_manifests(Path(args.manifest))
        pages = [(m, load_segment_placement(m), load_sugya_structure(m)) for m in manifests]
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"SEMANTIC SCOPE FAIL: {exc}")
        sys.exit(1)

    files = changed_files(args.base)
    scope = "the batch's declared pages" if is_batch else "one-daf semantic scope"
    errors = [f"{path}: outside {scope}" for path in files
              if not any(path_allowed(path, *page) for page in pages)]
    if is_batch:
        errors.extend(batch_errors(args.base, files, manifests))
    failed = [("batch" if is_batch else manifests[0]["daf"], errors)]
    source_pages = {m["daf"] for m in manifests if any(b in m for b in SOURCE_BLOCKS)}
    placements = {m["daf"]: p for m, p, _ in pages if p is not None}
    for manifest, placement, structure in pages:
        # Each page that may change the source store proves its own change; the
        # other pages of the batch are not blamed for it.
        page_files = files
        if source_pages and manifest["daf"] not in source_pages:
            page_files = [f for f in files if f != f"modules/{manifest['module']}/source_store.js"]
        failed.append((manifest["daf"], page_errors(args.base, page_files, manifest, placement, structure, placements)))

    if any(items for _, items in failed):
        for name, items in failed:
            if items:
                print(f"SEMANTIC SCOPE FAIL ({name})")
            for item in items:
                print(f"  ERROR {item}")
        sys.exit(1)

    if is_batch:
        print(f"OK: measured batch of {len(pages)} page(s), each MEASURED and inside its own scope")
    for manifest, placement, structure in pages:
        print(f"OK: semantic scope limited to {manifest['daf']}, {len(manifest['sugyaIds'])} target sugya(s)")
        if placement is not None:
            print("OK: owner-approved segment placement; source store Hebrew and English are unchanged letter for letter")
            for change in placement["changes"]:
                print(f"  placement: {change}")
        if structure is not None:
            print("OK: topic set change; source store segments are unchanged letter for letter and in the same order")
            print(f"  added: {sorted(structure['addedSugyaIds'])}  removed: {sorted(structure['removedSugyaIds'])}")
            print(f"  reason: {structure['reason']}")
    print("Meaning is not certified by this scope check. The semantic certification ratchet must pass separately.")


if __name__ == "__main__":
    main()
