# External source check: Yoma 10b

Generated 2026-12-09T03:24:45+00:00 by `scripts/external_source_check.py`.

Possible repository errors (FLAG): 1. Edition variants: 4. Benign (abbreviation, spelling, label, order, catchword): 6.

## Gemara Hebrew (consonants, word level)

| Compared with | Our words | Their words | Matched | Agreement | Differences |
|---|---|---|---|---|---|
| Sefaria (Wikisource Talmud Bavli) | 123 | 122 | 122 | 99.2% | 1 |
| Sefaria (William Davidson Aramaic) | 123 | 124 | 119 | 96.8% | 4 |
| Mechon Mamre (independent edition) | 123 | 122 | 122 | 99.2% | 1 |
| Kollel Iyun Hadaf outline quotes | 123 | 140 | 117 | 95.1% | 2 |

### Where ours differs from Sefaria (Wikisource Talmud Bavli)

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| להא דתנו רבנן | כל | (none) | catchword |  |

### Where ours differs from Sefaria (William Davidson Aramaic)

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| השנה אטו שבעה | ור | ורבי | abbreviation |  |
| סבר לא גזרינן | אל | אמר ליה | text |  |
| בשאר ימות השנה | כע | כולי עלמא | text |  |
| להא דתנו רבנן | כל | (none) | catchword |  |

### Where ours differs from Mechon Mamre (independent edition)

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| להא דתנו רבנן | כל | (none) | catchword | yes |

### Where ours differs from Kollel Iyun Hadaf outline quotes

| After | Ours | Theirs | Kind | Sefaria sides with ours |
|---|---|---|---|---|
| (start) | (none) | בשלמא עירוב ומזוזה איכא למימר מדרבנן אלא מעשר מי איכא למימר מדרבנן | text | yes |
| חבוש בבית האסורין | מאן תנא להא דתנו רבנן כל | טבלאות בעברית יוסף דעת חידונים על הדף גלי מסכתא חומר בעברית | text | yes |

## Vocalized Hebrew shown in the app

Against Sefaria William Davidson Vocalized: 99.2% agreement, 1 differences.

## English

Our segments: 8. Sefaria segments: 7.
Our English not found in Sefaria: 0. Sefaria segments not shown: 0. Literal lines not taken from Sefaria's bold text: 1.

## Rashi Hebrew

Against Sefaria Rashi (Vilna Edition): 99.2% agreement, 1 differences.

| After | Ours | Sefaria | Kind |
|---|---|---|---|
| נמי לענין מזוזה | כל | (none) | catchword |

## Reader checks against independent sources

### English against the Hebrew and the Soncino translation

| Where | Ours | Sefaria | Third party | Verdict |
|---|---|---|---|---|
| yoma-010b-l19 en_lit | All the gates that were there did not have a mezuza except for the Gate of Nicanor... | (en empty; Hebrew on 10b is only the catchword kol) | Soncino 10b ends: Who has taught the following which our Rabbis have taught: | OURS_WRONG |

### Learning write-ups against the independent outline

| Where | Ours | Sefaria | Third party | Verdict |
|---|---|---|---|---|
| yoma-010b-s01 argumentFlow step-03 sourceRefs (l07, vilna 7) | note: 'The cited wording completes the objection' | l06: amar leih Rava, veha sukkat hechag bechag katani? (objection complete on l06) | Soncino: Raba said to him: But the teaching reads... Therefore says Raba: | OURS_WRONG |

### Rashi English against the Hebrew Rashi

No discrepancies found.

### Hebrew variants

| Where | Ours | Sefaria | Third party | Verdict |
|---|---|---|---|---|
| gemara-hebrew vs sefariaWdAramaic, offset 38 | אל | אמר ליה | Mechon Mamre: א"ל | TOOL_ARTIFACT |
| gemara-hebrew vs sefariaWdAramaic, offset 51 | כע | כולי עלמא | Mechon Mamre: כ"ע | TOOL_ARTIFACT |
| gemara-hebrew vs dafyomiOutlineQuotes, insert at 0 |  | (Sefaria sides with ours) | בשלמא עירוב ומזוזה איכא למימר מדרבנן... | TOOL_ARTIFACT |
| gemara-hebrew vs dafyomiOutlineQuotes, offset 117 | מאן תנא להא דתנו רבנן כל | (Sefaria sides with ours) | website navigation text | TOOL_ARTIFACT |
| literal-english yoma-010b-l19 (FLAG) | All the gates that were there did not have a mezuza except for the Gate of Nicanor... | Hebrew on 10b: כל only | Soncino 10b ends before the baraita text | FLAG_FOR_OWNER |

