#!/usr/bin/env python3
"""
pages.py - the one place that says which pages of Kiddushin exist.

assets/pages/<daf>.json holds what belongs to one page and to nothing else:

  {"topic": "<the daf topic line>", "counts": [5, 3, 3]}

`counts` is the number of Sefaria segments in each topic, in order. A page is
part of the module when its file is here. Every script, gate and generated page
list reads this folder, so two pull requests that add different pages never
touch the same hand-written file.

The printed text of the whole tractate (assets/talmuddev, assets/tosafot,
assets/daftexts, assets/literal_en and the Sefaria witnesses) is stored for
every page, also for pages that are not here yet: a reviewer's packet shows
lines of the neighbouring pages.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES_DIR = ROOT / "assets" / "pages"

# Every amud of the tractate, 2a to 82b.
TRACTATE = [f"{n}{s}" for n in range(2, 83) for s in "ab"]

# Chapter numbers, names and boundaries. A chapter that opens in the middle of
# an amud starts on that amud; the amud itself is listed under the chapter at
# its top, as in Yoma.
CHAPTERS = [
    {"n": 1, "name_he": "הָאִשָּׁה נִקְנֵית", "name_en": "HaIsha Nikneit", "start": "2a", "end": "41a",
     "topic": "How a woman, slaves, animals and property are acquired; the commandments of parents and children"},
    {"n": 2, "name_he": "הָאִישׁ מְקַדֵּשׁ", "name_en": "HaIsh Mekadesh", "start": "41a", "end": "58b",
     "topic": "Betrothal and divorce through an agent, and who may accept them"},
    {"n": 3, "name_he": "הָאוֹמֵר לַחֲבֵירוֹ", "name_en": "HaOmer LaChaveiro", "start": "58b", "end": "69a",
     "topic": "An agent who betroths for himself; betrothal on a condition; claims about betrothal"},
    {"n": 4, "name_he": "עֲשָׂרָה יוֹחֲסִין", "name_en": "Asarah Yochasin", "start": "69a", "end": "82b",
     "topic": "The ten classes of lineage and who may marry whom; being alone together; teaching a trade"},
]


def daf_key(daf):
    return (int(daf[:-1]), daf[-1])


def load_pages():
    """{daf: page file} for every page of the module, in order."""
    out = {}
    for path in sorted(PAGES_DIR.glob("*.json"), key=lambda p: daf_key(p.stem)):
        daf = path.stem
        doc = json.loads(path.read_text(encoding="utf-8"))
        counts = doc.get("counts")
        if daf not in TRACTATE:
            raise SystemExit(f"ERROR: {path.name} is not a page of the tractate")
        if set(doc) != {"topic", "counts"} or not isinstance(doc["topic"], str) or not doc["topic"].strip():
            raise SystemExit(f"ERROR: {path.name} must hold exactly topic and counts")
        if not isinstance(counts, list) or not counts or not all(type(c) is int and c > 0 for c in counts):
            raise SystemExit(f"ERROR: {path.name}: counts must be a list of positive numbers")
        out[daf] = doc
    if not out:
        raise SystemExit("ERROR: assets/pages holds no page")
    return out


def page_list():
    return list(load_pages())


def is_whole():
    return page_list() == TRACTATE


def perek_of(daf):
    """The chapter at the top of the amud."""
    for c in CHAPTERS:
        if daf_key(daf) <= daf_key(c["end"]):
            return c["n"]
    raise SystemExit(f"ERROR: {daf} is after the last chapter")


def runs(dafs):
    """Unbroken runs of pages: [("2a", "11b"), ("42a", "44b")]."""
    out = []
    for d in dafs:
        if out and TRACTATE.index(d) == TRACTATE.index(out[-1][1]) + 1:
            out[-1] = (out[-1][0], d)
        else:
            out.append((d, d))
    return out
