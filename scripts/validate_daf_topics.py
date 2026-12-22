#!/usr/bin/env python3
"""Daf topic line gate.

Each study page has one short topic line in DAF_INDEX (source_store.js). The
app shows it in the page list, in search and on the "continue" card. Until
2026-12-22 nothing checked these lines, and most Yoma lines named
subjects that are not on the page.

verification/<module>/daf_topics.json records, for every study page, the exact
topic line that was checked and a digest of the printed Gemara it was checked
against (assets/talmuddev/<daf>.json). The gate fails when:

  missing    a study page has no record, or a record has no study page
  topic      the live topic line is not the one that was checked
  hebrew     the printed Gemara changed after the check
  unchecked  the record does not carry a verdict of OK from a named check
  style      length, dashes, double quotes, abbreviations, final period

It cannot prove that a line is true. A person or a blind checker reads the
Hebrew and judges the line; the gate makes sure that no line ships without
that step and that none changes after it.

The digest covers the Hebrew and not the page's certified summary, because the
line is judged against the Hebrew. A repaired summary therefore does not void
it, and a topic line changes no semantic or source fingerprint.

Usage:
  validate_daf_topics.py --module yoma
  validate_daf_topics.py --all                every module in manifest.js
  validate_daf_topics.py --module yoma --packet OUT.json [--daf 2a 2b]
        items for a blind checker: the page, its topic line, the printed Hebrew
  validate_daf_topics.py --module yoma --record CHECK.json --check NAME
        write records for the pages CHECK.json rates OK
  validate_daf_topics.py --self-test
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r'\{ id: "(\d+[ab])",\s+perek: \d+, status: "(\w+)", topic: "((?:[^"\\]|\\.)*)"')
MIN_LEN, MAX_LEN = 60, 140
# "R." for Rabbi and the like; the app is for readers who do not know them.
ABBREVIATION = re.compile(r"\b(?:KG|HP|YK|R)\b\.?")


def daf_topics(source_text):
    """{daf: topic} for every study page in DAF_INDEX, in order."""
    start = source_text.index("const DAF_INDEX = [")
    block = source_text[start:source_text.index("\n];", start)]
    return {d: json.loads(f'"{t}"') for d, status, t in ROW.findall(block) if status != "title"}


def printed_lines(module_dir, daf):
    data = json.loads((module_dir / "assets/talmuddev" / f"{daf}.json").read_text(encoding="utf-8"))
    return [x if isinstance(x, str) else (x.get("he") or x.get("text") or "") for x in data["lines"]]


def digest(lines):
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:16]


def style_errors(topic):
    out = []
    if not MIN_LEN <= len(topic) <= MAX_LEN:
        out.append(f"{len(topic)} characters, must be {MIN_LEN} to {MAX_LEN}")
    if re.search("[\u2013\u2014]|--", topic):
        out.append("contains a dash")
    if '"' in topic:
        out.append("contains a double quote")
    if ABBREVIATION.search(topic):
        out.append("contains an abbreviation")
    if topic.endswith(".") or topic != topic.strip():
        out.append("ends with a period or has outer spaces")
    return out


def findings(topics, hebrew, records):
    """topics {daf: line}, hebrew {daf: digest}, records {daf: record}."""
    out = []
    for daf in records:
        if daf not in topics:
            out.append(("missing", daf, "a record without a study page"))
    for daf, topic in topics.items():
        out += [("style", daf, e) for e in style_errors(topic)]
        rec = records.get(daf)
        if not rec:
            out.append(("missing", daf, "no record: the topic line was never checked against the Hebrew"))
            continue
        if rec.get("topic") != topic:
            out.append(("topic", daf, "the live line is not the one that was checked"))
        if rec.get("hebrewDigest") != hebrew[daf]:
            out.append(("hebrew", daf, "the printed Gemara changed after the check"))
        if rec.get("verdict") != "OK" or not rec.get("check"):
            out.append(("unchecked", daf, "no OK verdict from a named check"))
    return out


def load(module):
    module_dir = ROOT / "modules" / module
    topics = daf_topics((module_dir / "source_store.js").read_text(encoding="utf-8"))
    path = ROOT / "verification" / module / "daf_topics.json"
    doc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"topics": {}}
    return module_dir, topics, path, doc


def run(module):
    module_dir, topics, _, doc = load(module)
    if not topics:
        print(f"ERROR: {module}: no study page found in DAF_INDEX")
        return 1
    hebrew = {d: digest(printed_lines(module_dir, d)) for d in topics}
    found = findings(topics, hebrew, doc["topics"])
    for kind, daf, text in found:
        print(f"  {kind:<9} {module} {daf}: {text}")
    print(f"{'FAIL' if found else 'OK'}: {module}, {len(topics)} topic lines, {len(found)} finding(s)")
    return 1 if found else 0


def published_modules():
    text = (ROOT / "manifest.js").read_text(encoding="utf-8")
    return re.findall(r"modules/([a-z0-9]+)/learning_data\.js", text)


def write_packet(module, out, only):
    module_dir, topics, _, _ = load(module)
    items = [{"daf": d, "topic": t, "hebrewLines": [f"{n}: {x}" for n, x in enumerate(printed_lines(module_dir, d), 1)]}
             for d, t in topics.items() if not only or d in only]
    Path(out).write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(items)} page(s) written to {out}")


def record(module, check_file, name):
    module_dir, topics, path, doc = load(module)
    checked = json.loads(Path(check_file).read_text(encoding="utf-8"))
    done = 0
    for daf, topic in topics.items():
        row = checked.get(daf)
        if not row or row.get("verdict") != "OK":
            continue
        if row.get("topic") != topic:
            print(f"  skipped {daf}: the checked line is not the live line")
            continue
        doc["topics"][daf] = {"topic": topic, "hebrewDigest": digest(printed_lines(module_dir, daf)),
                              "verdict": "OK", "check": name}
        done += 1
    doc["topics"] = {d: doc["topics"][d] for d in topics if d in doc["topics"]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{done} record(s) written to {path.relative_to(ROOT)}")


def self_test():
    line = "Which tithes bakers did not have to separate; the High Priests of the two Temples"
    src = ('const DAF_INDEX = [\n  { id: "1a",  perek: 1, status: "title", topic: "Title page" },\n'
           f'  {{ id: "9a",  perek: 1, status: "rich", topic: "{line}" }},\n];\n')
    topics = daf_topics(src)
    heb = {"9a": digest(["א", "ב"])}
    good = {"9a": {"topic": line, "hebrewDigest": heb["9a"], "verdict": "OK", "check": "c1"}}

    def kinds(t=topics, h=heb, r=good):
        return [k for k, _, _ in findings(t, h, r)]

    cases = [
        ("title pages are not study pages", list(topics) == ["9a"]),
        ("a checked line passes", kinds() == []),
        ("a page without a record fails", kinds(r={}) == ["missing"]),
        ("a record without a page fails", kinds(r={**good, "9b": good["9a"]}) == ["missing"]),
        ("a line edited after the check fails", kinds(t={"9a": line.replace("two", "three")}) == ["topic"]),
        ("Hebrew edited after the check fails", kinds(h={"9a": digest(["א", "ג"])}) == ["hebrew"]),
        ("a verdict other than OK fails", kinds(r={"9a": {**good["9a"], "verdict": "MINOR"}}) == ["unchecked"]),
        ("an unnamed check fails", kinds(r={"9a": {**good["9a"], "check": ""}}) == ["unchecked"]),
    ]
    for bad in ("Too short", line + " " + line, line + ".", line.replace("; ", " \u2014 "), line.replace("; ", " -- "),
                line.replace("High Priests", "KG"), line.replace("bakers", "R. Meir")):
        cases.append((f"style is refused: {bad[:40]}", style_errors(bad) != []))
    cases.append(("Rabbi and Rav are accepted", style_errors(line.replace("bakers", "Rabbi Meir and Rav")) == []))
    for name, ok in cases:
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
    failed = sum(not ok for _, ok in cases)
    print(f"{'FAIL' if failed else 'OK'}: {len(cases)} checks, {failed} failed")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--module")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--packet")
    ap.add_argument("--daf", nargs="*")
    ap.add_argument("--record")
    ap.add_argument("--check")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.all:
        return max([run(m) for m in published_modules()] or [1])
    if not a.module:
        ap.error("--module, --all or --self-test is required")
    if a.packet:
        return write_packet(a.module, a.packet, a.daf) or 0
    if a.record:
        if not a.check:
            ap.error("--record needs --check NAME")
        return record(a.module, a.record, a.check) or 0
    return run(a.module)


if __name__ == "__main__":
    sys.exit(main())
