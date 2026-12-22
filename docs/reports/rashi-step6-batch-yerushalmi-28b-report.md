# Rashi helper English fix, Yoma 28b line 46

Found when the measured record of 28b was assembled on 2026-12-21: the
content lint `rashi-unbracketed-verse` (standard P7) refuses a measured page
whose Rashi helper English carries a bare chapter:verse number, and this line
was in the lint baseline.

| Rashi line | Hebrew | Was | Now |
|---|---|---|---|
| 46 | ומצינו בתלמוד ירושלמי (פ"ג ה"א) כדי | and we find in the Jerusalem Talmud (3:1) that in order | and we find in the Jerusalem Talmud (chapter 3, halacha 1) that in order |

Why: the parenthesis is Rashi's own (פ"ג ה"א, chapter 3, halacha 1), so
nothing is added; the English now spells it out instead of a bare "3:1" that
reads like a verse number. Severity S3 (wording). Only the English of this
one line changes. 28b is measured again on the corrected text (version 4,
both confirmation reviews 10 of 10 planted errors, no S1 or S2).
