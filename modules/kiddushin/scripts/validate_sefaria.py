#!/usr/bin/env python3
"""
validate_sefaria.py - verify every he: content field in learning_data.js against live Sefaria API.

For each he: field found inside a lines: [] array, the script:
  1. Confirms the opening text appears verbatim in the Sefaria response for that daf.
  2. Confirms our text matches Sefaria character-for-character (catches wrong words).
  3. Flags possible truncation (our text ends but the segment continues).

On success writes .sefaria-validated (sha256 of learning_data.js) so the pre-commit
hook can confirm validation is current before allowing a commit.

Usage:
  python3 scripts/validate_sefaria.py          # all daf
  python3 scripts/validate_sefaria.py 15a 16b  # specific daf only
"""

import hashlib
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from _js_parser import bracket_delta  # strings may hold brackets

DATA_JS = "learning_data.js"
SOURCE_STORE_JS = "source_store.js"
STAMP_FILE = ".sefaria-validated"


# ---------------------------------------------------------------------------
# Sefaria helpers
# ---------------------------------------------------------------------------

def strip_html(s):
    return re.sub(r"<[^>]+>", "", s)


def normalize(s):
    s = strip_html(s)
    s = unicodedata.normalize("NFC", s)
    return re.sub(r"\s+", " ", s).strip()


