#!/usr/bin/env python3
"""Structure gate: page set, printed-line coordinates, topic ranges and Rashi numbering.

Written after the 2026-12-11 pipeline review, which proved that the build could
drop a whole daf silently, that wrong printed-line labels and uncovered printed
lines reached readers with no gate failing (the line-break audit was report
only and not in CI), that topic line ranges were copied without any check, and
that the page-end Rashi catchword lint matched only one wording.

Checks, all against the shipped learning_data.js read through Node and the
printed line list in modules/<module>/assets/talmuddev/<daf>.json:

  page-set           DAF_CONTENT, DAF_INDEX (study pages), the learning files and
                     the source store hold exactly the same daf, in order
  label              each Gemara segment's vilna_line is the printed line its first
                     word is on (scripts/vilna_break_audit.py alignment)
  break              each segment's internal line breaks fall where the printed
                     lines break
  align              places where the alignment itself is ambiguous
  uncovered-line     a printed line (other than the page-end catchword row) that no
                     segment covers
  catchword-row      the printed catchword row at the foot of the page has no segment
  range              a topic's lineRange: startVilnaLine must equal its first line's
                     vilna_line, and endVilnaLine must lie between its last line's
                     first and last printed row
  rashi-numbering    Rashi entries numbered 1..N with N = printed Rashi lines, and
                     every link names a Gemara line on the same daf
  catchword-wording  the helper English on the one-word Rashi catchword (the first
                     word of the next amud's Rashi) must not claim the comment is cut
                     off or continues when the previous Rashi line ends with ':' (the previous
                     comment is complete)

Known findings that are not fixed yet are listed one by one in
verification/<module>/structure_exceptions.json. The gate fails on anything not
listed and on any listed finding that no longer occurs, so the list only
shrinks.

Usage:
  python3 scripts/validate_structure_exact.py --module yoma [--verbose]
  python3 scripts/validate_structure_exact.py --module yoma --write-exceptions "<reason>"
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import vilna_break_audit as vba  # noqa: E402

DUMP_JS = r"""
const fs = require('fs'), vm = require('vm');
const ctx = {window: {}}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8') +
  ';this.__o = {index: DAF_INDEX, content: DAF_CONTENT};', ctx);
