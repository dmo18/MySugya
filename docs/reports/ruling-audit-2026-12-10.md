# Yoma bottom-line ruling audit, 2026-12-10

Scope: every non-empty `finalRuling` in the Yoma module at VERSION 15.668,
430 rulings on 154 daf. The app shows this field as "Bottom line".

## Result

| Daf group | Rulings | Supported as written | Overstated (FIX) | No ruling on the lines (REMOVE) |
|---|---|---|---|---|
| Not certified (18b to 88a) | 394 | 10 | 180 | 204 |
| Certified in the current run (2a to 10b) | 6 | 6 | 0 | 0 |
| Certified by the older run (11a to 18a) | 30 | 1 | 6 | 23 |
| Total | 430 | 17 | 186 | 227 |

413 rulings are withheld from display through
`modules/yoma/assets/ruling_holds.json`. 17 stay visible.

Main defect per withheld ruling, by checklist item of
`docs/reports/semantic-nothing-beyond-the-page.md`:

| Item | Defect | Count |
|---|---|---|
| 1 | added circumstance | 30 |
| 2 | unstated reason | 9 |
| 3 | generalized rule | 10 |
| 4 | no decision on the lines, or a dispute decided | 160 |
| 5 | evaluative label | 3 |
| 6 | wrong layer or speaker | 11 |
| 7 | loose quotation | 20 |
| 8 | wrong referent | 2 |
| 9 | out of range | 157 |
| 10 | settled too early | 11 |

## Method

1. For each ruling, a packet held the sugya's own raw Vilna lines (its
   `lineRange`) and the Rashi lines linked to them, in Hebrew only. No English
   translation and no other learning field except the title was shown.
2. One reader (Claude Fable 5.2) per ruling read the Hebrew first, then judged
   the ruling: KEEP (every clause is a decision stated on those lines or in
   that Rashi), FIX (the lines state a decision but the ruling adds to it,
   overstates it, or misattributes it), REMOVE (the lines state no halachic
   decision: aggadic, narrative, analytical, unresolved, out of range, or a
   note such as "disputed" that is not a ruling).
3. All 19 first-pass KEEP verdicts were read a second time against the Hebrew.
   17 were confirmed and 2 (55a s01, 80a s01) were moved to FIX.
4. A random sample of 7 REMOVE verdicts was re-read against the Hebrew, and
   the stated reasons of 12 random FIX verdicts were reviewed; none was
   overturned.
5. On 75a and 75b (7 rulings, all aggadic, all REMOVE) the reader judged from
   the Gemara lines without reading Rashi.

## Limits, stated plainly

- This is one source-first pass, not certification. FIX and REMOVE verdicts
  had one reader each, apart from the sample. A wrongly withheld ruling costs a
  hidden line; nothing wrong is shown because of it.
- The 17 visible rulings had two reads. On not certified daf (10 of them) they
  are still not certified.
- Only `finalRuling` was audited. No other field was checked here.
- A ruling was judged against the sugya's stored `lineRange`. Where a stored
  range looks wrong (several one-line ranges on 44b to 48a, and notes that
  describe a different topic from their lines across 53b to 62a), the ruling
  was withheld as out of range. The ranges themselves were not repaired.
- `proposedFix` texts in `docs/reports/data/yoma-ruling-audit.json` are
  unreviewed candidates for each daf's certification, not approved wording.
- No learning JSON, certificate, or source text was changed. The 29 withheld
  rulings on 11a to 18a remain in records the registry counts as CERTIFIED;
  those daf need a fresh certification pass.

## Rulings that stay visible

- `yoma-002a-s01` (certified): Seven days before Yom Kippur the Kohen Gadol is separated from his house to the Chamber of Parhedrin, and another kohen is prepared in his place.
- `yoma-002a-s02` (certified): The kohen who burns the parah adumah is separated from his house seven days beforehand to the chamber facing the Bira to the northeast, the Chamber of the Stone House.
- `yoma-002a-s03` (certified): A tvul yom is fit to perform the parah adumah, and the Sages required that its service use dung, stone, and earth vessels, which cannot receive impurity.
- `yoma-002a-s04` (certified): The Sages instituted that the parah kohen's chamber be to the northeast as a distinguishing sign, since the parah is a chatat, and a chatat requires the north, and its verse speaks of facing the Tent of Meeting.
- `yoma-008b-s01` (certified): Rava: the Yom Kippur kohen gadol is separated on 3 Tishrei whenever it falls; the priest who burns the parah is separated on the fourth day of the week, so that his fourth day falls on Shabbat.
- `yoma-008b-s03` (certified): Mishnah: the Sages obligated bakers to separate only terumat maaser and challah.
- `yoma-17b-s01` (certified): Chamber of the Lambs = SW corner. 'All turns right' applies to service movement only.
- `yoma-020a-s02` (uncertified): Ash removal on ordinary days: at keriat hagever; Yom Kippur: from midnight; Festivals: from the first watch.
- `yoma-025b-s02` (uncertified): The priest who sprinkles the blood on the altar is the same priest who collected it after slaughter.
- `yoma-026b-s03` (uncertified): Communal ram requires eleven priests. Individual and communal offerings are equal for flaying and cutting.
- `yoma-034a-s01` (uncertified): Morning sequence concludes: Meal-offering - Griddle-cake - Libation - Musaf. Frankincense vessel ordering relative to musaf is disputed.
- `yoma-034a-s02` (uncertified): Afternoon incense comes between the limbs and the wine libation. This sequence differs from the morning, where incense precedes the limbs.
- `yoma-035b-s03` (uncertified): The bull stands between the vestibule and altar, head south, face west; the KG stands east facing west, hands on the bull.
- `yoma-052b-s02` (uncertified): The outer curtain had hookings on the south side that shaped the HP's path between the two curtains.
- `yoma-053a-s02` (uncertified): The incense is piled inside the Holy of Holies (Sages/baraita position); the Sadducee position is rejected.
- `yoma-072a-s02` (uncertified): Tearing priestly vestments is a Torah prohibition punishable by lashes.
- `yoma-074b-s02` (uncertified): Yom Kippur affliction means denying food and drink.
