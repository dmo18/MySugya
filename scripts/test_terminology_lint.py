#!/usr/bin/env python3
"""Proves the common-terminology check catches what it is for and nothing else.

  python3 scripts/test_terminology_lint.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import terminology_lint as tl  # noqa: E402

TERMS = tl.load_terms()


def found(text: str) -> list:
    return [tid for tid, _ in tl.lint_text(text, TERMS)]


def main() -> int:
    fails = []

    def check(name: str, got, want) -> None:
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    # The case that started it, in every form it took in the corpus.
    for s in ("with one Paschal offering", "the Paschal lambs", "a Passover offering", "the Pesach-offering",
              "paschal-offering", "two PASCHAL SACRIFICES"):
        check(s, found(s), ["korban-pesach"])
    check("korban pesach is clean", found("all Israel can fulfill their obligation with one korban pesach"), [])
    check("the festival is clean", found("on Pesach and on Passover night"), [])
    # One of each remaining term.
    one = {"phylacteries": "tefillin", "a phylactery": "tefillin", "ritual fringes": "tzitzit", "the Sabbath": "shabbat",
           "Day of Atonement": "yom-kippur", "the Festival of Booths": "sukkot", "Tabernacles": "sukkot",
           "Pentecost": "shavuot", "a ritual bath": "mikveh", "immersion pools": "mikveh", "heave-offering": "terumah",
           "liable to excision": "karet", "a menstruating woman": "niddah", "unleavened bread": "matzah",
           "leavened bread": "chametz", "two Nazirites": "nazir"}
    for s, tid in one.items():
        check(s, found(s), [tid])
    # Words that only look like a listed one.
    for s in ("the Sabbatical year", "the Tabernacle in the wilderness", "leaven is forbidden at an olive-bulk",
              "bread that was not leavened", "the bath of the High Priest", "Shabbat, Yom Kippur, tefillin and karet"):
        check(s, found(s), [])
    # A gloss in parentheses after the common term is allowed; the same words elsewhere are not.
    check("gloss", found("the penalty of kareth (spiritual excision) applies"), [])
    check("gloss needs the common term", found("the penalty (spiritual excision) applies"), ["karet"])
    check("gloss must be inside the brackets", found("karet (the penalty) is excision"), ["karet"])
    check("gloss of another term does not count", found("tefillin (excision)"), ["karet"])
    # Every string of a learning file is read, with its path, and keyed by page and term.
    doc = {"summary": "a ritual bath", "glossary": [{"en": "fine"}],
           "sugyot": [{"topicTags": ["paschal-offering"], "argumentFlow": [{"text": "the Sabbath and the sabbath"}]}],
           "rashiTranslations": [{"en": "\"With one Paschal offering\""}]}
    hits = tl.lint_doc("9z", doc, TERMS)
    check("paths", sorted(h["path"] for h in hits),
          ["rashiTranslations[0].en", "sugyot[0].argumentFlow[0].text", "sugyot[0].argumentFlow[0].text",
           "sugyot[0].topicTags[0]", "summary"])
    check("keys", sorted({h["key"] for h in hits}), ["9z|korban-pesach", "9z|mikveh", "9z|shabbat"])
    # Every module under modules/ is covered without being named, and a module
    # that the baseline does not list has no allowance.
    mods = tl.modules()
    check("modules found", {"yoma", "kiddushin"} <= set(mods), True)
    check("unlisted module has no allowance", tl.load_baseline("no-such-module"), set())
    base = json.loads(tl.BASELINE.read_text(encoding="utf-8"))
    check("baseline lists only real modules", set(base) - {"_comment"} <= set(mods), True)
    # The live corpus holds nothing outside the baseline (this is the gate itself).
    for m in mods:
        new = sorted({h["key"] for h in tl.lint_module(m, TERMS)} - tl.load_baseline(m))
        check(f"{m} new hits", new, [])
    # The baseline may only shrink: against a base that has the file, an added
    # page-and-term pair is reported and a removed one is not.
    import subprocess
    rel = str(tl.BASELINE.relative_to(tl.REPO))
    at_head = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=tl.REPO, capture_output=True, text=True)
    if at_head.returncode == 0:
        head = json.loads(at_head.stdout)
        grown = json.loads(at_head.stdout)
        grown.setdefault("yoma", {"keys": []})["keys"] = list(grown["yoma"]["keys"]) + ["2a|tefillin-test"]
        check("growth is reported", tl.baseline_growth("yoma", "HEAD", json.dumps(grown)), ["2a|tefillin-test"])
        shrunk = json.loads(at_head.stdout)
        shrunk["yoma"]["keys"] = shrunk["yoma"]["keys"][1:]
        check("shrinking is allowed", tl.baseline_growth("yoma", "HEAD", json.dumps(shrunk)), [])
        check("unchanged is allowed", tl.baseline_growth("yoma", "HEAD", json.dumps(head)), [])
    # The docs list is the generated one.
    check("docs/terminology.md is current", tl.DOC.read_text(encoding="utf-8"), tl.markdown(TERMS))
    for f in fails:
        print("FAIL", f)
    print(f"terminology lint tests: {'FAIL' if fails else 'OK'} ({len(fails)} failure(s))")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
