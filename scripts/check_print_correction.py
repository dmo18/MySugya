#!/usr/bin/env python3
"""
check_print_correction.py - prove that a print-correction pull request changed
the approved words and nothing else.

The approved words are listed in verification/<module>/print_corrections.json:
page, layer, line, the word before and after, and the owner's decision. The
list must already be on the base branch, unchanged, so a pull request cannot
approve its own corrections. The expected version of every content file is
built here from the base version and the list, and the pull request's file must
equal it:

  - assets/talmuddev/<daf>.json   the listed words in `rashi` or `lines`
  - assets/daftexts/<daf>.txt     the same words, for `lines`
  - assets/learning/.../<daf>.learning.json and the Rashi inventory
                                  the `he` copy of a listed Rashi line, and
                                  the listed helper English or link edits
  - verification/.../rashi_differences.json   a new or changed difference
                                  only on a listed Rashi line
  - assurance records             only the listed pages, each MEASURED

A corrected Gemara word changes the source of its topic, and the certification
ratchet then wants that topic certified in the same pull request. A page that
was never certified is therefore named in the list's `certifiedHere` and
brings its whole certification along: its write-up (summary, glossary, topics)
may change, but only as a page that is MEASURED here, and its certificates are
the only ones that may change. Its Hebrew and its Rashi rows stay under the
rules above.

A partial tractate stores the print of pages that readers do not have yet.
Such a page has no write-up and no inventory rows, so only its print files
change; it may not be added to the reader here.

Every listed correction must be made. Any other file is left to the task
type's file list. That learning_data.js was built from these files is proved
by check:generated:<module>.

  python3 scripts/check_print_correction.py --base origin/main [--module yoma]

Tests: scripts/test_print_correction.py.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ("rashi", "lines")
FOLLOW_FIELDS = ("en", "linkedGemaraLineIds")
WRITE_UP = ("summary", "glossary", "sugyot")
INVENTORY = "docs/reports/data/rashi-translation-quality-inventory.json"
ASSURANCE = "docs/reports/data/semantic-assurance"


def registry_path(module: str) -> str:
    return f"docs/reports/data/{module}-semantic-certifications.json"


def list_path(module: str) -> str:
    return f"verification/{module}/print_corrections.json"


def list_problems(doc) -> list:
    """What is wrong with the approved list itself."""
    if not isinstance(doc, dict):
        return ["the approved list is not a JSON object"]
    out = []
    a = doc.get("approval") if isinstance(doc.get("approval"), dict) else {}
    if not re.fullmatch(r"cmsg_[0-9A-Za-z]{10,}", str(a.get("ownerDecision") or "")) or not a.get("date") or not a.get("answer"):
        out.append("approval needs the owner's ownerDecision id, date and answer")
    if not doc.get("corrections"):
        out.append("the approved list has no corrections")
    for c in doc.get("corrections") or []:
        if not (re.fullmatch(r"\d+[ab]", str(c.get("daf"))) and c.get("layer") in LAYERS and isinstance(c.get("line"), int)
                and c.get("line") > 0 and c.get("before") and c.get("after") and c.get("before") != c.get("after")):
            out.append(f"bad correction {c}")
    pages = {c.get("daf") for c in doc.get("corrections") or []}
    for f in doc.get("follow") or []:
        if not (f.get("daf") in pages and isinstance(f.get("line"), int) and f.get("field") in FOLLOW_FIELDS
                and "before" in f and "after" in f and f.get("reason")):
            out.append(f"bad follow-up edit {f}")
    gemara = {c.get("daf") for c in doc.get("corrections") or [] if c.get("layer") == "lines"}
    for daf in doc.get("certifiedHere") or []:
        if daf not in gemara:
            out.append(f"certifiedHere: {daf} has no corrected Gemara word, so its certification lands on its own")
    return out


def replace_word(text: str, before: str, after: str) -> str:
    """Replace the one occurrence of a whole word or phrase."""
    edge = r"\u05d0-\u05ea\"'"
    rx = rf"(?<![{edge}]){re.escape(before)}(?![{edge}])"
    if len(re.findall(rx, text)) != 1:
        raise ValueError(f"{before!r} does not occur exactly once in {text!r}")
    return re.sub(rx, lambda m: after, text)


def of(rows, daf, **want):
    return [r for r in rows or [] if r["daf"] == daf and all(r.get(k) == v for k, v in want.items())]


def expected_print(base: dict, daf: str, doc: dict) -> dict:
    new = copy.deepcopy(base)
    for c in of(doc["corrections"], daf):
        new[c["layer"]][c["line"] - 1] = replace_word(new[c["layer"]][c["line"] - 1], c["before"], c["after"])
    return new


def expected_daftext(base: str, daf: str, before: dict, after: dict) -> str:
    """The page text with each changed Gemara line exchanged whole."""
    for a, b in zip(before["lines"], after["lines"]):
        if a != b:
            if base.count(a) != 1:
                raise ValueError(f"line {a!r} is not in the page text exactly once")
            base = base.replace(a, b)
    return base


def expected_rows(base: list, daf: str, doc: dict, he_required: bool) -> list:
    """rashiTranslations rows, or the inventory entries of one page."""
    new = copy.deepcopy(base)
    by_line = {}
    for r in new:
        by_line.setdefault(r.get("vilnaLine"), []).append(r)
    for c in of(doc["corrections"], daf, layer="rashi"):
        rows = by_line.get(c["line"], [])
        if len(rows) != 1:
            raise ValueError(f"{daf} Rashi {c['line']}: {len(rows)} rows")
        if "he" in rows[0] or he_required:
            rows[0]["he"] = replace_word(rows[0]["he"], c["before"], c["after"])
    for f in of(doc.get("follow"), daf):
        rows = by_line.get(f["line"], [])
        if len(rows) != 1 or rows[0].get(f["field"]) != f["before"]:
            raise ValueError(f"{daf} Rashi {f['line']}: {f['field']} is not the listed text on the base branch")
        rows[0][f["field"]] = copy.deepcopy(f["after"])
    return new


def check(module: str, changed: list, base, head, doc: dict, measured) -> list:
    """Errors. `base` and `head` return a file's text or None; `measured`
    returns the state of a page's assurance record."""
    lp = list_path(module)
    if base(lp) is None:
        return [f"{lp} is not on the base branch: the approved list lands first, in its own pull request"]
    if lp in changed or base(lp) != head(lp):
        return [f"{lp} may not change in the pull request that uses it"]
    errors = list_problems(doc)
    if errors:
        return errors
    root = f"modules/{module}/assets"
    pages = sorted({c["daf"] for c in doc["corrections"]})
    must = set()
    stored_only = set()  # stored pages that readers do not have yet
    certified = doc.get("certifiedHere") or []

    def compare(path, want):
        must.add(path)
        try:
            text = head(path)
            if (text if isinstance(want, str) else json.loads(text or "null")) != want:
                errors.append(f"{path}: is not the base version with exactly the approved changes")
        except ValueError as ex:
            errors.append(f"{path}: {ex}")

    for daf in pages:
        try:
            p = f"{root}/talmuddev/{daf}.json"
            old = json.loads(base(p))
            new = expected_print(old, daf, doc)
            compare(p, new)
            if of(doc["corrections"], daf, layer="lines"):
                t = f"{root}/daftexts/{daf}.txt"
                compare(t, expected_daftext(base(t), daf, old, new))
            lj = f"{root}/learning/{module}/{daf}.learning.json"
            if base(lj) is None and base(f"{root}/pages/{daf}.json") is None:
                # A stored page that is not in the reader yet has no write-up
                # to follow; it is measured on the corrected text later.
                if daf in certified or of(doc.get("follow"), daf):
                    errors.append(f"{daf}: is not in the reader, so it has nothing to certify or follow here")
                for q in (lj, f"{root}/pages/{daf}.json"):
                    if head(q) is not None:
                        errors.append(f"{q}: a page may not be added in a print correction")
                stored_only.add(daf)
                continue
            page = json.loads(base(lj))
            page["rashiTranslations"] = expected_rows(page["rashiTranslations"], daf, doc, he_required=False)
            if daf in certified:
                # The write-up is held to the MEASURED record below.
                now = json.loads(head(lj) or "{}")
                if [s.get("id") for s in now.get("sugyot") or []] != [s.get("id") for s in page.get("sugyot") or []]:
                    errors.append(f"{lj}: the topics of the page may not be added, removed or reordered here")
                page.update({k: now[k] for k in WRITE_UP if k in now})
            compare(lj, page)
        except (ValueError, IndexError, TypeError, KeyError) as ex:
            errors.append(f"{daf}: the approved change does not fit the base branch ({ex})")
    try:
        inv = json.loads(base(INVENTORY))
        for daf in pages:
            if daf in stored_only:
                continue
            at = [i for i, e in enumerate(inv["entries"]) if e["daf"] == daf]
            for i, row in zip(at, expected_rows([inv["entries"][i] for i in at], daf, doc, he_required=True)):
                inv["entries"][i] = row
        compare(INVENTORY, inv)
    except (ValueError, KeyError, TypeError) as ex:
        errors.append(f"{INVENTORY}: {ex}")

    # Any other page's content is refused here, whatever the file list allows.
    for p in changed:
        if p.startswith(root + "/") and p not in must:
            errors.append(f"{p}: not a file of an approved page")

    dp = f"verification/{module}/rashi_differences.json"
    if dp in changed:
        def rows(text):
            return {json.dumps(r, sort_keys=True, ensure_ascii=False) for r in json.loads(text)["differences"]}
        allowed = {f"{c['daf']}:L{c['line']}" for c in doc["corrections"] if c["layer"] == "rashi"}
        for r in sorted(rows(head(dp)) ^ rows(base(dp))):
            if not allowed & set(re.findall(r"\d+[ab]:L\d+", r)):
                errors.append(f"{dp}: difference outside the approved lines: {r[:160]}")

    rp = registry_path(module)
    if rp in changed:
        old, new = json.loads(base(rp) or "{}"), json.loads(head(rp) or "{}")
        if {k: v for k, v in old.items() if k != "records"} != {k: v for k, v in new.items() if k != "records"}:
            errors.append(f"{rp}: only certificates may change")
        a, b = old.get("records") or {}, new.get("records") or {}
        for sid in sorted(set(a) | set(b)):
            if a.get(sid) != b.get(sid) and any((r or {}).get("daf") not in certified for r in (a.get(sid) or b.get(sid), b.get(sid) or a.get(sid))):
                errors.append(f"{rp}: certificate of {sid}, which is not on a page certified here")

    remeasured = [*(doc.get("measuredAgain") or []), *certified]
    for p in changed:
        if not p.startswith(ASSURANCE + "/"):
            continue
        m = re.fullmatch(rf"{ASSURANCE}/{re.escape(module)}/(?:(?:ledgers/)?(\d+[ab])\.json|evidence/(\d+[ab])/[^/]+)", p)
        if not m or (m.group(1) or m.group(2)) not in remeasured:
            errors.append(f"{p}: assurance files are only for {', '.join(remeasured) or 'no page'}")
    for daf in remeasured:
        state = measured(daf)
        if state != "MEASURED":
            errors.append(f"{daf}: must be MEASURED on the corrected text in this pull request, and is {state}")
    return errors


