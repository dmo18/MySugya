# Sefaria English and print items flagged on 5b and 11a to 15b: outside-source check (2026-12-17)

The measured certification of 11a to 15b flagged seven lines of the shown
Sefaria English (owner layer) and one word of the stored Vilna print wording.
The owner asked for five trustworthy outside sources per item and handed the
call to Claude ("I am not the expert on this", 2026-12-17, message
cmsg_01S9Qp6SdGLURg9CpaL7vX2K6DF78k8g2WnFJw6Pdtzeuv; standing instruction not
to pause with questions, message cmsg_01S9Qp6SdGLURg9CpaL7vX2KRVACmjgvA2iBcEqjt7snsL).

## Sources

- Soncino English translation of Yoma (1938): https://www.halakhah.com/pdf/moed/Yoma.pdf
- Goldschmidt German translation (1929), on Sefaria: `https://www.sefaria.org/api/v3/texts/Yoma.<daf>?version=german`
- Rashi on Yoma (Vilna text), on Sefaria: `https://www.sefaria.org/api/v3/texts/Rashi_on_Yoma.<daf>`
- Kollel Iyun Hadaf Point by Point outlines: `https://www.dafyomi.co.il/yoma/points/yo-ps-0NN.htm`
- Wikisource Talmud Bavli (on Sefaria) and mechon-mamre: https://mechon-mamre.org/b/l/l2501.htm
- Steinsaltz Hebrew commentary (the original behind Sefaria's English; used to tell a copying slip from his own reading): `https://www.sefaria.org/api/v3/texts/Steinsaltz_on_Yoma.<daf>`
- Torah text, Exodus 29:1 and 30:7 to 8
- Vilna page photograph (hebrewbooks.org), read blind on 2026-12-16 (docs/reports/pipeline-verification-2026-12-16.md, section 4)

Two blind outside checkers on two models (opus, sonnet) were then given only
the Hebrew, the current English and the proposed English for the six English
items and asked to find their own sources. Both confirmed all six. Their
files: `docs/reports/data/sefaria-english-check-2026-12-17/check-a.json`
(opus) and `check-b.json` (sonnet); the items they saw are in `items.json`.

## Rulings

| Item | Finding | Ruling | Action |
|---|---|---|---|
| 11a l26 | "Rabbi Yehuda said to him" for אמר ליה רב יהודה | Error (wrong person). Soncino "Rab Judah", Steinsaltz Hebrew, Wikisource, mechon-mamre, Kollel Iyun Hadaf all have Rav | english-correction |
| 11b l15 | "Rava said to him" for אמר ליה with no name; Rava asked the question in l10 | Error (wrong speaker). Soncino "He replied", Goldschmidt "Jener erwiderte", Steinsaltz Hebrew and Wikisource name no one, Kollel Iyun Hadaf gives it as the reciter's answer | english-correction: Rav Shmuel bar Yehuda |
| 12b l19 | Bold "Rabbi Yehuda says:" where the Hebrew names him only at the end (דברי רבי יהודה) | Error, no change of meaning | english-correction |
| 13a l29a | "since the divorce takes effect only if neither of the women dies" after the condition "that one of you dies" | Error in Steinsaltz's own gloss (his Hebrew says the same). Soncino nn. 17 to 18, Goldschmidt n. 232, Rashi (שהרי כל ימי חייה קשורה בו), Kollel Iyun Hadaf: the condition hangs on the wife's own life | english-correction |
| 14a l10 | Added "therefore it is appropriate to prohibit his performance of the service" | Not an error. Steinsaltz Hebrew says the same and Tosafot Yeshanim (cited in Soncino n. 5) reads the passage this way: but for Yom Kippur he could not serve, lest he eat of the sacrifices. A compressed gloss, ruled minor | No change |
| 14b l28 | "He shall burn it" cited as Exodus 30:8 | Error: both phrases are in Exodus 30:7 (Torah text; Soncino "Ibid. in the same passage"; Goldschmidt n. 256). Steinsaltz Hebrew has the same slip | english-correction |
| 15b l09 | "Since the animal ... is slaughtered to the north of the altar" as the reason the northeast corner comes first | Error in Steinsaltz's own gloss. Rashi, Soncino n. 7, Goldschmidt and Kollel Iyun Hadaf: every circuit starts from the south and turns right, passes the southeast corner (no base), so the northeast is met first | english-correction |
| 5b print line 11 | Stored print line has אותם | Error in the stored print wording (talmud.dev): the Vilna photograph, Sefaria's unpointed Vilna-based Aramaic, mechon-mamre and the verse (Exodus 29:1 אֹתָם) all have אתם; only Wikisource has אותם | Deferred, see below |

## What happens to the measured pages

The shown English is part of each page's measured fingerprint, so the six
corrected pages (11a, 11b, 12b, 13a, 14b, 15b) are withdrawn in this pull
request, corrected one page per pull request through `english-correction`,
and measured again blind under standard 1.2 before they count as checked.
Until then the app shows "Not yet checked" on their topics.

The 5b print-wording fix is a one-letter spelling in the layer only the Vilna
page view shows; the study view shows Sefaria's pointed text, which is right.
Fixing it changes the source fingerprint of the 5b topics and needs a fresh
certification and measurement of 5b, so under the standard's rule for small
findings it waits for the next time 5b is opened, when it is fixed with
`gemara-layout-repair` together with any other logged item.
