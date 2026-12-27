#!/usr/bin/env python3
"""
fetch_tosafot.py - fetch the Tosafot column of each Vilna page from talmud.dev
and store it line for line, for the Vilna page view only.

talmud.dev /api/daf/<tractate>/<page> returns tosafot.hebrew with one printed
line per \\r\\n, one <div> per comment, the large opening word in
<span class="shastitle7"> and the rest of the heading (dibbur hamatchil) in
<span class="five">. This script keeps exactly that and nothing else.

Output: assets/tosafot/<daf>.json
  { "daf": "2a", "source": "talmud.dev", "lines": [ { "runs": [[kind, text], ...],
    "start": true?, "catchword": true? }, ... ] }
  kind is "big" (large opening word), "dh" (heading) or "" (plain text).
  "start" marks the first printed line of a comment. "catchword" marks the
  single word printed under the column that repeats the next page's opening.
  A page with no Tosafot gets "lines": [].

Usage (from modules/bavakamma):
  python3 scripts/fetch_tosafot.py 2a 2b
  python3 scripts/fetch_tosafot.py --all [--skip-existing]
  python3 scripts/fetch_tosafot.py --from-cache <dir> --all   (dir holds <daf>.json API responses)
"""
import argparse, json, re, subprocess, sys, time
from pathlib import Path

TRACTATE = "Bava%20Kamma"  # any other spelling returns a page without printed lines
BASE_URL = "https://www.talmud.dev/api/daf"
OUT_DIR = Path("assets/tosafot")
KINDS = {"shastitle7": "big", "five": "dh"}
# the opening "<" of a span is missing in places upstream (9b), so it is optional
TOKEN = re.compile(r'<?span class="([^"]+)">|</span>|<div[^>]*>|</div>|\r?\n|<[^>]+>')


def parse_tosafot(html):
    """Printed lines as lists of [kind, text] runs."""
    lines, cur, kind, start_next, pos = [], [], "", False, 0

    def push_text(t):
        if not t:
            return
        if cur and cur[-1][0] == kind:
            cur[-1][1] += t
        else:
            cur.append([kind, t])

    def end_line():
        nonlocal cur, start_next
        runs = [[k, re.sub(r'\s+', ' ', t)] for k, t in cur]
        if runs:
            runs[0][1] = runs[0][1].lstrip()
            runs[-1][1] = runs[-1][1].rstrip()
        merged = []
        for k, t in runs:
            if not t:
                continue
            if not t.strip():
                if merged and not merged[-1][1].endswith(' '):
                    merged[-1][1] += ' '
                continue
            merged.append([k, t])
        runs = merged
        if runs:
            runs[-1][1] = runs[-1][1].rstrip()
        if runs:
            line = {"runs": runs}
            if start_next:
                line["start"] = True
                start_next = False
            lines.append(line)
        cur = []

    for m in TOKEN.finditer(html):
        push_text(html[pos:m.start()])
        pos = m.end()
        tok = m.group(0)
        if tok.endswith("\n"):
            end_line()
        elif tok.startswith("<div"):
            end_line()
            start_next = True
        elif tok == "</div>":
            end_line()
        elif m.group(1):
            kind = KINDS.get(m.group(1), "")
        elif tok == "</span>":
            kind = ""
    push_text(html[pos:])
    end_line()
    # a page without Tosafot can come with only a page number (119a: "119.2")
    lines = [ln for ln in lines if not re.fullmatch(r"[\d.\s]+", "".join(t for _, t in ln["runs"]))]
    # the catchword: one plain word alone on the last line, after a comment that ended
    if len(lines) >= 2:
        last, prev = lines[-1], lines[-2]
        text = "".join(t for _, t in last["runs"])
        prev_text = "".join(t for _, t in prev["runs"])
        if (len(text.split()) == 1 and not last.get("start")
                and all(k == "" for k, _ in last["runs"]) and prev_text.rstrip().endswith(":")):
            last["catchword"] = True
    return lines


def fetch_api(daf):
    url = f"{BASE_URL}/{TRACTATE}/{daf}"
    r = subprocess.run(["curl", "-s", "--max-time", "40", url], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"fetch failed for {daf}")
    d = json.loads(r.stdout)
    if d.get("_source") != "hebrewbooks":
        raise RuntimeError(f"no printed lines for {daf}: the answer comes from {d.get('_source')!r}")
    return d


def all_daf():
    return sorted((p.stem for p in Path("assets/talmuddev").glob("*.json")),
                  key=lambda d: (int(d[:-1]), d[-1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("daf", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--from-cache")
    o = ap.parse_args()
    dafs = all_daf() if o.all else o.daf
    if not dafs:
        ap.error("name pages or pass --all")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for daf in dafs:
        out = OUT_DIR / f"{daf}.json"
        if o.skip_existing and out.exists():
            continue
        if o.from_cache:
            d = json.loads((Path(o.from_cache) / f"{daf}.json").read_text(encoding="utf-8"))
        else:
            d = fetch_api(daf)
            time.sleep(0.2)
        if not (d.get("mainText") or {}).get("hebrew"):
            sys.exit(f"ERROR {daf}: the answer is not a printed page; the stored file is kept")
        html = (d.get("tosafot") or {}).get("hebrew") or ""
        rec = {"daf": daf, "source": "talmud.dev", "lines": parse_tosafot(html)}
        out.write_text(json.dumps(rec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{daf}: {len(rec['lines'])} Tosafot lines")


if __name__ == "__main__":
    main()
