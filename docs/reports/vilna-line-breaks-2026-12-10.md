# Vilna line break corrections, 2026-12-10

Task type `vilna-line-breaks`. Break positions only: no letter, vowel, mark, punctuation, English text, `vilna_line` label or line id changes (`scripts/check_line_break_only.py` proves it in the scope check).

Owner approval: D approved fixing line breaks to match the printed page on 2026-12-10 ("No word changes, only where lines break"), each confirmed by two outside sources; the coordinator relayed on 2026-12-10 12:23 UTC that the same holds for the pages after 10b.

## Method

1. `python3 scripts/vilna_break_audit.py --module yoma` aligned every Gemara segment word on all 173 pages to the cached printed-line list (`assets/talmuddev/<daf>.json`, from talmud.dev, which follows the HebrewBooks Vilna pages). It found 22 segments on 19 pages whose breaks put words on the wrong printed line while the segment's `vilna_line` label is right.
2. Each of those line edges was then read by eye on the e-daf.com scan of the printed Vilna page (second source). All 22 agree with the line list. One further candidate (50a line 55) came from a flaw in an early version of the tool, was refuted by the scan and is not changed.
3. `--apply` moved the breaks; `learning_data.js` was rebuilt.

## Not covered

- 19 segments whose `vilna_line` label itself is early (first word sits on a later printed line): 7b l04, 11b l41b, 15b l30, 27b l10, 33a l09, 34a l02b, 39b l47c, 40a l23, 40b l07, 47b l37, 48b l01b, 52b l05, 52b l14, 58a l02, 59a l06, 81a l48b, 83b l01b, 85a l01b, 87b l26. A label change renames the line id, so these belong to each page's certification path. 5b and 6a were excluded because another change owns them.
- 3 places the tool could not decide and left as they are: 48a lines 12 to 13, 65a lines 41 to 42, 73b lines 23 to 24. Not checked on a scan.
- Missing catchword rows at the foot of pages (separate, needs a new row).
- The scans were read by one reader (Claude). Rashi line breaks were not part of this check.

## Changes

