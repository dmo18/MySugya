#!/usr/bin/env python3
"""Planted-defect tests for the import checks (outside audit of 2026-12-27).

A page whose English lost, gained or blanked a segment, an answer for another
page, and an error answer must be refused before a stored file is replaced.
No test here uses the network.
"""
from __future__ import annotations

import importlib.util
import io
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import fetch_sefaria_snapshot as fss  # noqa: E402
import sefaria_shape as shape  # noqa: E402

# A docs-tooling pull request may change the import scripts of one tractate, so
# the tractates get these checks one after another.
IMPORT_SCRIPTS_CHECKED = ("yoma", "kiddushin")
failures = 0


def check(ok, name):
    global failures
    print(("  ok   " if ok else "  FAIL ") + name)
    failures += 0 if ok else 1


def load(module, name):
    here = os.getcwd()
    os.chdir(REPO / "modules" / module)
    sys.path.insert(0, str(REPO / "modules" / module / "scripts"))
    try:
        spec = importlib.util.spec_from_file_location(f"{module}_{name}", REPO / "modules" / module / "scripts" / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)
        os.chdir(here)


def answer(doc):
    return mock.patch("urllib.request.urlopen", lambda *a, **k: io.BytesIO(json.dumps(doc).encode("utf-8")))


HE, EN = ["אמר רבא", "אמר אביי", "תנו רבנן"], ["Rava said", "Abaye said", "The Sages taught"]
HADRAN = "<br><strong>הֲדַרַן עֲלָךְ שִׁבְעַת יָמִים</strong>"
check(not shape.pair_problems(HE, EN), "a whole page pairs")
check(not shape.pair_problems(HE + [HADRAN], EN), "a closing Hadran may have no English entry")
check(not shape.pair_problems([HE[0], HADRAN, HE[1]], [EN[0], "", EN[1]]), "a Hadran inside the page may be empty")
for name, he, en in (("an English segment lost inside the page", HE, [EN[0], EN[2]]),
                     ("a surplus English segment", HE, EN + ["x"]),
                     ("an empty English segment", HE, [EN[0], " ", EN[2]]),
                     ("a null English segment", HE, [EN[0], None, EN[2]]),
                     ("an empty Hebrew segment", [HE[0], "", HE[2]], EN),
                     ("no segments", [], []),
                     ("nothing at all", None, None),
                     ("a lost segment on a page that ends with a Hadran", HE + [HADRAN], EN[:2])):
    check(bool(shape.pair_problems(he, en)), f"refused: {name}")

for module, (title, _, _) in fss.TRACTATE.items():
    pages = sorted((REPO / "verification" / module / "sefaria").glob("*.json"))
    bad = [p.stem for p in pages if shape.pair_problems(*(json.loads(p.read_text(encoding="utf-8"))[k] for k in ("he", "en")))]
    check(pages and not bad, f"{module}: every stored page pairs ({len(pages)} pages)")

page = {"ref": "Yoma 2a", "sectionRef": "Yoma 2a", "he": HE, "text": EN, "heVersionTitle": "h", "versionTitle": "e"}
with mock.patch("time.sleep", lambda *_: None):
    with answer(page):
        check(fss.fetch("Yoma", "2a")["en"] == EN, "the page asked for is taken")
    for name, title, doc in (("another page's answer", "Kiddushin", page),
                             ("an error answer", "Yoma", {"error": "busy"}),
                             ("a short English list", "Yoma", dict(page, text=EN[:2])),
                             ("a commentary without a text", "Rashi on Yoma", {"sectionRef": "Rashi on Yoma 2a", "versions": []})):
        with answer(doc):
            try:
                fss.fetch(title, "2a")
                check(False, f"refused: {name}")
            except SystemExit:
                check(True, f"refused: {name}")

    # A refresh that stops half way changes nothing.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        stored = root / "verification" / "yoma" / "sefaria"
        stored.mkdir(parents=True)
        (stored / "2a.json").write_text("before", encoding="utf-8")
        with mock.patch.object(fss, "REPO", root), answer(page), \
                mock.patch.object(sys, "argv", ["x", "--module", "yoma", "--daf", "2a", "2b"]):
            try:
                fss.main()
                check(False, "a refresh with a bad page stops")
            except SystemExit as e:
                check(bool(e.code), "a refresh with a bad page stops")
        check((stored / "2a.json").read_text(encoding="utf-8") == "before", "and leaves the stored pages as they were")

    for module in IMPORT_SCRIPTS_CHECKED:
        lit, dev, tos = (load(module, n) for n in ("fetch_literal_en", "fetch_talmuddev", "fetch_tosafot"))
        with tempfile.TemporaryDirectory() as tmp:
            lit.OUT_DIR, lit.PROGRESS = Path(tmp), Path(tmp) / "progress.json"
            (Path(tmp) / "2a.json").write_text("before", encoding="utf-8")
            with answer({"error": "busy"}), mock.patch.object(sys, "stdout", io.StringIO()):
                took = lit.process_daf("2a", False)
            check(not took and (Path(tmp) / "2a.json").read_text(encoding="utf-8") == "before",
                  f"{module}: an error answer keeps the stored literal file")
        with answer({"error": "busy"}):
            try:
                dev.fetch_daf("2a")
                check(False, f"{module}: a print answer without lines is refused")
            except (ValueError, RuntimeError):
                check(True, f"{module}: a print answer without lines is refused")
        check(dev.split_lines("א ב\r\nג ד") == dev.split_lines("א ב\nג ד") == ["א ב", "ג ד"], f"{module}: both line endings split the print")
        check(len(tos.parse_tosafot("א ב\r\nג ד ה")) == len(tos.parse_tosafot("א ב\nג ד ה")) == 2, f"{module}: both line endings split Tosafot")

for module in IMPORT_SCRIPTS_CHECKED:
    live = load(module, "validate_sefaria")
    out = io.StringIO()
    here = os.getcwd()
    os.chdir(REPO / "modules" / module)
    try:
        with mock.patch.object(live, "fetch_joined", lambda daf: (None, "offline", None)), mock.patch.object(sys, "argv", ["x", "2a"]), \
                mock.patch("time.sleep", lambda *_: None), mock.patch.object(sys, "stdout", out):
            try:
                live.main()
                code = 0
            except SystemExit as e:
                code = e.code
    finally:
        os.chdir(here)
    check(bool(code) and "NOT VERIFIED" in out.getvalue(), f"{module}: a page that was not compared is never reported as verified")

print(f"\n{failures} failure(s)" if failures else "\nOK: import checks")
sys.exit(1 if failures else 0)