### Reader summary

The Hebrew agrees with Mechon Mamre and Sefaria. The only flagged Hebrew differences are abbreviation artifacts or outline-scrape noise. Our en and en_lit for l01 through l18 match the Hebrew and agree with Soncino on every step: the separating-tithes concern, Abaye's seven-days answer, Rava's objection, and Rava's two separate reasons, including the rabbinic mezuza so people will not say the High Priest is imprisoned. The Rashi helper English matches the Sefaria Vilna Rashi with no change in meaning. The daf summary and both sugya write-ups agree with the Hebrew, the Kollel Iyun outline and Soncino. One thing needs the owner: the en_lit on the catchword line l19 carries 11a's baraita text. There is also one minor sourceRef note in s01 step-03 that mislabels l07 as part of Rava's objection.

## Sources

- dafyomi:points: 200 https://www.dafyomi.co.il/yoma/points/yo-ps-010.htm
- mechonmamre:perek1: 200 https://www.mechon-mamre.org/b/l/l2501.htm
- mechonmamre:perek2: 200 https://www.mechon-mamre.org/b/l/l2502.htm
- mechonmamre:perek3: 200 https://www.mechon-mamre.org/b/l/l2503.htm
- mechonmamre:perek4: 200 https://www.mechon-mamre.org/b/l/l2504.htm
- mechonmamre:perek5: 200 https://www.mechon-mamre.org/b/l/l2505.htm
- mechonmamre:perek6: 200 https://www.mechon-mamre.org/b/l/l2506.htm
- mechonmamre:perek7: 200 https://www.mechon-mamre.org/b/l/l2507.htm
- mechonmamre:perek8: 200 https://www.mechon-mamre.org/b/l/l2508.htm
- sefaria:rashi_vilna: 200 https://www.sefaria.org/api/v3/texts/Rashi_on_Yoma.10b?version=hebrew%7CVilna%20Edition
- sefaria:wd_aramaic: 200 https://www.sefaria.org/api/v3/texts/Yoma.10b?version=hebrew%7CWilliam%20Davidson%20Edition%20-%20Aramaic
- sefaria:wd_english: 200 https://www.sefaria.org/api/v3/texts/Yoma.10b?version=english%7CWilliam%20Davidson%20Edition%20-%20English
- sefaria:wd_vocalized: 200 https://www.sefaria.org/api/v3/texts/Yoma.10b?version=hebrew%7CWilliam%20Davidson%20Edition%20-%20Vocalized%20Aramaic
- sefaria:wikisource: 200 https://www.sefaria.org/api/v3/texts/Yoma.10b?version=hebrew%7CWikisource%20Talmud%20Bavli
- soncino:halakhah.com: 200 https://www.halakhah.com/pdf/moed/Yoma.pdf

## Notes

- he.wikisource.org rate-limits this environment (HTTP 429); its Talmud text is still compared through Sefaria's imported 'Wikisource Talmud Bavli' version.
- Comparison is consonantal and word level: vowels, punctuation, quotation marks and short parenthetical verse references are ignored.
- The dafyomi.co.il outline quotes the Gemara in sections and may skip words, so its coverage figure is the meaningful one, not agreement.
- FLAG: ours differs from Sefaria in the same version family (a possible repository error). VARIANT: another edition reads differently; the 'Sefaria sides with ours' column shows whether Sefaria agrees with us there. BENIGN: an abbreviation written out in full, a plene or defective spelling (yod or vav only), a heading label such as 'matni', a passage in a different order, or the Vilna catchword (the next amud's first word printed at the foot of the page).
