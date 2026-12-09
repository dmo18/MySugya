# External source check: Yoma 8b

Generated 2026-12-09T03:24:42+00:00 by `scripts/external_source_check.py`.

Possible repository errors (FLAG): 2. Edition variants: 4. Benign (abbreviation, spelling, label, order, catchword): 8.

## Gemara Hebrew (consonants, word level)

| Compared with | Our words | Their words | Matched | Agreement | Differences |
|---|---|---|---|---|---|
| Sefaria (Wikisource Talmud Bavli) | 206 | 205 | 205 | 99.5% | 1 |
| Sefaria (William Davidson Aramaic) | 206 | 205 | 202 | 98.1% | 4 |
| Mechon Mamre (independent edition) | 206 | 205 | 204 | 99.0% | 2 |
| Kollel Iyun Hadaf outline quotes | 206 | 215 | 187 | 90.8% | 3 |

### Where ours differs from Sefaria (Wikisource Talmud Bavli)

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| גדולה לא דתניא | לפי | (none) | catchword |  |

### Where ours differs from Sefaria (William Davidson Aramaic)

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| בו כמאן או | רמ | רבי מאיר | text |  |
| רבי יוסי דאי | ר | רבי | abbreviation |  |
| בשבת ללשכת פרהדרין | וכו | (none) | text |  |
| גדולה לא דתניא | לפי | (none) | catchword |  |

### Where ours differs from Mechon Mamre (independent edition)

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| חמישי שמא שביעי | ששי | שישי | spelling | yes |
| גדולה לא דתניא | לפי | (none) | catchword | yes |

### Where ours differs from Kollel Iyun Hadaf outline quotes

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| (start) | (none) | כמאן אזלא הא דתנו רבנן אין בין כהן השורף את הפרה לכהן גדול ביום הכפורים אלא | text | yes |
| חמישי שמא שביעי | ששי | שישי | spelling | yes |
| אותה לשכת פרהדרין | תנן התם הנחתומין לא חייבו אותן חכמים להפריש אלא תרומת מעשר וחלה בשלמא תרומה גדולה לא דתניא לפי | טבלאות בעברית יוסף דעת חידונים על הדף גלי מסכתא חומר בעברית | text | yes |

## Vocalized Hebrew shown in the app

Against Sefaria William Davidson Vocalized: 99.5% agreement, 1 differences.

## English

Our segments: 10. Sefaria segments: 9.
Our English not found in Sefaria: 0. Sefaria segments not shown: 0. Literal lines not taken from Sefaria's bold text: 0.

## Rashi Hebrew

Against Sefaria Rashi (Vilna Edition): 99.1% agreement, 3 differences.

| After | Ours | Sefaria | Kind |
|---|---|---|---|
| מלבן של צדוקים | לכך | לכן | text |
| דמאי לעלות לירושלים | או | (none) | text |
| לירושלים או לפדות | לפי | (none) | catchword |

## Reader checks against independent sources

### English against the Hebrew and the Soncino translation

| Where | Ours | Sefaria | Third party | Verdict |
|---|---|---|---|---|
| yoma-008b-l14 (en) | whenever the third of Tishrei occurs on a weekday, we remove him | same as ours | on whatever day the third of Tishri falls, we would remove him | OURS_WRONG |
| yoma-008b-l14 (speaker) | Rava said | Rava said (Hebrew אמר רבא) | Rabah said | THIRD_PARTY_WRONG |

### Learning write-ups against the independent outline

No discrepancies found.

### Rashi English against the Hebrew Rashi

| Where | Ours | Sefaria | Third party | Verdict |
|---|---|---|---|---|
| rashi-yoma-008b-003 | because of the lightheadedness they practice with him: to render him impure | מפני קל שעושין בו לטמאו בו ביום להטבילו |  | OURS_WRONG |

### Hebrew variants

