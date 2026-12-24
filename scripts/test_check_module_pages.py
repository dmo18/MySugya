#!/usr/bin/env python3
"""Tests for check_module_pages.py: what a pull request that grows a partial
tractate may change, and that everything else is refused. Each case edits a
small made-up module in a temporary git repository."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_module_pages as cp  # noqa: E402
import worker_pipeline as wp  # noqa: E402

failures = 0
M = "modules/demo"
V = "verification/demo"
REGISTRY = "docs/reports/data/demo-semantic-certifications.json"
OWNER = {"ownerDecision": "cmsg_0123456789ab", "date": "2026-12-22", "answer": "yes"}


def check(cond, name, detail=""):
    global failures
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f" ({str(detail)[:500]})"))
    failures += 0 if cond else 1


def finding(daf: str, n: int = 1) -> dict:
    return {"kind": "lemma-elsewhere", "key": f"rashi-demo-{int(daf[:-1]):03d}{daf[-1]}-{n:03d}#1", "finding": "x"}


class Repo:
    """A module with page 2a in the reader and the stored text of 2a to 3a."""

    def __init__(self, tmp: str, stored=("2a", "2b", "3a"), page_files=True):
        self.root = Path(tmp)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        for d in stored:
            self.store(d)
        if page_files:
            self.put(f"{M}/assets/pages/2a.json", {"topic": "t", "counts": [1]})
        self.put(f"{M}/assets/learning/demo/2a.learning.json", {"sugyot": [{"id": "s"}]})
        self.put(f"{M}/assets/en_corrections.json", {"_comment": "c", "corrections": [{"lineId": "demo-002a-l01", "en": "x"}]})
        self.put(f"{V}/daf_topics.json", {"topics": {"2a": {"topic": "t"}}})
        self.put(f"{V}/rashi_lemma_exceptions.json", {"exceptions": []})
        self.put(f"{V}/{cp.APPROVED_LIST}", {"approval": OWNER, "exceptions": [finding("2b"), finding("3a")]})
        self.put(REGISTRY, {"module": "demo", "records": {"demo-002a-s01": {"daf": "2a", "x": 1}}})
        self.put("modules/other/learning_data.js", "x")
        self.data({"2a": "text"})
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("checkout", "-q", "-b", "pr")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def put(self, path: str, doc):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(doc if isinstance(doc, str) else json.dumps(doc), encoding="utf-8")

    def store(self, d: str):
        for path in (f"{M}/assets/talmuddev/{d}.json", f"{M}/assets/daftexts/{d}.txt", f"{M}/assets/tosafot/{d}.json",
                     f"{M}/assets/literal_en/{d}.json", f"{V}/sefaria/{d}.json", f"{V}/sefaria-rashi/{d}.json",
                     f"{V}/sefaria-tosafot/{d}.json"):
            self.put(path, "{}")

    def data(self, pages: dict):
        self.put(f"{M}/learning_data.js", "const DAF_INDEX = " + json.dumps([{"id": d} for d in pages])
                 + ";\nconst DAF_CONTENT = " + json.dumps(pages) + ";\n")

    def edit(self, path: str, change):
        doc = json.loads((self.root / path).read_text(encoding="utf-8"))
        change(doc)
        self.put(path, doc)

    def add_page(self, d: str):
        """A complete new page, the good case every other case spoils."""
        key = f"{int(d[:-1]):03d}{d[-1]}"
        self.put(f"{M}/assets/pages/{d}.json", {"topic": "t", "counts": [1]})
        self.put(f"{M}/assets/learning/demo/{d}.learning.json", {"sugyot": [{"id": "s"}]})
        self.edit(f"{M}/assets/en_corrections.json", lambda x: x["corrections"].append({"lineId": f"demo-{key}-l01", "en": "y"}))
        self.edit(f"{V}/daf_topics.json", lambda x: x["topics"].update({d: {"topic": "t"}}))
        self.edit(REGISTRY, lambda x: x["records"].update({f"demo-{key}-s01": {"daf": d}}))
        self.data({"2a": "text", d: "new"})

    def addition(self, targets, measured=lambda *a: []):
        self.git("add", "-A")
        return cp.addition_errors(cp.Tree("main", self.root), "demo", targets, measured)

    def extension(self):
        self.git("add", "-A")
        return cp.extension_errors(cp.Tree("main", self.root), "demo")


def case(name, spoil, needle, targets=("2b",), measured=lambda *a: [], **kw):
    """A complete new page 2b, then `spoil`; needle "" means it must pass."""
    with tempfile.TemporaryDirectory() as tmp:
        r = Repo(tmp, **kw)
        r.add_page("2b")
        spoil(r)
        errs = r.addition(list(targets), measured)
        check(not errs if not needle else any(needle in e for e in errs), name, errs)


def extend(name, spoil, needle, **kw):
    with tempfile.TemporaryDirectory() as tmp:
        r = Repo(tmp, **kw)
        r.store("3b")
        spoil(r)
        errs = r.extension()
        check(not errs if not needle else any(needle in e for e in errs), name, errs)


print("module-page-addition")
case("a complete new page passes", lambda r: None, "")
case("an unmeasured page is refused", lambda r: None, "not MEASURED",
     measured=lambda m, files, added: [f"{d}: assurance record is INVALID, not MEASURED" for d in added])
case("a manifest that does not name the page is refused", lambda r: None, "the manifest names", targets=("3a",))
case("a manifest that names one more page is refused", lambda r: None, "the manifest names", targets=("2b", "3a"))
case("a second page the manifest leaves out is refused", lambda r: r.put(f"{M}/assets/pages/3a.json", {}), "the manifest names")
case("the page file of a live page may not change", lambda r: r.put(f"{M}/assets/pages/2a.json", {"topic": "u", "counts": [1]}), "readers already have")
case("the write-up of a live page may not change", lambda r: r.put(f"{M}/assets/learning/demo/2a.learning.json", {}), "readers already have")
case("a live page may not be removed", lambda r: (r.root / f"{M}/assets/pages/2a.json").unlink(), "removed from the reader")
case("built data of a live page may not change", lambda r: r.data({"2a": "texT", "2b": "new"}), "the data of 2a")
case("nor may it lose the live page", lambda r: r.data({"2b": "new"}), "the data of 2a")
case("a page whose printed text is not stored yet is refused",
     lambda r: r.store("2b"), "lands before the page", stored=("2a",))
case("a live page's English correction may not change",
     lambda r: r.edit(f"{M}/assets/en_corrections.json", lambda x: x["corrections"][0].update(en="z")), "already there")
case("nor be removed", lambda r: r.edit(f"{M}/assets/en_corrections.json", lambda x: x["corrections"].pop(0)), "already there")
case("an English correction for a live page may not be added",
     lambda r: r.edit(f"{M}/assets/en_corrections.json", lambda x: x["corrections"].append({"lineId": "demo-002a-l02"})), "is for 2a")
case("an English correction without a page is refused",
     lambda r: r.edit(f"{M}/assets/en_corrections.json", lambda x: x["corrections"].append({"en": "x"})), "is for None")
case("the comment of a shared list may not change",
     lambda r: r.edit(f"{M}/assets/en_corrections.json", lambda x: x.update(_comment="d")), "something other")
case("a live page's topic line may not change",
     lambda r: r.edit(f"{V}/daf_topics.json", lambda x: x["topics"]["2a"].update(topic="u")), "entry of 2a")
case("a topic line for a page that is not added is refused",
     lambda r: r.edit(f"{V}/daf_topics.json", lambda x: x["topics"].update({"3a": {}})), "is for 3a")
case("a live page's certificate may not change",
     lambda r: r.edit(REGISTRY, lambda x: x["records"]["demo-002a-s01"].update(x=2)), "demo-002a-s01")
case("a certificate that names another page than its id is refused",
     lambda r: r.edit(REGISTRY, lambda x: x["records"].update({"demo-002a-s09": {"daf": "2b"}})), "demo-002a-s09")
case("a pull request that adds nothing is refused",
     lambda r: r.git("checkout", "-q", "main", "--", ".") or [(r.root / p).unlink() for p in
                                                              (f"{M}/assets/pages/2b.json", f"{M}/assets/learning/demo/2b.learning.json")],
     "no page is added")

print("the first page of a module whose text is stored already")
for folder, needle in ((True, ""), (False, "no page folder")):
    with tempfile.TemporaryDirectory() as tmp:
        r = Repo(tmp)
        r.git("checkout", "-q", "main")
        for p in (f"{M}/assets/pages/2a.json", f"{M}/assets/learning/demo/2a.learning.json"):
            (r.root / p).unlink()
        if folder:
            r.put(f"{M}/assets/pages/.gitkeep", "")
        r.edit(f"{M}/assets/en_corrections.json", lambda x: x["corrections"].clear())
        r.edit(f"{V}/daf_topics.json", lambda x: x["topics"].clear())
        r.edit(REGISTRY, lambda x: x["records"].clear())
        r.data({})
        r.git("add", "-A")
        r.git("commit", "-q", "-m", "no page yet")
        r.git("checkout", "-q", "-B", "pr")
        errs = r.extension() if folder else []
        check(not errs, "the stored text may grow before any page is there", errs)
        r.add_page("2b")
        r.data({"2b": "new"})
        errs = r.addition(["2b"])
        check(not errs if not needle else any(needle in e for e in errs),
              "is added like any other" if folder else "but not to a module without a page folder", errs)

print("known findings of a new page")
row = lambda f: json.dumps(f, sort_keys=True, ensure_ascii=False)  # noqa: E731
approved = json.dumps({"approval": OWNER, "exceptions": [finding("2b"), finding("2a")]})
lemma = f"{V}/rashi_lemma_exceptions.json"
left = lambda grown, text=approved, added=("2b",): cp.unapproved_growth(grown, "demo", set(added), text)  # noqa: E731
check(left({lemma: [row(finding("2b"))]}) == {}, "a row the owner approved for an added page may be listed")
check(left({lemma: [row(finding("2b", 2))]}), "a row that is not on the approved list may not")
check(left({lemma: [row(dict(finding("2b"), finding="y"))]}), "nor one whose value differs from the approved one")
check(left({lemma: [row(finding("2a"))]}), "nor an approved row of a page that is not added here")
check(left({lemma: [row(finding("2b"))]}, None), "without an approved list on the base branch nothing may")
check(left({lemma: [row(finding("2b"))]}, json.dumps({"exceptions": [finding("2b")]})), "nor from a list without the owner's decision")
check(left({f"{V}/source_exceptions.json": [row(finding("2b"))]}), "no other known-finding list opens this way")
check("approved_page_findings.json" in wp.KNOWN_FINDING_FILES, "the approved list itself only grows with the owner's authorization")

print("module-source-extension")
extend("the stored text of further pages passes", lambda r: None, "")
extend("a module without page files yet may start them", lambda r: r.put(f"{M}/assets/pages/2a.json", {}), "", page_files=False)
extend("but only for the pages readers have", lambda r: [r.put(f"{M}/assets/pages/{d}.json", {}) for d in ("2a", "2b")],
       "use module-page-addition", page_files=False)
extend("a page may not be added", lambda r: r.put(f"{M}/assets/pages/2b.json", {}), "use module-page-addition")
extend("a page file may not change", lambda r: r.put(f"{M}/assets/pages/2a.json", {"topic": "u"}), "already there")
extend("a stored line may not change", lambda r: r.put(f"{M}/assets/talmuddev/2b.json", "{ }"), "changed or removed")
extend("a stored witness may not be removed", lambda r: (r.root / f"{V}/sefaria/2a.json").unlink(), "changed or removed")
extend("a write-up may not ride along", lambda r: r.put(f"{M}/assets/learning/demo/3b.learning.json", {}), "write-up")
extend("another module may not be touched", lambda r: r.put("modules/other/learning_data.js", "y"), "another module")
extend("built data of a live page may not change", lambda r: r.data({"2a": "texT"}), "the data of 2a")

print("recorded differences of pages the reader does not list")
with tempfile.TemporaryDirectory() as tmp:
    keep = wp.REPO
    try:
        wp.REPO = Path(tmp)
        r = Repo(tmp)
        sh = wp.sh
        wp.sh = lambda cmd, cwd=None, env=None: sh(cmd, cwd=wp.REPO)
        diffs = f"{V}/rashi_differences.json"
        rows = lambda *at: r.put(diffs, {"differences": [{"at": a, "ours": "x", "sefaria": "y"} for a in at]})  # noqa: E731
        rows("2b:L1", "3a:L4")
        check(wp.known_findings_growth("main", [diffs]) == {}, "may be stored with the text")
        rows("2b:L1", "2a:L1")
        check(len(wp.known_findings_growth("main", [diffs]).get(diffs, [])) == 1, "a live page's may not")
        rows("2b:L1")
        r.add_page("2b")
        check(diffs in wp.known_findings_growth("main", [diffs]), "nor a page's own when the page is added")
        r.put(f"{V}/source_exceptions.json", {"exceptions": [{"at": "3a:L1"}]})
        check(wp.known_findings_growth("main", [f"{V}/source_exceptions.json"]) != {}, "an accepted exception never may")
        r.put("modules/bare/x", "x")
        check(not wp.unpublished_page_row("main", "bare", {"at": "2b:L1"}), "a module without a page list has no such pages")
        was = {json.dumps({"at": "44b:L46", "ours": "x", "sefaria": "", "sefariaAt": "44b"})}
        same = {"at": "44b:L46", "ours": "x", "sefaria": "", "sefariaAt": "45a"}
        check(wp.same_difference_elsewhere(same, was), "a recorded difference may move to Sefaria's next page")
        for field, value in (("at", "44b:L45"), ("ours", "y"), ("sefaria", "z")):
            check(not wp.same_difference_elsewhere({**same, field: value}, was), f"a difference with another {field} is new")
        check(not wp.same_difference_elsewhere(same, set()), "a difference the base did not have is new")
    finally:
        wp.REPO, wp.sh = keep, sh

print("task types")
types = wp.load_registry()
add, ext = types[cp.ADDITION], types[cp.EXTENSION]
fa = wp.file_allowed
check(set(cp.TYPES) == set(wp.MODULE_PAGE_TYPES), "both task types run this check")
check(all(fa(p, add, ["2b"], "demo") for p in (f"{M}/assets/pages/2b.json", f"{M}/assets/learning/demo/2b.learning.json", REGISTRY,
                                               "docs/reports/data/semantic-assurance/demo/evidence/2b/x.json")), "a new page's files are allowed")
check(not any(fa(p, add, ["2b"], "demo") for p in (
    f"{M}/assets/pages/2a.json", f"{M}/assets/learning/demo/2a.learning.json", f"{M}/assets/talmuddev/2b.json", f"{V}/sefaria/2b.json",
    f"{V}/{cp.APPROVED_LIST}", f"{V}/source_exceptions.json", f"{V}/rashi_differences.json", "scripts/x.py", "app.jsx",
    ".github/workflows/deploy-pages.yml", "modules/yoma/learning_data.js", "docs/certification-standard.md")),
      "a live page, stored text, witnesses, gates, the app, the standard and another module are not")
check(not any(fa(p, ext, [], "demo") for p in (f"{M}/assets/learning/demo/2b.learning.json", f"{M}/assets/en_corrections.json",
                                               "modules/yoma/source_store.js")), "the stored text brings no write-up and no correction")

if failures:
    print(f"\n{failures} FAILED")
    sys.exit(1)
print("OK: check_module_pages")
