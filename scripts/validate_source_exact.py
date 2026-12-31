#!/usr/bin/env python3
"""Exact, complete, in-order check of every Gemara line against Sefaria.

This gate exists because the older source validators could not see a missing,
swapped, duplicated or truncated line, matched English by the first place its
Hebrew appears instead of by the line's own Sefaria reference, and stopped
reading a sugya when a string value held a stray bracket (pipeline review,
2026-12-11).

It reads the shipped data file (modules/<module>/learning_data.js) through
Node, so it sees exactly what the app sees, and compares it with the stored
Sefaria snapshot in verification/<module>/sefaria/<daf>.json (written only by
scripts/fetch_sefaria_snapshot.py). For every daf:

  * every Gemara line whose sefaria_ref names a segment of this daf must carry
    that segment's Hebrew and English exactly (after the normalizations below);
  * every Sefaria segment of the daf must be carried by exactly one such line,
    and the segments must appear in Sefaria's order;
  * any other line must be the page-end catchword: the last line of the daf,
    empty English, Hebrew equal to the opening word(s) of the next daf;
  * every owner-approved English correction must still name Sefaria's current
    English for its line.

Normalizations (and nothing else): HTML tags removed, Unicode NFC, Vilna line
breaks and runs of whitespace collapsed, typographic quotes folded to plain
quotes, and the section labels Sefaria adds at the head of a segment
(Hebrew "matni" / "gemara" headings, English "MISHNA:" / "GEMARA:" and the
section sign) removed. Bold markup is compared separately (--markup) because
it carries which English words are the literal translation.

Known differences that have not been fixed yet are listed, one by one with a
reason, in verification/<module>/source_exceptions.json. The gate fails on any
difference that is not listed, and on any listed exception that no longer
occurs, so the list can only shrink.

Usage:
  python3 scripts/validate_source_exact.py --module yoma
  python3 scripts/validate_source_exact.py --module yoma --data <file> --verbose
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from sefaria_shape import pair_problems  # noqa: E402
TITLES = {"yoma": "Yoma", "kiddushin": "Kiddushin", "bavakamma": "Bava_Kamma"}

DUMP_JS = r"""
const fs = require('fs'), vm = require('vm');
const ctx = {window: {}}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8') +
  ';this.__out = {index: DAF_INDEX, meta: TRACTATE_META, content: DAF_CONTENT};', ctx);
