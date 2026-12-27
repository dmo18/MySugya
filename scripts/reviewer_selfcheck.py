#!/usr/bin/env python3
"""Self-check a blind reviewer runs on its own findings file before handing it in.

Copied into each reviewer's folder beside the packet (standalone: it imports
nothing from the repository, so the reviewer still opens no other file).

    python3 reviewer_selfcheck.py packet.json findings.json

It checks form only, never judgement:
  * every path names a field that exists in this packet, in the packet's own
    path scheme (sugyot[i].<field> with 0-based indexes; rashi[n] with the n
    shown in the rashi list, which starts at 1; segments[<id>]);
  * the English "quote" of a write-up or Rashi English finding is found in the
    value at one of its paths (this catches a Rashi path counted from 0
    instead of by n, which on 2026-12-16 voided a review that had found all
    three Rashi plants);
  * a finding on the shown Sefaria English quotes one unbroken piece of it
    that stands nowhere in the write-up or the Rashi English;
  * S1 and S2 findings carry Hebrew that is really on the cited lines;
  * `counts` covers every segment and every Rashi line of the packet;
  * a segmentEn finding of any severity quotes the Hebrew of its own segment.

The lead runs the same path checks again (`measured_cert.py check-findings`)
and the authoritative Hebrew check. A form problem is the reviewer's to fix
before hand-in; the lead never edits a findings file.
"""
from __future__ import annotations

import json
import re
import sys
from typing import Any, Dict, List, Optional

_NIKUD = re.compile(r"[֑-ׇ]")
_NON_HEB = re.compile(r"[^א-ת ]")
QUOTE_LAYERS = ("writeup", "rashiEn")


