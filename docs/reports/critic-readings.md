# Pages read by the two critics: running tally

The critics are Claude working as Rashi and as Tosafot (`docs/critics/`). They are not outside readers. A page is in the first two tables once both have read it. "Confirmed" means that the lead checked the point against the Hebrew under precedent P21 of the standard; these rulings are the lead's alone, and a page gets blind reviewers when it is opened.

## Totals (2026-12-31)

| | Pages | False statement of ours | Pages with a confirmed missing explanation |
|---|---|---|---|
| Chosen for risk (2026-12-30) | 6 | 0 | 2 |
| Random, first round (2026-12-30) | 20 | 0 | 8 |
| Random, second round (2026-12-31) | 12 | 0 | 4, and 1 doubtful |
| All random pages | 32 | 0 | 12 (38%) |

571 pages in the three tractates. These two critics read 38; Rashi alone then read the other 533 (next section). The missing explanations of the first 26 pages have been written in. Those of the second round have not. The first round is described in `docs/reports/two-critics-2026-12-30.md`.

## All remaining pages, read by Rashi alone (2026-12-31)

The owner chose "Rashi reads every page". The other 533 pages were read in random order, four to a reader, as they stood at commit `3b3e85d7`. Every finding is listed in `docs/reports/critic-findings-all-pages.md`. Nothing has been repaired yet.

| | Yoma | Kiddushin | Bava Kamma | All |
|---|---|---|---|---|
| Pages read | 161 | 150 | 222 | 533 |
| No gap of weight | 78 | 48 | 102 | 228 |
| A missing explanation, by his reading | 82 | 101 | 120 | 303 |
| A false statement of ours, confirmed | 1 | 1 | 0 | 2 |

- **The two false statements.** Kiddushin 67b, topic 2 (in three fields): the Gemara learns from a wife's sister that one may not betroth at the outset (lines 27 to 28, Rashi 60 to 62), and our notes say that betrothal does not take hold, which is the other half of the question. Yoma 14a, topic 2, `learningBlocker`: "only one who touches the water becomes impure", while the Sages' answer there is about one who carries enough of it for a sprinkling (lines 39 to 41).
- **How a gap was counted.** After each report the critic read all our notes on the same topic again and wrote down whether any of them says the missing thing. Said elsewhere in the topic, or not supplied by this page: minor (precedent P21). Said nowhere: a gap. On most pages the lead sorted by that answer and did not open the page himself.
- **How far to trust that.** The lead then checked 20 gaps, drawn at random, against our notes and the Hebrew. 14 held and 6 were minor. So 303 is too high. At that rate about 240 of the 533 pages have a gap that would be confirmed, a little under half, against 38% of the random pages before.
- **Mistakes planted in the copies:** 799. He reported 770 (96%). Of the 29 he missed, 13 were a wrong speaker on a step.
- **Sefaria's English:** 11 doubts about explanations added by its translators. They are in the list for the check of that English and have not been ruled on.
- On two pages (Yoma 67b and 69a) the reader opened the page and our notes together, not the page first.
- Price: about 37,000 tokens a page.

## Second round, page by page

Pages drawn by `random.Random(20261231)`, four from each tractate, leaving out pages already read.

| Page | Rashi | Tosafot | Ruling |
|---|---|---|---|
| Kiddushin 9b | gap | gap, the same | **Confirmed.** Topic 5: the baraita of the ten men is quoted without what makes it an objection to Rabbi, that strangulation for the others means the first man made her no longer a virgin (Rashi 38 to 39: בתולה ולא בעולה שהבעולה בחנק). |
| Yoma 3a | gap | gap, the same | **Confirmed.** The notes speak of "the separation" and never say whose or before what; the same defect as Yoma 3b (Rashi 22 to 23 names Yom Kippur and the inauguration). |
| Bava Kamma 26b | gap | another point | **Confirmed.** Topic 3: nothing says that throwing four is itself the Shabbat labor, so two and four cannot be told apart (Rashi 39 to 43: מלאכת מחשבת דזרק ארבע). Rabbi Steinsaltz supplies just this point. The unnamed "four things" are minor: this page does not list them. |
| Kiddushin 43b | gap | another point | **Confirmed.** Topic 1: "they come to make her forbidden" without why that makes them believed (Rashi 2: מה להם לאוסרה עליהם ועל כל העולם בשקר). |
| Bava Kamma 104a | gap | small only | **Doubtful.** "His hired worker or his lekito" is given without how it answers "how would we know". Rashi 24 to 25 supplies half of it. |
| Kiddushin 37a | gap | gap, the same | Minor: the two meanings of "dwelling" are set against each other in the overview. |
| Yoma 39a | gap | gap, the same | Minor: the notes say that the deputy performs no service at all, one step short of saying that he takes no part in the drawing. |
| Bava Kamma 116b | gap | gap, the same | Minor: "only his wage" and "in full" both stand in the topic; that the second is larger is Tosafot's explanation. |
| Yoma 38b | gap | another point | Minor. |
| Bava Kamma 19a | gap | nothing | Minor. |
| Yoma 61b | small only | small only | Holds. |
| Kiddushin 80a | small only | small only | Holds. |

Five of the pages ruled minor carry a gap that a critic called misleading and the lead called minor. A stricter reader would count more pages than this table does.

## How well the reading worked

- Mistakes planted in the copies: 18 for Rashi, 18 for Tosafot. Rashi caught 17, Tosafot 18.
- Rashi alone found all four confirmed pages. Tosafot found two of them.
- Every S1 that either critic reported was a planted mistake.
- On eight of the pages Rashi opened the Hebrew explanation of Rabbi Adin Steinsaltz after his own report was written. It added one small point and nothing larger, and bore out nearly all of his remarks. It does not add enough to be a check of its own.
- Price: 40,000 tokens a page for Rashi, 47,000 for Tosafot.

What both critics said, apart from each other, in every group of pages: the notes repeat faithfully what was said and stop before why it was said.