| Where | Ours | Sefaria | Third party | Verdict |
|---|---|---|---|---|
| gemara-hebrew @17 vs sefariaWdAramaic | ר"מ | רבי מאיר | Mechon Mamre: ר"מ | FINE |
| gemara-hebrew @144 vs sefariaWdAramaic | ללשכת פרהדרין וכו' | ללשכת פרהדרין (no וכו') | Mechon Mamre: וכו' | FINE |
| rashi-yoma-008b-004 @39 vs sefariaVilna | לכך החמירו בטהרתו | לכן החמירו בטהרתו |  | FLAG_FOR_OWNER |
| rashi-yoma-008b-049 @325 vs sefariaVilna | לעלות לירושלים [או] לפדות | לעלות לירושלים לפדות |  | FINE |
| gemara-hebrew @0 vs dafyomiOutlineQuotes |  |  | כמאן אזלא הא דתנו רבנן אין בין כהן השורף... | FINE |
| gemara-hebrew @188 vs dafyomiOutlineQuotes | תנן התם הנחתומין ... דתניא לפי | same as ours | website navigation text | FINE |

### Reader summary

The Hebrew of 8b matches Mechon Mamre and Sefaria apart from abbreviation, catchword, and citation-marker artifacts. Our English and en_lit agree with Soncino on every step; the only meaning-level translation issue is the Sefaria-inherited gloss 'on a weekday' in Rava's statement (l14), which the Hebrew does not say. The daf summary and all three sugya write-ups follow the Hebrew flow correctly (speakers, the fourth-day objection, the Shabbat answer, Rava's conclusion, the Balvati/Parhedrin baraita, the bakers' Mishnah cut off at lefi) and keep Rashi material labeled as Rashi; no nothing-beyond-the-page defect found. One Rashi helper-English error: rashi-003 renders קל as 'lightheadedness' instead of 'leniency'. Two small Rashi Hebrew differences from Sefaria Vilna (לכך vs לכן; bracketed או) are meaning-neutral, the first flagged for owner confirmation.

## Sources

- dafyomi:points: 200 https://www.dafyomi.co.il/yoma/points/yo-ps-008.htm
- mechonmamre:perek1: 200 https://www.mechon-mamre.org/b/l/l2501.htm
- mechonmamre:perek2: 200 https://www.mechon-mamre.org/b/l/l2502.htm
- mechonmamre:perek3: 200 https://www.mechon-mamre.org/b/l/l2503.htm
- mechonmamre:perek4: 200 https://www.mechon-mamre.org/b/l/l2504.htm
- mechonmamre:perek5: 200 https://www.mechon-mamre.org/b/l/l2505.htm
- mechonmamre:perek6: 200 https://www.mechon-mamre.org/b/l/l2506.htm
- mechonmamre:perek7: 200 https://www.mechon-mamre.org/b/l/l2507.htm
- mechonmamre:perek8: 200 https://www.mechon-mamre.org/b/l/l2508.htm
- sefaria:rashi_vilna: 200 https://www.sefaria.org/api/v3/texts/Rashi_on_Yoma.8b?version=hebrew%7CVilna%20Edition
- sefaria:wd_aramaic: 200 https://www.sefaria.org/api/v3/texts/Yoma.8b?version=hebrew%7CWilliam%20Davidson%20Edition%20-%20Aramaic
- sefaria:wd_english: 200 https://www.sefaria.org/api/v3/texts/Yoma.8b?version=english%7CWilliam%20Davidson%20Edition%20-%20English
- sefaria:wd_vocalized: 200 https://www.sefaria.org/api/v3/texts/Yoma.8b?version=hebrew%7CWilliam%20Davidson%20Edition%20-%20Vocalized%20Aramaic
- sefaria:wikisource: 200 https://www.sefaria.org/api/v3/texts/Yoma.8b?version=hebrew%7CWikisource%20Talmud%20Bavli
- soncino:halakhah.com: 200 https://www.halakhah.com/pdf/moed/Yoma.pdf

## Notes

- he.wikisource.org rate-limits this environment (HTTP 429); its Talmud text is still compared through Sefaria's imported 'Wikisource Talmud Bavli' version.
- Comparison is consonantal and word level: vowels, punctuation, quotation marks and short parenthetical verse references are ignored.
- The dafyomi.co.il outline quotes the Gemara in sections and may skip words, so its coverage figure is the meaningful one, not agreement.
- FLAG: ours differs from Sefaria in the same version family (a possible repository error). VARIANT: another edition reads differently; the 'Sefaria sides with ours' column shows whether Sefaria agrees with us there. BENIGN: an abbreviation written out in full, a plene or defective spelling (yod or vav only), a heading label such as 'matni', a passage in a different order, or the Vilna catchword (the next amud's first word printed at the foot of the page).