def git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--module", default="yoma")
    o = ap.parse_args()
    mb = git("merge-base", o.base, "HEAD").stdout.strip()
    if not mb:
        print(f"PRINT CORRECTION CHECK FAILED: no merge base with {o.base}")
        return 1
    # Untracked files count too, so a local run sees what a commit would hold.
    changed = sorted(set((git("diff", "--name-only", mb).stdout + git("ls-files", "--others", "--exclude-standard").stdout).splitlines()))

    def base(path):
        r = git("show", f"{mb}:{path}")
        return r.stdout if r.returncode == 0 else None

    def head(path):
        return (ROOT / path).read_text(encoding="utf-8") if (ROOT / path).exists() else None

    def measured(daf):
        sys.path.insert(0, str(ROOT / "scripts"))
        import measured_cert as mc

        p = mc.assurance_dir(o.module) / f"{daf}.json"
        return mc.validate_record(o.module, json.loads(p.read_text(encoding="utf-8")))[0] if p.exists() else "missing"

    text = head(list_path(o.module))
    errors = check(o.module, changed, base, head, json.loads(text) if text else None, measured)
    if errors:
        print("PRINT CORRECTION CHECK FAILED:\n")
        for e in errors:
            print(f"  ERROR  {e}")
        return 1
    doc = json.loads(text)
    print(f"OK: {len(doc['corrections'])} approved corrections on {len({c['daf'] for c in doc['corrections']})} pages, "
          f"{len(doc.get('follow') or [])} listed follow-up edits, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
