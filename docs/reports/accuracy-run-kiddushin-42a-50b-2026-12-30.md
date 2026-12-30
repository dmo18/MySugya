# Accuracy run, Kiddushin 42a to 50b (2026-12-30)

The owner asked for all 18 pages to be run through the whole accuracy plan. Claude models did all the reading. Every page was already MEASURED when the run began, so this run looked for what that review had missed.

## Phase 1: Hebrew and page layout

- All offline checks passed, and the stored Sefaria text equals what Sefaria served that day.
- `sefaria_en_audit.py` gave 3 candidates (42b l36, 44b l12, 48a l16). None is an error.
- The 264 places where the scan reading and our text differ were listed. Nearly all are words cut off at the edge of a column. The doubtful ones and all of 47b were checked by eye on the scan. No difference changes a meaning. Only one scan was used.

## Phase 2: blind reading

- Two readers per page (opus and sonnet), 36 readings. Each packet held planted errors and Sefaria's old wording on the 19 lines already corrected on these pages.
- Planted errors caught: write-up and Rashi 344 of 360, English 104 of 108.
- Known real English errors caught: opus 10 of 19, sonnet 6 of 19, together 11 of 19.
- New errors in the write-ups, Rashi English, Rashi placement, source links or line ranges: none.
- Because 11 of 19 is too low, one more reader (opus) gave a verdict on every added explanation in the English, one by one: 1258 explanations. It flagged all 19 known lines. For a few of them the reason it gave was not the recorded one. Tool: `scripts/gloss_packet.py`.
- Limit: this counts only errors somebody had already found. It does not show how many unknown errors are left.

## Phase 3: rulings

Every finding with its ruling is in `docs/reports/data/accuracy-run-kiddushin-42a-50b-2026-12-30/gloss-findings.json`.

Twelve lines went to two blind checkers on two models with outside sources (`items.json`, `checker-a.json`, `checker-b.json`). Neither rejected any new wording.

| Line | opus | sonnet | Result |
| --- | --- | --- | --- |
| 42b l09, who asks for a court valuation | CONFIRMED | IMPROVE | see 42b below |
| 46a l32, which case needed stating | IMPROVE | CONFIRMED | corrected |
| 46a l37, why the dates are a loan | CONFIRMED | IMPROVE | corrected |
| 47a l28, the question on "one of them" | IMPROVE | IMPROVE | corrected |
| 47a l31, what makes piggul | CONFIRMED | CONFIRMED | corrected |
| 47a l36, why she is not betrothed | IMPROVE | IMPROVE | corrected |
| 47b l23, borrower and debtor | IMPROVE | IMPROVE | corrected |
| 47b l46, how a note is transferred | CONFIRMED | CONFIRMED | corrected |
| 49a l06, a dispute announced where all agree | CONFIRMED | CONFIRMED | corrected |
| 49a l18, i.e. and for example | IMPROVE | IMPROVE | corrected |
| 49a l38, Torah and Bible | IMPROVE | IMPROVE | corrected |
| 49a l39, written Torah as a first assumption | IMPROVE | CONFIRMED | corrected |

Lead ruling where one checker said CONFIRMED and the other IMPROVE: moderate (S2). Both find the new wording right, and 46a l32 is the same mistake, in the same words, as 50b l21, which two checkers confirmed on 2026-12-22. 46a was opened again on that ground. The lines marked IMPROVE by both changed only because their page was measured again anyway.

**42b.** The page has used its four versions, and its last version has no open finding of a page reviewer, so the escalation rule does not apply to it. A fifth version needs the owner's decision. The owner allowed one on 2026-12-30 (decision card `cmsg_01S9Qp6SdGLURg9CpaL7vX2KEuCDy6qJv4an3TDdJFqjfM`), so its record is withdrawn here and its correction and new review follow in their own pull requests.

**Left as they are.** 10 points where Steinsaltz holds the shown reading and Rashi explains differently (42a l27, 43a l44, 43b l14, 43b l22, 48a l21, 48b l02, 49b l03, 50a l18, 50a l24, 50b l25). A finished page is not opened for a held reading. The other points are small wording matters.

## New measurement

46a, 47a, 47b and 49a were each reviewed again on the exact corrected page: two blind reviewers (opus, sonnet), a new claim ledger, and an independent adjudicator. The eight reviewers caught 77 of 80 planted errors. The only finding on the pages themselves is minor ("The Sages say" for an unnamed answer, 47a l39), and the adjudicator rejected it.

## What this does not prove

- All readers are Claude models and can share a blind spot. The outside books are the only independent witness.
- No Talmud scholar has read these pages.
- A clean result means no known error above the bar. It does not mean the page is free of errors.
