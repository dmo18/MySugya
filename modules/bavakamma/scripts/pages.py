#!/usr/bin/env python3
"""
pages.py - the one place that says which pages of Bava Kamma exist.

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

# Every amud of the tractate, 2a to 119b.
TRACTATE = [f"{n}{s}" for n in range(2, 120) for s in "ab"]

# Chapter numbers, names and boundaries. A chapter that opens in the middle of
# an amud starts on that amud; the amud itself is listed under the chapter at
# its top, as in Yoma.
CHAPTERS = [
    {"n": 1, "name_he": "אַרְבָּעָה אָבוֹת", "name_en": "Arba'ah Avot", "start": "2a", "end": "17a",
     "topic": "The main kinds of damage: the ox, the pit, grazing and fire; how payment is made; the ordinary and the forewarned ox"},
    {"n": 2, "name_he": "כֵּיצַד הָרֶגֶל", "name_en": "Keitzad HaRegel", "start": "17a", "end": "27a",
     "topic": "Damage an animal does by walking and by eating, pebbles it kicks, and a person who does damage"},
    {"n": 3, "name_he": "הַמַּנִּיחַ", "name_en": "HaMeniach", "start": "27a", "end": "36a",
     "topic": "Jugs and other hazards left in the public domain, people who collide, and one ox that gores another"},
    {"n": 4, "name_he": "שׁוֹר שֶׁנָּגַח אַרְבָּעָה וַחֲמִשָּׁה", "name_en": "Shor SheNagach Arba'ah VaChamishah", "start": "36a", "end": "46a",
     "topic": "An ox that gores several times, and an ox that kills a person"},
    {"n": 5, "name_he": "שׁוֹר שֶׁנָּגַח אֶת הַפָּרָה", "name_en": "Shor SheNagach Et HaParah", "start": "46a", "end": "55a",
     "topic": "An ox that gores a pregnant cow, animals brought into another's yard, and damage by a pit"},
    {"n": 6, "name_he": "הַכּוֹנֵס", "name_en": "HaKones", "start": "55b", "end": "62b",
     "topic": "Guarding a flock, what an animal eats in another's field, and damage by fire"},
    {"n": 7, "name_he": "מְרוּבָּה", "name_en": "Merubah", "start": "62b", "end": "83a",
     "topic": "Double payment, and four or five times for a stolen animal that was slaughtered or sold"},
    {"n": 8, "name_he": "הַחוֹבֵל", "name_en": "HaChovel", "start": "83b", "end": "93a",
     "topic": "One who injures another person: the five payments"},
    {"n": 9, "name_he": "הַגּוֹזֵל עֵצִים", "name_en": "HaGozel Etzim", "start": "93b", "end": "111a",
     "topic": "A robber who changed what he took, craftsmen who spoil their work, and returning what was robbed with an oath"},
    {"n": 10, "name_he": "הַגּוֹזֵל בָּתְרָא", "name_en": "HaGozel Batra", "start": "111b", "end": "119b",
     "topic": "Robbed goods that reached heirs or buyers, saving one's property from robbers, and buying what may be stolen"},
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
    return out  # empty until the first finished page lands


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