const o = ctx.__out, days = [];
for (const daf of Object.keys(o.content)) {
  const lines = [];
  for (const s of o.content[daf].sugyot || []) for (const l of s.lines || [])
    lines.push({id: l.id, ref: l.sefaria_ref, he: l.he, en: l.en, en_lit: l.en_lit ?? null, sugya: s.id});
  days.push({daf, lines});
}
const index = (o.index || []).map(d => typeof d === 'string' ? d : (d.id || d.daf));
process.stdout.write(JSON.stringify({index, days, corrections: o.meta.enCorrections || {}}));
"""

QUOTES = {"“": '"', "”": '"', "‘": "'", "’": "'", " ": " "}
NIKUD = re.compile(r"[֑-ׇ]")


def _base(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "")
    for a, b in QUOTES.items():
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def norm_he(s: str) -> str:
    # Headings (מתני׳ / גמ׳) are compared like any other word: stripping them on
    # both sides hid a heading added or dropped (re-review 2026-12-11).
    return _base(re.sub(r"<[^>]+>", "", s or ""))


def norm_en(s: str) -> str:
    return _base(re.sub(r"<[^>]+>", "", s or ""))


def markup(s: str) -> str:
    """English with the formatting the app shows kept, everything else normalized.

    The app shows <b> and <strong> as bold (bold marks the literal translation)
    and <i> and <em> as italic, so all four are compared (re-review 2026-12-11:
    only <b> was, and a <strong> around added words passed).
    """
    s = s or ""
    s = re.sub(r"<(/?)strong\b[^>]*>", r"<\1b>", s, flags=re.I)
    s = re.sub(r"<(/?)em\b[^>]*>", r"<\1i>", s, flags=re.I)
    s = re.sub(r"<(/?)(b|i)\b[^>]*>", lambda m: f"<{m.group(1)}{m.group(2).lower()}>", s, flags=re.I)
    s = re.sub(r"<(?!/?[bi]>)[^>]+>", "", s)
    # adjacent identical runs (</b><b>) render the same as one run
    s = re.sub(r"</([bi])>(\s*)<\1>", r"\2", s)
    return _base(s)


def letters(s: str) -> str:
    s = NIKUD.sub("", unicodedata.normalize("NFD", re.sub(r"<[^>]+>", "", s or "")))
    return re.sub(r"[^א-ת ]", "", re.sub(r"\s+", " ", s)).strip()


def literal_extractor(module: str):
    """The module's own en_lit extractor (bold parts of the Sefaria English).

    en_lit is checked against what this function makes of the Sefaria snapshot,
    so a stale, cut or hand-edited literal layer fails (pipeline review 2026-12-11).
    """
    import importlib.util
    p = REPO / "modules" / module / "scripts" / "fetch_literal_en.py"
    if not p.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"_lit_{module}", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.extract_literal


# Kinds that may be listed as known differences. Anything else (a missing
# segment, since the last one was added to Yoma 48a on 2026-12-27, a missing
# snapshot, a missing page, a stray or duplicated line, a stale correction) is
# never an accepted state.
EXCEPTABLE_KINDS = {"he-mismatch", "en-mismatch", "markup-mismatch"}


def full_daf_list(module: str):
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        from fetch_sefaria_snapshot import published_list
    except ImportError:
        return None
    return published_list(module)


def following_amud(daf: str) -> str:
    """42a -> 42b, 42b -> 43a."""
    n, side = int(daf[:-1]), daf[-1]
    return f"{n}b" if side == "a" else f"{n + 1}a"


def evidence(finding_key: str, data_by_id: dict, message: str) -> str:
    """A digest of the full value behind a finding.

    An exception binds to this digest, so a listed difference that changes into
    another wrong value is reported instead of staying silently accepted.
    """
    import hashlib
    rec = data_by_id.get(finding_key)
    payload = json.dumps(rec, ensure_ascii=False, sort_keys=True) if rec is not None else message
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def load_data(path: Path) -> dict:
    r = subprocess.run(["node", "-e", DUMP_JS, str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ERROR: could not load {path}:\n{r.stderr}")
    return json.loads(r.stdout)


def check(module: str, data: dict, snap_dir: Path, with_markup: bool) -> tuple[list, dict]:
    """Return (findings, stats). Each finding is (kind, key, message)."""
    title = TITLES[module]
    ref_re = re.compile(rf"^{title}\.(\d+[ab])\.(\d+)$")
    findings = []
    stats = {"daf": 0, "lines": 0, "segments": 0, "catchwords": 0, "en_lit": 0}
    extract = literal_extractor(module)
    order = [d["daf"] for d in data["days"]]
    # The tractate's full page list, independent of the data: a dropped daf
    # used to shrink the check silently (re-review 2026-12-11).
    expected = full_daf_list(module)
    if expected is not None and order != expected:
        findings.append(("page-set", module,
                         f"DAF_CONTENT does not hold the tractate's pages in order: missing "
                         f"{sorted(set(expected) - set(order))}, unexpected {sorted(set(order) - set(expected))}"))
    snaps = {}
    for daf in order:
        p = snap_dir / f"{daf}.json"
        if not p.exists():
            findings.append(("no-snapshot", daf, f"{daf}: no Sefaria snapshot at {p.relative_to(REPO)}"))
            continue
        snaps[daf] = json.loads(p.read_text(encoding="utf-8"))
        # The page's English is paired with its Hebrew by position, here and in
        # the builders, so a snapshot that lost a segment would agree with
        # itself (outside audit 2026-12-27, SRC2).
        for problem in pair_problems(snaps[daf].get("he"), snaps[daf].get("en")):
            findings.append(("snapshot-shape", daf, f"{daf}: stored Sefaria page cannot be paired: {problem}"))
    index = [d for d in data["index"] if d in set(order)]
    if index and index != order:
        findings.append(("index-order", module, "DAF_INDEX order differs from DAF_CONTENT order"))

    by_id = {}
    for pos, day in enumerate(data["days"]):
        daf = day["daf"]
        if daf not in snaps:
            continue
        stats["daf"] += 1
        snap = snaps[daf]
        n_seg = len(snap["he"])
        stats["segments"] += n_seg
        carried = []
        for i, line in enumerate(day["lines"]):
            stats["lines"] += 1
            by_id[line["id"]] = (daf, line)
            m = ref_re.match(line.get("ref") or "")
            if m and m.group(1) == daf and 1 <= int(m.group(2)) <= n_seg:
                k = int(m.group(2))
                carried.append((k, line["id"]))
                she, sen = snap["he"][k - 1], (snap["en"][k - 1] if k - 1 < len(snap["en"]) else "")
                if norm_he(line["he"]) != norm_he(she):
                    findings.append(("he-mismatch", line["id"],
                                     f"{line['id']} ({line['ref']}): Hebrew differs from Sefaria\n"
                                     f"      ours:    {norm_he(line['he'])[:220]}\n"
                                     f"      Sefaria: {norm_he(she)[:220]}"))
                if norm_en(line["en"]) != norm_en(sen):
                    a, b = norm_en(line["en"]), norm_en(sen)
                    what = "is empty" if not a else ("is cut short" if b.startswith(a) else "differs")
                    findings.append(("en-mismatch", line["id"],
                                     f"{line['id']} ({line['ref']}): English {what} against Sefaria\n"
                                     f"      ours:    {a[:220]}\n"
                                     f"      Sefaria: {b[:220]}"))
                elif with_markup and markup(line["en"]) != markup(sen):
                    findings.append(("markup-mismatch", line["id"],
                                     f"{line['id']} ({line['ref']}): bold markup differs from Sefaria"))
                if extract is not None:
                    want = " ".join(extract(sen).split())
                    have = " ".join((line.get("en_lit") or "").split())
                    if have != want:
                        findings.append(("en-lit-mismatch", line["id"],
                                         f"{line['id']} ({line['ref']}): en_lit is not the literal (bold) part "
                                         f"of the Sefaria English\n      ours:    {have[:220]}\n      expected: {want[:220]}"))
                    else:
                        stats["en_lit"] += 1
                continue
            # Not a segment of this daf: only the page-end catchword may be here.
            # The catchword is the first word(s) of the next amud as PRINTED, so it is
            # checked against the printed line list as well as Sefaria's text.
            # The last page of a partial tractate continues on an amud the module does
            # not carry; its stored snapshot (if there is one) still shows how it begins.
            # So does a page before a gap (Kiddushin, whose pages arrive in groups).
            nxt = following_amud(daf)
            beyond = snap_dir / f"{nxt}.json"
            if nxt not in snaps and beyond.exists():
                snaps[nxt] = json.loads(beyond.read_text(encoding="utf-8"))
            starts = []
            if nxt in snaps and snaps[nxt]["he"]:
                starts.append(letters(norm_he(snaps[nxt]["he"][0])))
            printed = REPO / "modules" / module / "assets" / "talmuddev" / f"{nxt}.json"
            if nxt and printed.exists():
                plines = json.loads(printed.read_text(encoding="utf-8")).get("lines") or []
                if plines:
                    starts.append(letters(plines[0]))
            ours = letters(line["he"])
            ok = (i == len(day["lines"]) - 1 and not (line.get("en") or "").strip() and ours
                  and any(st == ours or st.startswith(ours + " ") for st in starts))
            if ok and (line.get("en_lit") or "").strip():
                findings.append(("en-lit-mismatch", line["id"], f"{line['id']}: catchword carries en_lit"))
            # A catchword is no segment. Its reference is empty, the first segment of
            # the next amud (Yoma), or the number after this page's last segment
            # (Kiddushin and Bava Kamma, an internal number).
            if ok and (line.get("ref") or "") not in ("", f"{title}.{nxt}.1", f"{title}.{daf}.{n_seg + 1}"):
                findings.append(("catchword-ref", line["id"],
                                 f"{line['id']}: the page-end catchword names {line.get('ref')!r}, which is not where it comes from"))
            if ok:
                stats["catchwords"] += 1
            else:
                findings.append(("stray-line", line["id"],
                                 f"{line['id']} (ref {line.get('ref')!r}): not a segment of {daf} and not the "
                                 f"page-end catchword of {nxt}"))
        seen = {}
        for k, lid in carried:
            seen.setdefault(k, []).append(lid)
        for k in range(1, n_seg + 1):
            ref = f"{title}.{daf}.{k}"
            if k not in seen:
                findings.append(("missing-segment", ref,
                                 f"{ref}: Sefaria segment carried by no line: {norm_he(snap['he'][k - 1])[:120]}"))
            elif len(seen[k]) > 1:
                findings.append(("duplicate-segment", ref, f"{ref}: carried by {len(seen[k])} lines {seen[k]}"))
        ks = [k for k, _ in carried]
        if ks != sorted(ks):
            findings.append(("segment-order", daf, f"{daf}: segments out of Sefaria order: {ks}"))

    for lid, c in (data.get("corrections") or {}).items():
        # A plain line break that Sefaria's own English of the line has may stay:
        # the app shows every <br> as a space, in Sefaria's text and in ours.
        shown, plain_br = c.get("en") or "", r"<br\s*/?>"
        if len(re.findall(plain_br, shown)) <= len(re.findall(plain_br, c.get("sefariaEn") or "")):
            shown = re.sub(plain_br, " ", shown)
        bad_tags = [t for t in re.findall(r"<\s*/?\s*([A-Za-z!][^\s>/]*)", shown)
                    if t.lower() not in ("b", "i", "strong", "em")]
        if bad_tags:
            findings.append(("correction-markup", lid, f"{lid}: corrected English carries markup the app does not "
                                                       f"show as text formatting: {sorted(set(bad_tags))}"))
        if lid not in by_id:
            findings.append(("correction-orphan", lid, f"{lid}: English correction names no Gemara line"))
            continue
        daf, line = by_id[lid]
        m = ref_re.match(line.get("ref") or "")
        if not m or daf not in snaps:
            continue
        k = int(m.group(2))
        sen = snaps[daf]["en"][k - 1] if k - 1 < len(snaps[daf]["en"]) else ""
        if norm_en(c.get("sefariaEn")) != norm_en(sen):
            findings.append(("correction-stale", lid,
                             f"{lid}: correction's sefariaEn is not Sefaria's current English; review it again"))
    return findings, stats


def judge(findings, ev, exc, exc_path):
    """Return (unlisted findings, problems, listed) for one run."""
    listed = {}
    problems = []
    for e in exc.get("exceptions", []):
        key = (e.get("kind"), e.get("key"))
        if not e.get("reason") or not e.get("kind") or not e.get("key"):
            problems.append(f"exception {key}: kind, key and reason are all required")
        if e.get("kind") not in EXCEPTABLE_KINDS:
            problems.append(f"exception {key}: kind {e.get('kind')!r} can never be listed as known "
                            f"(allowed: {', '.join(sorted(EXCEPTABLE_KINDS))})")
        if key in listed:
            problems.append(f"exception {key}: listed twice")
        listed[key] = e
    found = {(k, key) for k, key, _ in findings}
    new = [f for f in findings if (f[0], f[1]) not in listed]
    stale = [key for key in listed if key not in found]
    for key in stale:
        problems.append(f"exception {key} no longer occurs; remove it from {exc_path}")
    for key, e in listed.items():
        if key in ev and e.get("evidence") != ev[key]:
            problems.append(f"exception {key}: the listed difference has changed (evidence {e.get('evidence')} "
                            f"is now {ev[key]}); review the new value before re-recording it")

    return new, problems, listed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--data", help="data file to check (default: the module's learning_data.js)")
    ap.add_argument("--snapshot", help="snapshot directory (default: verification/<module>/sefaria)")
    ap.add_argument("--exceptions", help="exceptions file (default: verification/<module>/source_exceptions.json)")
    ap.add_argument("--no-markup", action="store_true", help="skip the bold-markup comparison")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--write-evidence", action="store_true",
                    help="record the evidence digest of each listed exception (review the diff)")
    a = ap.parse_args()
    data_path = Path(a.data) if a.data else REPO / "modules" / a.module / "learning_data.js"
    snap_dir = Path(a.snapshot) if a.snapshot else REPO / "verification" / a.module / "sefaria"
    exc_path = Path(a.exceptions) if a.exceptions else REPO / "verification" / a.module / "source_exceptions.json"

    data = load_data(data_path)
    findings, stats = check(a.module, data, snap_dir, not a.no_markup)
    data_by_id = {l["id"]: l for d in data["days"] for l in d["lines"]}
    ev = {(k, key): evidence(key, data_by_id, msg) for k, key, msg in findings}
    exc = json.loads(exc_path.read_text(encoding="utf-8")) if exc_path.exists() else {"exceptions": []}
    if a.write_evidence:
        for e in exc.get("exceptions", []):
            if (e.get("kind"), e.get("key")) in ev:
                e["evidence"] = ev[(e["kind"], e["key"])]
        exc_path.write_text(json.dumps(exc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"evidence digests written to {exc_path.relative_to(REPO)}")
    new, problems, listed = judge(findings, ev, exc, exc_path)

    print(f"{a.module}: {stats['daf']} daf, {stats['lines']} Gemara lines, {stats['segments']} Sefaria segments, "
          f"{stats['catchwords']} page-end catchwords, {stats['en_lit']} en_lit values checked")
    print(f"  {len(findings)} difference(s) from Sefaria; {len(findings) - len(new)} listed as known, {len(new)} not listed")
    if a.verbose:
        for k, key, msg in findings:
            if (k, key) in listed:
                print(f"  KNOWN [{k}] {msg.splitlines()[0]}  ({listed[(k, key)]['reason']})")
    for k, key, msg in new:
        print(f"  ERROR [{k}] {msg}")
    for p in problems:
        print(f"  ERROR {p}")
    if new or problems:
        print("\nSOURCE EXACTNESS GATE FAILED")
        return 1
    print("\nOK: every Gemara line matches its own Sefaria segment, every segment is present once and in order "
          "(known differences listed in the exceptions file).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
