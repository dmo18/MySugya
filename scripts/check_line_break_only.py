#!/usr/bin/env python3
"""
check_line_break_only.py - prove that a change to a module's source_store.js
moved printed-line breaks and nothing else.

Compares the file at the merge base with the working copy. The change passes
only when both files have the same number of physical lines, every line that
differs is a Hebrew (`he:`) field line, and the two versions of that line are
identical once every break (the two characters backslash n) and every single
space between words are treated as the same separator. So a break may be
added, removed or moved between words; no letter, vowel, cantillation mark,
punctuation mark, English text, line number or id can change.

Usage:
  python3 scripts/check_line_break_only.py --base origin/main [--module yoma]
  python3 scripts/check_line_break_only.py --self-test
"""
import argparse, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HE_FIELD = ' he: "'


def split_he(line):
    """(text before the Hebrew field, the field and the rest) or None."""
    i = line.find(HE_FIELD)
    if i < 0 or line.find(HE_FIELD, i + 1) >= 0:
        return None
    return line[:i], line[i:]


def normalize(line):
    return line.replace('\\n', ' ')


def compare(old_text, new_text):
    """Returns (errors, changed_line_count)."""
    old, new = old_text.split('\n'), new_text.split('\n')
    if len(old) != len(new):
        return [f'physical line count changed: {len(old)} -> {len(new)}'], 0
    errors, changed = [], 0
    for i, (a, b) in enumerate(zip(old, new), 1):
        if a == b:
            continue
        changed += 1
        sa, sb = split_he(a), split_he(b)
        if not sa or not sb:
            errors.append(f'line {i}: changed line is not a Hebrew (he:) field')
            continue
        if sa[0] != sb[0]:
            errors.append(f'line {i}: text before the Hebrew field changed (id or kind)')
            continue
        if normalize(sa[1]) != normalize(sb[1]):
            errors.append(f'line {i}: Hebrew field differs beyond the position of its line breaks')
            continue
        for bad in ('\\n\\n', '\\n ', ' \\n'):
            if b.count(bad) > a.count(bad):
                errors.append(f'line {i}: a doubled or space-padded break was introduced')
                break
    return errors, changed


def self_test():
    base = '  { id: "x-l03", kind: "gemara", he: "אָמַר רַבִּי\\nיוֹסֵי אוֹמֵר",\n    vilna_line: 3,\n    en: "x" },\n'
    moved = base.replace('אָמַר רַבִּי\\nיוֹסֵי', 'אָמַר\\nרַבִּי יוֹסֵי')
    added = base.replace('אָמַר רַבִּי\\n', 'אָמַר\\nרַבִּי\\n')
    letter = base.replace('יוֹסֵי', 'יוֹסִי')
    label = base.replace('vilna_line: 3', 'vilna_line: 4')
    ident = base.replace('x-l03', 'x-l04')
    doubled = base.replace('רַבִּי\\n', 'רַבִּי\\n\\n')
    english = base.replace('en: "x"', 'en: "y"')
    extra = base + '\n'
    cases = [
        ('unchanged file passes', base, base, True),
        ('a moved break passes', base, moved, True),
        ('an added break passes', base, added, True),
        ('a changed letter fails', base, letter, False),
        ('a changed line number fails', base, label, False),
        ('a changed line id fails', base, ident, False),
        ('a doubled break fails', base, doubled, False),
        ('changed English fails', base, english, False),
        ('an added physical line fails', base, extra, False),
    ]
    bad = 0
    for name, a, b, want in cases:
        errs, _ = compare(a, b)
        ok = (not errs) == want
        print(('ok   ' if ok else 'FAIL ') + name)
        bad += 0 if ok else 1
    if bad:
        sys.exit(1)
    print(f'OK: {len(cases)} self-test cases passed')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='origin/main')
    ap.add_argument('--module', default='yoma')
    ap.add_argument('--self-test', action='store_true')
    o = ap.parse_args()
    if o.self_test:
        return self_test()
    rel = f'modules/{o.module}/source_store.js'
    mb = subprocess.run(['git', 'merge-base', o.base, 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip() or o.base
    r = subprocess.run(['git', 'show', f'{mb}:{rel}'], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f'ERROR: cannot read {rel} at {mb}: {r.stderr[-300:]}')
    errors, changed = compare(r.stdout, (ROOT / rel).read_text(encoding='utf-8'))
    if errors:
        print(f'LINE BREAK ONLY CHECK FAILED ({rel} vs {mb[:12]}):')
        for e in errors[:40]:
            print('  ERROR  ' + e)
        sys.exit(1)
    print(f'OK: {changed} Hebrew field line(s) changed in {rel}; only printed-line break positions differ.')


if __name__ == '__main__':
    main()
