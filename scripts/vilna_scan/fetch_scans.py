#!/usr/bin/env python3
"""Download the scans of a tractate's pages as <daf>.png, for vilna_scan.py read.

  fetch_scans.py --module bavakamma --copy archive --shard 1/8 --out DIR

Prints the --scale to read them with. Scans are never committed.
"""
import argparse
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ITEM = "https://archive.org/download/Talmud_Bavli_Vilna_images"


def leaf(daf, leaf_of_2a):
    return leaf_of_2a + 2 * (int(daf[:-1]) - 2) + (daf[-1] == "b")


def address(daf, copy, source):
    if copy == "archive":
        volume = source["volume"]
        return f"{ITEM}/{volume}_jp2.zip/{volume}_jp2%2F{volume}_{leaf(daf, source['leafOf2a']):04d}.jp2"
    return f"https://manuscripts.sefaria.org/vilna-romm/{source['title']}_{daf}.jpg"


def pages(module, shard):
    folder = REPO / "modules" / module / "assets" / "talmuddev"
    found = [p.stem for p in folder.glob("*.json") if p.stem[:-1].isdigit() and p.stem[-1] in "ab"]
    found.sort(key=lambda d: (int(d[:-1]), d[-1]))
    index, count = map(int, shard.split("/"))
    return found[index - 1::count]


def fetch(job):
    daf, url, out = job
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "printed-page-check"})
            with urllib.request.urlopen(request, timeout=90) as response:
                data = response.read()
            image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise ValueError("not an image")
            cv2.imwrite(str(out / f"{daf}.png"), image, [cv2.IMWRITE_PNG_COMPRESSION, 1])
            return None
        except Exception as error:  # network errors come in many types; the last one is reported
            problem = f"{daf}: {error}"
            time.sleep(2 ** attempt)
    return problem


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", required=True)
    parser.add_argument("--copy", choices=("archive", "sefaria"), required=True)
    parser.add_argument("--shard", default="1/1")
    parser.add_argument("--daf", help="comma-separated pages instead of a shard")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    source = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))[args.module].get(args.copy)
    if not source:
        raise SystemExit(f"{args.module} has no {args.copy} copy in sources.json")
    args.out.mkdir(parents=True, exist_ok=True)
    wanted = args.daf.split(",") if args.daf else pages(args.module, args.shard)
    if source.get("last"):
        wanted = [d for d in wanted if (int(d[:-1]), d[-1]) <= (int(source["last"][:-1]), source["last"][-1])]
    with ThreadPoolExecutor(4) as pool:
        problems = [p for p in pool.map(fetch, [(d, address(d, args.copy, source), args.out) for d in wanted]) if p]
    for problem in problems:
        print("NOT FETCHED", problem, file=sys.stderr)
    print(source.get("scale", 1.0))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
