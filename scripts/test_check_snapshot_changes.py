#!/usr/bin/env python3
"""Tests for check_snapshot_changes.py with a fake Sefaria."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_snapshot_changes as c  # noqa: E402

path = "verification/yoma/sefaria/39a.json"
stored = json.loads((c.REPO / path).read_text(encoding="utf-8"))
same = lambda title, daf: dict(stored)  # noqa: E731
edited = lambda title, daf: dict(stored, en=["something else"] + stored["en"][1:])  # noqa: E731
failures = 0
for name, changes, fetch, want_fail in (
    ("an unchanged snapshot passes", [("M", path)], same, False),
    ("a snapshot that differs from live Sefaria fails", [("M", path)], edited, True),
    ("a deleted snapshot fails", [("D", path)], same, True),
    ("a non-snapshot file is ignored", [("M", "verification/yoma/source_exceptions.json")], edited, False),
):
    got = bool(c.check(changes, fetch=fetch))
    ok = got == want_fail
    failures += 0 if ok else 1
    print(("  ok   " if ok else "  FAIL ") + name)
if failures:
    sys.exit(1)
print("OK: snapshot change gate")
