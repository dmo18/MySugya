#!/usr/bin/env python3
"""Tests for check_print_correction.py: it must refuse everything but the
owner's approved words. Uses the repository's real approved list and files
where they exist on the page as found, and small fixtures for the rest."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_print_correction as cp  # noqa: E402

failures = 0
LIST = cp.list_path("demo")
A = "modules/demo/assets"
TD, TXT, LJ = f"{A}/talmuddev/2a.json", f"{A}/daftexts/2a.txt", f"{A}/learning/demo/2a.learning.json"
DIFF = "verification/demo/rashi_differences.json"
REC = f"{cp.ASSURANCE}/demo/2a.json"


def ok(cond, name):
    global failures
    print(("  ok   " if cond else "  FAIL ") + name)
    failures += 0 if cond else 1


def j(x):
    return json.dumps(x, ensure_ascii=False)


DOC = {
    "approval": {"ownerDecision": "cmsg_0123456789abc", "date": "2026-12-22", "answer": "Fix them"},
    "corrections": [{"daf": "2a", "layer": "rashi", "line": 2, "before": "עהורים", "after": "טהורים"},
                    {"daf": "2a", "layer": "lines", "line": 1, "before": "פייסותמייתי", "after": "פייסות' מייתי"}],
    "follow": [{"daf": "2a", "line": 2, "field": "en", "before": "it is", "after": "they are", "reason": "follows the Hebrew"}],
    "measuredAgain": ["2a"],
}
PRINT = {"daf": "2a", "lines": ["נפישי להו פייסותמייתי", "שורה שניה"], "rashi": ["שורה אחת", "כולם עהורים הם"]}
PAGE = {"summary": "s", "rashiTranslations": [{"vilnaLine": 1, "en": "one"}, {"vilnaLine": 2, "he": PRINT["rashi"][1], "en": "it is"}]}
INV = {"entries": [{"daf": "2a", "vilnaLine": 1, "he": PRINT["rashi"][0], "en": "one"},
                   {"daf": "2a", "vilnaLine": 2, "he": PRINT["rashi"][1], "en": "it is"},
                   {"daf": "2b", "vilnaLine": 1, "he": "אחר", "en": "other"}]}
BASE = {LIST: j(DOC), TD: j(PRINT), TXT: "\n".join(PRINT["lines"]) + "\n", LJ: j(PAGE), cp.INVENTORY: j(INV),
        DIFF: j({"differences": [{"at": "2a:L2", "ours": "עהורים"}, {"at": "3a:L5", "ours": "x"}]}), REC: "{}",
        f"{A}/talmuddev/2b.json": j(PRINT)}


def good():
    head = dict(BASE)
    pr, page, inv = copy.deepcopy(PRINT), copy.deepcopy(PAGE), copy.deepcopy(INV)
    pr["lines"][0], pr["rashi"][1] = "נפישי להו פייסות' מייתי", "כולם טהורים הם"
    for r in (page["rashiTranslations"][1], inv["entries"][1]):
        r.update(he=pr["rashi"][1], en="they are")
    head.update({TD: j(pr), TXT: "\n".join(pr["lines"]) + "\n", LJ: j(page), cp.INVENTORY: j(inv),
                 DIFF: j({"differences": [{"at": "3a:L5", "ours": "x"}]}), REC: '{"new": 1}'})
    return head


def run(head, base=None, state="MEASURED"):
    base = BASE if base is None else base
    changed = sorted(p for p in set(base) | set(head) if base.get(p) != head.get(p))
    text = head.get(LIST)
    return cp.check("demo", changed, base.get, head.get, json.loads(text) if text else None, lambda daf: state)


def edit(path, fn):
    head = good()
    x = json.loads(head[path])
    fn(x)
    head[path] = j(x)
    return run(head)


ok(run(good()) == [], f"exactly the approved change passes {run(good())}")
ok(edit(TD, lambda x: x["rashi"].__setitem__(1, "כולם טהורים המ")), "an extra changed letter on an approved line is refused")
ok(edit(TD, lambda x: x["rashi"].__setitem__(0, "שורה אחד")), "an unlisted Rashi line is refused")
ok(edit(TD, lambda x: x["lines"].__setitem__(1, "שורה שנית")), "an unlisted Gemara line is refused")
ok(edit(TD, lambda x: x["rashi"].append("עוד")), "an added line is refused")
ok(edit(LJ, lambda x: x.__setitem__("summary", "t")), "a write-up edit is refused")
ok(edit(LJ, lambda x: x["rashiTranslations"][0].__setitem__("en", "two")), "helper English on an unlisted line is refused")
ok(edit(LJ, lambda x: x["rashiTranslations"][1].__setitem__("en", "they were")), "helper English other than the listed text is refused")
ok(edit(cp.INVENTORY, lambda x: x["entries"][2].__setitem__("he", "אחרת")), "an inventory entry of another page is refused")
ok(edit(DIFF, lambda x: x["differences"].append({"at": "4a:L1", "ours": "y"})), "a recorded difference on an unlisted line is refused")

for path in (TD, TXT, LJ, cp.INVENTORY):
    ok(run(dict(good(), **{path: BASE[path]})), f"an approved correction left out of {path.rsplit('/', 1)[-1]} is refused")
ok(run(dict(good(), **{TXT: good()[TXT] + "עוד\n"})), "an extra line in the page text is refused")
other = json.loads(BASE[f"{A}/talmuddev/2b.json"])
other["rashi"][0] = "שורה אחד"
ok(run(dict(good(), **{f"{A}/talmuddev/2b.json": j(other)})), "a page that is not on the list is refused")

more = copy.deepcopy(DOC)
more["corrections"].append({"daf": "2b", "layer": "rashi", "line": 1, "before": "אחת", "after": "אחד"})
ok(run(dict(good(), **{LIST: j(more)})), "a page added to the list in the same pull request is refused")
ok(run(good(), base={k: v for k, v in BASE.items() if k != LIST}), "a list that is not on the base branch is refused")
ok(cp.list_problems(dict(DOC, approval={})), "a list without the owner's decision is refused")
ok(cp.list_problems(dict(DOC, follow=[dict(DOC["follow"][0], daf="9a")])), "a follow-up edit on a page with no correction is refused")

for state in ("STALE", "INVALID", "missing"):
    ok(run(good(), state=state), f"a page to be measured again that is {state} is refused")
ok(run(dict(good(), **{f"{cp.ASSURANCE}/demo/3a.json": "{}"})), "an assurance record of another page is refused")
ok(run(dict(good(), **{f"{cp.ASSURANCE}/demo/evidence/3a/x.json": "{}"})), "evidence of another page is refused")

# A page certified here brings its write-up and certificates, and nothing else.
REG = cp.registry_path("demo")
CDOC = dict(DOC, measuredAgain=[], certifiedHere=["2a"])
CPAGE = dict(PAGE, sugyot=[{"id": "demo-2a-s01", "title": "t"}])
CBASE = dict(BASE, **{LIST: j(CDOC), LJ: j(CPAGE), REG: j({"module": "demo", "records": {"demo-3a-s01": {"daf": "3a", "state": "x"}}})})


def cgood():
    head = dict(good(), **{LIST: j(CDOC), REG: j({"module": "demo", "records": {
        "demo-3a-s01": {"daf": "3a", "state": "x"}, "demo-2a-s01": {"daf": "2a", "state": "CERTIFIED"}}})})
    page = json.loads(head[LJ])
    page.update(summary="new", sugyot=[{"id": "demo-2a-s01", "title": "new"}])
    head[LJ] = j(page)
    return head


def cedit(path, fn, state="MEASURED"):
    head = cgood()
    x = json.loads(head[path])
    fn(x)
    head[path] = j(x)
    return run(head, base=CBASE, state=state)


same = lambda x: None  # noqa: E731
ok(cedit(LJ, same) == [], f"a page certified here may bring its write-up and certificates {cedit(LJ, same)}")
ok(cedit(LJ, same, state="missing"), "a page certified here that is not MEASURED is refused")
ok(cedit(LJ, lambda x: x["rashiTranslations"][0].__setitem__("en", "two")), "its helper English stays under the list")
ok(cedit(LJ, lambda x: x.__setitem__("review", "y")), "a field outside the write-up is refused")
ok(cedit(LJ, lambda x: x["sugyot"].append({"id": "demo-2a-s02"})), "an added topic is refused")
ok(cedit(TD, lambda x: x["lines"].__setitem__(1, "שורה שנית")), "its other Hebrew stays unchanged")
ok(cedit(REG, lambda x: x["records"]["demo-3a-s01"].__setitem__("state", "CERTIFIED")), "a certificate of another page is refused")
ok(cedit(REG, lambda x: x["records"].pop("demo-3a-s01")), "a removed certificate of another page is refused")
ok(cedit(REG, lambda x: x["records"].__setitem__("demo-3a-s01", {"daf": "2a"})), "a certificate moved to the page certified here is refused")
ok(cedit(REG, lambda x: x.__setitem__("policy", {})), "a registry policy change is refused")
ok(run(dict(good(), **{REG: j({"records": {"demo-2a-s01": {"daf": "2a"}}})})), "a certificate without certifiedHere is refused")
ok(cp.list_problems(dict(CDOC, certifiedHere=["9a"])), "certifiedHere without a corrected Gemara word is refused")

# A stored page that is not in the reader yet: only its print files change.
UDOC = dict(DOC, measuredAgain=[], follow=[])
UINV = {"entries": [e for e in INV["entries"] if e["daf"] != "2a"]}
UBASE = {k: v for k, v in dict(BASE, **{LIST: j(UDOC), cp.INVENTORY: j(UINV)}).items() if k not in (LJ, REC)}


def ugood():
    return dict(UBASE, **{k: good()[k] for k in (TD, TXT, DIFF)})


ok(run(ugood(), base=UBASE) == [], f"a stored page not in the reader changes only its print files {run(ugood(), base=UBASE)}")
ok(run(dict(ugood(), **{TD: UBASE[TD]}), base=UBASE), "its approved correction left out is refused")
ok(run(dict(ugood(), **{TXT: ugood()[TXT] + "עוד\n"}), base=UBASE), "an extra line in its page text is refused")
ok(run(dict(ugood(), **{LJ: j(PAGE)}), base=UBASE), "adding its write-up in the same pull request is refused")
ok(run(dict(ugood(), **{f"{A}/pages/2a.json": "{}"}), base=UBASE), "adding the page to the reader is refused")
UF = dict(UBASE, **{LIST: j(dict(UDOC, follow=DOC["follow"]))})
ok(run(dict(ugood(), **{LIST: UF[LIST]}), base=UF), "a follow-up edit on a page with no write-up is refused")
ok(run(ugood(), base=dict(UBASE, **{f"{A}/pages/2a.json": "{}"})), "a reader page whose write-up is missing is refused")

try:
    cp.replace_word("טהורים עהורים עהורים", "עהורים", "טהורים")
    ok(False, "a word that occurs twice on its line is refused")
except ValueError:
    ok(True, "a word that occurs twice on its line is refused")

# The manifest of a print correction names stored pages that readers do not have yet.
import tempfile  # noqa: E402

import worker_pipeline as wp  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    for folder, names in (("talmuddev", ("2a", "2b", "3a")), ("pages", ("2b",))):
        (Path(tmp) / "assets" / folder).mkdir(parents=True)
        for n in names:
            (Path(tmp) / "assets" / folder / f"{n}.json").write_text("{}", encoding="utf-8")
    keep, wp.YROOT = wp.YROOT, Path(tmp)
    try:
        ok(wp.expand_range("2a-3a", stored=True) == ["2a", "2b", "3a"], "a print correction's range covers stored pages")
        ok(wp.expand_range("2a-3a") == ["2b"], "every other range covers only the pages in the reader")
    finally:
        wp.YROOT = keep

# The committed lists are well formed.
for p in sorted((cp.ROOT / "verification").glob("*/print_corrections.json")):
    ok(cp.list_problems(json.loads(p.read_text(encoding="utf-8"))) == [], f"{p.parent.name}: the approved list is well formed")

if failures:
    sys.exit(f"{failures} test(s) failed")
print("print correction tests passed")
