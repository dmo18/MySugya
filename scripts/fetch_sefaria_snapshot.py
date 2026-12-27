#!/usr/bin/env python3
"""Fetch (or compare) the Sefaria Gemara snapshot that validate_source_exact.py checks against.

The snapshot is an outside witness: verification/<module>/sefaria/<daf>.json holds
Sefaria's own Hebrew and English segment arrays for each daf, exactly as the API
returned them, with the version titles and the fetch date. It is written only by
this script and never edited by hand.

Usage:
  python3 scripts/fetch_sefaria_snapshot.py --module yoma            # write snapshot
  python3 scripts/fetch_sefaria_snapshot.py --module yoma --layer rashi    # Rashi on the tractate
  python3 scripts/fetch_sefaria_snapshot.py --module yoma --layer tosafot  # Tosafot on the tractate
  python3 scripts/fetch_sefaria_snapshot.py --module yoma --compare  # live vs snapshot, exit 1 on drift
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from sefaria_shape import pair_problems, response_problems  # noqa: E402

# module: (Sefaria title, first daf number, last amud of the tractate)
TRACTATE = {"yoma": ("Yoma", 2, "88a"), "kiddushin": ("Kiddushin", 2, "82b"),
            "bavakamma": ("Bava Kamma", 2, "119b")}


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


def published_list(module: str) -> list[str]:
    """The pages the module carries now. A module whose pages arrive in groups
    lists them one file each in assets/pages/; the others carry them all."""
    pages = REPO / "modules" / module / "assets" / "pages"
    full = daf_list(module)
    if not pages.is_dir():
        return full
    have = {p.stem for p in pages.glob("*.json")}
    return [d for d in full if d in have] + sorted(have - set(full))


def fetch(title: str, daf: str) -> dict:
    commentary = " on " in title
    # The v1 texts API returns only the first comment section of a commentary
    # daf, so commentaries use the v3 API's full Hebrew version.
    if commentary:
        url = f"https://www.sefaria.org/api/v3/texts/{title.replace(' ', '_')}.{daf}?version=hebrew"
    else:
        url = f"https://www.sefaria.org/api/texts/{title.replace(' ', '_')}.{daf}?context=0&commentary=0"
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "MySugyaValidator/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                j = json.loads(r.read().decode("utf-8"))
            problems = response_problems(j, title, daf)
            if commentary and not problems and not (j.get("versions") or [{}])[0].get("text"):
                problems = ["no Hebrew version in the answer"]
            if not commentary and not problems:
                problems = pair_problems(j.get("he"), j.get("text"))
            if problems:
                raise ValueError("; ".join(problems))
            if commentary:
                v = (j.get("versions") or [{}])[0]
                return {
                    "ref": f"{title}.{daf}",
                    "heVersionTitle": v.get("versionTitle"),
                    "enVersionTitle": None,
                    "fetched": datetime.date.today().isoformat(),
                    "source": url,
                    "he": v.get("text", []),
                    "en": [],
                }
            return {
                "ref": f"{title}.{daf}",
                "heVersionTitle": j.get("heVersionTitle"),
                "enVersionTitle": j.get("versionTitle"),
                "fetched": datetime.date.today().isoformat(),
                "source": url,
                "he": j.get("he", []),
                "en": j.get("text", []),
            }
        except urllib.error.HTTPError as e:
            if e.code == 404 and commentary:
                # Sefaria has no such commentary page (for example a daf without Tosafot).
                return {"ref": f"{title}.{daf}", "heVersionTitle": None, "enVersionTitle": None,
                        "fetched": datetime.date.today().isoformat(), "source": url, "he": [], "en": [],
                        "absent": True}
            last = e
            time.sleep(2 * (attempt + 1))
        except Exception as e:  # network hiccup: retry with backoff
            last = e
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"ERROR: could not fetch {url}: {last}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--compare", action="store_true", help="compare live Sefaria with the stored snapshot")
    ap.add_argument("--daf", nargs="*")
    ap.add_argument("--layer", choices=("gemara", "rashi", "tosafot"), default="gemara",
                    help="gemara (default), or the Rashi / Tosafot commentary on the tractate")
    a = ap.parse_args()
    base = TRACTATE[a.module][0]
    title = {"gemara": base, "rashi": f"Rashi on {base}", "tosafot": f"Tosafot on {base}"}[a.layer]
    sub = {"gemara": "sefaria", "rashi": "sefaria-rashi", "tosafot": "sefaria-tosafot"}[a.layer]
    out_dir = REPO / "verification" / a.module / sub
    out_dir.mkdir(parents=True, exist_ok=True)
    drift = []
    fetched = {}
    for daf in a.daf or daf_list(a.module):
        live = fetch(title, daf)
        path = out_dir / f"{daf}.json"
        if a.compare:
            old = json.loads(path.read_text(encoding="utf-8"))
            for key in ("he", "en", "heVersionTitle", "enVersionTitle"):
                if old.get(key) != live.get(key):
                    drift.append(f"{daf}: {key} differs from the snapshot of {old.get('fetched')}")
        else:
            fetched[path] = json.dumps(live, ensure_ascii=False, indent=0) + "\n"
        time.sleep(0.2)
    if a.compare:
        for d in drift:
            print("DRIFT", d)
        print(f"{len(drift)} drift finding(s)")
        return 1 if drift else 0
    # Written only after every page arrived whole, so a refresh that stops
    # half way leaves the stored set as it was.
    for path, text in fetched.items():
        tmp = path.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    print(f"wrote snapshot for {len(a.daf or daf_list(a.module))} daf to {out_dir.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
