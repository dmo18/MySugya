#!/usr/bin/env python3
"""Find candidate errors in Sefaria's Gemara English, by program, for a module.

This is a candidate finder, not a gate and not a ruling. It reads the stored
Sefaria snapshots (verification/<module>/sefaria/<daf>.json, Hebrew and
English per segment) and lists places where the English disagrees with the
Hebrew in a way a program can see. Every candidate still goes through the
outside-source procedure in docs/sefaria-english-corrections.md before any
correction is made, and a page with no candidate is not thereby correct.

Kinds of candidate (each was a real Sefaria error found on Yoma 11a to 15b,
2026-12-17):

  title-mismatch   English "Rabbi X" where the Hebrew has only "רב X", or
                   "Rav X" where it has only "רבי X" (Yoma 11a l26).
  supplied-speaker A name the translator added before a bold "said" (the
                   name itself is not bold, so it is not in the Hebrew) and
                   that name does not occur in the segment's Hebrew at all
                   (Yoma 11b l15).
  bold-not-in-hebrew
                   A titled name ("Rabbi X", "Rav X") in bold more often
                   than the segment's Hebrew has it (Yoma 12b l19). Bold
                   marks words translated from the Hebrew, so every bold
                   name should be there.
  verse-citation   A cited verse that shares no word with the segment's
                   Hebrew while a neighbouring verse (up to 3 away) does,
                   or a cited verse that does not exist. Needs the network
                   (Sefaria) unless --offline; fetched verses are cached
                   under .cache/sefaria-tanakh/ (not committed).

Meaning errors in a gloss (Yoma 13a l29a, 15b l09) and a verse number that
points to a verse which also shares a word (Yoma 14b l28, Exodus 30:8 for
30:7) cannot be seen by this program. They are the reviewers' job: see the
segmentEn section of docs/certification-reviewer-brief.md.

Usage:
  python3 scripts/sefaria_en_audit.py --module yoma [--range 11a 15b]
      [--offline] [--json out.json]
Exit code is 0 whether or not candidates are found; a run that cannot read
its inputs exits 2.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Transliterated name (as Sefaria's William Davidson English writes it) to the
# Hebrew name without vowels. Only names that appear with both titles.
NAMES = {
    "Yehuda": "יהודה", "Meir": "מאיר", "Yosei": "יוסי", "Shimon": "שמעון",
    "Elazar": "אלעזר", "Eliezer": "אליעזר", "Yehoshua": "יהושע",
    "Yishmael": "ישמעאל", "Akiva": "עקיבא", "Yoḥanan": "יוחנן",
    "Ḥanina": "חנינא", "Ḥiyya": "חייא", "Yitzḥak": "יצחק", "Zeira": "זירא",
    "Abba": "אבא", "Ami": "אמי", "Asi": "אסי", "Huna": "הונא",
    "Ḥisda": "חסדא", "Pappa": "פפא", "Naḥman": "נחמן", "Ashi": "אשי",
    "Kahana": "כהנא", "Sheshet": "ששת", "Yosef": "יוסף", "Yannai": "ינאי",
    "Levi": "לוי", "Shmuel": "שמואל", "Ḥananel": "חננאל", "Dimi": "דימי",
    "Avin": "אבין", "Yirmeya": "ירמיה", "Abbahu": "אבהו", "Tarfon": "טרפון",
    "Natan": "נתן", "Gamliel": "גמליאל", "Ḥanan": "חנן", "Mattana": "מתנה",
    "Adda": "אדא", "Idi": "אידי", "Yeimar": "יימר", "Ravina": "רבינא",
}
SOLO = {"Rava": "רבא", "Abaye": "אביי", "Rabba": "רבה", "Rav": "רב",
        "Shmuel": "שמואל", "Ravina": "רבינא", "Levi": "לוי"}

BOOKS = {
    "Genesis": "Genesis", "Exodus": "Exodus", "Leviticus": "Leviticus",
    "Numbers": "Numbers", "Deuteronomy": "Deuteronomy", "Joshua": "Joshua",
    "Judges": "Judges", "I Samuel": "I Samuel", "II Samuel": "II Samuel",
    "I Kings": "I Kings", "II Kings": "II Kings", "Isaiah": "Isaiah",
    "Jeremiah": "Jeremiah", "Ezekiel": "Ezekiel", "Hosea": "Hosea",
    "Joel": "Joel", "Amos": "Amos", "Obadiah": "Obadiah", "Jonah": "Jonah",
    "Micah": "Micah", "Nahum": "Nahum", "Habakkuk": "Habakkuk",
    "Zephaniah": "Zephaniah", "Haggai": "Haggai", "Zechariah": "Zechariah",
    "Malachi": "Malachi", "Psalms": "Psalms", "Proverbs": "Proverbs",
    "Job": "Job", "Song of Songs": "Song of Songs", "Ruth": "Ruth",
    "Lamentations": "Lamentations", "Ecclesiastes": "Ecclesiastes",
    "Esther": "Esther", "Daniel": "Daniel", "Ezra": "Ezra",
    "Nehemiah": "Nehemiah", "I Chronicles": "I Chronicles",
    "II Chronicles": "II Chronicles",
}
CITE_RE = re.compile(
    r"\((" + "|".join(sorted(map(re.escape, BOOKS), key=len, reverse=True))
    + r") (\d+):(\d+)(?:[-\u2013](\d+))?\)")

MARKS_RE = re.compile(r"[\u0591-\u05C7]")
TAG_RE = re.compile(r"<[^>]+>")


def plain_he(text):
    text = TAG_RE.sub(" ", text or "")
    text = MARKS_RE.sub("", text)
    text = text.replace("״", " ").replace("׳", "").replace("־", " ")
    return re.sub(r"[^\u05D0-\u05EA ]", " ", text)


def he_words(text):
    return plain_he(text).split()


def norm_word(w):
    # Spelling with or without vav/yod (ktiv male and haser) and final
    # letters should not split a match.
    w = w.translate(str.maketrans("ךםןףץ", "כמנפצ"))
    return w.replace("ו", "").replace("י", "")


def daf_list(module):
    path = os.path.join(ROOT, "modules", module, "assets", "talmuddev")
    order = []
    for name in os.listdir(path):
        m = re.fullmatch(r"(\d+)([ab])\.json", name)
        if m:
            order.append((int(m.group(1)), m.group(2)))
    return ["%d%s" % x for x in sorted(order)]


PREFIX_RE = re.compile(r"[ובכלמשדה]{0,3}")


def titled(word, title_he):
    """word is the title with up to three one-letter prefixes (ו, ד, כד, בר...)."""
    return word.endswith(title_he) and bool(PREFIX_RE.fullmatch(word[:-len(title_he)]))


def has_name(he_plain_words, title_he, name_he):
    return count_name(he_plain_words, title_he, name_he) > 0


def name_anywhere(he_plain_words, name_he):
    for w in he_plain_words:
        if w == name_he or (len(w) == len(name_he) + 1 and w[1:] == name_he):
            return True
    return False


def check_titles(en, hw):
    out = []
    text = TAG_RE.sub("", en)
    for m in re.finditer(r"\b(Rabbi|Rav) (%s)\b" % "|".join(map(re.escape, NAMES)), text):
        title, name = m.groups()
        nh = NAMES[name]
        rav = has_name(hw, "רב", nh)
        rabbi = has_name(hw, "רבי", nh)
        if title == "Rabbi" and rav and not rabbi:
            out.append(("title-mismatch", "English 'Rabbi %s', Hebrew has only רב %s" % (name, nh)))
        if title == "Rav" and rabbi and not rav:
            out.append(("title-mismatch", "English 'Rav %s', Hebrew has only רבי %s" % (name, nh)))
    return out


SPEAKER_RE = re.compile(
    r"(?:^|[^>\w])((?:Rabbi|Rav) (%s)|(%s)) <b>(?:said|says|asked|replied|objected)"
    % ("|".join(map(re.escape, NAMES)), "|".join(map(re.escape, SOLO))))


def check_speakers(en, hw):
    out = []
    for m in SPEAKER_RE.finditer(en):
        full, name, solo = m.group(1), m.group(2), m.group(3)
        nh = NAMES[name] if name else SOLO[solo]
        if not name_anywhere(hw, nh):
            out.append(("supplied-speaker", "'%s' added before a bold verb; %s is not in the segment's Hebrew" % (full, nh)))
    return out


BOLD_RE = re.compile(r"<b>(.*?)</b>", re.S)
TITLED_RE = re.compile(r"\b(Rabbi|Rav) (%s)\b" % "|".join(map(re.escape, NAMES)))


def count_name(he_plain_words, title_he, name_he):
    n = 0
    for i, w in enumerate(he_plain_words[:-1]):
        if titled(w, title_he) and he_plain_words[i + 1] == name_he:
            n += 1
    return n


def check_bold_names(en, hw):
    """A titled name inside bold more often than the Hebrew has it."""
    out = []
    counts = {}
    for span in BOLD_RE.findall(en):
        for m in TITLED_RE.finditer(TAG_RE.sub("", span)):
            counts[m.groups()] = counts.get(m.groups(), 0) + 1
    for (title, name), n in sorted(counts.items()):
        nh = NAMES[name]
        th = "רבי" if title == "Rabbi" else "רב"
        have = count_name(hw, th, nh)
        if n > have:
            out.append(("bold-not-in-hebrew", "bold '%s %s' %d time(s), Hebrew %s %s %d time(s)"
                        % (title, name, n, th, nh, have)))
    return out


class Tanakh:
    def __init__(self, offline):
        self.offline = offline
        self.dir = os.path.join(ROOT, ".cache", "sefaria-tanakh")
        self.mem = {}

    def chapter(self, book, ch):
        key = (book, ch)
        if key in self.mem:
            return self.mem[key]
        path = os.path.join(self.dir, "%s.%d.json" % (book.replace(" ", "_"), ch))
        data = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        elif not self.offline:
            url = ("https://www.sefaria.org/api/texts/%s.%d?context=0&commentary=0"
                   % (urllib.parse.quote(book.replace(" ", "_")), ch))
            for attempt in range(4):
                try:
                    with urllib.request.urlopen(url, timeout=30) as r:
                        raw = json.load(r)
                    he = raw.get("he") or []
                    data = [plain_he(v) for v in he] if isinstance(he, list) else []
                    os.makedirs(self.dir, exist_ok=True)
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False)
                    break
                except Exception:  # network trouble: retry, then give up
                    time.sleep(2 ** attempt)
        self.mem[key] = data
        return data


def overlap(verse_plain, seg_norm):
    words = {norm_word(w) for w in verse_plain.split() if len(w) >= 3}
    words.discard("")
    return len(words & seg_norm)


def check_verses(en, hw, tanakh):
    out = []
    seg_norm = {norm_word(w) for w in hw if len(w) >= 3}
    for m in CITE_RE.finditer(en):
        book, ch, v1, v2 = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
        verses = tanakh.chapter(BOOKS[book], ch)
        if verses is None:
            continue  # offline and not cached
        if not verses or v1 > len(verses):
            out.append(("verse-citation", "%s %d:%d does not exist" % (book, ch, v1)))
            continue
        last = int(v2) if v2 else v1
        cited = max(overlap(verses[v - 1], seg_norm)
                    for v in range(v1, min(last, len(verses)) + 1))
        if cited:
            continue
        best = None
        for v in range(max(1, v1 - 3), min(len(verses), last + 3) + 1):
            if v1 <= v <= last:
                continue
            score = overlap(verses[v - 1], seg_norm)
            if score >= 2 and (best is None or score > best[1]):
                best = (v, score)
        if best:
            out.append(("verse-citation", "%s %d:%d shares no word with the Hebrew; %d:%d shares %d"
                        % (book, ch, v1, ch, best[0], best[1])))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--module", required=True)
    ap.add_argument("--range", nargs=2, metavar=("FROM", "TO"))
    ap.add_argument("--offline", action="store_true",
                    help="skip verses not already in .cache/sefaria-tanakh/")
    ap.add_argument("--json", help="also write the candidates to this file")
    args = ap.parse_args()

    try:
        dafs = daf_list(args.module)
    except OSError as e:
        print("cannot list pages: %s" % e, file=sys.stderr)
        return 2
    if args.range:
        try:
            a, b = dafs.index(args.range[0]), dafs.index(args.range[1])
        except ValueError:
            print("unknown daf in --range", file=sys.stderr)
            return 2
        dafs = dafs[a:b + 1]

    tanakh = Tanakh(args.offline)
    found = []
    for daf in dafs:
        path = os.path.join(ROOT, "verification", args.module, "sefaria", daf + ".json")
        try:
            with open(path, encoding="utf-8") as f:
                snap = json.load(f)
        except OSError as e:
            print("cannot read %s: %s" % (path, e), file=sys.stderr)
            return 2
        for i, (he, en) in enumerate(zip(snap.get("he", []), snap.get("en", []))):
            hw = he_words(he)
            items = (check_titles(en, hw) + check_speakers(en, hw)
                     + check_bold_names(en, hw) + check_verses(en, hw, tanakh))
            for kind, detail in items:
                found.append({"daf": daf, "ref": "%s:%d" % (snap.get("ref") or daf, i + 1),
                              "kind": kind, "detail": detail})

    for c in found:
        print("%-5s %-28s %-18s %s" % (c["daf"], c["ref"], c["kind"], c["detail"]))
    kinds = {}
    for c in found:
        kinds[c["kind"]] = kinds.get(c["kind"], 0) + 1
    print("%d candidate(s) on %d page(s): %s" % (
        len(found), len(dafs), ", ".join("%s %d" % kv for kv in sorted(kinds.items())) or "none"))
    print("Candidates are not rulings. Each goes through docs/sefaria-english-corrections.md.")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(found, f, ensure_ascii=False, indent=2)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
