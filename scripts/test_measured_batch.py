#!/usr/bin/env python3
"""Tests for the measured batch: many finished pages in one pull request.

A batch must be exactly as strict as the same pages landed one by one, plus
one rule of its own: every page in it is MEASURED. The checks run against
real measured pages of the live tree; nothing is written outside a temporary
folder."""
from __future__ import annotations

import copy
import importlib.util
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measured_cert as mc  # noqa: E402
import measured_pr  # noqa: E402
import semantic_repair_scope_v2 as scope  # noqa: E402
import validate_semantic_certification as ratchet  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
failures = 0


def check(cond, name, detail=""):
    global failures
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f" ({str(detail)[:600]})"))
    failures += 0 if cond else 1


def page(daf: str) -> dict:
    ids = [s["id"] for s in mc.learning_doc("yoma", daf)["sugyot"]]
    return {"schemaVersion": "1.0", "type": "semantic-daf-repair", "module": "yoma", "daf": daf,
            "sugyaIds": ids, "firstReviewId": f"mc1-{daf}-d1"}


def batch_of(*pages) -> dict:
    return {"schemaVersion": "1.0", "type": "measured-batch", "module": "yoma", "pages": list(pages)}


def load(doc) -> list:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "m.json"
        path.write_text(json.dumps(doc), encoding="utf-8")
        return scope.load_manifests(path)


def refused(doc, needle: str) -> bool:
    try:
        load(doc)
    except ValueError as exc:
        return needle in str(exc)
    return False


def has(errors, needle: str) -> bool:
    return any(needle in e for e in errors)


