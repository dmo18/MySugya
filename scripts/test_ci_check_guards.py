#!/usr/bin/env python3
"""Tests for the ci-check guards added after the 2026-12-11 re-review:
known-finding lists only shrink, code and witnesses need a manifest, and a
source store change stays on the manifest's target daf."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import worker_pipeline as wp  # noqa: E402

failures = 0


def check(cond, name):
    global failures
    print(("  ok   " if cond else "  FAIL ") + name)
    failures += 0 if cond else 1


def fake_base(text_by_path):
    def sh(cmd, **kw):
        path = cmd[-1].split(":", 1)[1]
        if path in text_by_path:
            return subprocess.CompletedProcess(cmd, 0, text_by_path[path], "")
        return subprocess.CompletedProcess(cmd, 128, "", "missing")
    return sh


orig_sh, orig_repo = wp.sh, wp.REPO
try:
    with tempfile.TemporaryDirectory() as tmp:
        wp.REPO = Path(tmp)
        lst = "verification/yoma/source_exceptions.json"
        (Path(tmp) / "verification/yoma").mkdir(parents=True)
        base = {"exceptions": [{"kind": "en-mismatch", "key": "a", "reason": "r", "evidence": "1"},
                               {"kind": "en-mismatch", "key": "b", "reason": "r", "evidence": "2"}]}
        wp.sh = fake_base({lst: json.dumps(base)})

        def head(rows):
            (Path(tmp) / lst).write_text(json.dumps({"exceptions": rows}))
            return wp.known_findings_growth("mb", [lst])

        check(head(base["exceptions"]) == {}, "an unchanged list passes")
        check(head(base["exceptions"][:1]) == {}, "removing an entry (a fix) passes")
        check(lst in head(base["exceptions"] + [{"kind": "he-mismatch", "key": "c", "reason": "r", "evidence": "3"}]),
              "adding an entry is growth")
        changed = [dict(base["exceptions"][0], evidence="9"), base["exceptions"][1]]
        check(lst in head(changed), "re-binding an entry to a new value is growth")
        diffs = "verification/yoma/rashi_differences.json"
        wp.sh = fake_base({diffs: json.dumps({"differences": [{"at": "2a:L1", "ours": "", "sefaria": "x"}]})})
        (Path(tmp) / diffs).write_text(json.dumps({"differences": [{"at": "2a:L1", "ours": "", "sefaria": "x"},
                                                                   {"at": "2a:L2", "ours": "y", "sefaria": "z"}]}))
        check(diffs in wp.known_findings_growth("mb", [diffs]), "a new recorded commentary difference is growth")

        # A module that is new in the PR (nothing at the merge-base) may record
        # its commentary differences, but never an accepted exception.
        (Path(tmp) / "verification/newmod").mkdir(parents=True)
        nd, ne = "verification/newmod/rashi_differences.json", "verification/newmod/source_exceptions.json"
        (Path(tmp) / nd).write_text(json.dumps({"differences": [{"at": "2a:L1", "ours": "", "sefaria": "x"}]}))
        (Path(tmp) / ne).write_text(json.dumps({"exceptions": [{"kind": "en-mismatch", "key": "a", "reason": "r"}]}))
        on_base = {"newmod": False}

        def sh_new(cmd, **kw):
            if cmd[1] == "ls-tree":
                return subprocess.CompletedProcess(cmd, 0, "modules/newmod/x\n" if on_base["newmod"] else "", "")
            return subprocess.CompletedProcess(cmd, 128, "", "missing")
        wp.sh = sh_new
        check(wp.known_findings_growth("mb", [nd]) == {}, "a new module may record its commentary differences")
        check(ne in wp.known_findings_growth("mb", [ne]), "a new module may not bring an accepted exception")
        check(not wp.module_on_base("mb", "newmod"), "a module with no files at the merge-base is new")
        on_base["newmod"] = True
        check(nd in wp.known_findings_growth("mb", [nd]), "a module already on the base may not start a difference list")
        check(wp.module_on_base("mb", "newmod"), "a module with files at the merge-base is not new")

        store = "modules/yoma/source_store.js"
        (Path(tmp) / "modules/yoma").mkdir(parents=True)
        old = "// YOMA 30a\nconst a = 1;\n// YOMA 30b\nconst b = 2;\n// YOMA 60a\nconst c = 3;\n"
        wp.sh = fake_base({store: old})
        (Path(tmp) / store).write_text(old.replace("const c = 3", "const c = 4"))
        check(wp.changed_source_store_daf("mb", store) == ["60a"], "a source store edit is located on its daf")
        headed = "/* store */\n" + old
        wp.sh = fake_base({store: headed})
        (Path(tmp) / store).write_text(headed.replace("store", "changed"))
        check(wp.changed_source_store_daf("mb", store) == [wp.STORE_HEADER],
              "an edit above the first page of an existing source store is reported")
        wp.sh = fake_base({})
        check(wp.changed_source_store_daf("mb", store) == ["30a", "30b", "60a"],
              "a new source store is located on its daf only")

    check(wp.guarded_paths(["modules/yoma/learning_data.js", "modules/yoma/scripts/build_learning_data.py",
                            "scripts/validate_source_exact.py", "verification/yoma/sefaria/2a.json", "app.jsx",
                            "docs/x.md"]) == ["modules/yoma/learning_data.js", "modules/yoma/scripts/build_learning_data.py",
                                              "scripts/validate_source_exact.py", "verification/yoma/sefaria/2a.json",
                                              "app.jsx"],
          "generated data, build scripts, validators, witnesses and renderer need a manifest; docs do not")
finally:
    wp.sh, wp.REPO = orig_sh, orig_repo

onboarding = wp.load_registry()[wp.ONBOARDING_TYPE]
check(wp.file_allowed("modules/newmod/learning_data.js", onboarding, [], "newmod")
      and wp.file_allowed("modules/newmod/assets/learning/newmod/2a.learning.json", onboarding, [], "newmod"),
      "tractate-onboarding may add the new module's files")
check(not any(wp.file_allowed(p, onboarding, [], "newmod") for p in
              ("modules/yoma/source_store.js", "modules/yoma/learning_data.js",
               "modules/yoma/assets/learning/yoma/2a.learning.json", "modules/yoma/scripts/validate_rashi.py")),
      "tractate-onboarding may not touch another module")

row = '  { id: "%s",  perek: 1, status: "rich", topic: "%s" },\n'
store = ('const PERAKIM = [\n  { n: 1, topic: "The week before", start: "2a", end: "2b" },\n];\nconst DAF_INDEX = [\n'
         + row % ("2a", "old line") + row % ("2b", "other line") + '];\n// YOMA 2a\n  he: "\u05d0", topic: "x"\n')
topic_ok = wp.mask_daf_topics(store)
check(wp.mask_daf_topics(store.replace("old line", 'a \\"new\\" line')) == topic_ok,
      "daf-topic-lines: a topic line may change")
for name, old, new in (("the chapter table", "The week before", "Another week"), ("a page id", 'id: "2b"', 'id: "3b"'),
                       ("a chapter number", 'id: "2a",  perek: 1', 'id: "2a",  perek: 2'),
                       ("Gemara text", "\u05d0", "\u05d1"), ("a topic field outside DAF_INDEX", 'topic: "x"', 'topic: "y"'),
                       ("a removed page", row % ("2b", "other line"), "")):
    check(old in store and wp.mask_daf_topics(store.replace(old, new)) != topic_ok,
          f"daf-topic-lines: {name} may not change")

gen = [sys.executable, str(Path(__file__).resolve().parent / "worker_pipeline.py"), "manifest",
       "--type", "docs-tooling", "--module", "yoma"]
plain = subprocess.run(gen, capture_output=True, text=True)
again = subprocess.run(gen, capture_output=True, text=True)
named = subprocess.run(gen + ["--purpose", "second tooling PR"], capture_output=True, text=True)
check(plain.returncode == 0 and plain.stdout == again.stdout and "purpose" not in json.loads(plain.stdout),
      "a generated docs-tooling manifest is the same every time and carries no purpose by default")
check(named.returncode == 0 and json.loads(named.stdout).get("purpose") == "second tooling PR"
      and named.stdout != plain.stdout,
      "--purpose makes a second docs-tooling PR's manifest differ from the one on main")
blank = subprocess.run(gen + ["--purpose", "  "], capture_output=True, text=True)
check(blank.returncode != 0, "a blank --purpose is refused")

if failures:
    sys.exit(1)
print("OK: ci-check guards")
