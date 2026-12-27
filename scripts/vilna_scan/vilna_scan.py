#!/usr/bin/env python3
"""Compare a module's printed-line Hebrew with scans of the printed Vilna page.

  vilna_scan.py read  --module yoma --scans DIR --daf 5b,23a --work W
  vilna_scan.py sheet --work W [--second DIR]
  vilna_scan.py plant --work W

`read` reads every Gemara (`lines`) and Rashi (`rashi`) line of
modules/<module>/assets/talmuddev/<daf>.json on DIR/<daf>.png and writes
W/lines.pkl and W/flags.json. `sheet` draws every flagged spot, beside the same
spot on a second scan if one is given, for a person or a blind reader. `plant`
measures how often the reader notices a letter changed inside the scan.

It only reports. It never edits module data. Method, limits and what to do with
a finding: docs/printed-page-check.md. Needs torch, opencv-python and numpy,
which the site build does not install.
"""
import argparse
import json
import os
import pickle
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import torch

import plant
from page_layout import comps, crop, cropw, load, segs, words
from reader import Net, ali, dec, ed, logits, norm, ops, score, strip

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
WEIGHTS = ("reader-even-unseen.pt", "reader-odd-unseen.pt")
COLUMNS = {"g": "lines", "r": "rashi"}
LINE_PITCH = {"g": 69.5, "r": 61.5}
LETTER_WIDTH = {"g": 28.0, "r": 23.0}
DOUBLES = "יונלמבהאשת"


def fold_of(key):
    """The reader that never saw this page: Yoma was split by even and odd daf."""
    return int(key[1][:-1]) % 2


def readers():
    nets = []
    for name in WEIGHTS:
        net = Net()
        net.load_state_dict(torch.load(HERE / name, weights_only=True))
        nets.append(net)
    return nets


def segment(job):
    path, scale, edge_min = job
    page = load(path, scale)
    if page is None:
        raise SystemExit(f"cannot read {path}")
    try:
        found, gutters, block = segs(words(comps(page)[2]), 1.0, edge_min)
    except ValueError:  # no straight page edge: a warped or dark photograph
        return None
    slopes = []
    for s in found:
        long_words = [w for w in s["ws"] if w["n"] >= 3]
        if s["n"] > 15 and s["x1"] - s["x0"] > 500 and len(long_words) >= 4:
            slopes.append(np.polyfit([(w["x0"] + w["x1"]) / 2 for w in long_words], [w["yc"] for w in long_words], 1)[0])
    kept = [s for s in found if s["n"] >= 2 and s["h"] >= 27]
    out = [dict(x0=s["x0"], x1=s["x1"], yc=s["yc"], img=crop(page, s, gutters, block, 1, 40)) for s in kept]
    return out, gutters, block, float(np.median(slopes)) if slopes else 0.0


def windows(job):
    """Fixed windows across the page for the lines that segmentation missed or read badly."""
    path, scale, page_segs, gutters, block, slope, text, aligned, wide = job
    page = load(path, scale)
    left = [block[0], gutters[0][1], gutters[1][1], gutters[2][1]]
    right = [gutters[0][0], gutters[1][0], gutters[2][0], block[1]]
    spans = [(left[i], right[j]) for i in range(4) for j in range(i, 4)]
    middle = (block[0] + block[1]) / 2
    level = [s["yc"] + slope * (middle - (s["x0"] + s["x1"]) / 2) for s in page_segs]
    out = []
    for q, rows in text.items():
        good = {j: level[aligned[q, j][0]] for j in range(len(rows)) if aligned.get((q, j)) and aligned[q, j][1] <= 0.15}
        for j, row in enumerate(rows):
            letters = len(strip(norm(row)))
            if j in good or not letters or (wide is not None and (q, j) not in wide):
                continue
            if wide is not None:
                ys = {round(y) for y in level}
            else:
                before = max([x for x in good if x < j], default=None)
                after = min([x for x in good if x > j], default=None)
                guess = []
                if before is not None and after is not None:
                    guess.append(good[before] + (good[after] - good[before]) * (j - before) / (after - before))
                if before is not None:
                    guess.append(good[before] + LINE_PITCH[q] * (j - before))
                if after is not None:
                    guess.append(good[after] - LINE_PITCH[q] * (after - j))
                ys = {round(e) for e in guess} | {round(y) for e in guess for y in level if abs(y - e) < 45}
            kept = []
            for y in sorted(ys):
                if not kept or y - kept[-1] > 5:
                    kept.append(y)
            for a, b in spans:
                expected = letters * LETTER_WIDTH[q]
                if (letters > 12 and not 0.6 < (b - a) / expected < 1.6) or (letters <= 12 and b - a > 1250):
                    continue
                out += [(q, j, a, b, y, cropw(page, a, b, y, slope, middle)) for y in kept]
    return out


