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

        store = "modules/yoma/source_store.js"
        (Path(tmp) / "modules/yoma").mkdir(parents=True)
        old = "// YOMA 30a\nconst a = 1;\n// YOMA 30b\nconst b = 2;\n// YOMA 60a\nconst c = 3;\n"
        wp.sh = fake_base({store: old})
        (Path(tmp) / store).write_text(old.replace("const c = 3", "const c = 4"))
        check(wp.changed_source_store_daf("mb", store) == ["60a"], "a source store edit is located on its daf")

    check(wp.guarded_paths(["modules/yoma/learning_data.js", "modules/yoma/scripts/build_learning_data.py",
                            "scripts/validate_source_exact.py", "verification/yoma/sefaria/2a.json", "app.jsx",
                            "docs/x.md"]) == ["modules/yoma/learning_data.js", "modules/yoma/scripts/build_learning_data.py",
                                              "scripts/validate_source_exact.py", "verification/yoma/sefaria/2a.json",
                                              "app.jsx"],
          "generated data, build scripts, validators, witnesses and renderer need a manifest; docs do not")
finally:
    wp.sh, wp.REPO = orig_sh, orig_repo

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
