# Rashi source repair: six words corrected to the Vilna print (2026-12-16)

The Rashi Hebrew the app shows comes from the stored printed line lists (`modules/yoma/assets/talmuddev/<daf>.json`, key `rashi`), which were taken from talmud.dev. On pages 2a to 10b six words in those lists differ from the Vilna print. This report is the evidence for correcting them. One pull request per page carries the change; each changes only the entries named here.

## Approval

The owner approved all six corrections on a decision card on 2026-12-16 ("Fix all six now"), including recording them as known differences from Sefaria (`ownerApprovedKnownFindings`) and a fifth review round for 5b.

## How the task type is used

`rashi-source-repair` was written for one corrupted entry whose upstream is right. These six are different in kind: talmud.dev itself carries the other reading, and so does Sefaria's Rashi. The authority here is the printed page. The type is used because it is the only one that may touch the Rashi lines of a `talmuddev` file, and its escalation points (more than one entry, sources that disagree) were put to the owner, who approved the corrections one by one on the card. Nothing else in any `talmuddev` file changes: no Gemara line, no other Rashi entry, no line break.

## Evidence

Two witnesses, read independently of each other:

- Photographs of the Vilna print: hebrewbooks.org page images of the Vilna Shas volume that holds Yoma (`https://beta.hebrewbooks.org/pagefeed/hebrewbooks_org_37956_<n>.pdf`; Yoma 2a is page 206 and each amud adds one). Read by eye at high magnification.
- The typeset Vilna-layout pages published by daf-yomi.com (`https://daf-yomi.com/Data/UploadedFiles/DY_Page/<n>.pdf`; Yoma 2a is 927). Read by program, letter by letter.

| Page | Rashi line | Stored | Corrected to | Photograph (page) | Typeset | Sefaria's Rashi |
|---|---|---|---|---|---|---|
| 4a | 49 | היה ששה ימים | היו ששה ימים | היו (210) | היו | היה |
| 5a | 4 | לא כיפר נמי | לא כיפר כמי | כמי (212) | כמי | נמי |
| 5b | 56 | לרבויינהו וי"ו | לרבויינהו מוי"ו | מוי"ו (213) | מוי"ו | וי"ו |
| 5b | 62 | בגדים וגו' והלבישו | בגדים וגמר והלבישו | וגמר (213) | וגמר | וגו' |
| 6b | 11 | דמשכבה | דמשכבו | דמשכבו (215) | דמשכבו | דמשכבה |
| 9b | 7 | חורבא | חורבה | חורבה (221) | חורבה | חורבא |

Sefaria's Rashi has the stored reading at all six, so each correction is recorded as a difference in `verification/yoma/rashi_differences.json` in the same pull request, as the witness gate requires.

## What each pull request proves

- Only the named entry or entries of that page's `rashi` list change, by the letters shown above.
- `learning_data.js` is rebuilt from the changed file and nothing else.
- The stored inventory copy of the line (`docs/reports/data/rashi-translation-quality-inventory.json`) follows.
- The page's measured record was withdrawn beforehand and the page is measured again afterwards by two blind reviewers.

## What was not checked

The rest of each page's Rashi was compared with the typeset page by program (same letters on every line not listed in `docs/reports/outside-checks-2a-10b-2026-12-16.md`, section 6), but only the six words above were read on the photographs.
