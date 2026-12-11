#!/usr/bin/env python3
"""Planted-defect tests for validate_commentary_witness.py: a changed letter,
a deleted line, a swapped pair of lines and an extra word in the shipped Rashi
or Tosafot Hebrew must each change the recorded difference list."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_commentary_witness as w  # noqa: E402

failures = 0
for layer in ("rashi", "tosafot"):
    real = w.our_lines("yoma", layer)
    recorded = json.loads((w.REPO / "verification" / "yoma" / f"{layer}_differences.json").read_text(encoding="utf-8"))

    def run(mutate):
        data = copy.deepcopy(real)
        mutate(data)
        orig = w.our_lines
        w.our_lines = lambda module, lay, _d=data: _d
        try:
            diffs, *_ = w.differences("yoma", layer)
        finally:
            w.our_lines = orig
        return diffs

    def letter(d):
        d["20a"][9] = d["20a"][9].replace("ר", "ד", 1)

    def delete(d):
        del d["20a"][9]

    def swap(d):
        d["20a"][9], d["20a"][10] = d["20a"][10], d["20a"][9]

    def extra(d):
        d["20a"][9] = d["20a"][9] + " שלום"

    def bracket(d):
        d["20a"][9] = d["20a"][9] + " (שמות יב)"

    cases = [("unchanged", lambda d: None, False), ("one letter changed", letter, True),
             ("bracketed citation added", bracket, True),
             ("line deleted", delete, True), ("two lines swapped", swap, True), ("word added", extra, True)]
    for name, mutate, should_differ in cases:
        differs = run(mutate) != recorded["differences"]
        ok = differs == should_differ
        failures += 0 if ok else 1
        print(("  ok   " if ok else "  FAIL ") + f"{layer}: {name} " + ("is caught" if should_differ else "passes"))
if failures:
    print(f"\n{failures} test(s) FAILED")
    sys.exit(1)
print("\nOK: every planted change to the commentary Hebrew is caught")
