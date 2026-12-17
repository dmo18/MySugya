# Rashi helper English fix on Yoma 15b (2026-12-17)

Source: the content lint `rashi-unbracketed-verse` (standard P7), found when
the 15b assurance record was assembled. A measured page may carry no content
lint hit.

| Entry | Hebrew | Before | After | Level |
|---|---|---|---|---|
| rashi-yoma-015b-009 | כדאמרינן במסכת מדות | in tractate Middot (3:1): the base | in tractate Middot [3:1]: the base | S3 |

Rashi names the tractate but not the chapter and mishna; the helper English
added "3:1". The reference is correct (Middot 3:1 describes the base of the
altar), so under P7 it is S3 without brackets and fine inside them. Only the
brackets change.

The page was measured again blind on this exact text before this fix landed:
blind reviews mc1-15b-c7 (opus, 10 of 10 planted errors) and mc1-15b-c8
(sonnet, 9 of 10), ledger audit mc1-15b-l5 (passes, no defects), and every
reviewer finding ruled by an independent adjudicator (mc1-15b-i6, no real S1
or S2). The 15b write-up repair and its record follow in separate pull
requests.
