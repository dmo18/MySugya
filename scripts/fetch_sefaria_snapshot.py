#!/usr/bin/env python3
"""Fetch (or compare) the Sefaria Gemara snapshot that validate_source_exact.py checks against.

The snapshot is an outside witness: verification/<module>/sefaria/<daf>.json holds
Sefaria's own Hebrew and English segment arrays for each daf, exactly as the API
returned them, with the version titles and the fetch date. It is written only by
this script and never edited by hand.

Usage:
  python3 scripts/fetch_sefaria_snapshot.py --module yoma            # write snapshot
  python3 scripts/fetch_sefaria_snapshot.py --module yoma --compare  # live vs snapshot, exit 1 on drift
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TRACTATE = {"yoma": ("Yoma", 2, "88a")}


def daf_list(module: str) -> list[str]:
    _, first, last = TRACTATE[module]
    out = []
    n = first
    while True:
        for side in "ab":
            d = f"{n}{side}"
            out.append(d)
            if d == last:
                return out
        n += 1


def fetch(title: str, daf: str) -> dict:
    url = f"https://www.sefaria.org/api/texts/{title}.{daf}?context=0&commentary=0"
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "MySugyaValidator/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                j = json.loads(r.read().decode("utf-8"))
            return {
                "ref": f"{title}.{daf}",
                "heVersionTitle": j.get("heVersionTitle"),
                "enVersionTitle": j.get("versionTitle"),
                "fetched": datetime.date.today().isoformat(),
                "source": url,
                "he": j.get("he", []),
                "en": j.get("text", []),
            }
        except Exception as e:  # network hiccup: retry with backoff
            last = e
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"ERROR: could not fetch {url}: {last}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--compare", action="store_true", help="compare live Sefaria with the stored snapshot")
    ap.add_argument("--daf", nargs="*")
    a = ap.parse_args()
    title = TRACTATE[a.module][0]
    out_dir = REPO / "verification" / a.module / "sefaria"
    out_dir.mkdir(parents=True, exist_ok=True)
    drift = []
    for daf in a.daf or daf_list(a.module):
        live = fetch(title, daf)
        path = out_dir / f"{daf}.json"
        if a.compare:
            old = json.loads(path.read_text(encoding="utf-8"))
            for key in ("he", "en", "heVersionTitle", "enVersionTitle"):
                if old.get(key) != live.get(key):
                    drift.append(f"{daf}: {key} differs from the snapshot of {old.get('fetched')}")
        else:
            path.write_text(json.dumps(live, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
        time.sleep(0.2)
    if a.compare:
        for d in drift:
            print("DRIFT", d)
        print(f"{len(drift)} drift finding(s)")
        return 1 if drift else 0
    print(f"wrote snapshot for {len(a.daf or daf_list(a.module))} daf to {out_dir.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
