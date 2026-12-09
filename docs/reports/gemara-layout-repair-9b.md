# Gemara layout repair, Yoma 9b line 1

Owner-approved correction (D, decision card 2026-12-09 15:03 UTC) of one word in the raw Vilna page layout.

- File: `modules/yoma/assets/talmuddev/9b.json` key `lines[0]`, and line 1 of `modules/yoma/assets/daftexts/9b.txt`.
- Before: `שהו את קיניהן מיהא מעלה עליהן הכתוב`
- After: `ששהו את קיניהן מיהא מעלה עליהן הכתוב`
- The displayed Gemara Hebrew (from Sefaria via source_store.js) already read ששהו; only the raw layout file was wrong. No line count, boundary or lineRange changes.

## Evidence

- Live Sefaria Hebrew (Wikisource and William Davidson Aramaic versions) begins 9b with ששהו.
- Blind outside check A (Sefaria texts and commentaries): the first Rashi on 9b opens "ששהו את קיניהן".
- Blind outside check B (no Sefaria): Mechon Mamre reads "...טועה מתוך [דף ט,ב] ששהו את קיניהן" (https://mechon-mamre.org/b/l/l2501.htm); dafyomi.co.il Background 9b cites "[line 1] ששהו את קיניהן" (https://www.dafyomi.co.il/yoma/backgrnd/yo-in-009.htm).

The 9a page-final catchword line "ששהו" is the printed catchword and is unchanged.

## Re-certification

rawHebrew is part of each sugya's source fingerprint, so yoma-009b-s01 (lines 1-9) was re-certified on the corrected text in this PR: fresh first pass (rv3h-first-9b, VERIFIED), independent second pass (rv3h-second1-9b, CONFIRMED), and final whole-record audit (rv3h-final-9b), all recorded with `scripts/semantic_review_state.py`. No other sugya covers line 1.