def read_all(nets, keyed_images):
    """Read images given as (key, image), each with the reader that never saw its page."""
    out = [None] * len(keyed_images)
    for f, net in enumerate(nets):
        idx = [i for i, (k, _) in enumerate(keyed_images) if fold_of(k) == f]
        for i, lattice in zip(idx, logits(net, [keyed_images[i][1] for i in idx])):
            out[i] = lattice
    return out


def cmd_read(args):
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    cache = REPO / "modules" / args.module / "assets" / "talmuddev"
    pages = args.daf.split(",") if args.daf else sorted(p.stem for p in Path(args.scans).glob("*.png"))
    keys = [(args.module, d) for d in pages]
    paths = {k: str(Path(args.scans) / f"{k[1]}.png") for k in keys}
    raw = {k: json.loads((cache / f"{k[1]}.json").read_text(encoding="utf-8")) for k in keys}
    text = {k: {q: raw[k][name] for q, name in COLUMNS.items()} for k in keys}
    nets = readers()
    with ProcessPoolExecutor(args.jobs) as pool:
        seg = dict(zip(keys, pool.map(segment, [(paths[k], args.scale, args.edge_min) for k in keys])))
        failed = [k[1] for k in keys if seg[k] is None]
        keys = [k for k in keys if seg[k] is not None]
        if not keys:
            raise SystemExit("no page could be read")
        lattices = read_all(nets, [(k, s["img"]) for k in keys for s in seg[k][0]])
        lines, at, aligned = {}, 0, {}
        for k in keys:
            found = seg[k][0]
            mine = lattices[at:at + len(found)]
            at += len(found)
            aligned[k] = ali({"segs": found, "T": text[k]}, [dec(o) for o in mine])
            for (q, j), hit in aligned[k].items():
                if hit:
                    s = found[hit[0]]
                    keep(lines, k + (q, j), text[k][q][j], mine[hit[0]], s["img"], (s["x0"], s["x1"], s["yc"], (s["x0"] + s["x1"]) / 2, seg[k][3]))
        for wide_pass in (False, True):
            jobs, who = [], []
            for k in keys:
                bad = {(q, j) for q in COLUMNS for j, t in enumerate(text[k][q])
                       if strip(norm(t)) and (k + (q, j) not in lines or lines[k + (q, j)]["cer"] > 0.15)}
                if wide_pass and len(bad) < 5:
                    continue
                found, gutters, block, slope = seg[k]
                slim = [{z: s[z] for z in ("x0", "x1", "yc")} for s in found]
                jobs.append((paths[k], args.scale, slim, gutters, block, slope, text[k], aligned[k], bad if wide_pass else None))
                who.append((k, (block[0] + block[1]) / 2, slope))
            views = list(pool.map(windows, jobs))
            flat = [(k, w) for (k, _, _), page in zip(who, views) for w in page]
            info = {k: (m, s) for k, m, s in who}
            for (k, w), lattice in zip(flat, read_all(nets, [(k, w[5]) for k, w in flat])):
                keep(lines, k + (w[0], w[1]), text[k][w[0]][w[1]], lattice, w[5], (w[2], w[3], w[4]) + info[k])
    unread = [f"{k[1]}:{q}{j + 1}" for k in keys for q in COLUMNS for j, t in enumerate(text[k][q])
              if strip(norm(t)) and k + (q, j) not in lines]
    flags = []
    for k, x in sorted(lines.items(), key=lambda z: (int(z[0][1][:-1]), z[0][1:])):
        diff, a, b = ops(x["read"], x["t"])
        doubled = []
        if not diff:
            base = score(x["lattice"], x["t"])
            doubled = [i for i, c in enumerate(x["t"]) if c in DOUBLES and not (i and x["t"][i - 1] == c)
                       and score(x["lattice"], x["t"][:i] + c + x["t"][i:]) - base > -2]
        for _, i, i2, j, j2 in diff:
            flags.append(dict(daf=k[1], column=k[2], line=k[3] + 1, ours=b[j:j2], scan=a[i:i2], text=x["t"], read=x["read"], at=(j + j2) / 2 / max(1, len(b))))
        for i in doubled:
            n = len(strip(x["t"][:i]))
            flags.append(dict(daf=k[1], column=k[2], line=k[3] + 1, ours=x["t"][i], scan=x["t"][i] * 2, text=x["t"], read=x["read"], at=n / max(1, len(b))))
    with open(work / "lines.pkl", "wb") as f:
        pickle.dump(dict(lines=lines, paths=paths, scale=args.scale), f)
    exact = sum(not ops(x["read"], x["t"])[0] for x in lines.values())
    (work / "flags.json").write_text(json.dumps(dict(module=args.module, pages=len(keys), failed=failed, lines=len(lines) + len(unread), exact=exact, unread=unread, flags=flags), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(keys)} pages, {len(lines) + len(unread)} lines, {exact} read letter for letter, {len(flags)} spots to look at, {len(unread)} lines not found")
    if failed:
        print("PAGES NOT READ on this copy, use another:", ", ".join(failed))
    if unread:
        print("NOT CHECKED, look at these by eye:", ", ".join(unread))


def keep(lines, key, row, lattice, image, place):
    """Keep the best reading of a line."""
    want = strip(norm(row))
    if not want:
        return
    said = dec(lattice)
    cer = ed(strip(said), want) / len(want)
    if key not in lines or cer < lines[key]["cer"]:
        lines[key] = dict(t=norm(row), read=said, cer=cer, lattice=lattice, img=image, place=place)


@lru_cache(4)
def page_image(path, scale):
    return load(path, scale)


def same_spot(view, page):
    """Find on another scan the spot shown in view, at whatever size that scan has."""
    best = (-1.0, 1.0, (0, 0))
    small = cv2.resize(page, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    for s in np.arange(0.8, 1.3, 0.03):
        t = cv2.resize(view[10:-10, 130:530], None, fx=0.5 * s, fy=0.5 * s, interpolation=cv2.INTER_AREA)
        _, m, _, at = cv2.minMaxLoc(cv2.matchTemplate(small, t, cv2.TM_CCOEFF_NORMED))
        if m > best[0]:
            best = (m, s, at)
    _, s, (x, y) = best
    part = page[max(0, 2 * y - int(10 * s)):2 * y + int(114 * s), max(0, 2 * x - int(130 * s)):2 * x + int(530 * s)]
    return cv2.resize(part, (660, 124))


def cmd_sheet(args):
    work = Path(args.work)
    saved = pickle.loads((work / "lines.pkl").read_bytes())
    flags = json.loads((work / "flags.json").read_text(encoding="utf-8"))["flags"]
    module = next(iter(saved["paths"]))[0]
    rows = []
    for n, f in enumerate(flags):
        x0, x1, y, middle, slope = saved["lines"][(module, f["daf"], f["column"], f["line"] - 1)]["place"]
        xc = x1 - f["at"] * (x1 - x0)
        yy = y + slope * (xc - middle)
        page = page_image(saved["paths"][(module, f["daf"])], saved["scale"])
        left = int(max(0, xc - 330))
        top = max(0, int(yy) - 62)
        view = page[top:top + 124, left:left + 660]
        view = np.pad(view, ((0, 124 - view.shape[0]), (0, 660 - view.shape[1])), constant_values=255)
        row = [np.full((124, 80), 255, np.uint8), view]
        cv2.putText(row[0], str(n), (4, 70), 0, 0.9, 0, 2)
        if args.second:
            row += [np.full((124, 12), 0, np.uint8), same_spot(view, page_image(str(next(Path(args.second).glob(f"{f['daf']}.*"))), args.second_scale))]
        rows.append(np.hstack(row))
        print(n, f"{f['daf']} {'Gemara' if f['column'] == 'g' else 'Rashi'} {f['line']}: ours {f['ours'] or '-'} scan {f['scan'] or '-'} in: {f['text']}")
    for s in range(0, len(rows), 10):
        cv2.imwrite(str(work / f"sheet{s // 10:02d}.png"), np.vstack(rows[s:s + 10]))


def cmd_plant(args):
    saved = pickle.loads((Path(args.work) / "lines.pkl").read_bytes())
    counts, missed = plant.run(saved["lines"], readers(), fold_of)
    planted = sum(c["planted"] for c in counts.values())
    if not planted:
        raise SystemExit("no line was fit for planting: add pages")
    noticed = sum(c["noticed"] for c in counts.values())
    print(json.dumps(counts))
    print(f"noticed {noticed} of {planted} planted letters ({100 * noticed / planted:.1f}%)")
    for key, kind, _, altered in missed:
        print("missed", key[1], key[2], key[3] + 1, kind, altered)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read")
    r.add_argument("--module", required=True)
    r.add_argument("--scans", required=True, help="folder of <daf>.png page images")
    r.add_argument("--daf", help="comma-separated pages (default: every image in the folder)")
    r.add_argument("--work", required=True)
    r.add_argument("--scale", type=float, default=1.0, help="enlarge the scan so the printed block is about 2,326 px wide")
    r.add_argument("--edge-min", type=int, default=16, help="lines that must start at the same place to mark the page edge")
    r.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    r.set_defaults(run=cmd_read)
    s = sub.add_parser("sheet")
    s.add_argument("--work", required=True)
    s.add_argument("--second", help="folder of <daf>.jpg or .png from another copy of the print")
    s.add_argument("--second-scale", type=float, default=2.0)
    s.set_defaults(run=cmd_sheet)
    t = sub.add_parser("plant")
    t.add_argument("--work", required=True)
    t.set_defaults(run=cmd_plant)
    args = p.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
