# Owner spot-checks of measured pages

Recommended by the second outside audit (2026-12-17): no file the lead writes
can prove a review happened, so the owner checks the outcome directly. After
each batch the owner picks one measured page at random (Claude does not
choose it), gives an outside model the owner controls only the page's final
Hebrew and English (no findings, no record), and asks for every S1 or S2
error under `docs/certification-standard.md`. Each row below records the
result. A confirmed S1 or S2 the record missed counts against that batch and
reopens the page.

| Date | Batch | Page | Checked by | New S1/S2 | Notes |
|---|---|---|---|---|---|
| 2026-12-17 | 2a to 10b | 8a | D (outside model) | 1 S1 | Rashi 11: "and he shall purify himself" for וחטאו (Numbers 19:19) should be "and he shall purify him". Confirmed. The 8a record is withdrawn. The follow-up two-model sweep of all Rashi English on 2a to 15b also confirmed 8a Rashi 18 (S1) and 8b Rashi 19 (S2); the 8b record is withdrawn too. See `docs/reports/data/rashi-grammar-sweep-2026-12-17/`. |