| Page | Segment | Change |
|---|---|---|
| 11b | yoma-011b-l15 | remove break after גבוהה, before עשרה (printed line 18 starts there) |
| 11b | yoma-011b-l15 | add break after עשרה, before ואין (printed line 19 starts there) |
| 11b | yoma-011b-l21 | add break after שלשה, before ואין (printed line 22 starts there) |
| 11b | yoma-011b-l21 | remove break after ואין, before ברחבה (printed line 22 starts there) |
| 12b | yoma-012b-l33 | add break after רבי, before יוסי (printed line 34 starts there) |
| 12b | yoma-012b-l33 | remove break after יוסי, before אומר: (printed line 34 starts there) |
| 16a | yoma-016a-l26 | remove break after מתוכה,, before היורדות (printed line 26 starts there) |
| 16a | yoma-016a-l26 | add break after היורדות, before מעזרת (printed line 27 starts there) |
| 16a | yoma-016a-l26 | remove break after אמה., before ותנן: (printed line 27 starts there) |
| 16a | yoma-016a-l26 | add break after בין, before האולם (printed line 28 starts there) |
| 16a | yoma-016a-l26 | remove break after אמה,, before ושתים (printed line 28 starts there) |
| 16a | yoma-016a-l26 | add break after אמה, before ושילחה (printed line 29 starts there) |
| 16b | yoma-016b-l01 | remove break after היכל,, before אחת (printed line 1 starts there) |
| 16b | yoma-016b-l01 | add break after אמה, before לצפון, (printed line 2 starts there) |
| 16b | yoma-016b-l01 | remove break after לדרום,, before נמצא (printed line 2 starts there) |
| 16b | yoma-016b-l01 | add break after מכוון, before כנגד (printed line 3 starts there) |
| 16b | yoma-016b-l03 | add break after מדות, before רבי (printed line 4 starts there) |
| 16b | yoma-016b-l03 | add break after משכחת, before ליה? (printed line 5 starts there) |
| 16b | yoma-016b-l03 | remove break after ליה?, before והתנן: (printed line 5 starts there) |
| 16b | yoma-016b-l03 | add break after מאה, before ושמונים (printed line 6 starts there) |
| 16b | yoma-016b-l03 | remove break after אמה;, before מקום (printed line 8 starts there) |
| 16b | yoma-016b-l03 | add break after מקום, before דריסת (printed line 9 starts there) |
| 16b | yoma-016b-l03 | remove break after אמה;, before מזבח (printed line 9 starts there) |
| 16b | yoma-016b-l03 | add break after שלשים, before ושתים; (printed line 10 starts there) |
| 16b | yoma-016b-l03 | add break after בית, before הכפורת. (printed line 12 starts there) |
| 19a | yoma-019a-l11 | remove break after אומר:, before לשכת (printed line 14 starts there) |
| 19a | yoma-019a-l11 | add break after וגג, before שלשתן (printed line 15 starts there) |
| 26b | yoma-026b-l18 | remove break after רבי, before שמעון (printed line 18 starts there) |
| 26b | yoma-026b-l18 | add break after יוחאי, before אומר: (printed line 19 starts there) |
| 28b | yoma-028b-l19 | remove break after דאמר, before רבי (printed line 23 starts there) |
| 28b | yoma-028b-l19 | add break after רבי, before חמא (printed line 24 starts there) |
| 31a | yoma-031a-l20 | remove break after ברום, before שלש (printed line 24 starts there) |
| 31a | yoma-031a-l20 | add break after שלש, before אמות. (printed line 25 starts there) |
| 39b | yoma-039b-l30 | remove break after שנכנסו, before גוים (printed line 30 starts there) |
| 39b | yoma-039b-l30 | add break after גוים, before להיכל (printed line 31 starts there) |
| 40a | yoma-040a-l10 | add break after רבי, before שמעון (printed line 11 starts there) |
| 40a | yoma-040a-l10 | remove break after שמעון, before לא (printed line 11 starts there) |
| 52b | yoma-052b-l35 | add break after ואתיא, before ״משמרת״ (printed line 36 starts there) |
| 58a | yoma-058a-l20 | remove break after הכי, before בעא (printed line 20 starts there) |
| 58a | yoma-058a-l20 | add break after בעא, before מיניה: (printed line 21 starts there) |
| 69b | yoma-069b-l35 | remove break after ואמר:, before גוים (printed line 37 starts there) |
| 69b | yoma-069b-l35 | add break after מקרקרין, before בהיכלו, (printed line 38 starts there) |
| 77a | yoma-077a-l09 | remove break after עולם,, before דיי (printed line 10 starts there) |
| 77a | yoma-077a-l09 | add break after דיי, before לטובים (printed line 11 starts there) |
| 77a | yoma-077a-l43 | remove break after לא, before הוה (printed line 44 starts there) |
| 77a | yoma-077a-l43 | add break after איכא, before דאמרי: (printed line 45 starts there) |
| 78a | yoma-078a-l37 | remove break after בן, before חקולא (printed line 39 starts there) |
| 78a | yoma-078a-l37 | add break after רגליו,, before ואמר: (printed line 40 starts there) |
| 79b | yoma-079b-l09 | remove break after דהוו, before להו (printed line 9 starts there) |
| 79b | yoma-079b-l09 | add break after להו, before פירי, (printed line 10 starts there) |
| 80b | yoma-080b-l23 | remove break after ואמר, before רב (printed line 24 starts there) |
| 80b | yoma-080b-l23 | add break after רב, before פפא: (printed line 25 starts there) |
| 82a | yoma-082a-l06 | add break after ליכא., before בן (printed line 12 starts there) |
| 82a | yoma-082a-l06 | add break after —, before משלימין (printed line 13 starts there) |
| 84b | yoma-084b-l22 | remove break after ידי, before גוים, (printed line 22 starts there) |
| 84b | yoma-084b-l22 | add break after גוים,, before ולא (printed line 23 starts there) |

Result after the change: `vilna_break_audit.py` reports 0 misplaced breaks (labels aside); `lint:content:yoma` segment-continuity hits fall by 4; certification report and measured records are unchanged.
