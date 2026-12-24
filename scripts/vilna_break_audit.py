#!/usr/bin/env python3
"""
vilna_break_audit.py - check, and on request move, the printed-line breaks
inside a module's Gemara Hebrew.

Each Gemara segment's `he` carries a literal line break wherever the printed
Vilna page starts a new line, and `vilna_line` names the printed line its
first row sits on. This tool aligns the segment words to the module's raw
printed-line list (assets/talmuddev/<daf>.json, key "lines") word by word and
reports every word that the breaks place on a different printed line than the
print does.

  report (default)   list misplaced breaks and segments whose first word is on
                     a different printed line than their label
  --apply            rewrite only the break positions in source_store.js for
                     segments whose label is right; no letter, mark or
                     punctuation changes, and labels and line ids never change
  --daf 16a 16b      limit to these pages
  --exclude 5b 6a    skip these pages

A segment whose label is wrong is never rewritten: a label change renames the
line id and needs that page's certification path. Words the print omits at a
line edge are left where they are (reported as AMBIGUOUS).

The alignment is evidence from one source (the cached line list). Before a
break is moved, confirm the line edge on a scan of the printed page as well.
"""
import argparse, difflib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NODE_DUMP = r"""
const fs=require('fs');const vm=require('vm');
const src=fs.readFileSync(process.argv[1],'utf8');
const ctx={window:{}};vm.createContext(ctx);
vm.runInContext(src+';this.DC=DAF_CONTENT;',ctx);
const out={};
for(const [daf,d] of Object.entries(ctx.DC)){
  out[daf]=d.sugyot.flatMap(s=>s.lines.filter(Boolean).map(l=>({id:l.id,he:l.he,vl:l.vilna_line})));
}
process.stdout.write(JSON.stringify(out));
"""


def strip_marks(w):
    return re.sub(r'[\u0591-\u05c7]', '', w)


def letters(w):
    return re.sub(r'[^א-ת]', '', strip_marks(w))


def print_token(w):
    return re.sub(r'[^א-ת"\']', '', w.replace('״', '"').replace('׳', "'"))


def split_ok(ab, words):
    """True when the abbreviation letters split into prefixes of the words."""
    if not words:
        return ab == ''
    w = words[0]
    for k in range(1, len(ab) + 1):
        if w.startswith(ab[:k]):
            if len(words) > 1:
                if split_ok(ab[k:], words[1:]):
                    return True
            elif k == len(ab):
                return True
    return False


def consume(tok, words):
    """How many segment words one printed token stands for, or None."""
    tl = letters(tok)
    if not re.search(r'["\']', tok):
        return 1
    for k in range(1, min(5, len(words)) + 1):
        if split_ok(tl, words[:k]):
            return k
    if tok.endswith("'") and words and words[0].startswith(tl):
        return 1
    return None


def spelling_match(words, toks):
    """Match every segment word to a printed word that differs only in spelling.

    Used when the print holds extra words, so counting words cannot place the
    segment's own (Kiddushin 43a: segment "ועבדי אדני", print "וכל עבדי אדוני").
    Returns the index in toks of each word, in order, or None unless every word
    has exactly one such partner.
    """
    out, start = [], 0
    for w in words:
        hits = [i for i in range(start, len(toks))
                if not re.search(r'["\']', toks[i])
                and difflib.SequenceMatcher(None, w, letters(toks[i]), autojunk=False).ratio() >= 0.8]
        if len(hits) != 1:
            return None
        out.append(hits[0])
        start = hits[0] + 1
    return out