def heb_norm(text: str) -> str:
    text = _NIKUD.sub("", text or "")
    text = text.replace("־", " ").replace("-", " ").replace("\n", " ")
    text = _NON_HEB.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def en_norm(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"[‘’“”'\"`]", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip(" .,;:")


def canonical_path(p: str) -> str:
    p = re.sub(r"\s+", "", p)
    p = re.sub(r"^writeup\.", "", p)
    return re.sub(r"^(sugyot\[\d+\])\.authored\.", r"\1.", p)


def _walk(cur: Any, path: str) -> Any:
    for tok in re.findall(r"[^.\[\]]+", path):
        if isinstance(cur, list):
            cur = cur[int(tok)]
        else:
            cur = cur[tok]
    return cur


def resolve(packet: Dict[str, Any], path: str) -> Any:
    """The packet value a findings path names. Raises LookupError when none."""
    p = canonical_path(path)
    try:
        if p == "summary":
            return packet["writeup"]["summary"]
        m = re.fullmatch(r"glossary\[(\d+)\](?:\.(.+))?", p)
        if m:
            g = packet["writeup"]["glossary"][int(m.group(1))]
            return _walk(g, m.group(2)) if m.group(2) else g
        m = re.fullmatch(r"sugyot\[(\d+)\]\.(.+)", p)
        if m:
            topic = packet["writeup"]["sugyot"][int(m.group(1))]
            try:
                return _walk(topic["authored"], m.group(2))
            except (KeyError, IndexError, ValueError, TypeError):
                # lineRange and the topic id sit beside the authored fields.
                return _walk(topic, m.group(2))
        m = re.fullmatch(r"sugyot\[(\d+)\]", p)
        if m:
            return packet["writeup"]["sugyot"][int(m.group(1))]["authored"]
        m = re.fullmatch(r"rashi\[(\d+)\]\.(en|links)", p)
        if m:
            n = int(m.group(1))
            r = next((x for x in packet["rashi"] if x.get("n") == n), None)
            if r is None:
                raise LookupError(f"no Rashi entry with n={n}")
            return r["en"] if m.group(2) == "en" else r.get("linkedGemaraLineIds")
        m = re.fullmatch(r"segments\[([^\]]+)\]\.(en|layout)", p)
        if m:
            s = next((x for x in packet["segments"] if x.get("id") == m.group(1)), None)
            if s is None:
                raise LookupError(f"no segment {m.group(1)}")
            return s.get("enShown") if m.group(2) == "en" else s.get("he")
    except (KeyError, IndexError, ValueError, TypeError) as e:
        raise LookupError(f"path does not exist in the packet ({e.__class__.__name__})")
    raise LookupError("path is not in the packet's path scheme")


def _strings(v: Any) -> List[str]:
    if isinstance(v, str):
        return [v]
    if isinstance(v, list):
        return [s for x in v for s in _strings(x)]
    if isinstance(v, dict):
        return [s for x in v.values() for s in _strings(x)]
    return []


def path_problems(packet: Dict[str, Any], findings_doc: Dict[str, Any]) -> List[str]:
    problems: List[str] = []
    for f in findings_doc.get("findings") or []:
        if not isinstance(f, dict):
            continue
        fid = f.get("id")
        values: List[str] = []
        for p in f.get("paths") or []:
            try:
                values.extend(_strings(resolve(packet, str(p))))
            except LookupError as e:
                problems.append(f"{fid}: path {p!r}: {e}")
        # A quote may join pieces with an ellipsis or wrap them in labels; one
        # piece of eight or more characters standing at a path is enough.
        pieces = [en_norm(x) for x in re.split(r"\.\.\.|\u2026|[\"()\[\]{}]|\bspeaker\b:?", f.get("quote") or "")]
        pieces = [x for x in pieces if len(x) >= 8]
        hay = [en_norm(v) for v in values]
        if f.get("layer") in QUOTE_LAYERS and pieces and hay \
                and not any(x in v for x in pieces for v in hay):
            problems.append(f"{fid}: the quoted English is not in the value at any of its paths "
                            "(Rashi paths use the n shown in the rashi list, starting at 1; "
                            "sugyot and glossary indexes start at 0)")
    return problems


def owner_quote_problem(packet: Dict[str, Any], f: Dict[str, Any]) -> Optional[str]:
    """The record accepts a finding on Sefaria's English as the owner's layer
    only when its quote is one unbroken piece of the shown English that is
    nowhere in the write-up or the Rashi English. On 75b and 78a (2026-12-22)
    two true flags quoted "The Gemara asks: ... The Gemara explains:" and
    "Ashi", failed that test, and each page had to be measured again."""
    if f.get("layer") != "segmentEn":
        return None

    def plain(text: Any) -> str:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(text or ""))).strip().lower()

    quote = plain(f.get("quote"))
    shown: List[str] = []
    for p in f.get("paths") or []:
        try:
            shown.extend(plain(v) for v in _strings(resolve(packet, str(p))))
        except LookupError:
            return None  # reported by path_problems
    if len(quote) < 8 or not any(quote in v for v in shown):
        return ("quote one unbroken piece of the shown English, 8 characters or more, copied exactly "
                "(no '...'); add the words around it when the wrong part is short")
    elsewhere = _strings(packet.get("writeup")) + [r.get("en") for r in packet.get("rashi") or [] if isinstance(r, dict)]
    if any(quote in plain(v) for v in elsewhere):
        return "the quoted English also stands in the write-up or the Rashi English; quote a longer piece of the segment"
    return None


