#!/usr/bin/env python3
"""Shape rules for Sefaria responses and the snapshots made from them.

A page's English is paired with its Hebrew by position, so one English segment
lost in the middle of a page would put every later translation beside the wrong
Hebrew (outside audit of 2026-12-27, SRC2 and SRC3). The rule: every Hebrew
segment has English of its own, except the Hadran that closes a chapter, which
Sefaria leaves empty, or leaves off when it is the last segment of the page.

An exchange of two translations keeps the shape. Against that stand the
comparison with live Sefaria on every pull request that changes a snapshot
(check_snapshot_changes.py) and the reading of both languages in every review.
"""
from __future__ import annotations

import re

_MARKS = re.compile(r"<[^>]+>|[\u0591-\u05c7]")


def is_hadran(he: str) -> bool:
    """A chapter's closing line, spelled with or without vowels, once with a yod."""
    return re.match(r"\s*הדרן על[י]?ך", _MARKS.sub("", he or "")) is not None


def pair_problems(he, en) -> list[str]:
    """Why these Hebrew and English segments cannot be paired by position."""
    if not isinstance(he, list) or not isinstance(en, list) or not he:
        return ["no list of Hebrew segments, or no list of English segments"]
    out = []
    for what, rows in (("Hebrew", he), ("English", en)):
        bad = [i for i, x in enumerate(rows, 1) if not isinstance(x, str)]
        if bad:
            out.append(f"{what} segment(s) {bad} are not text")
    if out:
        return out
    blank = [i for i, x in enumerate(he, 1) if not x.strip()]
    if blank:
        out.append(f"Hebrew segment(s) {blank} are empty")
    if len(en) > len(he) or (len(en) < len(he) and not (len(en) == len(he) - 1 and is_hadran(he[-1]))):
        out.append(f"{len(he)} Hebrew segments but {len(en)} English ones")
    else:
        gaps = [i for i, x in enumerate(en, 1) if not x.strip() and not is_hadran(he[i - 1])]
        if gaps:
            out.append(f"segment(s) {gaps} have no English")
    return out


def response_problems(j, title: str, daf: str) -> list[str]:
    """Why a Sefaria answer is not the page that was asked for."""
    if not isinstance(j, dict):
        return ["the answer is not an object"]
    if j.get("error"):
        return [f"Sefaria answered with an error: {j['error']}"]
    want = f"{title.replace('_', ' ')} {daf}"
    got = str(j.get("sectionRef") or j.get("ref") or "")
    if got != want:
        return [f"asked for {want}, got {got or 'no page name'}"]
    return []