const o = ctx.__o, days = [];
for (const daf of Object.keys(o.content)) {
  const d = o.content[daf];
  days.push({daf,
    sugyot: (d.sugyot || []).map(s => ({id: s.id, lineRange: s.lineRange,
      lines: (s.lines || []).map(l => ({id: l.id, he: l.he, vl: l.vilna_line}))})),
    rashi: (d.rashiLines || []).map(r => ({id: r.id, vl: r.vilnaLine, he: r.he, en: r.en,
      links: r.linkedGemaraLineIds || []}))});
}
const index = (o.index || []).filter(e => e.status !== 'title').map(e => e.id);
process.stdout.write(JSON.stringify({index, days}));
"""

# Wording that says the comment is cut off or continues. On the printed catchword
# the previous Rashi comment is complete; the catchword only repeats the first
# word of the next amud's Rashi (docs/certification-standard.md, precedent P1).
CUT_OFF = re.compile(
    r"break(s)? off|cut off|continues|continued|is completed|truncated|mid-word|mid-sentence|"
    r"breaks here|the comment .* (on|onto) (the )?next|carries over|runs over",
    re.I)


def load(path: Path) -> dict:
    r = subprocess.run(["node", "-e", DUMP_JS, str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ERROR: cannot read {path}:\n{r.stderr[-600:]}")
    return json.loads(r.stdout)


TAG = re.compile(r"<\s*/?\s*[A-Za-z!]")


def authored_markup(paths) -> list:
    """authored-markup findings: HTML in the learning files.

    The learning files are our own writing (summaries, hints, rulings, Rashi
    helper English); none of it may carry HTML. The renderer was the only
    defence (re-review 2026-12-11).
    """
    out = []

    def walk(o, path, fname):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{path}.{k}", fname)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}]", fname)
        elif isinstance(o, str) and TAG.search(o):
            out.append(("authored-markup", f"{fname}{path}", f"{fname}{path}: HTML markup in authored text: {o[:120]!r}"))

    for p in paths:
        walk(json.loads(Path(p).read_text(encoding="utf-8")), "", Path(p).name)
    return out


def rows(he: str) -> int:
    return he.count("\n") + 1


def check(module: str, data: dict) -> list:
    findings = []
    mod = REPO / "modules" / module
    order = [d["daf"] for d in data["days"]]

    # page-set
    learn = sorted((p.name.split(".")[0] for p in (mod / "assets" / "learning" / module).glob("*.learning.json")),
                   key=lambda d: (int(d[:-1]), d[-1]))
    store = re.findall(rf"^\s*// {module.upper()} (\S+)",
                       (mod / "source_store.js").read_text(encoding="utf-8"), re.M)
    sys.path.insert(0, str(REPO / "scripts"))
    from fetch_sefaria_snapshot import published_list
    try:
        full = published_list(module)
    except KeyError:
        full = order
    for name, other in (("tractate page list", full), ("DAF_INDEX", data["index"]), ("learning files", learn),
                        ("source store", store)):
        if other != order:
            missing = sorted(set(other) - set(order))
            extra = sorted(set(order) - set(other))
            findings.append(("page-set", name,
                             f"DAF_CONTENT and {name} differ: only in {name}: {missing}; only in DAF_CONTENT: {extra}"
                             + ("" if missing or extra else " (order differs)")))

    findings += authored_markup(sorted((mod / "assets" / "learning" / module).glob("*.learning.json")))

    settled = vba.load_settled(module)
    for day in data["days"]:
        daf = day["daf"]
        pf = mod / "assets" / "talmuddev" / f"{daf}.json"
        printed_doc = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}
        printed = printed_doc.get("lines") or []
        segs = [{"id": l["id"], "he": l["he"], "vl": l["vl"]} for s in day["sugyot"] for l in s["lines"]]

        # label / break / align (word alignment with the printed line list)
        if printed:
            changes, flags = vba.audit_daf(daf, segs, printed, breaks_despite_label=True, settled=settled)
            for kind, msg in flags:
                if kind == "STARTLABEL":
                    lid = msg.split(" ")[0]
                    findings.append(("label", lid, f"{daf}: {msg}"))
                else:
                    findings.append(("align", f"{daf}:{kind}:{msg[:60]}", f"{daf}: {kind}: {msg}"))
            for s, _new, notes in changes:
                findings.append(("break", s["id"], f"{daf}: {s['id']} line breaks differ from the print: {'; '.join(notes)}"))

            # coverage of printed lines
            covered = set()
            for s in segs:
                covered.update(range(s["vl"], s["vl"] + rows(s["he"])))
            n = len(printed)
            for k in range(1, n + 1):
                if k in covered:
                    continue
                last_is_catchword = k == n and len(vba.letters(" ".join(printed[-1].split())).split()) <= 2
                if last_is_catchword:
                    findings.append(("catchword-row", daf, f"{daf}: printed catchword row {k} ('{printed[-1]}') has no segment"))
                else:
                    findings.append(("uncovered-line", f"{daf}:{k}", f"{daf}: printed line {k} ('{printed[k - 1]}') is covered by no segment"))
            beyond = sorted(k for k in covered if k > n)
            if beyond:
                findings.append(("uncovered-line", f"{daf}:beyond", f"{daf}: segments claim printed lines {beyond} past the page's {n}"))

        # topic ranges
        for s in day["sugyot"]:
            if not s["lines"]:
                findings.append(("range", s["id"], f"{s['id']}: topic has no lines"))
                continue
            r = s.get("lineRange") or {}
            first, last = s["lines"][0], s["lines"][-1]
            lo, hi = last["vl"], last["vl"] + rows(last["he"]) - 1
            if r.get("startVilnaLine") != first["vl"] or not (lo - 1 <= (r.get("endVilnaLine") or -99) <= hi):
                findings.append(("range", s["id"],
                                 f"{s['id']}: lineRange {r.get('startVilnaLine')}-{r.get('endVilnaLine')} does not fit its lines "
                                 f"(first line starts {first['vl']}, last line spans {lo}-{hi})"))
            if r.get("startLineId") != first["id"] or r.get("endLineId") != last["id"]:
                findings.append(("range", s["id"] + ":ids", f"{s['id']}: lineRange line ids do not name its first and last line"))

        # Rashi numbering and links
        raw = [l for l in (printed_doc.get("rashi") or []) if l and l.strip()]
        nums = [r["vl"] for r in day["rashi"]]
        if nums != list(range(1, len(raw) + 1)):
            findings.append(("rashi-numbering", daf, f"{daf}: Rashi entries numbered {nums[:5]}... ({len(nums)}) but the print has {len(raw)} Rashi lines"))
        for r, he in zip(day["rashi"], raw):
            if r["he"] != he:
                findings.append(("rashi-numbering", r["id"], f"{r['id']}: Hebrew is not printed Rashi line {r['vl']}"))
        ids = {l["id"] for l in segs}
        for r in day["rashi"]:
            bad = [x for x in r["links"] if x not in ids]
            if bad:
                findings.append(("rashi-numbering", r["id"] + ":links", f"{r['id']}: links {bad} name no Gemara line on {daf}"))

        # catchword wording
        if day["rashi"]:
            tail = day["rashi"][-1]
            prev_done = len(day["rashi"]) > 1 and day["rashi"][-2]["he"].rstrip().endswith(":")
            if len(vba.letters(tail["he"]).split()) == 1 and prev_done and CUT_OFF.search(tail["en"] or ""):
                findings.append(("catchword-wording", tail["id"],
                                 f"{tail['id']}: catchword English says the comment is cut off or continues: {tail['en']}"))
    return findings


# A page missing from the data, the index, the learning files or the source
# store is never an accepted state.
NEVER_LISTED = {"page-set", "authored-markup"}


def judge(findings: list, exc: dict) -> tuple[list, list]:
    """Return (unlisted findings, problems).

    An exception binds to the exact finding text it was listed with, so a listed
    item that changes into another wrong value (a line range that moves again,
    a label that shifts further) is reported, not silently accepted
    (re-review 2026-12-11).
    """
    problems, listed = [], {}
    for e in exc.get("exceptions", []):
        key = (e.get("kind"), e.get("key"))
        if not e.get("reason") or not e.get("finding"):
            problems.append(f"exception {key}: finding and reason are required")
        if e.get("kind") in NEVER_LISTED:
            problems.append(f"exception {key}: kind {e.get('kind')!r} can never be listed as known")
        if key in listed:
            problems.append(f"exception {key}: listed twice")
        listed[key] = e
    current = {(k, key): msg for k, key, msg in findings}
    new = [f for f in findings if (f[0], f[1]) not in listed]
    for key, e in listed.items():
        if key not in current:
            problems.append(f"exception {key} no longer occurs; remove it from the exceptions file")
        elif e.get("finding") != current[key]:
            problems.append(f"exception {key}: the listed finding has changed; listed: {e.get('finding')!r}; "
                            f"now: {current[key]!r}")
    return new, problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--data")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--write-exceptions", metavar="REASON",
                    help="record every current finding as a known exception with this reason (initial listing only)")
    a = ap.parse_args()
    data = load(Path(a.data) if a.data else REPO / "modules" / a.module / "learning_data.js")
    findings = check(a.module, data)
    exc_path = REPO / "verification" / a.module / "structure_exceptions.json"
    if a.write_exceptions:
        exc_path.parent.mkdir(parents=True, exist_ok=True)
        exc_path.write_text(json.dumps({
            "_comment": ("Known structure findings not fixed yet (validate_structure_exact.py). The gate fails on any "
                         "finding not listed and on any listed entry that no longer occurs, so this list only shrinks. "
                         "Remove an entry in the PR that fixes it."),
            "exceptions": [{"kind": k, "key": key, "finding": msg, "reason": a.write_exceptions} for k, key, msg in findings],
        }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"recorded {len(findings)} finding(s)")
        return 0
    exc = json.loads(exc_path.read_text(encoding="utf-8")) if exc_path.exists() else {"exceptions": []}
    new, problems = judge(findings, exc)
    by_kind = {}
    for k, _, _ in findings:
        by_kind[k] = by_kind.get(k, 0) + 1
    print(f"{a.module}: {len(data['days'])} daf; {len(findings)} structure finding(s) "
          f"({', '.join(f'{k} {v}' for k, v in sorted(by_kind.items())) or 'none'}); {len(new)} not listed")
    if a.verbose:
        for k, key, msg in findings:
            print(f"  {'NEW  ' if (k, key, msg) in new else 'KNOWN'} [{k}] {msg}")
    for k, key, msg in new:
        print(f"  ERROR [{k}] {msg}")
    for p in problems:
        print(f"  ERROR {p}")
    if new or problems:
        print("\nSTRUCTURE GATE FAILED")
        return 1
    print("\nOK: page set, printed-line coordinates, topic ranges and Rashi numbering hold (known findings listed).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
