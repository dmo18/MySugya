#!/usr/bin/env python3
"""Tests for scripts/sefaria_en_audit.py: each kind of candidate is found on
the real Sefaria error it was built from, and a correct line gives none."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sefaria_en_audit as a  # noqa: E402

FAILS = []


def check(name, cond):
    if not cond:
        FAILS.append(name)
    print(("OK: " if cond else "FAIL: ") + name)


def kinds(en, he, tanakh=None):
    hw = a.he_words(he)
    out = a.check_titles(en, hw) + a.check_speakers(en, hw) + a.check_bold_names(en, hw)
    if tanakh:
        out += a.check_verses(en, hw, tanakh)
    return [k for k, _ in out]


class FakeTanakh:
    def __init__(self, chapters):
        self.chapters = chapters

    def chapter(self, book, ch):
        return self.chapters.get((book, ch), [])


# Yoma 11a l26: אמר ליה רב יהודה rendered "Rabbi Yehuda".
he = "תני רב כהנא קמיה דרב יהודה ... אמר ליה רב יהודה: טעמא דרוחצות"
check("title-mismatch found", "title-mismatch" in kinds("<b>Rabbi Yehuda said to him: The reason</b>", he))
check("title-mismatch clean", kinds("<b>Rav Yehuda said to him: The reason</b>", he) == [])

# Prefixed titles count: ולרב יהודה, ברבי שמעון.
check("prefixed title clean", kinds("<b>And according to Rav Yehuda,</b>", "ולרב יהודה סתמא") == [])
check("bar Rabbi clean", kinds("<b>Rabbi Elazar, son of Rabbi Shimon, says</b>", "רבי אלעזר ברבי שמעון אומר") == [])

# Yoma 11b l15: "Rava <b>said to him:</b>" with no Rava in the Hebrew.
check("supplied-speaker found", "supplied-speaker" in kinds("Rava <b>said to him:</b> Go", "אמר ליה: זיל"))
check("supplied-speaker clean when named", kinds("Rava <b>said to him:</b> Go", "אמר ליה רבא: זיל") == [])

# Yoma 12b l19: a second bold Rabbi Yehuda the Hebrew does not have.
he12 = "להביא מצנפת ואבנט להרמת הדשן, דברי רבי יהודה"
check("bold-not-in-hebrew found", "bold-not-in-hebrew" in kinds(
    "<b>the words of Rabbi Yehuda.</b> <b>Rabbi Yehuda says:</b> It comes", he12))
check("bold-not-in-hebrew clean", kinds("<b>the words of Rabbi Yehuda.</b> It comes", he12) == [])

# Verse citations: a cited verse with no shared word while a neighbour has two.
t = FakeTanakh({("Exodus", 30): ["", "", "", "", "", "",
                                 "והקטיר עליו אהרן קטרת סמים בבקר בבקר בהיטיבו את הנרת יקטירנה",
                                 "ובהעלת אהרן את הנרת בין הערבים יקטירנה"],
                ("II Chronicles", 35): ["", "", "ויאמר ללוים המבינים"]})
hev = "דכתיב בבקר בבקר בהיטיבו את הנרות"
check("verse-citation clean", kinds("<b>\u201cEvery morning\u201d</b> (Exodus 30:7)", hev, t) == [])
check("verse-citation found", "verse-citation" in kinds(
    "<b>\u201cEvery morning\u201d</b> (Exodus 30:5)", "דכתיב והקטיר עליו אהרן קטרת", t))
check("verse-citation missing verse", "verse-citation" in kinds("text (I Chronicles 35:3)", "ויאמר ללוים", t))
check("verse-citation II Chronicles", kinds("text (II Chronicles 35:3)", "ויאמר ללוים", t) == [])

print("sefaria_en_audit tests: %d failed" % len(FAILS) if FAILS else "sefaria_en_audit tests: all passed")
sys.exit(1 if FAILS else 0)
