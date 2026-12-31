#!/usr/bin/env python3
"""Turn a measured page into its two pull request branches.

The measured process (docs/certification-standard.md) ends with the write-up
repair and its new certificates, then the assurance record with its evidence.
`batch` lands both for any number of finished pages in ONE pull request
(2026-12-22; the usual path). `content` and `record` build the older two pull
requests for a single page. It records decisions; it never makes them. Every
review, ruling and hand-back must already exist in the work folder.

Work folder layout (one per amud, WORK/<daf>/), every name fixed:

  plan.json                 see PLAN below
  candidate.learning.json   the final learning file (rashiTranslations must
                            already be on main: Rashi English lands first in
                            its own rashi-translation-review PR)
  adjudication.json         the lead's rulings ({module, daf, leadModel, reviews})
  <reviewId>.findings.json  every reviewer's findings
  <reviewId>.key.json       every reviewer's seed key
  <reviewId>.handback.txt   every verbatim hand-back (reviewers, ledger
                            auditors and independent adjudicators)
                            A discovery review whose hand-back was lost has
                            none: its entry in plan.agents then carries
                            "provenance": "not-recorded" and a
                            "provenanceNote" that says what happened. Never
                            reconstruct one.
  <reviewId>.ledger.json    every ledger audit, lead rulings filled in
  <adjudicatorId>.rulings.json  each independent adjudicator's rulings file
                            ({rulings: {reviewId: {findingId: ruling}},
                              ledgerRulings: {"<topic>|<path>": ruling}})
  packet-<name>.json        the clean packet of each reviewed version
  negation-check.json       who read the page's Rashi comments with a negative
                            whole (scripts/rashi_negation_check.py record --work);
                            only needed for comments main does not hold as read
  files/<repo path>         any other file the write-up PR carries, copied as
                            is (for example verification/<module>/structure_exceptions.json
                            when a repair removes a listed finding; only the
                            removals about this daf are applied, so the copy
                            may be older than main). With a "placement" block
                            in the plan, source_store.js here gives only this
                            daf's block; the rest stays as on the base
  mc1-<daf>-x<n>.*          escalation or cap-ruling files, copied to the evidence

A page the reader does not have yet (a tractate added page by page, Kiddushin
2026-12-22) adds two files, and `batch` lands it as part of a
module-page-addition pull request:

  page.json                 the page file: {"topic": "...", "counts": [5, 3]}
  rows.json                 this page's own rows of the shared lists, all
                            optional except dafTopic:
                            {"dafTopic": {topic, hebrewDigest, verdict, check},
                             "enCorrections": [...],
                             "approvedFindings": [...]}  rows the owner approved
                            (verification/<module>/approved_page_findings.json)
  files/docs/reports/...    may then also hold new evidence of the English
                            and topic line checks

The write-up of a new page comes with its Rashi English in
candidate.learning.json. Both passes of its certificate are reviews of the
final page, on two models: firstPass and secondPass name the two reviews of
the last version. One batch holds only new pages or only pages already there.

PLAN (plan.json):

  {"daf": "18a",
   "agents": {"<reviewId or adjudicatorId>": {"agentId": "...", "model": "opus"}},
   "versions": [
     {"packet": "packet-v1.json", "candidateFingerprint": "<fp of the page as found>",
      "reviews": ["mc1-18a-d1", "mc1-18a-d2"], "ledgers": []},
     {"packet": "packet-v2.json", "reviews": ["mc1-18a-c1", "mc1-18a-c2"], "ledgers": ["mc1-18a-l1"]}],
   "firstPass": "mc1-18a-d1",
   "secondPass": "mc1-18a-c1",
   "finalLedger": "mc1-18a-l1",
   "independent": [{"id": "mc1-18a-i1", "ledgerReview": null},
                   {"id": "mc1-18a-i2", "ledgerReview": "mc1-18a-l1"}],
   "meta": {"ownerLayerFlags": [], "notes": [], "limitations": []}}

The last version is the final page; its reviews are recorded as
confirmation reviews, all earlier ones as discovery reviews. A version's
candidateFingerprint is read from its ledger when it has one.

A page measured under standard 1.1 and opened again (Yoma 4b, 2026-12-23)
names its old versions first, without a packet, because 1.1 kept none:

  {"frozen": true, "reviews": ["mc1-4b-c1", "mc1-4b-c2"]}

Their rows are copied from the committed record and their evidence stays as
committed. They count as versions and never as clean final reviews. The
work folder's adjudication.json then also holds the committed rulings.

A page whose printed line labels or display breaks change (owner approval per
page, docs/operator-recipes.md) adds to plan.json:

  "placement": {"approval": "<owner decision, where and when>",
                "changes": ["<each change in words>"],
                "lineIdRenames": {"<old line id>": "<new line id>"}}

A page that gets the one Sefaria segment no line carries (owner approval,
Yoma 48a, 2026-12-27) adds instead:

  "missingSegment": {"sefariaRef": "Yoma.48a.12", "vilnaLine": 32, "approval": "<owner decision>"}

The renames are then also applied to the other files that store line ids.

Usage:

  python3 scripts/measured_pr.py content --work WORK/18a --branch <branch>
  (open the PR, let CI pass, merge)
  python3 scripts/measured_pr.py record --work WORK/18a --branch <branch>
  (open the PR, let CI pass, merge; then the next amud)

  python3 scripts/measured_pr.py batch --work WORK/25a --work WORK/25b ... --branch <branch>
  python3 scripts/measured_pr.py batch --ready /mnt/project-files/measured/ready/yoma --branch <branch>
  (one pull request for all of them)

All start from a fresh origin/main (use --base to change that), refuse to
run on a dirty tree, and bump VERSION as their last commit. `batch` builds the
pages one after another, each with the same steps and commits as `content` and
`record`; a page that fails any of them is taken out whole, reported, and the
others go on. It then writes one measured-batch manifest and runs the pull
request checks. `--ready DIR` takes every page folder in DIR whose certificate
work is finished (it holds plan.json and a READY file) and that main does not
have as MEASURED yet.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAILER = ""
TITLE = "Yoma"


KNOWN_FINDING_LIST = re.compile(r"^verification/[^/]+/[^/]*_(exceptions|differences)\.json$")


def _entries(node, out):
    """Every dict that sits in a list anywhere in a known-finding file."""
    if isinstance(node, list):
        for x in node:
            if isinstance(x, dict):
                out.add(json.dumps(x, sort_keys=True, ensure_ascii=False))
            _entries(x, out)
    elif isinstance(node, dict):
        for v in node.values():
            _entries(v, out)
    return out


def unchanged_topics(module: str, daf: str, doc: dict, cand: dict, work: Path, plan: dict) -> set:
    """Topics whose authored content the repair does not change.

    Such a topic needed no repair, so its first pass is VERIFIED: a
    REPAIR_REQUIRED record without a repair can never become valid
    (Kiddushin 44b, 2026-12-22, where only one topic of three changed).
    Refuse when the lead confirmed an S1 or S2 on it in a version that had
    the very same text: then the repair is missing, not unneeded. A page
    opened again (Yoma 51b, 2026-12-22) had its early errors repaired in a
    version that is live by now, so each version is compared with the last.
    """
    import semantic_certification as sc
    new = {s["id"]: s for s in cand["sugyot"]}
    same = {s["id"] for s in doc["sugyot"] if s["id"] in new
            and sc.semantic_payload(doc, s) == sc.semantic_payload(cand, new[s["id"]])}
    rulings = json.loads((work / "adjudication.json").read_text(encoding="utf-8")).get("reviews") or {}

    def text_of(version: dict) -> dict:
        packet = json.loads((work / version["packet"]).read_text(encoding="utf-8"))
        return {t["index"]: t["authored"] for t in packet["writeup"]["sugyot"]}

    final = text_of(plan["versions"][-1])
    for rid, was in ((rid, text_of(v)) for v in plan["versions"] if not v.get("frozen") for rid in v["reviews"]):
        for f in json.loads((work / f"{rid}.findings.json").read_text(encoding="utf-8")).get("findings") or []:
            x = (rulings.get(rid) or {}).get(f.get("id")) or {}
            if x.get("verdict") != "CONFIRMED" or x.get("severity", f.get("severity")) not in ("S1", "S2"):
                continue
            for p in f.get("paths") or []:
                m = re.match(r"^sugyot\[(\d+)\]", str(p))
                if m and doc["sugyot"][int(m.group(1))]["id"] in same and was.get(int(m.group(1))) == final.get(int(m.group(1))):
                    raise SystemExit(f"{rid} {f['id']}: confirmed {x.get('severity', f.get('severity'))} on a topic the candidate does not change ({p})")
    return same


def apply_known_finding_removals(src: Path, rel: str, daf: str) -> None:
    """Take from the work folder's known-finding list only this daf's removals.

    The copy usually comes from a worktree where several pages were repaired
    at once, or from before other pages landed. Copying it whole would drop
    another page's entries (20a carried 20b's lineRange entry on 2026-12-18)
    or bring back entries main has already retired. So main's list stays the
    base, and an entry goes only when it is about this daf and the work
    folder's list no longer has it."""
    dest = ROOT / rel
    now = json.loads(dest.read_text(encoding="utf-8"))
    kept = _entries(json.loads(src.read_text(encoding="utf-8")), set())
    m = re.match(r"^0*(\d+)([ab])$", daf)
    own = re.compile(r"(?<![0-9])0*%s%s(?![0-9a-z])" % (m.group(1), m.group(2))) if m else re.compile(re.escape(daf))
    key = "exceptions" if "exceptions" in now else "differences"

    def stays(row: dict) -> bool:
        text = json.dumps(row, sort_keys=True, ensure_ascii=False)
        return text in kept or not own.search(text)

    rows = [r for r in now[key] if stays(r)]
    if len(rows) != len(now[key]):
        now[key] = rows
        write_json(dest, now, json_indent(dest))