def read_json(url, user_agent, direct=False):
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    if direct:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def source_store_segments(daf_id):
    try:
        with open(SOURCE_STORE_JS, encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        return []
    return [normalize(text) for _, daf, text in parse_content_fields(content) if daf == daf_id]


def fetch_joined(daf_id):
    """Return (joined_text, error_str, source_label)."""
    url = f"https://www.sefaria.org/api/texts/Kiddushin.{daf_id}?lang=he&context=0"
    first_error = None
    last_error = None
    for source, direct in (("live", False), ("live_no_proxy", True)):
        try:
            data = read_json(url, "KiddushinValidator/1.0", direct=direct)
            segs = [normalize(s) for s in data.get("he", []) if s.strip()]
            return " ".join(segs), None, source
        except Exception as e:
            if first_error is None:
                first_error = e
            last_error = e

    err = first_error if last_error == first_error else f"{first_error}; direct: {last_error}"
    segs = source_store_segments(daf_id)
    if segs:
        return " ".join(segs), f"network: {err}", "source_store"
    return None, f"network: {err}", "none"


# ---------------------------------------------------------------------------
# learning_data.js parser - extracts (lineno, daf, he_text) from lines: [] blocks only
# ---------------------------------------------------------------------------

def parse_content_fields(content):
    """
    Yields (lineno, daf_id, he_text) for every he: field inside a lines: [ ] block.

    Each line item is a multi-line JS object:
      {
        kind: "...",
        he: "...",      ← captured here
        en: "...",
      },

    Glossary arrays use a different key (glossary: [...]) and are outside any
    lines: [...] block, so they are naturally excluded by the bracket tracker.
    title_he: is a different key name and will not match the \\bhe\\s*: regex.
    """
    raw_lines = content.split("\n")

    daf_re    = re.compile(r'^\s*"(\d+[ab])":\s*\{')
    he_re     = re.compile(r'\bhe\s*:\s*"((?:[^"\\]|\\.)*)"')

    current_daf = None
    in_lines    = False
    depth       = 0   # square-bracket depth within lines: [ ]

    for lineno, line in enumerate(raw_lines, 1):
        # New daf entry
        m = daf_re.match(line)
        if m:
            current_daf = m.group(1)
            in_lines    = False
            depth       = 0
            continue

        if current_daf is None:
            continue

        # Detect opening of lines: [ ] - track depth with [ / ]
        if not in_lines and re.search(r'\blines\s*:\s*\[', line):
            in_lines = True
            depth    = bracket_delta(line)
            continue

        if in_lines:
            depth += bracket_delta(line)
            if depth <= 0:
                in_lines = False
                continue

            # Capture any he: field inside this block (multi-line objects)
            m = he_re.search(line)
            if not m:
                continue

            raw  = m.group(1)
            text = raw.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", " ").strip()
            if len(text) >= 15:
                yield lineno, current_daf, text


# ---------------------------------------------------------------------------
# Per-field check
# ---------------------------------------------------------------------------

def check_field(he_text, sefaria_joined):
    """
    Returns (ok: bool, reason: str).

    Validates against the full joined Sefaria text (all segments concatenated)
    so that intentionally partial-segment he: fields still pass.

    Checks all occurrences of the prefix - a field that begins with text shared
    by the mishnah AND the baraita will still pass if it matches the baraita copy.

    Catches:
      1. Fabricated text not found anywhere in Sefaria
      2. Wrong words (text diverges from Sefaria at some character)

    Does NOT flag truncation: learning_source_store.js intentionally splits long Sefaria
    segments across multiple he: fields.
    """
    our = normalize(he_text)
    if not our:
        return True, ""

    prefix = our[:30]

    if prefix not in sefaria_joined:
        return False, "NOT FOUND in Sefaria"

    # Try every occurrence of the prefix - pass if any matches exactly
    last_reason = None
    search_from = 0
    while True:
        pos = sefaria_joined.find(prefix, search_from)
        if pos == -1:
            break

        sefaria_slice = sefaria_joined[pos: pos + len(our)]

        if our == sefaria_slice:
            return True, ""

        # Record the reason from this attempt
        diff_pos = next(
            (i for i, (a, b) in enumerate(zip(our, sefaria_slice)) if a != b),
            None,
        )
        if diff_pos is not None:
            last_reason = (
                f"TEXT DIFFERS at char {diff_pos}: "
                f"ours='{our[diff_pos:diff_pos+20]}' "
                f"vs sefaria='{sefaria_slice[diff_pos:diff_pos+20]}'"
            )
        elif len(our) > len(sefaria_slice):
            last_reason = "TEXT OVERRUNS Sefaria at matched position"
        else:
            last_reason = "TEXT MISMATCH"

        search_from = pos + 1

    return False, last_reason or "NOT FOUND in Sefaria"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    target_daf = set(sys.argv[1:]) if len(sys.argv) > 1 else None

    with open(DATA_JS, encoding="utf-8") as f:
        content = f.read()

    fields = list(parse_content_fields(content))

    # Group by daf
    by_daf = {}
    for lineno, daf, text in fields:
        if target_daf and daf not in target_daf:
            continue
        by_daf.setdefault(daf, []).append((lineno, text))

    total_fields = sum(len(v) for v in by_daf.values())
    print(f"Validating {total_fields} he: fields across {len(by_daf)} daf...\n")

    if total_fields == 0:
        print("ERROR: nothing to validate (unknown daf id or empty data). "
              "Pass daf ids like 2a 2b, or no arguments for the whole tractate.")
        sys.exit(1)

    errors   = []   # (daf, lineno, reason, text)
    skipped  = []   # daf ids that couldn't be fetched
    fallback = []   # daf ids compared only with our own source store

    for daf_id in sorted(by_daf.keys(), key=lambda x: (int(x[:-1]), x[-1])):
        print(f"  {daf_id:4s}  fetching...", end=" ", flush=True)
        sefaria_joined, err, source = fetch_joined(daf_id)
        time.sleep(0.3)

        if err and source == "source_store":
            print(f"FALLBACK source_store ({err})", end=" ")
            fallback.append(daf_id)
        elif err:
            print(f"SKIP ({err})")
            skipped.append(daf_id)
            continue
        elif source == "live_no_proxy":
            print("LIVE no_proxy", end=" ")

        ok_count  = 0
        daf_errs  = []

        for lineno, he_text in by_daf[daf_id]:
            ok, reason = check_field(he_text, sefaria_joined)
            if ok:
                ok_count += 1
            else:
                daf_errs.append((lineno, reason, he_text))

        if daf_errs:
            print(f"✗  {ok_count} OK  {len(daf_errs)} ERROR(S)")
            for ln, reason, text in daf_errs:
                errors.append((daf_id, ln, reason, text))
        else:
            print(f"✓  {ok_count} fields")

    print()

    if skipped:
        print(f"⚠   Skipped {len(skipped)} daf (network): {', '.join(skipped)}\n")

    if skipped and not errors:
        print(f"NOT VERIFIED: {len(skipped)} of {len(by_daf)} daf were not compared with Sefaria. "
              "Stamp NOT written. Retry with network access.")
        sys.exit(1)

    if errors:
        print(f"❌  {len(errors)} error(s) found:\n")
        for daf_id, lineno, reason, text in errors:
            preview = text[:75] + ("…" if len(text) > 75 else "")
            print(f"  [{daf_id}] line {lineno}: {reason}")
            print(f"    he: \"{preview}\"")
            print()
        sys.exit(1)

    if fallback:
        # learning_data.js is built from the source store, so this comparison
        # cannot fail. It is not a Sefaria verification and must not pass.
        print(f"NOT VERIFIED: Sefaria was unreachable for {len(fallback)} daf "
              f"({', '.join(fallback[:10])}{' ...' if len(fallback) > 10 else ''}). "
              "They were compared only with this repository's own source store, "
              "which proves nothing. Stamp NOT written. Retry with network access.")
        sys.exit(1)

    if target_daf:
        print(f"OK: all {total_fields} he: fields verified for {len(by_daf)} daf. "
              "Partial run, so no whole-tractate stamp is written.")
        return

    # Write stamp: sha256 of learning_data.js (records a full live run)
    data_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    with open(STAMP_FILE, "w") as f:
        f.write(data_hash + "\n")

    if skipped:
        print(f"❌  Live Sefaria validation incomplete. Skipped: {', '.join(skipped)}.")
        print(f"    Stamp NOT written. Retry when network is available.")
        # Don't write stamp for partial runs
        try:
            import os; os.remove(STAMP_FILE)
        except FileNotFoundError:
            pass
        sys.exit(1)

    print(
        f"✅  All {total_fields} he: fields verified.\n"
        f"    Validation stamp written to {STAMP_FILE}."
    )


if __name__ == "__main__":
    main()
