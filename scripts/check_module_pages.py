#!/usr/bin/env python3
"""
check_module_pages.py - prove that a pull request that grows a partial tractate
adds only what it says and leaves every page readers already have unchanged.

A partial tractate lists its pages one file each in modules/<id>/assets/pages/.
Two task types use this check (scripts/worker_task_types.json):

module-source-extension
  Stores the printed text and the outside witnesses of pages the reader does
  not list yet, with the tooling that needs them. No page is added to or taken
  from the reader, no stored file of the module is changed or removed, and the
  data of every page in the reader is the same value for value.

module-page-addition
  Adds finished pages to the reader, each complete in this pull request: page
  file, write-up with its Rashi English, English corrections, topic line,
  certificates and assurance record.
    - a page the reader already has is refused, whatever changed on it
    - every added page must validate as MEASURED here, with every topic
    - in a file the pages share (English corrections, topic lines,
      certificates) only rows of the added pages may be new, and every row
      that was there stays as it was
    - assurance files only for the added pages
    - a page needs its printed text and witnesses on the base branch already
    - a known finding may be listed only for an added page, and only when that
      exact row stands in verification/<id>/approved_page_findings.json on the
      base branch, the list the owner approved. A pull request cannot approve
      its own rows.

That learning_data.js, source_store.js, coverage.json and the page range in
module.json and manifest.js were built from these files is proved by
check:generated:<id>.

  python3 scripts/check_module_pages.py --type module-page-addition --module kiddushin --base origin/main

Tests: scripts/test_check_module_pages.py.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDITION = "module-page-addition"
EXTENSION = "module-source-extension"
TYPES = (ADDITION, EXTENSION)
APPROVED_LIST = "approved_page_findings.json"
FINDINGS_OPEN_TO_APPROVAL = ("rashi_lemma_exceptions.json",)
PAGE = re.compile(r"\d+[ab]")
LINE_ID = re.compile(r"(?:^|-)0*(\d+[ab])(?:-|$)")

READ_PAGES = """
const fs = require('fs'), vm = require('vm');
const ctx = {}; ctx.window = ctx; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(0, 'utf8') + ';this.__OUT = {i: DAF_INDEX, c: DAF_CONTENT};', ctx);
process.stdout.write(JSON.stringify(ctx.__OUT));
"""


class Tree:
    """The files of the merge-base and of the pull request."""

    def __init__(self, base: str, root: Path = ROOT):
        self.root = root
        self.mb = self._git("merge-base", base, "HEAD").strip()

    def _git(self, *args: str) -> str:
        r = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"git {' '.join(args)}: {r.stderr.strip()}")
        return r.stdout

    def changed(self) -> list:
        """(status, path) of every file that differs from the merge-base."""
        rows = self._git("diff", "--no-renames", "--name-status", self.mb).splitlines()
        return [tuple(r.split("\t", 1)) for r in rows if r.strip()]

    def base_files(self, folder: str) -> set:
        return set(self._git("ls-tree", "-r", "--name-only", self.mb, folder.rstrip("/") + "/").split("\n")) - {""}

    def base_text(self, path: str) -> str | None:
        r = subprocess.run(["git", "show", f"{self.mb}:{path}"], cwd=self.root, capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None

    def head_text(self, path: str) -> str | None:
        p = self.root / path
        return p.read_text(encoding="utf-8") if p.is_file() else None


def _json(text: str | None, empty):
    return json.loads(text) if text is not None else empty


def page_of(line_id: str) -> str | None:
    """kiddushin-044b-l41 -> 44b"""
    m = LINE_ID.search(str(line_id))
    return m.group(1) if m else None


def base_pages(tree: Tree, module: str) -> set:
    return {Path(p).stem for p in tree.base_files(f"modules/{module}/assets/pages") if p.endswith(".json")}


def grows_by_page(tree: Tree, module: str) -> bool:
    """The base branch holds the module's page folder. Before the first finished
    page lands it holds only a .gitkeep (Bava Kamma, 2026-12-24)."""
    return bool(tree.base_files(f"modules/{module}/assets/pages"))


def list_errors(path: str, old: list, new: list, daf_of, added: set) -> list:
    """Rows already there stay, in their order; new rows are for added pages."""
    errors = []
    dump = lambda r: json.dumps(r, sort_keys=True, ensure_ascii=False)  # noqa: E731
    was, now = [dump(r) for r in old], [dump(r) for r in new]
    if [r for r in now if r in set(was)] != was:
        errors.append(f"{path}: a row that was already there was changed, moved, repeated or removed")
    for r in new:
        if dump(r) not in set(was) and daf_of(r) not in added:
            errors.append(f"{path}: a new row is for {daf_of(r)}, not for a page this pull request adds")
    return errors


def dict_errors(path: str, old: dict, new: dict, daf_of, added: set) -> list:
    errors = [f"{path}: the entry of {k} was changed or removed" for k in old if new.get(k) != old[k]]
    errors += [f"{path}: the new entry {k} is for {daf_of(k, new[k])}, not for a page this pull request adds"
               for k in new if k not in old and daf_of(k, new[k]) not in added]
    return errors


def shared_file_errors(tree: Tree, module: str, added: set) -> list:
    errors = []
    corrections = f"modules/{module}/assets/en_corrections.json"
    topics = f"verification/{module}/daf_topics.json"
    registry = f"docs/reports/data/{module}-semantic-certifications.json"
    for path, key, check, daf_of, empty in (
            (corrections, "corrections", list_errors, lambda r: page_of(r.get("lineId", "")), []),
            (topics, "topics", dict_errors, lambda k, v: k, {}),
            (registry, "records", dict_errors, lambda k, v: v.get("daf") if page_of(k) == v.get("daf") else f"{k}?", {})):
        old, new = _json(tree.base_text(path), {}), _json(tree.head_text(path), {})
        if old == new:
            continue
        if old and {k: v for k, v in old.items() if k != key} != {k: v for k, v in new.items() if k != key}:
            errors.append(f"{path}: something other than its {key} changed")
        errors += check(path, old.get(key, empty), new.get(key, empty), daf_of, added)
    return errors


def approved_rows(tree_or_text, module: str) -> set:
    """The rows the owner approved, read from the base branch only."""
    text = tree_or_text if isinstance(tree_or_text, (str, type(None))) else \
        tree_or_text.base_text(f"verification/{module}/{APPROVED_LIST}")
    doc = _json(text, {})
    a = doc.get("approval") if isinstance(doc.get("approval"), dict) else {}
    if not re.fullmatch(r"cmsg_[0-9A-Za-z]{10,}", str(a.get("ownerDecision") or "")) or not a.get("date") or not a.get("answer"):
        return set()
    return {json.dumps(r, sort_keys=True, ensure_ascii=False) for r in doc.get("exceptions") or []}


def unapproved_growth(grown: dict, module: str, added: set, approved_text: str | None) -> dict:
    """What is left of a known-finding growth after the owner's approved rows
    for the pages this pull request adds."""
    ok = approved_rows(approved_text, module)
    left = {}
    for path, rows in grown.items():
        name = path.rsplit("/", 1)[-1]
        if path == f"verification/{module}/{name}" and name in FINDINGS_OPEN_TO_APPROVAL:
            rows = [r for r in rows if not (r in ok and page_of(json.loads(r).get("key", "").split("#")[0]) in added)]
        if rows:
            left[path] = rows
    return left


def page_data(text: str | None) -> dict:
    """{daf: (index entry, content)} of a built learning_data.js."""
    if text is None:
        return {}
    r = subprocess.run(["node", "-e", READ_PAGES], input=text, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"learning_data.js cannot be read: {r.stderr[-400:]}")
    doc = json.loads(r.stdout)
    index = {d["id"]: d for d in doc["i"]}
    return {d: (index.get(d), c) for d, c in doc["c"].items()}


def existing_page_errors(tree: Tree, module: str, before: set) -> list:
    path = f"modules/{module}/learning_data.js"
    old, new = page_data(tree.base_text(path)), page_data(tree.head_text(path))
    if not before <= set(old):
        return [f"{path}: the base branch lacks {sorted(before - set(old))}"]
    return [f"{path}: the data of {d}, a page readers already have, changed" for d in sorted(old) if new.get(d) != old[d]]


def assurance_errors(module: str, files: list, added: set) -> list:
    """Every added page is MEASURED with every topic, and no assurance file is
    for any other page. The same rules as a measured batch."""
    import measured_cert as mc
    import semantic_repair_scope_v2 as scope
    pages = []
    for daf in sorted(added, key=mc.daf_sort_key):
        try:
            ids = [s.get("id") for s in mc.learning_doc(module, daf).get("sugyot") or []]
        except OSError:
            return [f"{daf}: no write-up for this page"]
        pages.append({"module": module, "daf": daf, "sugyaIds": ids})
    return scope.measured_page_errors(files, pages)


def addition_errors(tree: Tree, module: str, targets: list, measured=assurance_errors) -> list:
    root = f"modules/{module}"
    pages_dir = f"{root}/assets/pages"
    before = base_pages(tree, module)
    head = {p.stem for p in (tree.root / pages_dir).glob("*.json")}
    added = head - before
    errors = []
    if not grows_by_page(tree, module):
        errors.append(f"{pages_dir}: no page folder on the base branch; this type only adds to a module that lists its pages there")
    if before - head:
        errors.append(f"pages removed from the reader: {sorted(before - head)}")
    if not added:
        errors.append("no page is added")
    if set(targets) != added:
        errors.append(f"the manifest names {sorted(targets)} but the pull request adds {sorted(added)}")
    learning = re.compile(re.escape(f"{root}/assets/learning/{module}/") + r"([^/]+)\.learning\.json")
    for status, path in tree.changed():
        m = re.fullmatch(re.escape(pages_dir) + r"/([^/]+)\.json", path) or learning.fullmatch(path)
        if m and (m.group(1) not in added or status != "A"):
            errors.append(f"{path}: belongs to a page readers already have or that this pull request does not add")
    stored = tree.base_files(f"{root}/assets") | tree.base_files(f"verification/{module}")
    for daf in sorted(added):
        for need in (f"{root}/assets/talmuddev/{daf}.json", f"{root}/assets/daftexts/{daf}.txt",
                     f"{root}/assets/tosafot/{daf}.json", f"{root}/assets/literal_en/{daf}.json",
                     f"verification/{module}/sefaria/{daf}.json", f"verification/{module}/sefaria-rashi/{daf}.json",
                     f"verification/{module}/sefaria-tosafot/{daf}.json"):
            if need not in stored:
                errors.append(f"{daf}: {need} is not on the base branch; the printed text of a page lands before the page")
    errors += shared_file_errors(tree, module, added)
    errors += existing_page_errors(tree, module, before)
    if added:
        errors += measured(module, [p for _, p in tree.changed()], added)
    return errors


def extension_errors(tree: Tree, module: str) -> list:
    root = f"modules/{module}"
    errors = []
    kept = (f"{root}/assets/", f"verification/{module}/sefaria")
    # The page list may move from code into files, but not change.
    page_files = base_pages(tree, module)
    reader = set(page_data(tree.base_text(f"{root}/learning_data.js")))
    now = {p.stem for p in (tree.root / root / "assets" / "pages").glob("*.json")}
    if now != reader:
        errors.append(f"the reader had {sorted(reader)} and the page files are {sorted(now)}; use {ADDITION} to add a page")
    if not reader and not grows_by_page(tree, module):
        errors.append(f"modules/{module} has no page on the base branch")
    for status, path in tree.changed():
        if path.endswith("/literal_en/progress.json"):
            continue  # which pages have been fetched
        if path.startswith(f"{root}/assets/pages/") and page_files:
            errors.append(f"{path}: the page files are already there")
        elif path.startswith(kept) and status != "A":
            errors.append(f"{path}: a stored file of the module was changed or removed")
        elif path.startswith(f"{root}/assets/learning/"):
            errors.append(f"{path}: a write-up is not part of the stored text; use {ADDITION}")
        elif path.startswith("modules/") and not path.startswith(root + "/"):
            errors.append(f"{path}: belongs to another module")
    return errors + existing_page_errors(tree, module, reader)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--type", required=True, choices=TYPES)
    ap.add_argument("--module", required=True)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--targets", default="", help=f"{ADDITION}: the pages the manifest names, comma separated")
    args = ap.parse_args()
    tree = Tree(args.base)
    if args.type == EXTENSION:
        errors = extension_errors(tree, args.module)
        ok = "every page readers already have is unchanged value for value; no page was added"
    else:
        targets = [t for t in args.targets.split(",") if t]
        errors = addition_errors(tree, args.module, targets)
        ok = f"{len(targets)} new page(s), each MEASURED; every page readers already have is unchanged value for value"
    for e in errors:
        print(f"  ERROR  {e}")
    print(f"{args.type} FAILED: {len(errors)} problem(s)" if errors else f"OK: {args.type}: {ok}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
