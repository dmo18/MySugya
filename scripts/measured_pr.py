#!/usr/bin/env python3
"""Turn a measured page into its two pull request branches.

The measured process (docs/certification-standard.md) ends with two pull
requests per amud, merged one after the other: the write-up repair with its
new certificates, then the assurance record with its evidence. This script
builds both branches from one work folder, the way 16a to 20b were done
(2026-12-17). It records decisions; it never makes them. Every review,
ruling and hand-back must already exist in the work folder.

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
  <reviewId>.ledger.json    every ledger audit, lead rulings filled in
  <adjudicatorId>.rulings.json  each independent adjudicator's rulings file
                            ({rulings: {reviewId: {findingId: ruling}},
                              ledgerRulings: {"<topic>|<path>": ruling}})
  packet-<name>.json        the clean packet of each reviewed version
  files/<repo path>         any other file the write-up PR carries, copied as
                            is (for example verification/<module>/structure_exceptions.json
                            when a repair removes a listed finding)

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

Usage:

  python3 scripts/measured_pr.py content --work WORK/18a --branch <branch>
  (open the PR, let CI pass, merge)
  python3 scripts/measured_pr.py record --work WORK/18a --branch <branch>
  (open the PR, let CI pass, merge; then the next amud)

Both start from a fresh origin/main (use --base to change that), refuse to
run on a dirty tree, and bump VERSION as their last commit.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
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
    Refuse when the lead confirmed an S1 or S2 on it in the first version:
    then the repair is missing, not unneeded.
    """
    import semantic_certification as sc
    new = {s["id"]: s for s in cand["sugyot"]}
    same = {s["id"] for s in doc["sugyot"] if s["id"] in new
            and sc.semantic_payload(doc, s) == sc.semantic_payload(cand, new[s["id"]])}
    rulings = json.loads((work / "adjudication.json").read_text(encoding="utf-8")).get("reviews") or {}
    for rid in plan["versions"][0]["reviews"]:
        for f in json.loads((work / f"{rid}.findings.json").read_text(encoding="utf-8")).get("findings") or []:
            x = (rulings.get(rid) or {}).get(f.get("id")) or {}
            if x.get("verdict") != "CONFIRMED" or x.get("severity", f.get("severity")) not in ("S1", "S2"):
                continue
            for p in f.get("paths") or []:
                m = re.match(r"^sugyot\[(\d+)\]", str(p))
                if m and doc["sugyot"][int(m.group(1))]["id"] in same:
                    raise SystemExit(f"{rid} {f['id']}: confirmed {x.get('severity', f.get('severity'))} on a topic the candidate does not change ({p})")
    return same


def check_known_finding_removals(dest: Path, daf: str) -> None:
    """A write-up PR may only remove known findings about its own daf.

    Copying a known-finding list from a worktree where several pages were
    repaired at once removes the other pages' entries too; those pages'
    data is still unrepaired on main, so the gate fails (20a carried 20b's
    lineRange removal on 2026-12-18). Refuse instead of landing that.
    """
    rel = str(dest.relative_to(ROOT))
    if not KNOWN_FINDING_LIST.match(rel):
        return
    base = json.loads(sh("git", "show", f"HEAD:{rel}"))
    now = json.loads(dest.read_text(encoding="utf-8"))
    removed = _entries(base, set()) - _entries(now, set())
    m = re.match(r"^0*(\d+)([ab])$", daf)
    own = re.compile(r"(?<![0-9])0*%s%s(?![0-9a-z])" % (m.group(1), m.group(2))) if m else re.compile(re.escape(daf))
    foreign = sorted(e for e in removed if not own.search(e))
    if foreign:
        raise SystemExit(f"files/{rel} removes known findings that are not about {daf}; keep them for their own page's PR:\n  "
                         + "\n  ".join(foreign))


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