def hebrew_problem(packet: Dict[str, Any], hebrew: Any) -> Optional[str]:
    if not isinstance(hebrew, dict):
        return "hebrew must be an object {src, lines, quote}"
    src, lines, quote = hebrew.get("src"), hebrew.get("lines"), hebrew.get("quote")
    if isinstance(lines, list) and len(lines) == 1:
        lines = lines[0]
    q = heb_norm(quote if isinstance(quote, str) else "")
    if not q:
        return "hebrew.quote has no Hebrew letters"
    if src == "s":
        seg = next((s for s in packet["segments"] if s["id"] == lines), None)
        if seg is None:
            return f"unknown segment id {lines!r}"
        hay = heb_norm(seg["he"])
    elif src in ("g", "r", "p"):
        if isinstance(lines, int):
            lines = [lines, lines]
        if not (isinstance(lines, list) and len(lines) == 2 and all(isinstance(x, int) for x in lines)):
            return "hebrew.lines must be one line number or [first, last] (two numbers, not a list of lines)"
        pool = {"g": packet["vilnaLines"], "r": packet["rashi"],
                "p": (packet.get("context") or {}).get("previousAmudLines") or []}[src]
        hay = heb_norm(" ".join(x.get("he") or "" for x in pool[lines[0] - 1: lines[1]]))
    else:
        return "hebrew.src must be g, r, s or p"
    if q not in hay:
        return f"quoted Hebrew is not on the cited lines ({src} {lines}); copy it exactly from those lines"
    if f" {q} " not in f" {hay} ":
        return f"quoted Hebrew starts or ends inside a word ({src} {lines}); copy whole words, with their prefixes"
    if len(q.split(" ")) < 2 and len(q) < 4 and q != hay:
        return "hebrew.quote is too short to identify a place on the page; quote two words or more"
    return None


def coverage_problems(packet: Dict[str, Any], doc: Dict[str, Any]) -> List[str]:
    """`counts` must match the packet. On 52 measured pages one final review
    reported fewer segments than its packet held, and nobody could tell a slip
    in counting from a line not read (outside audit 2026-12-27, V1)."""
    counts = doc.get("counts") if isinstance(doc.get("counts"), dict) else {}
    out = []
    for key, rows in (("segmentsChecked", "segments"), ("rashiLinesChecked", "rashi")):
        have, want = counts.get(key), len(packet.get(rows) or [])
        if type(have) is not int or have != want:
            out.append(f"counts.{key} is {have!r}, but the packet has {want} {rows} entries. Go back to any you did not "
                       "read, then write the number you read. All of them must be read, also a line with no English")
    return out


def segment_hebrew_problem(f: Dict[str, Any]) -> Optional[str]:
    """A finding on the shown Sefaria English, S3 included, quotes the Hebrew of
    its own segment (src "s"). With another line's or Rashi's Hebrew the record
    cannot place it in the owner's layer, and the page needs another review
    round (Yoma 51a to 60b, 2026-12-22, seven pages). What another line or
    Rashi proves belongs in "problem"."""
    if f.get("layer") != "segmentEn":
        return None
    ids = [m.group(1) for m in (re.fullmatch(r"segments\[(.+?)\]\.en", canonical_path(str(p)))
                                for p in f.get("paths") or []) if m]
    heb = f.get("hebrew")
    if isinstance(heb, dict) and heb.get("src") == "s" and heb.get("lines") in ids:
        return None
    return ('a finding on the shown Sefaria English quotes the Hebrew of its own segment: '
            '{"src": "s", "lines": "<that segment id>", "quote": ...}')


def main(argv: List[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    packet = json.load(open(argv[1], encoding="utf-8"))
    doc = json.load(open(argv[2], encoding="utf-8"))
    problems = path_problems(packet, doc) + coverage_problems(packet, doc)
    for f in doc.get("findings") or []:
        if isinstance(f, dict):
            err = owner_quote_problem(packet, f)
            if err:
                problems.append(f"{f.get('id')}: {err}")
        if isinstance(f, dict) and f.get("severity") in ("S1", "S2"):
            err = hebrew_problem(packet, f.get("hebrew"))
            if err:
                problems.append(f"{f.get('id')}: {err}")
        err = segment_hebrew_problem(f) if isinstance(f, dict) else None
        if err:
            problems.append(f"{f.get('id')}: {err}")
    for p in problems:
        print("FIX:", p)
    print("OK: form checks pass" if not problems else f"{len(problems)} form problem(s); fix them and run again")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
