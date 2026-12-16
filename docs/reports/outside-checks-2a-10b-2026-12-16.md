# Outside checks on Yoma 2a to 10b (2026-12-16)

These checks were run after all 18 pages reached MEASURED. They cover parts the measured process lists as "not checked". Nothing here says a page is free of error; each section says what was compared, with what, and what was left out.

## 1. Cross-page links

What: every id in `relatedSugyot` and `requiresUnderstanding` on the 18 pages that points to another topic (105 references, 39 of them to another amud).

How: by program, each id was resolved against all learning files; by hand, each cross-amud reference was read beside the title of the topic it points to.

Result: all ids resolve. No reference points to a topic that does not fit the stated relation. Not checked: whether a better target exists.

## 2. Sefaria English (owner layer)

What: the English shown beside each Gemara segment.

How: `fetch_sefaria_snapshot.py --compare` for the 18 pages against live Sefaria on 2026-12-16.

Result: 0 drift findings, so the stored copy equals what Sefaria serves. The exact-text gate already proves the app shows the stored copy.

Reviewer notes on the English itself, for the owner (not changed, since this layer is Sefaria's text):

- 2b, segment l19: Sefaria explains "its mitzva is numerous" as numerous offerings; Rashi on the page explains it as many commandments, and the write-up follows Rashi.
- 6a, segment l15: typos ("twenty-fours", "had with relations").
- 9b, segment l47: Sefaria assigns the roles in the second pairing opposite to Rashi on the page, and the write-up follows Rashi.

Not checked: a full read of the Sefaria English against the Hebrew for errors of its own.

## 3. Gemara words against a second transcription

What: the stored printed line lists (`assets/talmuddev/<daf>.json`), which the structure gate aligns word for word with the shown Hebrew.

How: compared word by word with the "Wikisource Talmud Bavli" text that Sefaria serves, after removing vowels, punctuation and Wikisource's verse references.

Result: the two agree on every word of all 18 pages except:

- the page-end catchword (in the line lists, not in Wikisource), as expected
- 2a: Wikisource opens with the heading word for the Mishnah, the line list does not
- 4b: Wikisource carries a second, square-bracketed "dichtiv vayikra el Moshe bayom hashevi'i" that the line list does not have
- 6a: a marginal reference letter in the line list
- 10a: one parenthesised letter (vav) before "ha'ayil"

Not checked: either text against a photograph of the print.

## 4. Gemara line breaks against a typeset Vilna-layout page

What: where each printed Gemara line begins and ends.

How: the page PDFs published by daf-yomi.com (a modern typesetting that keeps the Vilna page layout) were read by program; words were grouped into rows by position and each stored printed line was looked for as one row.

Result: 581 of 607 lines were found as one row with the same words. The other 26 differ only by what looks like text-extraction noise (a dropped letter, a word next to a colon, bracketed words); in each the neighbouring words show the same line boundary. Four of them (3a line 16, 4a line 31, 7a lines 22 and 23) could not be confirmed either way by program.

This check confirmed the two known wrong line labels: 6a segment Yoma.6a.13 starts on line 31 (labelled 30) and 7b segment Yoma.7b.2 starts on line 5 (labelled 4). Both labels are now corrected and both pages measured again on the corrected text: the owner approved the two guard changes this needed on decision cards on 2026-12-16 (PR 842), 7b was corrected in PR 843 and 6a in PR 845. Each corrected page was read by two blind reviewers who caught 10 of 10 planted errors and reported no S1 or S2.

Not checked: a photograph of the 1880s print. The typeset edition can differ from it.

## 5. Rashi and Tosafot lines

The same program check was tried on the Rashi lines. About two thirds of the 742 lines were found on one row; for the rest the text extraction of the commentary columns is too broken to tell a real difference from noise. So Rashi and Tosafot line breaks are not confirmed by this check. The Rashi and Tosafot wording is compared with Sefaria's text by the existing witness gates, which record 57 small differences on these pages (mostly verse-reference numbering and spelling).

Still needed for these two layers: a look at page images by eye, or a better text source.