def content(work: Path, plan: dict, module: str, base: str) -> None:
    daf = plan["daf"]
    agents = plan["agents"]
    learning = ROOT / "modules" / module / "assets" / "learning" / module / f"{daf}.learning.json"
    doc = json.loads(learning.read_text(encoding="utf-8"))
    sids = [s["id"] for s in doc["sugyot"]]
    tmp = work / "_pr"
    tmp.mkdir(exist_ok=True)
    first, second, led = plan["firstPass"], plan["secondPass"], plan["finalLedger"]
    others = [r for r in plan["versions"][0]["reviews"] if r != first]
    write_json(tmp / "first.json", {"reviewId": first, "summary": (
        f"First source-first pass under the measured process. Blind reviewer {first} ({agents[first]['model']})"
        + (f" and {', '.join(f'{r} ({agents[r]['model']})' for r in others)}" if others else "")
        + " read the Hebrew first from seeded packets of the page as found; agent ids and verbatim hand-backs are"
        " kept in the assurance record evidence. The page needs repair: see the lead's and the independent"
        " adjudicators' rulings in that evidence. Every topic is re-reviewed.")})
    cand = json.loads((work / "candidate.learning.json").read_text(encoding="utf-8"))
    same = unchanged_topics(module, daf, doc, cand, work, plan)
    write_json(tmp / "first-verified.json", {"reviewId": first, "summary": (
        f"First source-first pass under the measured process. Blind reviewer {first} ({agents[first]['model']})"
        " read the Hebrew first from a seeded packet of the page as found. No S1 or S2 was confirmed on this topic"
        " and the repair of the page does not change it; rulings and hand-backs are in the assurance record evidence.")})
    for s in sids:
        verdict, evidence = ("VERIFIED", "first-verified.json") if s in same else ("REPAIR_REQUIRED", "first.json")
        sh("python3", "scripts/semantic_review_state.py", "first", "--module", module, "--sugya", s, "--review-id", first,
           "--reviewer-context-id", agents[first]["agentId"], "--verdict", verdict, "--evidence-file", str(tmp / evidence))
    sh("python3", "scripts/make_semantic_repair_manifest.py", "--module", module, "--daf", daf, "--type", "semantic-daf-repair",
       "--review-id", first, "--all-sugyot", "--out", ".semantic-repair-manifest.json")
    # A module's first page creates its registry, which git does not track yet.
    registry = ROOT / "docs" / "reports" / "data" / f"{module}-semantic-certifications.json"
    commit(f"{TITLE} {daf}: first pass on the page as found ({first})", (registry,))

    if cand.get("rashiTranslations") != doc.get("rashiTranslations"):
        raise SystemExit("candidate Rashi English differs from main: land it first in a rashi-translation-review PR")
    write_json(learning, cand, json_indent(learning))
    extra = work / "files"
    if extra.exists():
        for f in extra.rglob("*"):
            if f.is_file():
                dest = ROOT / f.relative_to(extra)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, dest)
                if sh("git", "ls-files", str(dest.relative_to(ROOT))).strip() == "":
                    raise SystemExit(f"files/{f.relative_to(extra)} is not a tracked file; the write-up PR only changes existing files")
                check_known_finding_removals(dest, daf)
    sh("npm", "run", "-s", f"build:{module}")
    commit(f"{TITLE} {daf}: repair of the write-up from the measured certification")
    ref = sh("git", "rev-parse", "HEAD").strip()
    for s in (x for x in sids if x not in same):
        sh("python3", "scripts/semantic_review_state.py", "repaired", "--module", module, "--sugya", s, "--repair-ref", ref)
    commit(f"{TITLE} {daf}: record repaired state")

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
    bump_version(daf)
    print(sh("python3", "scripts/semantic_repair_scope_v2.py", "--base", base))


def record(work: Path, plan: dict, module: str, base: str) -> None:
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
    for vi, v in enumerate(versions):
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
            for ext in ("findings.json", "key.json", "handback.txt"):
                shutil.copy(work / f"{rid}.{ext}", ev / f"{rid}.{ext}")
            reviews.append({"reviewId": rid, "contextId": agents[rid]["agentId"], "agentId": agents[rid]["agentId"],
                            "reviewerModel": agents[rid]["model"], "role": role, "candidateFingerprint": fp})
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
        if r.get("ledgerRulings"):
            if not a.get("ledgerReview"):
                raise SystemExit(f"{aid} has ledger rulings but plan names no ledgerReview")
            rul[a["ledgerReview"]] = r["ledgerRulings"]
        ind.append({"adjudicatorId": aid, "adjudicatorModel": agents[aid]["model"], "agentId": agents[aid]["agentId"], "rulings": rul})
        shutil.copy(work / f"{aid}.handback.txt", ev / f"{aid}.handback.txt")
    write_json(ev / "independent-rulings.json", {"module": module, "daf": daf, "adjudications": ind})
    meta = {"reviews": reviews}
    meta.update(plan.get("meta") or {})
    tmp = work / "_pr"
    tmp.mkdir(exist_ok=True)
    write_json(tmp / "meta.json", meta)
    print(sh("python3", "scripts/measured_cert.py", "record", "--module", module, "--daf", daf, "--meta", str(tmp / "meta.json")))
    out = subprocess.run(["python3", "scripts/measured_cert.py", "validate", "--module", module], cwd=ROOT, capture_output=True, text=True)
    line = [x for x in out.stdout.splitlines() if x.strip().startswith(daf + " ")]
    print("\n".join(line))
    if out.returncode or not line or "MEASURED" not in line[0]:
        raise SystemExit(out.stdout[-3000:] + out.stderr[-2000:])
    sh("python3", "scripts/worker_pipeline.py", "manifest", "--type", "docs-tooling", "--module", module,
       "--purpose", f"{TITLE} {daf} measured assurance record", "--out", ".worker-manifest.json")
    commit(f"{TITLE} {daf}: measured assurance record", (ev, adir / f"{daf}.json", adir / "ledgers" / f"{daf}.json"))
    bump_version(daf)
    sh("python3", "scripts/worker_pipeline.py", "ci-check", "--base", base)
    sh("python3", "scripts/measured_cert.py", "history-check", "--module", module, "--base", base)


def main() -> int:
    global TRAILER, TITLE, ROOT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("content", "record"))
    ap.add_argument("--work", required=True, help="the amud's work folder")
    ap.add_argument("--branch", required=True)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--repo", default=str(ROOT), help="repository to work in (default: the one holding this script)")
    ap.add_argument("--trailer", default="", help="text appended to every commit message (co-author and session lines)")
    args = ap.parse_args()
    TRAILER = ("\n\n" + args.trailer.strip()) if args.trailer.strip() else ""
    TITLE = args.module.capitalize()
    ROOT = Path(args.repo).resolve()
    work = Path(args.work).resolve()
    plan = json.loads((work / "plan.json").read_text(encoding="utf-8"))
    start(args.branch, args.base)
    (content if args.cmd == "content" else record)(work, plan, args.module, args.base)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