def main() -> int:
    adir = ROOT / "docs/reports/data/semantic-assurance/yoma"
    measured = []
    for path in sorted(adir.glob("*.json"), key=lambda p: mc.daf_sort_key(p.stem)):
        if mc.validate_record("yoma", json.loads(path.read_text(encoding="utf-8")))[0] == "MEASURED":
            measured.append(path.stem)
        if len(measured) == 2:
            break
    # None once every page is measured; one check then has no page to use.
    unmeasured = next((d for d in reversed(mc.all_dafs("yoma")) if not (adir / f"{d}.json").exists()), None)
    a, b = (page(d) for d in measured)

    print("manifest")
    check(load(a) == (False, [a]), "a one-daf manifest is still a single page")
    check(load(batch_of(a, b)) == (True, [a, b]), "a batch lists its pages")
    check(refused(batch_of(), "nonempty"), "an empty batch is refused")
    check(refused(batch_of(a, a), "only once"), "a daf named twice is refused")
    check(refused(batch_of(a, dict(b, module="kiddushin")), "batch's module"), "a page of another module is refused")
    check(refused(batch_of(a, {k: v for k, v in b.items() if k != "sugyaIds"}), "sugyaIds"), "a page without topics is refused")
    check(refused(batch_of(a, dict(b, type="measured-batch")), "unsupported"), "a batch inside a batch is refused")
    check(refused(batch_of(dict(a, catchwordRow={}), dict(b, segmentPlacement={})), "source store"),
          "a catchword row next to another page that changes the source store is refused")
    check(refused(batch_of(dict(a, sugyaStructure={}), dict(b, segmentPlacement={})), "source store"), "so is a topic change")
    check(refused(batch_of(dict(a, segmentPlacement={}, sugyaStructure={}), dict(b, segmentPlacement={})), "source store"),
          "and a page that mixes both")
    check(load(batch_of(dict(a, segmentPlacement={}), dict(b, segmentPlacement={})))[0], "two placement pages may share a batch")

    print("several placement pages in one batch")
    def store(l1: int, l2: int, l3: int, he: str = "x") -> str:
        block = '  "{}": {{\n          {{ kind: "gemara", he: "{}",\n          vilna_line: {}, en: "e" }},\n  }},\n'.format
        return "const X = {\n" + block("1a", he, l1) + block("1b", "y", l2) + block("2a", "z", l3) + "};\n"

    def placed(old: str, new: str, daf: str, others: list) -> list:
        return scope.segment_placement_errors(scope.with_blocks_from(old, new, others), new, daf)

    base_store = store(1, 5, 7)
    check(not placed(base_store, store(2, 5, 8), "1a", ["2a"]) and not placed(base_store, store(2, 5, 8), "2a", ["1a"]),
          "each of two declared placements passes")
    check(has(placed(base_store, store(2, 5, 8), "1a", []), "outside the 1a block"), "an undeclared second page fails")
    check(has(placed(base_store, store(2, 6, 8), "1a", ["2a"]), "outside the 1a block"), "a third page nobody declared fails")
    check(has(placed(base_store, store(2, 5, 8, "w"), "1a", ["2a"]), "segment text"), "a changed letter fails on its own page")
    check(not placed(base_store, store(2, 5, 8, "w"), "2a", ["1a"]), "and is reported there, not on the other page")

    other = unmeasured or "99a"

    print("which files a batch may touch")
    learning = "modules/yoma/assets/learning/yoma/{}.learning.json".format
    allowed = lambda path: any(scope.path_allowed(path, p, None, None) for p in (a, b))  # noqa: E731
    check(allowed(learning(a["daf"])) and allowed(learning(b["daf"])), "each named page's learning file")
    check(not allowed(learning(other)), "not the learning file of a page it does not name")
    for path in ("modules/yoma/source_store.js", "scripts/measured_cert.py", ".github/workflows/deploy-pages.yml",
                 "modules/yoma/assets/en_corrections.json"):
        check(not allowed(path), f"not {path}")

    print("the batch's own rules, on live pages")
    root = "docs/reports/data/semantic-assurance/yoma"
    files = [f"{root}/{d}.json" for d in measured] + [f"{root}/ledgers/{measured[0]}.json", f"{root}/evidence/{measured[1]}/x.json"]
    ok = scope.batch_errors("HEAD", files, [a, b])
    check(ok == [], "two measured pages pass", ok)
    check(has(scope.batch_errors("HEAD", files[1:], [a, b]), "does not write"), "a page whose record is not in the pull request fails")
    for stray in (f"{root}/{other}.json", f"{root}/evidence/{other}/k.json", f"{root}/ledgers/{other}.json",
                  "docs/reports/data/semantic-assurance/kiddushin/42a.json", f"{root}/evidence/{measured[0]}/../{other}/k.json"):
        check(has(scope.batch_errors("HEAD", files + [stray], [a, b]), "does not name"), f"stray assurance file {stray[len(root) - 5:]} fails")
    if unmeasured:
        check(has(scope.batch_errors("HEAD", files + [f"{root}/{unmeasured}.json"], [a, b, page(unmeasured)]), "no assurance record"),
              "a page that was never measured fails")
    short = dict(b, sugyaIds=b["sugyaIds"][:-1])
    check(has(scope.batch_errors("HEAD", files, [a, short]), "every sugya"), "a page that leaves out a topic fails")
    real = mc.learning_doc
    try:
        def edited(module, daf):
            doc = copy.deepcopy(real(module, daf))
            if daf == b["daf"]:
                doc["summary"] = str(doc.get("summary")) + " One changed word."
            return doc
        mc.learning_doc = edited
        errs = scope.batch_errors("HEAD", files, [a, b])
        check(has(errs, f"{b['daf']}: assurance record is STALE") and not has(errs, f"{a['daf']}: assurance"),
              "one page whose text differs from what was measured fails, by name", errs)
    finally:
        mc.learning_doc = real

    print("certification ratchet and Rashi scope read the same pages")
    keep = ratchet.active_manifest
    try:
        ratchet.active_manifest = lambda base, name: batch_of(a, b) if name.startswith(".semantic") else None
        check(ratchet.authorized_certification_dafs("yoma", "HEAD") == set(measured), "the ratchet allows exactly the named pages")
        check(ratchet.authorized_certification_dafs("kiddushin", "HEAD") == set(), "and none of another module")
        moved = dict(b, sugyaStructure={"removedSugyaIds": ["x"]})
        ratchet.active_manifest = lambda base, name: batch_of(a, moved)
        got = ratchet.declared_structure_change("HEAD")
        check(got == {"module": "yoma", "daf": b["daf"], "removed": {"x"}}, "a topic structure change is tied to its own page", got)
    finally:
        ratchet.active_manifest = keep
    sys.path.insert(0, str(ROOT / "modules/yoma/scripts"))
    spec = importlib.util.spec_from_file_location("rashi_scope", ROOT / "modules/yoma/scripts/check_rashi_pr_scope.py")
    rashi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rashi)
    for doc in (a, batch_of(a, b), batch_of(a, dict(b, module="kiddushin")), {"type": "measured-batch", "pages": "x"}, None):
        check(rashi.semantic_pages(doc) == scope.page_manifests(doc), f"same page list for {str(doc)[:60]}")

    print("files that follow a renamed line id")
    renames = {"yoma-081a-l48a": "yoma-081a-l48"}
    corr = "modules/yoma/assets/en_corrections.json"
    moving = {"changes": ["x"], "approval": "x", "lineIdRenames": renames}
    check(scope.path_allowed(corr, a, moving, None), "a declared rename may touch the English corrections")
    check(not scope.path_allowed(corr, a, None, None), "a page with no placement change may not")
    check(not scope.path_allowed(corr, a, dict(moving, lineIdRenames={}), None), "nor one that renames no line")
    before = {"corrections": [{"lineId": "yoma-081a-l48a", "en": "one"}, {"lineId": "yoma-081a-l48b", "en": "two"}]}
    after = scope._apply_renames(before, renames)
    check(after["corrections"] == [{"lineId": "yoma-081a-l48", "en": "one"}, before["corrections"][1]], "only the renamed id moves", after)
    keep_root, keep_json, keep_run = scope.ROOT, scope.git_json, scope.run
    with tempfile.TemporaryDirectory() as tmp:
        try:
            scope.ROOT = Path(tmp)
            for rel, text in ((corr, ""), ("modules/yoma/source_store.js", "x")):
                (Path(tmp) / rel).parent.mkdir(parents=True, exist_ok=True)
                (Path(tmp) / rel).write_text(text, encoding="utf-8")
            scope.git_json = lambda ref, path: copy.deepcopy(before) if path == corr else None
            files_now = [corr, "modules/yoma/source_store.js"]
            for text, bad in ((after, False), (dict(after, corrections=[dict(after["corrections"][0], en="uno"), after["corrections"][1]]), True),
                              (dict(after, corrections=after["corrections"][:1]), True)):
                (Path(tmp) / corr).write_text(json.dumps(text), encoding="utf-8")
                got = has(scope.page_errors("HEAD", files_now, a, moving, None), "en_corrections.json: changed beyond")
                check(got == bad, "a correction whose English changed or that vanished fails" if bad else "the pure rename passes", got)
        finally:
            scope.ROOT, scope.git_json, scope.run = keep_root, keep_json, keep_run

    print("placement in a work folder")
    keep_root = measured_pr.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        try:
            measured_pr.ROOT = Path(tmp)
            store = lambda n1, n2, other: f'const X = {{\n  "1a": {{\n    vilna_line: {other},\n  }},\n  "1b": {{\n    vilna_line: {n1},\n  }},\n  "2a": {{\n    vilna_line: {n2},\n  }},\n}};\n'  # noqa: E731
            dest = Path(tmp) / "modules/yoma/source_store.js"
            dest.parent.mkdir(parents=True)
            dest.write_text(store(1, 5, 7), encoding="utf-8")
            src = Path(tmp) / "mine.js"
            src.write_text(store(3, 9, 9), encoding="utf-8")
            measured_pr.apply_placement(src, "yoma", "1b", {})
            check(dest.read_text(encoding="utf-8") == store(3, 5, 7), "only this daf's block is taken from the folder", dest.read_text(encoding="utf-8"))
            measured_pr.apply_placement(src, "yoma", "2a", {})
            check(dest.read_text(encoding="utf-8") == store(3, 9, 7), "the last daf too, with nothing added at the end", dest.read_text(encoding="utf-8"))
        finally:
            measured_pr.ROOT = keep_root

    print("known-finding lists")
    keep_root = measured_pr.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        try:
            measured_pr.ROOT = Path(tmp)
            rel = "verification/yoma/structure_exceptions.json"
            row = lambda n: {"kind": "k", "key": n, "finding": f"{n}: something", "reason": "r"}  # noqa: E731
            dest = Path(tmp) / rel
            dest.parent.mkdir(parents=True)
            main_rows = [row("yoma-025a-s01"), row("yoma-025b-l10"), row("yoma-125a-s01")]
            dest.write_text(json.dumps({"_comment": "c", "exceptions": main_rows}, indent=1), encoding="utf-8")
            src = Path(tmp) / "old.json"
            # An older copy: 25a and 25b both retired there, and one entry main has already dropped.
            src.write_text(json.dumps({"_comment": "c", "exceptions": [row("yoma-024a-s01"), row("yoma-125a-s01")]}), encoding="utf-8")
            measured_pr.apply_known_finding_removals(src, rel, "25a")
            left = [r["key"] for r in json.loads(dest.read_text(encoding="utf-8"))["exceptions"]]
            check(left == ["yoma-025b-l10", "yoma-125a-s01"], "only this page's own retired entry goes, and none comes back", left)
        finally:
            measured_pr.ROOT = keep_root

    print("a review whose hand-back was lost")
    with tempfile.TemporaryDirectory() as tmp:
        work, ev = Path(tmp) / "work", Path(tmp) / "ev"
        work.mkdir()
        ev.mkdir()
        rid = "mc1-25a-d1"
        for ext in ("findings.json", "key.json"):
            (work / f"{rid}.{ext}").write_text("{}", encoding="utf-8")
        agent = {"agentId": "a" + "1" * 16, "model": "opus"}
        lost = dict(agent, provenance="not-recorded", provenanceNote="The closing message was lost before it was filed.")

        def filed(who: dict, role: str):
            try:
                return measured_pr.file_review(rid, who, role, "fp", work, ev)
            except (SystemExit, OSError) as exc:
                return str(exc)

        check(isinstance(filed(agent, "discovery"), str), "a missing hand-back that the plan does not declare stops the build")
        row = filed(lost, "discovery")
        check(isinstance(row, dict) and row["provenance"] == "not-recorded" and row["provenanceNote"] == lost["provenanceNote"],
              "a discovery review may be declared lost, and its row says so", row)
        check(not (ev / f"{rid}.handback.txt").exists(), "and no hand-back is made up for it")
        check("final page" in str(filed(lost, "confirmation")), "a review of the final page can never be declared lost")
        check("provenanceNote" in str(filed(dict(lost, provenanceNote="lost"), "discovery")), "the note must say what happened")
        (work / f"{rid}.handback.txt").write_text("text", encoding="utf-8")
        check("is in the folder" in str(filed(lost, "discovery")), "a hand-back that exists cannot be declared lost")
        row = filed(agent, "confirmation")
        check(isinstance(row, dict) and "provenance" not in row and (ev / f"{rid}.handback.txt").exists(),
              "a review with its hand-back is filed as before", row)

    print("escalation evidence")
    with tempfile.TemporaryDirectory() as tmp:
        work, ev = Path(tmp) / "work", Path(tmp) / "ev"
        work.mkdir()
        ev.mkdir()

        def escalated(esc: dict) -> str:
            try:
                measured_pr.file_escalation(esc, work, ev)
                return ""
            except SystemExit as exc:
                return str(exc)

        esc = {"adjudicatorId": "mc1-25a-x1", "file": "mc1-25a-x1.json"}
        (work / "mc1-25a-x1.json").write_text("{}", encoding="utf-8")
        check("handback" in escalated(esc), "an escalation without its hand-back stops the build")
        (work / "mc1-25a-x1.handback.txt").write_text("text", encoding="utf-8")
        check(escalated(esc) == "" and (ev / "mc1-25a-x1.json").exists() and (ev / "mc1-25a-x1.handback.txt").exists(),
              "a complete escalation is filed with the evidence")
        check("must be named" in escalated(dict(esc, file="other.json")), "a file under another name is refused")

    # A page opened again: an early S1 that a live version repaired does not
    # block it; one whose text never changed does (Yoma 51b, 2026-12-22).
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        topic = lambda text: {"id": "yoma-002a-s01", "title": text}  # noqa: E731
        live = {"sugyot": [topic("right")]}
        for name, text in (("v1", "wrong"), ("v2", "right"), ("v3", "right")):
            (w / f"{name}.json").write_text(json.dumps({"writeup": {"sugyot": [{"index": 0, "authored": {"title": text}}]}}), encoding="utf-8")
        plan = {"versions": [{"packet": f"{v}.json", "reviews": [r]} for v, r in (("v1", "d1"), ("v2", "c1"), ("v3", "c2"))]}

        def reopened(confirmed_by: str) -> str:
            for r in ("d1", "c1", "c2"):
                (w / f"{r}.findings.json").write_text(json.dumps({"findings": [{"id": "F1", "severity": "S1", "paths": ["sugyot[0].title"]}]}), encoding="utf-8")
            verdict = lambda r: {"F1": {"verdict": "CONFIRMED" if r == confirmed_by else "PLANTED", "severity": "S1"}}  # noqa: E731
            (w / "adjudication.json").write_text(json.dumps({"reviews": {r: verdict(r) for r in ("d1", "c1", "c2")}}), encoding="utf-8")
            try:
                return str(measured_pr.unchanged_topics("yoma", "2a", live, live, w, plan))
            except SystemExit as exc:
                return f"refused: {exc}"

        check(reopened("d1") == "{'yoma-002a-s01'}", "an error repaired in an earlier version does not block a reopened page", reopened("d1"))
        for r in ("c1", "c2"):
            check(reopened(r).startswith(f"refused: {r} F1"), f"an error confirmed on the text as it stands does ({r})", reopened(r))

    # A page measured under 1.1 and opened again lists its old versions from
    # the committed record (Yoma 4b, 2026-12-23).
    old = {"reviews": [{"reviewId": r, "contextId": f"ctx-{r}", "role": "confirmation", "candidateFingerprint": "f1",
                        "confirmed": {"S1": 9}} for r in ("mc1-4b-c1", "mc1-4b-z1")]}

    def frozen(rid: str) -> str:
        try:
            return str(measured_pr.frozen_rows("yoma", "4b", {"reviews": [rid]}, old))
        except SystemExit as exc:
            return f"refused: {exc}"

    check(frozen("mc1-4b-c1") == str([{"reviewId": "mc1-4b-c1", "contextId": "ctx-mc1-4b-c1", "role": "confirmation", "candidateFingerprint": "f1"}]),
          "a 1.1 review keeps its committed row, and its counts are computed again", frozen("mc1-4b-c1"))
    check(frozen("mc1-4b-z1").startswith("refused"), "a review that was not frozen with the 1.1 records cannot be listed that way")
    check(frozen("mc1-4b-c2").startswith("refused"), "nor one the committed record does not hold")

    # New pages name each other's topics, so all are placed before any is
    # certified, and a refused page leaves nothing behind in the others.
    steps: list = []
    saved = {k: getattr(measured_pr, k) for k in ("sh", "place_page", "certify_page", "record", "clean_tree", "learning_topics", "write_page_manifest", "commit")}
    with tempfile.TemporaryDirectory() as tmp:
        works = []
        for daf in ("2a", "2b", "3a"):
            w = Path(tmp) / daf
            w.mkdir()
            (w / "plan.json").write_text(json.dumps({"daf": daf}), encoding="utf-8")
            works.append(w)

        def place(work, plan, module, added):
            steps.append(("place", plan["daf"]))
            added.append(plan["daf"])
            return [plan["daf"] + ".json"]

        def certify(bad):
            def run(work, plan, module):
                steps.append(("certify", plan["daf"]))
                if plan["daf"] in bad:
                    raise SystemExit("ledger check: FAIL")
            return run

        def run(bad, use=works):
            steps.clear()
            measured_pr.certify_page = certify(bad)
            return measured_pr.add_pages(use, "kiddushin", "base")

        try:
            measured_pr.sh = lambda *a: "start\n"
            measured_pr.place_page = place
            measured_pr.record = lambda work, plan, module, base, finish: steps.append(("record", plan["daf"]))
            measured_pr.clean_tree = lambda mark, module, *dafs: steps.append(("clean",) + dafs)
            measured_pr.learning_topics = lambda module, daf: []
            measured_pr.write_page_manifest = lambda module, added: steps.append(("manifest",) + tuple(added))
            measured_pr.commit = lambda message, paths: steps.append(("commit",) + tuple(paths))
            done, out = run(())
            kinds = [x[0] for x in steps]
            check(done == ["2a", "2b", "3a"] and not out and kinds[:3] == ["place"] * 3 and "place" not in kinds[3:],
                  "every new page is placed before any is certified", steps)
            check(steps[3:5] == [("manifest", "2a", "2b", "3a"), ("commit", "2a.json", "2b.json", "3a.json")]
                  and kinds.count("commit") == 1, "the placed pages are one commit that holds them all", steps)
            done, out = run(("2b",))
            again = steps[steps.index(("clean", "2a", "2b", "3a")) + 1:]
            check(done == ["2a", "3a"] and [x[0] for x in out] == ["2b"], "a refused new page is taken out and named", (done, out))
            check([x for x in again if x[0] == "place"] == [("place", "2a"), ("place", "3a")]
                  and [x for x in again if x[0] == "record"] == [("record", "2a"), ("record", "3a")],
                  "the other new pages are placed, certified and recorded again without it", again)
            done, out = run(("2a", "2b", "3a"))
            check(done == [] and len(out) == 3, "when every new page is refused nothing is added", (done, out))
            builds: list = []

            def broken(*cmd):
                """A build that fails while 2b is placed."""
                if cmd[:1] == ("npm",):
                    placed = [x[1] for x in steps[max((i for i, x in enumerate(steps) if x[0] == "clean"), default=-1) + 1:] if x[0] == "place"]
                    builds.append(list(placed))
                    if "2b" in placed:
                        raise SystemExit("build failed")
                return "start\n"

            measured_pr.sh = broken
            done, out = run(())
            check(done == ["2a", "3a"] and [x[0] for x in out] == ["2b"], "a page that breaks the build is found, named and taken out", (done, out))
            check(builds[0] == ["2a", "2b", "3a"] and builds[1] == ["2a"], "the build runs once for all pages, and after each only when that fails", builds)
            measured_pr.sh = lambda *a: "start\n"
            try:
                run((), works + works[:1])
                check(False, "a new page named twice is refused")
            except SystemExit as exc:
                check("2a named twice" in str(exc), "a new page named twice is refused", exc)
        finally:
            for k, v in saved.items():
                setattr(measured_pr, k, v)

    # A page's negation check keeps the independent rulings that close a report.
    print("negation check in a work folder")
    with tempfile.TemporaryDirectory() as tmp:
        saved = {k: getattr(measured_pr, k) for k in ("ROOT", "sh")}
        work = Path(tmp) / "work"
        work.mkdir()
        ruling = {"key": "9a:1-2", "verdict": "REJECTED"}
        (work / "negation-check.json").write_text(json.dumps({"checks": [{"agentId": "a"}], "rulings": [ruling]}), encoding="utf-8")
        try:
            measured_pr.ROOT, measured_pr.sh = Path(tmp), lambda *cmd: ""
            (Path(tmp) / "docs/reports/data/semantic-assurance/demo").mkdir(parents=True)
            for _ in range(2):
                dest = measured_pr.file_negation_check(work, "demo", "9a")
            filed = json.loads(dest[0].read_text(encoding="utf-8"))
            check(filed.get("rulings") == [ruling] and len(filed["checks"]) == 1, "its rulings are filed with it, once", filed)
        finally:
            for k, v in saved.items():
                setattr(measured_pr, k, v)

    # Line ids may carry any letter (Bava Kamma 15a l47c).
    print("line ids in the Rashi link check")
    for mod in ("bavakamma", "yoma"):
        f = ROOT / "modules" / mod / "scripts" / "validate_rashi_links.py"
        rx = re.search(r"GEMARA_ID_RE = re\.compile\(r'(.*)'\)", f.read_text(encoding="utf-8"))
        check(rx and re.search(rx.group(1), f'id: "{mod}-015a-l47c"'), f"{mod}: a line id with the letter c is read")

    print("measured batch tests: " + ("FAILED" if failures else "OK"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
