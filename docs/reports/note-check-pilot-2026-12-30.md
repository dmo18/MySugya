# Explanation by explanation check, pilot on 18 random pages (2026-12-30)

The owner asked to "check everything". This is the first batch of that run: 6 random pages from each tractate, outside Kiddushin 42a to 50b, read to learn what the check finds and what it costs. Claude models did all the reading.

Yoma 3b, 30a, 33b, 64b, 76b, 77b. Kiddushin 8a, 23b, 33b, 37b, 58b, 82b. Bava Kamma 8a, 46b, 58a, 62b, 83a, 84b.

## The reading

Each page was read twice, once by opus and once by sonnet, three pages to a reader. The readers got the packet of `scripts/gloss_packet.py` with Sefaria's old wording put back on 15 lines that had been corrected before. They gave a verdict on each of the 1144 added explanations.

| | opus | sonnet | together |
| --- | --- | --- | --- |
| Known corrected lines flagged | 11 of 15 | 12 of 15 | 12 of 15 |

- Missed by both: Bava Kamma 58a l22 (a held reading), Kiddushin 37b l19, and Kiddushin 82b l16 (words of a verse left out, which is not an added explanation).
- Kiddushin 42a to 50b gave 19 of 19. The two runs together give 31 of 34 for the reader or readers used. The check is good, not complete.
- Sonnet found every known line opus found, one more, and costs half as much per token. It also rates more small points as serious, so its flags need the lead's reading before the outside check.

## Rulings

The lead sent 8 new lines to two blind checkers with outside sources (`checker-a.json` opus, `checker-b.json` sonnet).

| Line | opus | sonnet | Result |
| --- | --- | --- | --- |
| Kiddushin 8a l11, what grain does in an exchange | CONFIRMED | CONFIRMED | corrected |
| Kiddushin 8a l21, why the son is redeemed | CONFIRMED | CONFIRMED | corrected |
| Kiddushin 8a l44, a closing sentence no source has | IMPROVE | CONFIRMED | corrected with the other two |
| Yoma 33b l09, slaughter and sprinkling | REJECTED | REJECTED | left, Rashi on 33a says the same |
| Yoma 76b l27, bathing or smearing oil | CONFIRMED | CONFIRMED | corrected |
| Bava Kamma 84b l18, what Rav Hisda asked | IMPROVE | IMPROVE | left, a held reading |
| Bava Kamma 8a l10, "no lien took effect" | IMPROVE | IMPROVE | left, small wording point |
| Bava Kamma 46b l28, how the payment is split | CONFIRMED | CONFIRMED | corrected |

Yoma 76b l27 had been settled on 2026-12-22 as minor or a recognised reading, because Steinsaltz's Hebrew has the same slip. Both new checkers found that Rashi and the next words of the Gemara leave no room for it.

The other flags were left by the lead: readings that Steinsaltz holds and Rashi explains differently (Yoma 30a l33, 76b l02, 77b l06; Kiddushin 37b l09), wording that follows Steinsaltz's Hebrew (Yoma 30a l22; Kiddushin 33b l15, 37b l34, 58b l30), and small points. All are in `data/note-check-pilot-2026-12-30/findings.json`.

So 3 of 18 pages (17%) had an explanation that both checkers called an error. With 18 pages the true share may be anywhere from about 4% to 41%.

## New measurement

Kiddushin 8a, Yoma 76b and Bava Kamma 46b were reviewed again on the exact corrected page: two blind reviewers each, a new claim ledger, an independent adjudicator. The six reviewers caught 59 of 60 planted errors. No serious or moderate finding on the clean pages. Three minor points are logged: the name Rabbah or Rava of Kovei and a stray "one" on 8a, and the held reading on 76b l02.

## What this does not prove

- All readers are Claude models and can share a blind spot.
- The catch rate counts only errors somebody had already found.
- No Talmud scholar has read these pages.