def encode_js(t):
    return t.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def load_segments(module):
    data = ROOT / 'modules' / module / 'learning_data.js'
    r = subprocess.run(['node', '-e', NODE_DUMP, str(data)], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('ERROR: cannot read learning_data.js: ' + r.stderr[-400:])
    return json.loads(r.stdout)


def load_settled(module):
    """Rulings on words the program cannot place by itself, one list per module.

    modules/<module>/assets/print_placements.json: {"placements": [{"daf",
    "words": the segment's words, "print": the printed words they stand
    against, "lines": the printed line of each word, "reason"}]}. A ruling
    counts only for exactly these words at exactly this place, and only for a
    line between the printed lines around them.

    A row with "expand" instead of "print" spells out printed abbreviations:
    {"daf", "expand": the printed words, "line": their printed line, "words":
    what they stand for, "reason"}. It is for a phrase the page repeats, where
    the abbreviation would send the words to the wrong copy (Bava Kamma 28a)."""
    path = ROOT / 'modules' / module / 'assets' / 'print_placements.json'
    if not path.exists():
        return []
    rows = json.loads(path.read_text(encoding='utf-8'))['placements']
    for r in rows:
        placed = type(r.get('line')) is int if 'expand' in r else len(r['lines']) == len(r['words'].split())
        if not placed or not r.get('reason'):
            sys.exit(f"ERROR: print_placements.json: bad entry for {r.get('daf')}")
    return rows


def settled_lines(settled, daf, words, toks, prev, nxt):
    for r in settled:
        if 'expand' not in r and r['daf'] == daf and r['words'] == ' '.join(words) and r['print'] == ' '.join(toks):
            if r['lines'] == sorted(r['lines']) and prev <= r['lines'][0] and r['lines'][-1] <= nxt:
                return r['lines']
    return None


def expand_printed(settled, daf, toks, lines):
    """Spell out the printed words an "expand" row names, once each, on its line."""
    for r in settled:
        if r['daf'] != daf or 'expand' not in r:
            continue
        old, new = r['expand'].split(), r['words'].split()
        at = [i for i in range(len(toks)) if toks[i:i + len(old)] == old
              and set(lines[i:i + len(old)]) == {r['line']}]
        if len(at) != 1:
            sys.exit(f"ERROR: print_placements.json: {r['expand']} is not once on line {r['line']} of {daf}")
        toks[at[0]:at[0] + len(old)] = new
        lines[at[0]:at[0] + len(old)] = [r['line']] * len(new)


def audit_daf(daf, segs, printed, breaks_despite_label=False, settled=()):
    """Returns (changes, flags). changes: list of (segment, new_he, notes).

    breaks_despite_label: also check the internal breaks of a segment whose
    start label is wrong (the structure gate sets it, so a listed label finding
    cannot hide a moved break; re-review 2026-12-11). --apply leaves it off.
    """
    A, Aseg, Acur = [], [], []
    for si, s in enumerate(segs):
        he = re.sub(r'<[^>]+>', '', s['he'])
        for ri, row in enumerate(he.split('\n')):
            for w in row.split(' '):
                if letters(w):
                    A.append(letters(w)); Aseg.append(si); Acur.append(s['vl'] + ri)
    T, Tline = [], []
    for i, t in enumerate(printed):
        for w in t.split():
            n = print_token(w)
            if letters(n):
                T.append(n); Tline.append(i + 1)
    expand_printed(settled, daf, T, Tline)
    Tl = [letters(x) for x in T]
    flags, changes = [], []
    if not A or not T:
        return changes, flags
    sm = difflib.SequenceMatcher(None, A, Tl, autojunk=False)
    amap = [None] * len(A)
    for tag, a1, a2, b1, b2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(a2 - a1):
                amap[a1 + k] = Tline[b1 + k]
            continue
        if a1 == a2:
            continue
        prev = Tline[b1 - 1] if b1 > 0 else 1
        nxt = Tline[b2] if b2 < len(Tline) else Tline[-1]
        if prev == nxt:
            for k in range(a1, a2):
                amap[k] = prev
            continue
        if len(set(Tline[b1:b2])) == 1:
            for k in range(a1, a2):
                amap[k] = Tline[b1]
            continue
        ai, ok = a1, True
        for bi in range(b1, b2):
            k = consume(T[bi], A[ai:a2])
            if k is None or ai + k > a2:
                ok = False
                break
            for j in range(ai, ai + k):
                amap[j] = Tline[bi]
            ai += k
        if ok and ai == a2:
            continue
        near = spelling_match(A[a1:a2], T[b1:b2])
        if near is not None:
            for k, i in enumerate(near):
                amap[a1 + k] = Tline[b1 + i]
            continue
        ruled = settled_lines(settled, daf, A[a1:a2], T[b1:b2], prev, nxt)
        if ruled is not None:
            amap[a1:a2] = ruled
            continue
        for k in range(a1, a2):
            if amap[k] is None:
                amap[k] = Acur[k]
        flags.append(('AMBIGUOUS', 'words "%s" against print "%s" between lines %d and %d; left as is'
                      % (' '.join(A[a1:a2]), ' '.join(T[b1:b2]), prev, nxt)))
    for i in range(1, len(amap)):
        if amap[i] < amap[i - 1]:
            flags.append(('NONMONOTONIC', 'word %s maps to line %d after line %d' % (A[i], amap[i], amap[i - 1])))
            return [], flags
    for si, s in enumerate(segs):
        idx = [i for i in range(len(A)) if Aseg[i] == si]
        if not idx:
            continue
        if amap[idx[0]] != s['vl']:
            flags.append(('STARTLABEL', '%s is labelled line %d but its first word is on printed line %d'
                          % (s['id'], s['vl'], amap[idx[0]])))
            if not breaks_despite_label:
                continue
        old = s['he']
        words = re.split(r'[ \n]', old)
        seps = re.findall(r'[ \n]', old)
        lw = [i for i, w in enumerate(words) if letters(re.sub(r'<[^>]+>', '', w))]
        if len(lw) != len(idx):
            flags.append(('TOKENS', '%s: word count mismatch, skipped' % s['id']))
            continue
        wl = [None] * len(words)
        for wi, ai in zip(lw, idx):
            wl[wi] = amap[ai]
        # a mark with no letters stays with the word it was attached to
        for i in range(1, len(words)):
            if wl[i] is None and seps[i - 1] == ' ' and wl[i - 1] is not None:
                wl[i] = wl[i - 1]
        nx = None
        for i in range(len(words) - 1, -1, -1):
            if wl[i] is None:
                wl[i] = nx
            else:
                nx = wl[i]
        last = [x for x in wl if x is not None][-1]
        wl = [x if x is not None else last + 1 for x in wl]
        new = words[0]
        for i in range(1, len(words)):
            new += ('\n' if wl[i] != wl[i - 1] else ' ') + words[i]
        if re.sub(r'[ \n]', ' ', new) != re.sub(r'[ \n]', ' ', old):
            flags.append(('INVARIANT', '%s: rebuilt text differs beyond breaks, skipped' % s['id']))
            continue
        ob = [i for i, c in enumerate(seps) if c == '\n']
        nb = [i - 1 for i in range(1, len(words)) if wl[i] != wl[i - 1]]
        if ob == nb:
            continue
        notes = []
        for i in sorted(set(ob) ^ set(nb)):
            notes.append('%s break after %s, before %s (printed line %s starts there)'
                         % ('remove' if i in ob else 'add', strip_marks(words[i]), strip_marks(words[i + 1]), wl[i + 1]))
        changes.append((s, new, notes))
    return changes, flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--module', default='yoma')
    ap.add_argument('--daf', nargs='*')
    ap.add_argument('--exclude', nargs='*', default=[])
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--fail-on-findings', action='store_true')
    o = ap.parse_args()
    segs = load_segments(o.module)
    store = ROOT / 'modules' / o.module / 'source_store.js'
    src = store.read_text(encoding='utf-8')
    n_changes = n_flags = 0
    for daf in (o.daf or list(segs)):
        if daf in o.exclude or daf not in segs:
            continue
        pf = ROOT / 'modules' / o.module / 'assets' / 'talmuddev' / f'{daf}.json'
        if not pf.exists():
            continue
        printed = json.loads(pf.read_text(encoding='utf-8')).get('lines', [])
        changes, flags = audit_daf(daf, segs[daf], printed)
        for kind, msg in flags:
            n_flags += 1
            print(f'{daf} FLAG {kind}: {msg}')
        for s, new, notes in changes:
            n_changes += 1
            print(f"{daf} {s['id']}:")
            for n in notes:
                print('    ' + n)
            if o.apply:
                eo = 'he: "' + encode_js(s['he']) + '"'
                if src.count(eo) != 1:
                    print(f"    NOT APPLIED: found {src.count(eo)} matches in source_store.js")
                    continue
                src = src.replace(eo, 'he: "' + encode_js(new) + '"')
    print(f'{n_changes} segment(s) with misplaced breaks, {n_flags} flag(s)')
    if o.apply:
        store.write_text(src, encoding='utf-8')
        print('applied to', store.relative_to(ROOT))
    if o.fail_on_findings and (n_changes or n_flags):
        sys.exit(1)


if __name__ == '__main__':
    main()
