#!/usr/bin/env python3
"""Number every explanation the translator added to the Gemara English.

Blind readers of a whole page skim the plain (added) words of Sefaria's
English. On Kiddushin 42a to 50b (2026-12-30) two readers together saw 11 of
the 19 lines already known to be wrong; one reader who had to give a verdict
on every numbered gloss flagged all 19. See docs/sefaria-english-corrections.md.

  gloss_packet.py build --module kiddushin --daf 47a --daf 47b --out DIR
        [--steinsaltz DIR2] [--restore]
  gloss_packet.py check --dir DIR

`build` writes DIR/packet.txt (Hebrew, English with the added words marked
[[G1: ...]], Rashi, and Steinsaltz's Hebrew from DIR2/<daf>.json when given)
and DIR/ids.json. --restore shows Sefaria's own words on the corrected lines,
so the reader's catch rate on known errors can be counted. `check` fails
unless DIR/ledger.json has a verdict and a reason for every gloss.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VERDICTS = {"ok", "wrong", "unsupported", "clash"}
BOLD = re.compile(r"(<(b|strong)>.*?</\2>)", re.S)


def number_glosses(en: str, min_words: int = 4) -> tuple[str, int]:
    """Mark each run of added words of min_words or more; returns (text, count)."""
    out, n = [], 0
    parts = BOLD.split(en)
    # split() with two groups gives plain, bold, tag name, plain, bold, ...
    for i in range(0, len(parts), 3):
        plain = parts[i]
        if len(re.sub(r"<[^>]+>", "", plain).split()) >= min_words:
            n += 1
            plain = f"[[G{n}: {plain.strip()}]]"
        out.append(plain)
        if i + 1 < len(parts):
            out.append(parts[i + 1])
    return " ".join(x for x in out if x), n


def build(module: str, dafs: list, out: Path, steinsaltz: Path | None, restore: bool) -> int:
    sys.path.insert(0, str(REPO / "scripts"))
    import measured_cert as mc
    path = REPO / "modules" / module / "assets/en_corrections.json"
    original = {c["lineId"]: c["sefariaEn"] for c in json.loads(path.read_text(encoding="utf-8"))["corrections"]} if path.exists() else {}
    ids, text = [], []
    for daf in dafs:
        packet = mc.build_packet(module, daf)
        st = json.loads((steinsaltz / f"{daf}.json").read_text(encoding="utf-8"))["versions"][0]["text"] if steinsaltz else []
        text.append(f"######## {module} {daf}\n")
        for s in packet["segments"]:
            en = original.get(s["id"], s["enShown"]) if restore else s["enShown"]
            shown, n = number_glosses(en or "")
            ids += [f"{s['id']}#G{i}" for i in range(1, n + 1)]
            rashi = " ".join(r["he"] for r in packet["rashi"] if s["id"] in r["linkedGemaraLineIds"])
            at = int(str(s.get("sefariaRef") or "0").rsplit(".", 1)[-1])
            hebrew = re.sub(r"<[^>]+>", "", st[at - 1]) if 0 < at <= len(st) else ""
            text.append(f"[{s['id']}]\nHE {' '.join(s['he'].split())}\nEN {shown}\n" + (f"ST {hebrew}\n" if hebrew else "") + f"RASHI {rashi}\n")
    out.mkdir(parents=True, exist_ok=True)
    (out / "packet.txt").write_text("\n".join(text), encoding="utf-8")
    (out / "ids.json").write_text(json.dumps(ids), encoding="utf-8")
    print(f"{len(ids)} glosses on {len(dafs)} page(s)")
    return 0


def check(folder: Path) -> int:
    ids = json.loads((folder / "ids.json").read_text(encoding="utf-8"))
    doc = json.loads((folder / "ledger.json").read_text(encoding="utf-8"))
    rows = doc.get("glosses") or {}
    bad = [i for i in ids if not isinstance(rows.get(i), list) or len(rows[i]) != 2
           or rows[i][0] not in VERDICTS or not str(rows[i][1]).strip()]
    print(f"{len(ids) - len(bad)} of {len(ids)} glosses have a verdict and a reason; {len(doc.get('findings') or [])} finding(s)")
    for i in bad[:20]:
        print("MISSING:", i)
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--module", required=True)
    b.add_argument("--daf", action="append", required=True)
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--steinsaltz", type=Path)
    b.add_argument("--restore", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("--dir", type=Path, required=True)
    a = ap.parse_args()
    return check(a.dir) if a.cmd == "check" else build(a.module, a.daf, a.out, a.steinsaltz, a.restore)


if __name__ == "__main__":
    sys.exit(main())