def sh(*cmd: str) -> str:
    r = subprocess.run(list(cmd), cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"failed: {' '.join(cmd)}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return r.stdout


def commit(msg: str, new: tuple = ()) -> None:
    # Only tracked files and the named new paths: a stray untracked file
    # (an earlier dry run's evidence, a node_modules link) never rides along.
    sh("git", "add", "-u")
    for p in new:
        sh("git", "add", str(p))
    sh("git", "commit", "-q", "-m", msg + TRAILER)


def start(branch: str, base: str) -> None:
    if sh("git", "status", "--porcelain", "--untracked-files=no").strip():
        raise SystemExit("working tree has uncommitted changes")
    sh("git", "fetch", "-q", "origin", "main")
    sh("git", "checkout", "-q", "-B", branch, base)


def bump_version(daf: str) -> None:
    v = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    major, minor = v.split(".")
    nv = f"{major}.{int(minor) + 1}"
    (ROOT / "VERSION").write_text(nv + "\n", encoding="utf-8")
    sh("python3", "scripts/sync_version.py")
    commit(f"{TITLE} {daf}: VERSION {nv}")


def write_json(path: Path, doc, indent: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")


def json_indent(path: Path) -> int:
    """The indent a JSON file already uses, so a repair diff shows only the repair."""
    m = re.match(r"[{\[]\n( +)", path.read_text(encoding="utf-8"))
    return len(m.group(1)) if m else 1


def apply_placement(src: Path, module: str, daf: str, placement: dict) -> None:
    """Take this daf's source store block from the work folder's copy and let
    every file that stores line ids follow the declared renames. The scope
    check then proves that no letter and no other daf changed."""
    import semantic_repair_scope_v2 as scope
    dest = ROOT / "modules" / module / "source_store.js"
    old = scope._split_source_store(dest.read_text(encoding="utf-8"), daf)
    new = scope._split_source_store(src.read_text(encoding="utf-8"), daf)
    if old is None or new is None:
        raise SystemExit(f"cannot find the {daf} block in the source store")
    dest.write_text("\n".join([old[0], *new[1], *([old[2]] if old[2] else [])]), encoding="utf-8")
    renames = placement.get("lineIdRenames") or {}
    for follower in scope.rename_followers(module):
        path = ROOT / follower
        if not renames or not path.exists():
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        moved = scope._apply_renames(doc, renames)
        if moved != doc:
            write_json(path, moved, json_indent(path))


def second_and_final(work: Path, plan: dict, module: str, sids: list, tmp: Path) -> None:
    """Record the second pass and the final audits of the page as it stands."""
    daf, agents = plan["daf"], plan["agents"]
    second, led = plan["secondPass"], plan["finalLedger"]
    final = plan["versions"][-1]["reviews"]
    other = [r for r in final if r != second]
    write_json(tmp / "second.json", {"reviewId": second, "summary": (
        f"Second source-first pass on the final page under the measured process. Blind reviewer {second}"
        f" ({agents[second]['model']}) read the Hebrew first from a seeded packet of this exact page and reported no S1 or"
        " S2 against the page as it stands" + (f"; {', '.join(f'{r} ({agents[r]['model']})' for r in other)} did the same" if other else "")
        + ". Planted-error scores and the independent rulings are in the assurance record.")})
    for s in sids:
        sh("python3", "scripts/semantic_review_state.py", "second", "--module", module, "--sugya", s, "--review-id", second,
           "--reviewer-context-id", agents[second]["agentId"], "--verdict", "CONFIRMED", "--evidence-file", str(tmp / "second.json"))
    commit(f"{TITLE} {daf}: record second pass ({second})")

    ledger = work / f"{led}.ledger.json"
    sh("python3", "scripts/measured_cert.py", "ledger-check", "--module", module, "--daf", daf, "--ledger", str(ledger))
    fa = tmp / "final-audit"
    shutil.rmtree(fa, ignore_errors=True)
    sh("python3", "scripts/measured_cert.py", "ledger-to-final-audit", "--module", module, "--daf", daf, "--ledger", str(ledger), "--out-dir", str(fa))
    for s in sids:
        sh("python3", "scripts/semantic_review_state.py", "final-audit", "--module", module, "--sugya", s, "--review-id", led,
           "--auditor-context-id", agents[led]["agentId"], "--audit-file", str(fa / f"{s}-final-audit.json"), "--commit-ref", "HEAD")
    commit(f"{TITLE} {daf}: record final audits from the checked ledger ({led})")


def is_new_page(work: Path) -> bool:
    return (work / "page.json").is_file()


def merge_rows(path: Path, key: str, new) -> None:
    """Add one page's rows to a shared list; a row that is there already is an error."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(doc[key], list):
        doc[key] += [r for r in new if r not in doc[key]]
    else:
        for k, v in new.items():
            if doc[key].get(k, v) != v:
                raise SystemExit(f"{path.name} already has another entry for {k}")
            doc[key][k] = v
    write_json(path, doc, json_indent(path))


def place_page(work: Path, plan: dict, module: str, added: list) -> list:
    """Put a page the reader does not have yet into the module; returns its files.

    The page arrives finished: the text its two final reviews read is the text
    that is added, so both passes stand on exactly this page. The worker
    manifest on the branch names every page added so far."""
    daf, agents = plan["daf"], plan["agents"]
    first, second = plan["firstPass"], plan["secondPass"]
    final = plan["versions"][-1]["reviews"]
    if first == second or first not in final or second not in final:
        raise SystemExit("a new page needs firstPass and secondPass to be two reviews of its last version")
    if agents[first]["model"] == agents[second]["model"]:
        raise SystemExit("the two final reviews of a new page must come from two models")
    module_dir = ROOT / "modules" / module
    page = module_dir / "assets" / "pages" / f"{daf}.json"
    learning = module_dir / "assets" / "learning" / module / f"{daf}.learning.json"
    if page.exists() or learning.exists():
        raise SystemExit(f"{daf} is already in the module; a page readers have changes through its own repair")
    write_json(page, json.loads((work / "page.json").read_text(encoding="utf-8")))
    doc = json.loads((work / "candidate.learning.json").read_text(encoding="utf-8"))
    write_json(learning, doc)
    rows = json.loads((work / "rows.json").read_text(encoding="utf-8"))
    unknown = set(rows) - {"dafTopic", "enCorrections", "approvedFindings"}
    if unknown or not rows.get("dafTopic"):
        raise SystemExit(f"rows.json: needs dafTopic; unknown keys {sorted(unknown)}")
    witness = ROOT / "verification" / module
    merge_rows(witness / "daf_topics.json", "topics", {daf: rows["dafTopic"]})
    if rows.get("enCorrections"):
        merge_rows(module_dir / "assets" / "en_corrections.json", "corrections", rows["enCorrections"])
    if rows.get("approvedFindings"):
        merge_rows(witness / "rashi_lemma_exceptions.json", "exceptions", rows["approvedFindings"])
    new = [page, learning]
    extra = work / "files"
    for f in sorted(extra.rglob("*")) if extra.exists() else []:
        if f.is_file():
            rel = str(f.relative_to(extra))
            dest = ROOT / rel
            if not rel.startswith("docs/reports/"):
                raise SystemExit(f"files/{rel}: a new page brings only evidence under docs/reports/; its data goes in page.json, rows.json and candidate.learning.json")
            if dest.exists() and dest.read_bytes() != f.read_bytes():
                raise SystemExit(f"files/{rel}: another version of this file is already there")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, dest)
            new.append(dest)
    added.append(daf)
    return new


def certify_page(work: Path, plan: dict, module: str) -> None:
    """Certificates of a page that place_page put in."""
    daf, agents = plan["daf"], plan["agents"]
    first = plan["firstPass"]
    doc = json.loads((work / "candidate.learning.json").read_text(encoding="utf-8"))
    tmp = work / "_pr"
    tmp.mkdir(exist_ok=True)
    sids = [s["id"] for s in doc["sugyot"]]
    write_json(tmp / "first.json", {"reviewId": first, "summary": (
        f"First source-first pass under the measured process. Blind reviewer {first} ({agents[first]['model']}) read the"
        " Hebrew first from a seeded packet of this exact page, which is new in this pull request, and reported no S1 or"
        " S2 against the page as it stands. Earlier versions, their reviews, rulings and hand-backs are in the assurance"
        " record evidence.")})
    for s in sids:
        sh("python3", "scripts/semantic_review_state.py", "first", "--module", module, "--sugya", s, "--review-id", first,
           "--reviewer-context-id", agents[first]["agentId"], "--verdict", "VERIFIED", "--evidence-file", str(tmp / "first.json"))
    commit(f"{TITLE} {daf}: record first pass ({first})", (ROOT / "docs" / "reports" / "data" / f"{module}-semantic-certifications.json",))
    second_and_final(work, plan, module, sids, tmp)


def write_page_manifest(module: str, added: list) -> None:
    """One worker manifest that names every page of the pull request."""
    out = ROOT / ".worker-manifest.json"
    sh("python3", "scripts/worker_pipeline.py", "manifest", "--type", "module-page-addition", "--module", module,
       "--range", added[0], "--out", str(out))
    doc = json.loads(out.read_text(encoding="utf-8"))
    doc["targets"] = sorted(added, key=daf_key)
    doc["purpose"] = f"{TITLE}: add {', '.join(doc['targets'])}"
    write_json(out, doc, 2)


def content(work: Path, plan: dict, module: str, base: str, batch_pages: list | None = None) -> None:
    daf = plan["daf"]
    agents = plan["agents"]
    learning = ROOT / "modules" / module / "assets" / "learning" / module / f"{daf}.learning.json"
    doc = json.loads(learning.read_text(encoding="utf-8"))
    sids = [s["id"] for s in doc["sugyot"]]
    tmp = work / "_pr"
    tmp.mkdir(exist_ok=True)
    first, second, led = plan["firstPass"], plan["secondPass"], plan["finalLedger"]
    # The first pass may belong to a later version when a measured page is
    # opened again (Kiddushin 42a, 2026-12-22): its partners are the reviews
    # of that same version, the page as it stood before this repair.
    found = next((v for v in plan["versions"] if first in v["reviews"]), plan["versions"][0])
    others = [r for r in found["reviews"] if r != first]
    write_json(tmp / "first.json", {"reviewId": first, "summary": (
        f"First source-first pass under the measured process. Blind reviewer {first} ({agents[first]['model']})"
        + (f" and {', '.join(f'{r} ({agents[r]['model']})' for r in others)}" if others else "")
        + " read the Hebrew first from seeded packets of the page as found; agent ids, findings and "
        + ("a note on their lost hand-backs" if agents[first].get("provenance") == "not-recorded" else "verbatim hand-backs")
        + " are kept in the assurance record evidence. The page needs repair: see the lead's and the independent"
        " adjudicators' rulings in that evidence. Every topic is re-reviewed.")})
    cand = json.loads((work / "candidate.learning.json").read_text(encoding="utf-8"))
    same = unchanged_topics(module, daf, doc, cand, work, plan)
    import semantic_repair_scope_v2 as scope
    source_store = f"modules/{module}/source_store.js"
    placement = plan.get("placement") or {}
    renames = placement.get("lineIdRenames") or {}
    placement_args = []
    if placement:
        if not (work / "files" / source_store).is_file():
            raise SystemExit(f"the plan declares a placement change but files/{source_store} is missing")
        for change in placement["changes"]:
            placement_args += ["--placement-change", change]
        for old_id, new_id in renames.items():
            placement_args += ["--rename-line-id", f"{old_id}={new_id}"]
        placement_args += ["--authorize", scope.SEGMENT_PLACEMENT_AUTHORIZATION, "--approval", placement["approval"]]
    missing = plan.get("missingSegment")
    if missing:
        if placement or not (work / "files" / source_store).is_file():
            raise SystemExit(f"a missing segment needs files/{source_store} and no placement block")
        placement_args += ["--missing-segment", f"{missing['sefariaRef']}={missing['vilnaLine']}",
                           "--authorize", scope.MISSING_SEGMENT_AUTHORIZATION, "--approval", missing["approval"]]
    write_json(tmp / "first-verified.json", {"reviewId": first, "summary": (
        f"First source-first pass under the measured process. Blind reviewer {first} ({agents[first]['model']})"
        " read the Hebrew first from a seeded packet of the page as found. No S1 or S2 was confirmed on this topic"
        " and the repair of the page does not change it; rulings and hand-backs are in the assurance record evidence.")})
    for s in sids:
        verdict, evidence = ("VERIFIED", "first-verified.json") if s in same else ("REPAIR_REQUIRED", "first.json")
        sh("python3", "scripts/semantic_review_state.py", "first", "--module", module, "--sugya", s, "--review-id", first,
           "--reviewer-context-id", agents[first]["agentId"], "--verdict", verdict, "--evidence-file", str(tmp / evidence))
    sh("python3", "scripts/make_semantic_repair_manifest.py", "--module", module, "--daf", daf, "--type", "semantic-daf-certify" if same == set(sids) else "semantic-daf-repair",
       "--review-id", first, "--all-sugyot", *placement_args, "--out", ".semantic-repair-manifest.json")
    if batch_pages is not None:
        # The manifest on the branch always names every page built so far, so
        # the pre-commit scope check passes on each commit of the batch.
        manifest = ROOT / ".semantic-repair-manifest.json"
        batch_pages.append(json.loads(manifest.read_text(encoding="utf-8")))
        write_json(manifest, {"schemaVersion": "1.0", "type": "measured-batch", "module": module, "pages": batch_pages}, 2)
    # A module's first page creates its registry, which git does not track yet.
    registry = ROOT / "docs" / "reports" / "data" / f"{module}-semantic-certifications.json"
    commit(f"{TITLE} {daf}: first pass on the page as found ({first})", (registry,))

    allowed = [scope._apply_renames(doc.get("rashiTranslations"), renames)]
    if missing:
        allowed.append(scope.catchword_follows_missing_segment(doc, module, {"daf": daf, "missingSegment": missing}))
    if cand.get("rashiTranslations") not in allowed:
        raise SystemExit("candidate Rashi English differs from main: land it first in a rashi-translation-review PR")
    write_json(learning, cand, json_indent(learning))
    extra = work / "files"
    if extra.exists():
        for f in extra.rglob("*"):
            if f.is_file():
                rel = str(f.relative_to(extra))
                if sh("git", "ls-files", rel).strip() == "":
                    raise SystemExit(f"files/{rel} is not a tracked file; the write-up PR only changes existing files")
                if KNOWN_FINDING_LIST.match(rel):
                    apply_known_finding_removals(f, rel, daf)
                elif (placement or missing) and rel == source_store:
                    apply_placement(f, module, daf, placement)
                else:
                    shutil.copy(f, ROOT / rel)
    sh("npm", "run", "-s", f"build:{module}")
    if same != set(sids):
        commit(f"{TITLE} {daf}: repair of the write-up from the measured certification")
        ref = sh("git", "rev-parse", "HEAD").strip()
        for s in (x for x in sids if x not in same):
            sh("python3", "scripts/semantic_review_state.py", "repaired", "--module", module, "--sugya", s, "--repair-ref", ref)
        commit(f"{TITLE} {daf}: record repaired state")

    second_and_final(work, plan, module, sids, tmp)
    if batch_pages is None:
        bump_version(daf)
        print(sh("python3", "scripts/semantic_repair_scope_v2.py", "--base", base))


def file_review(rid: str, agent: dict, role: str, fp: str, work: Path, ev: Path) -> dict:
    """Copy one blind review's evidence and return its row of the record.

    A discovery review whose hand-back was lost is filed without it, and its
    row says so ("provenance": "not-recorded" and a note that the record
    keeps). A review of the final page is never filed that way."""
    lost = agent.get("provenance") == "not-recorded"
    if lost and role != "discovery":
        raise SystemExit(f"{rid}: a review of the final page needs its hand-back; not-recorded is for discovery reviews only")
    if lost and len(str(agent.get("provenanceNote") or "").strip()) < 30:
        raise SystemExit(f"{rid}: a lost hand-back needs a provenanceNote that says what happened")
    if lost and (work / f"{rid}.handback.txt").exists():
        raise SystemExit(f"{rid}: marked not-recorded, but its hand-back is in the folder")
    for ext in ("findings.json", "key.json") + (() if lost else ("handback.txt",)):
        shutil.copy(work / f"{rid}.{ext}", ev / f"{rid}.{ext}")
    row = {"reviewId": rid, "contextId": agent["agentId"], "role": role, "candidateFingerprint": fp}
    if not (lost and "model" not in agent):
        row.update(agentId=agent["agentId"], reviewerModel=agent["model"])
    # A discovery review from before standard 1.2 asked for agent ids (Yoma
    # 11b d1, d2) has neither an agent id nor a model on its committed row.
    # A page opened again keeps that row as committed; nothing is invented.
    if lost:
        row.update(provenance="not-recorded", provenanceNote=agent["provenanceNote"])
    return row


def frozen_rows(module: str, daf: str, version: dict, committed: dict) -> list:
    """The committed rows of a version reviewed under standard 1.1."""
    import measured_cert as mc
    rows = {r["reviewId"]: r for r in committed.get("reviews") or []}
    out = []
    for rid in version["reviews"]:
        if rid not in rows or not mc.legacy_review(module, daf, rid):
            raise SystemExit(f"{rid}: a frozen version may name only reviews whose evidence was frozen with the 1.1 records")
        out.append({k: rows[rid][k] for k in ("reviewId", "contextId", "role", "candidateFingerprint")})
    return out


def file_escalation(esc: dict, work: Path, ev: Path) -> None:
    """Copy the escalation adjudicator's file and hand-back into the evidence.

    A page past the version limit names them in plan.meta.escalation;
    measured_cert.py validate judges whether they are enough (83b, 2026-12-22)."""
    aid = esc["adjudicatorId"]
    if esc.get("file") != f"{aid}.json":
        raise SystemExit(f"escalation file must be named {aid}.json")
    for name in (f"{aid}.json", f"{aid}.handback.txt"):
        if not (work / name).exists():
            raise SystemExit(f"escalation evidence {name} is not in the work folder")
        shutil.copy(work / name, ev / name)


def record(work: Path, plan: dict, module: str, base: str, finish: bool = True) -> None:
    daf = plan["daf"]
    agents = plan["agents"]
    adir = ROOT / "docs" / "reports" / "data" / "semantic-assurance" / module
    ev = adir / "evidence" / daf
    ev.mkdir(parents=True, exist_ok=True)
    (adir / "ledgers").mkdir(exist_ok=True)
    adj = json.loads((work / "adjudication.json").read_text(encoding="utf-8"))
    write_json(ev / "adjudication.json", adj)
    reviews = []
    versions = plan["versions"]
    if versions[-1].get("frozen"):
        raise SystemExit("the final page needs its own reviews; a frozen version can only be an earlier one")
    old = adir / f"{daf}.json"
    committed = json.loads(old.read_text(encoding="utf-8")) if old.exists() else {}
    # A page opened again keeps the role each review was committed with
    # (history-check): the final reviews of an earlier record stay confirmations
    # of that version. Only reviews of the live page count as final ones.
    roles = {r["reviewId"]: r["role"] for r in committed.get("reviews") or []}
    for vi, v in enumerate(versions):
        if v.get("frozen"):
            reviews += frozen_rows(module, daf, v, committed)
            continue
        sh("python3", "scripts/measured_cert.py", "store-packet", "--module", module, "--daf", daf, "--packet", str(work / v["packet"]))
        fp = v.get("candidateFingerprint")
        for lid in v.get("ledgers") or []:
            led = json.loads((work / f"{lid}.ledger.json").read_text(encoding="utf-8"))
            fp = fp or led["candidateFingerprint"]
            shutil.copy(work / f"{lid}.ledger.json", ev / f"{lid}.ledger.json")
            shutil.copy(work / f"{lid}.handback.txt", ev / f"{lid}.handback.txt")
            if vi == len(versions) - 1:
                shutil.copy(work / f"{lid}.ledger.json", adir / "ledgers" / f"{daf}.json")
        if not fp:
            raise SystemExit(f"version {v['packet']}: no candidateFingerprint and no ledger to read it from")
        role = "confirmation" if vi == len(versions) - 1 else "discovery"
        for rid in v["reviews"]:
            reviews.append(file_review(rid, agents[rid], roles.get(rid, role), fp, work, ev))
        for lid in v.get("ledgers") or []:
            reviews.append({"reviewId": lid, "contextId": agents[lid]["agentId"], "agentId": agents[lid]["agentId"],
                            "reviewerModel": agents[lid]["model"], "role": "ledger", "candidateFingerprint": fp})
    ind = []
    for a in plan.get("independent") or []:
        aid = a["id"]
        r = json.loads((work / f"{aid}.rulings.json").read_text(encoding="utf-8"))
        rul = {}
        for rid, rows in (r.get("rulings") or {}).items():
            lead = adj.get("reviews", {}).get(rid) or {}
            rul[rid] = {}
            for fid, x in rows.items():
                x = dict(x)
                if x.get("verdict") == "PLANTED" and (lead.get(fid) or {}).get("verdict") != "PLANTED":
                    # Written before the brief said so (2026-12-17): an
                    # adjudicator's PLANTED on the other half of a planted
                    # change is a rejection as planted. Kept visible.
                    x["verdictAsWritten"] = "PLANTED"
                    x["verdict"] = "REJECTED"
                rul[rid][fid] = x
        row = {"adjudicatorId": aid, "adjudicatorModel": agents[aid]["model"], "agentId": agents[aid]["agentId"], "rulings": rul}
        if r.get("ledgerRulings"):
            # Rulings on a ledger draft that is not a review of its own (one
            # auditor carried the same ledger on to a later version) are kept
            # word for word with the reason. They never count for the page.
            why = str(a.get("earlierLedgerDraft") or "").strip()
            if a.get("ledgerReview"):
                rul[a["ledgerReview"]] = r["ledgerRulings"]
            elif len(why) >= 30:
                row["earlierLedgerDraftRulings"] = {"why": why, "rulings": r["ledgerRulings"]}
                if a.get("earlierLedger"):
                    # The draft itself, so that an escalation may rule on a
                    # defect it found (measured_cert.earlier_ledger_open).
                    draft = ev / f"earlier-ledger-{a['earlierLedger']}.json"
                    shutil.copy(work / draft.name, draft)
                    row["earlierLedgerDraftRulings"].update(
                        ledgerId=a["earlierLedger"], file=draft.name, sha256=hashlib.sha256(draft.read_bytes()).hexdigest())
            else:
                raise SystemExit(f"{aid} has ledger rulings but plan names no ledgerReview")
        ind.append(row)
        shutil.copy(work / f"{aid}.handback.txt", ev / f"{aid}.handback.txt")
    for f in sorted(work.glob(f"mc1-{daf}-x*")):
        shutil.copy(f, ev / f.name)
    write_json(ev / "independent-rulings.json", {"module": module, "daf": daf, "adjudications": ind})
    readings = file_negation_check(work, module, daf)
    esc = (plan.get("meta") or {}).get("escalation")
    if esc:
        file_escalation(esc, work, ev)
    meta = {"reviews": reviews}
    meta.update(plan.get("meta") or {})
    tmp = work / "_pr"
    tmp.mkdir(exist_ok=True)
    write_json(tmp / "meta.json", meta)
    print(sh("python3", "scripts/measured_cert.py", "record", "--module", module, "--daf", daf, "--meta", str(tmp / "meta.json")))
    if finish:
        # `record` above refuses a page that is not MEASURED. In a batch every
        # page is validated once more at the end, all together; validating all
        # of them after each page made a large batch several times slower.
        out = subprocess.run(["python3", "scripts/measured_cert.py", "validate", "--module", module], cwd=ROOT, capture_output=True, text=True)
        line = [x for x in out.stdout.splitlines() if x.strip().startswith(daf + " ")]
        print("\n".join(line))
        if out.returncode or not line or "MEASURED" not in line[0]:
            raise SystemExit(out.stdout[-3000:] + out.stderr[-2000:])
        sh("python3", "scripts/worker_pipeline.py", "manifest", "--type", "docs-tooling", "--module", module,
           "--purpose", f"{TITLE} {daf} measured assurance record", "--out", ".worker-manifest.json")
    commit(f"{TITLE} {daf}: measured assurance record", (ev, adir / f"{daf}.json", adir / "ledgers" / f"{daf}.json", *readings))
    if not finish:
        return
    bump_version(daf)
    sh("python3", "scripts/worker_pipeline.py", "ci-check", "--base", base)
    sh("python3", "scripts/measured_cert.py", "history-check", "--module", module, "--base", base)


def file_negation_check(work: Path, module: str, daf: str) -> list:
    """Add the work folder's readings to the page's negation check. Every
    comment with a negative must then be read, in the page's own wording."""
    dest = ROOT / "docs" / "reports" / "data" / "semantic-assurance" / module / "negation-checks" / f"{daf}.json"
    mine = work / "negation-check.json"
    if mine.exists():
        new = json.loads(mine.read_text(encoding="utf-8"))
        doc = json.loads(dest.read_text(encoding="utf-8")) if dest.exists() else {"module": module, "daf": daf, "checks": []}
        doc["checks"] += [c for c in new["checks"] if c not in doc["checks"]]
        rulings = [r for r in new.get("rulings") or [] if r not in (doc.get("rulings") or [])]
        if rulings:
            doc["rulings"] = [*(doc.get("rulings") or []), *rulings]
        dest.parent.mkdir(exist_ok=True)
        write_json(dest, doc)
    left = sh("python3", "scripts/rashi_negation_check.py", "unread", "--module", module, "--daf", daf).strip()
    if left:
        raise SystemExit(f"Rashi comments with a negative that two models have not read whole (docs/rashi-negation-check.md):\n{left}")
    return [dest] if dest.exists() else []


def daf_key(daf: str) -> tuple:
    m = re.match(r"^(\d+)([ab])$", daf)
    return (int(m.group(1)), m.group(2)) if m else (10**6, daf)


def ready_works(ready: Path, module: str) -> list:
    """Finished page folders that the checked-out tree does not hold as MEASURED yet."""
    status = sh("python3", "scripts/measured_cert.py", "status", "--module", module)
    measured = {x.split()[0] for x in status.splitlines() if "MEASURED" in x.split()[1:2]}
    out, tmp = [], Path(tempfile.mkdtemp(prefix="measured-ready-"))
    for d in sorted((x for x in ready.iterdir() if x.is_dir()), key=lambda x: daf_key(x.name)):
        if not (d / "plan.json").exists() or not (d / "READY").exists():
            print(f"  {d.name}: skipped, no READY file yet")
        elif d.name in measured:
            print(f"  {d.name}: already MEASURED on the base")
        else:
            # Build from a private copy: the shared folder may still change,
            # and the build writes scratch files beside its input.
            out.append(Path(shutil.copytree(d, tmp / d.name)))
    return out


def learning_topics(module: str, daf: str) -> list:
    path = ROOT / "modules" / module / "assets" / "learning" / module / f"{daf}.learning.json"
    return json.loads(path.read_text(encoding="utf-8"))["sugyot"]


def add_pages(works: list, module: str, base: str) -> tuple:
    """Add new pages together; returns (added, taken out).

    Every page is placed before any page is certified, because pages name each
    other's topics and the ledger check asks whether a named topic exists
    (Kiddushin 22a to 31b, 2026-12-22). When a page is refused, the rest is
    built again from the start without it, so no page is certified against a
    page that does not land. The placed pages go in as one commit, because the
    commit hook also refuses a topic id that is not there yet; if it refuses that
    commit the batch stops with its message.

    The module is built once, after the last page is placed: built after every
    page, 178 pages of Bava Kamma took over 20 minutes to place (2026-12-24).
    Only when that build fails is it run after each page, to name the page."""
    begin = sh("git", "rev-parse", "HEAD").strip()
    dropped: list = []
    build_each = False

    def take_out(daf: str, exc: BaseException) -> None:
        dropped.append((daf, f"{type(exc).__name__}: {exc}"))
        print(f"  {daf}: TAKEN OUT OF THE BATCH\n{exc}", flush=True)

    plans = [(w, json.loads((w / "plan.json").read_text(encoding="utf-8"))) for w in works]
    names = [p["daf"] for _, p in plans]
    twice = sorted({d for d in names if names.count(d) > 1})
    if twice:
        raise SystemExit(f"{', '.join(twice)} named twice")
    while plans:
        added: list = []
        files: list = []
        refused = set()
        for steps in ("place", "certify"):
            for work, plan in plans:
                daf = plan["daf"]
                if daf in refused:
                    continue
                mark = sh("git", "rev-parse", "HEAD").strip()
                try:
                    if steps == "place":
                        files += place_page(work, plan, module, added)
                        if build_each:
                            sh("npm", "run", "-s", f"build:{module}")
                    else:
                        certify_page(work, plan, module)
                        record(work, plan, module, base, finish=False)
                        print(f"  {daf}: built, {len(learning_topics(module, daf))} topic(s) certified, MEASURED", flush=True)
                except (SystemExit, KeyError, OSError, ValueError) as exc:
                    refused.add(daf)
                    take_out(daf, exc)
                    clean_tree(mark, module, daf)
            if refused:
                break
            if steps == "place":
                if not build_each:
                    try:
                        sh("npm", "run", "-s", f"build:{module}")
                    except SystemExit:
                        build_each = True
                        break
                write_page_manifest(module, added)
                commit(f"{TITLE} {', '.join(added)}: new pages, write-ups, Rashi English and links", tuple(files))
        if build_each and not refused and steps == "place":
            print("  the pages do not build together; placing them again with a build after each", flush=True)
            clean_tree(begin, module, *names)
            continue
        if not refused:
            return added, dropped
        clean_tree(begin, module, *names)
        plans = [(w, p) for w, p in plans if p["daf"] not in refused]
        if plans:
            print(f"  building the other {len(plans)} page(s) again from the start", flush=True)
    return [], dropped


def clean_tree(mark: str, module: str, *dafs: str) -> None:
    """Back to an earlier commit, with the files the named pages left behind removed."""
    adir = f"docs/reports/data/semantic-assurance/{module}"
    sh("git", "reset", "-q", "--hard", mark)
    left = ["docs/reports"]
    for daf in dafs:
        left += [f"{adir}/evidence/{daf}", f"{adir}/{daf}.json", f"{adir}/ledgers/{daf}.json",
                 f"modules/{module}/assets/pages/{daf}.json", f"modules/{module}/assets/learning/{module}/{daf}.learning.json"]
    sh("git", "clean", "-fdq", "--", *left)


def batch(works: list, module: str, base: str) -> int:
    """Every finished page as one pull request; see the module docstring."""
    done, dropped, pages = [], [], []
    new = [is_new_page(w) for w in works]
    if any(new) and not all(new):
        raise SystemExit("one batch holds only new pages or only pages already there; run it once for each kind")
    adir = f"docs/reports/data/semantic-assurance/{module}"
    if any(new):
        done, dropped = add_pages(works, module, base)
        works = []
    for work in works:
        plan = json.loads((work / "plan.json").read_text(encoding="utf-8"))
        daf = plan["daf"]
        if daf in done:
            raise SystemExit(f"{daf} is named twice")
        mark = sh("git", "rev-parse", "HEAD").strip()
        try:
            content(work, plan, module, base, batch_pages=pages)
            record(work, plan, module, base, finish=False)
        except (SystemExit, KeyError, OSError, ValueError) as exc:
            pages = [p for p in pages if p["daf"] != daf]
            # Back to the tree before this page, its new evidence files included.
            sh("git", "reset", "-q", "--hard", mark)
            sh("git", "clean", "-fdq", "--", f"{adir}/evidence/{daf}", f"{adir}/{daf}.json", f"{adir}/ledgers/{daf}.json")
            dropped.append((daf, f"{type(exc).__name__}: {exc}"))
            print(f"  {daf}: TAKEN OUT OF THE BATCH\n{exc}", flush=True)
            continue
        done.append(daf)
        print(f"  {daf}: built, {len(learning_topics(module, daf))} topic(s) certified, MEASURED", flush=True)
    if not done:
        raise SystemExit("no page could be built")
    bump_version(f"{done[0]} to {done[-1]}" if len(done) > 1 else done[0])
    checks = [
        ["python3", "scripts/worker_pipeline.py", "ci-check", "--base", base] if any(new) else
        ["python3", "scripts/semantic_repair_scope_v2.py", "--base", base],
        ["python3", "scripts/validate_semantic_certification.py", "--module", module, "--ratchet", "--base", base],
        ["python3", "scripts/measured_cert.py", "validate", "--module", module],
        ["python3", "scripts/measured_cert.py", "history-check", "--module", module, "--base", base],
        ["python3", "scripts/content_lints.py", "--module", module],
        ["npm", "run", "-s", f"validate:offline:{module}"],
    ]
    if module == "yoma":
        checks.append(["npm", "run", "-s", "check:rashi-pr-scope:yoma", "--", "--base", base])
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(lambda c: subprocess.run(c, cwd=ROOT, capture_output=True, text=True), checks))
    failed = 0
    for cmd, r in zip(checks, results):
        print(("ok    " if r.returncode == 0 else "FAILED ") + " ".join(cmd))
        if r.returncode:
            failed = 1
            print(r.stdout[-3000:] + r.stderr[-2000:])
    print(f"\nIn the batch ({len(done)}): {', '.join(done)}")
    for daf, why in dropped:
        print(f"Taken out: {daf}: {why.splitlines()[0][:300]}")
    print(f"Suggested title: {TITLE} {', '.join(done)}: measured write-ups, certificates and assurance records")
    return failed


def main() -> int:
    global TRAILER, TITLE, ROOT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("content", "record", "batch"))
    ap.add_argument("--work", action="append", default=[], help="the amud's work folder; repeat it for a batch")
    ap.add_argument("--ready", help="batch: a folder of finished work folders, each with a READY file")
    ap.add_argument("--branch", required=True)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--repo", default=str(ROOT), help="repository to work in (default: the one holding this script)")
    ap.add_argument("--trailer", default="", help="text appended to every commit message (co-author and session lines)")
    args = ap.parse_args()
    TRAILER = ("\n\n" + args.trailer.strip()) if args.trailer.strip() else ""
    TITLE = args.module.capitalize()
    ROOT = Path(args.repo).resolve()
    works = [Path(w).resolve() for w in args.work]
    if args.cmd == "batch":
        if bool(works) == bool(args.ready):
            raise SystemExit("batch needs either --work (one or more) or --ready")
        start(args.branch, args.base)
        if args.ready:
            works = ready_works(Path(args.ready).resolve(), args.module)
        if not works:
            raise SystemExit("no finished page to land")
        return batch(works, args.module, args.base)
    if len(works) != 1 or args.ready:
        raise SystemExit(f"{args.cmd} takes exactly one --work")
    work = works[0]
    plan = json.loads((work / "plan.json").read_text(encoding="utf-8"))
    start(args.branch, args.base)
    (content if args.cmd == "content" else record)(work, plan, args.module, args.base)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
