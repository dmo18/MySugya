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

## 6. Second round, later on 2026-12-16

Three layers that sections 3 to 5 left open were checked again with better tools. Two new witnesses were used: a letter-level reading of the typeset pages (letters grouped into rows and columns by position and type size, which avoids the broken word spacing that spoiled the first attempt), and photographs of the Vilna print itself (hebrewbooks.org page images of the Vilna Shas volume that holds Yoma), read by eye.

### 6.1 Line breaks of Rashi, Tosafot and Gemara against the typeset page

Each stored printed line was looked for on the typeset page as a run of letters that starts and ends at a row edge or column gap. Vowels, punctuation, final letter forms and parenthesised citations were ignored.

| Layer | Lines compared | Same letters, same start and end | Start and end agree, letters differ | Not confirmed by program |
|---|---|---|---|---|
| Gemara | 611 | 593 | 8 | 10 |
| Rashi | 748 | 702 | 15 | 31 |
| Tosafot | 1000 | 896 | 24 | 80 |

Every line in the last two columns was then read against the typeset row it belongs to. No line break difference was found in any of the three layers. The unmatched lines are explained by type the program does not read as part of the line (parenthesised and bracketed words, citations in small type, the opening words of a comment, which are set in another face) and by the word differences listed in 6.3. For Tosafot, 61 of the 80 match at the line end only because the large opening word is not measured, 12 match at the start only because a citation runs over the line end, and 7 short lines (an opening word and little else) are not confirmed either way.

### 6.2 Gemara line breaks against the photographed print

The four Gemara lines that section 4 could not confirm (3a line 16, 4a line 31, 7a lines 22 and 23) and the two corrected labels (6a line 31, 7b line 5) were read on the photographed Vilna pages. All six stand as stored: each line begins and ends with the stored words.

### 6.3 Rashi wording: the shown Hebrew against the Vilna print

The Rashi Hebrew the app shows comes from the stored printed line list. On these 18 pages it differs from the typeset page in ten places. Six are a different word or letter; all six were then read on the photographed Vilna page, and in all six the photograph agrees with the typeset page, not with the stored line:

| Page, Rashi line | Stored (shown in the app) | Vilna print | Effect |
|---|---|---|---|
| 4a line 49 | היה ששה ימים | היו ששה ימים | grammar only |
| 5a line 4 | לא כיפר נמי (שלא קיים) | לא כיפר כמי (שלא קיים) | "also" against "like one who"; the helper English follows the stored word |
| 5b line 56 | וי"ו מוסיף | מוי"ו מוסיף | none for the reader |
| 5b line 62 | בגדים וגו' והלבישו | בגדים וגמר והלבישו | none: וגמר is "etc." written out, and the helper English says "etc." |
| 6b line 11 | דמשכבה | דמשכבו | "her bedding" against "his bedding"; the helper English already says "his" |
| 9b line 7 | חורבא | חורבה | spelling |

Four more are spelling only and were not read on the photograph: 2b line 2 (ציבור / צבור), 5b line 57 (שנצטווה / שנצטוה), 6a line 38 (יבא / יבוא), 6a line 43 (לבוא / לבא).

Sefaria's Rashi has the stored reading at 5a, 6b and 9b, so the existing witness gate (which compares with Sefaria) could not see these. None of them is corrected here: the Rashi Hebrew is protected source text, each page has a measured record that a change would make stale, and 5b has used its four review versions. They are logged for the owner's decision. The owner approved correcting all six on a decision card on 2026-12-16 ("Fix all six now"), including a fifth review round for 5b and recording them as known differences from Sefaria. The five measured records were withdrawn (PR 849), the six words were corrected to the print (PRs 850, 851, 852, 854, 855, with the helper English of 5a line 4 in PR 853), an independent reader who was not told the expected reading confirmed all six from the photographs and the typeset pages, and each page was measured again on the corrected text by two new blind reviewers. Each of the ten reviewers caught 9 or 10 of 10 planted errors and none reported a real S1 or S2. The six places are recorded in `verification/yoma/rashi_differences.json`, since Sefaria keeps the old readings.

Tosafot (shown as a text-only column): seven places where the stored line and the typeset page differ by a letter or a word were found and not read on the photograph: 5a line 16 (ונתה / ונתת), 5a line 53 (ביה / ב), 5b line 45, 6b line 56 (דוהזב / דהזב), 8a line 38 (לשנויא / לשנויי), 8a line 44 (פלוגתא / פלוגתיה), 8a line 58 (אזנך / אזניך).

Gemara: the 593 matched lines are letter for letter the same as the typeset page. The other 18 differ only by parenthesised or bracketed words and by single-word lines the program could not place; one line (5b line 11) differs by one vav.

### 6.4 The shown Sefaria English

A program scan of the English on these 18 pages (doubled words, spacing and punctuation slips, and words that occur only once in the whole tractate) found three slips, all in Sefaria's own text:

- 6a, segment 7: "within twenty-fours after having relations"
- 6a, segment 7: "the man who had with relations with her" (twice)
- 8a, segment 1: "teaching that that he should not be distracted"

They are not corrected here; a correction goes through `en_corrections.json` with the owner's approval and would make the page's measured record stale.

### 6.5 The same Rashi letter check on the whole tractate

The program check of 6.1 was then run on the Rashi lines of all 173 pages. Of 8,740 lines compared, 8,281 have the same letters and the same start and end as the typeset page. 156 lines on 90 pages differ by a letter or a word, and 43 could not be placed by program. The list is in `docs/reports/data/yoma-rashi-vilna-letter-candidates.json`. These are candidates, not findings: only the six in 6.3 were read on a photograph. The list is meant to be read against the photographed page when each page is certified.

### What this round did not check

- The letters of whole pages against the photographs. Only the places listed above were read on a photograph.
- Whether Sefaria's English translates the Hebrew correctly. The scan finds slips of typing, not of meaning.
- Tosafot wording against the photograph.
- Pages after 10b, beyond the program list of 6.5.
