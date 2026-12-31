# Explanation by explanation check of every page (2026-12-30)

The owner asked to "check everything". After a pilot on 18 random pages (`note-check-pilot-2026-12-30.md`) the owner approved the other 535 pages of Yoma, Kiddushin (outside 42a to 50b) and Bava Kamma, up to $700. Claude models did all the work.

## The reading

Sonnet read every explanation the translator added to the Gemara English, 197 packets, one reader each.

| | pages | explanations | flagged |
| --- | --- | --- | --- |
| Yoma | 167 | 10,114 | 315 |
| Kiddushin | 138 | 9,257 | 278 |
| Bava Kamma | 230 | 18,457 | 409 |
| Together | 535 | 37,828 | 1,002 |

Most flags were readings that Steinsaltz holds or small points of wording. The lead sent 184 proposals to two blind checkers on two models with outside sources. A line was corrected when neither rejected the change and at least one confirmed a serious or moderate error.

- 107 English lines corrected on 90 pages (Yoma 35 on 27, Kiddushin 21 on 18, Bava Kamma 51 on 45), the 3 pilot pages included. Every correction is in `english-correction-*-2026-12-30.md`.
- All readers' verdicts: `data/note-check-2026-12-30/readers.json.gz`. All outside checks: `data/note-check-2026-12-30/outside-checks.json`.
- Kiddushin 65a l08 was first corrected by exchanging two Sages' names. An adjudicator then read the page the other way, by the reversed names of 64b. The Hebrew names neither Sage, so the English now names neither.

## Our own text on those pages

The changed pages also got a sweep for precedent P21, a premise our own text left out although the page has it. The write-up was repaired on 58 of the 87 pages (Yoma 6a is one of them, see below).

## New measurement

Each of the 87 pages was reviewed again on the exact corrected text: two blind reviewers on two models, a claim ledger, and an independent adjudicator.

- 221 reviews caught 2,161 of 2,210 planted errors (98%). This says how well reviewers find planted errors. It does not say how many real ones are left.
- One review (Yoma 47a c4) caught 7 of 10, below the bar. Another reviewer replaced it, and it stays in the evidence.
- On the final text of the 85 pages that land, no serious or moderate finding on our own text was confirmed. Findings on Sefaria's English that stay open are labelled "Translation in doubt" in the reader.
- Five pages went past four versions (Yoma 9b, Kiddushin 16b, 68a, 76a, Bava Kamma 6a), and a third model ruled on their open findings. The owner allowed extra rounds for Yoma 2b, 6a, 21b, 28b, 51a, 55a, 55b and 78a on two decision cards.

## Two pages are not finished

Both show "Not yet checked" until they are fixed and measured again.

- **Yoma 6a.** A late ruling found a moderate error that the final reviewers passed: topic 3 gives Rashi's "that small part is not counted" as the reason for the immersion, which turns his reckoning around. The English correction lands, the write-up repair does not.
- **Kiddushin 78a.** The independent adjudicator rated one minor finding as moderate: the English of line 36 says such a man disqualifies "the daughter of a priest" from marrying a priest, and Rashi says any woman. The line already carries our correction of another error, so it counts against the page. The correction lands, the new record does not.

The reviews already made of both pages are kept and are filed with their next record, so they count as reviewed versions.

## Decided without the owner

- The second extra round of Yoma 2b, 6a and 55a was run before the owner's answer came. The owner then allowed it.
- On Kiddushin 65a two adjudicators disagreed about one finding. The stricter ruling is filed.
- The adjudicators of 15 pages' minor findings from earlier versions worked five pages to a session.

## Minor points logged, to fix when a page is opened again

- Kiddushin 76a, from the other critic run: step 14 could say why the karet rule teaches something (Rashi 27 to 29), and step 1 of topic 2 could say that the check is for a priest who marries (Rashi 51).
- The other minor points are in each page's assurance record.

## What this does not prove

- All readers are Claude models and can share a blind spot.
- One reader per page finds about 8 of 10 known errors (pilot), so some wrong explanations remain.
- No Talmud scholar has read these pages.

Cost: about $570 when the reviews were done. This is the lead's estimate from token counts, not a bill.
