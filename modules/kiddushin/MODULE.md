# Kiddushin Module - partial tractate, 42a to 44b

Six pages of perek 2 (Haish Mekadesh): 42a, 42b, 43a, 43b, 44a, 44b. 17 sugyot, 134 argument
steps, 83 Gemara segments plus 6 page-end catchwords, 348 Rashi lines, and the Tosafot column
for the Vilna page view. The owner asked for exactly these pages on 2026-12-22 ("Add kiddushin.
42, 43 and 44 only."). Do not add other pages without a new request. `coverage.json` and
`module.json` hold the range; `partial: true` in `manifest.js` makes the app say "In part".

## Status: not yet checked

Every sugya shows the "Not yet checked" notice. There is no semantic certification registry and
no assurance record for this module, so the build marks nothing as checked, which is right.

What was done: each page was read once by an independent blind reviewer who had the source
(Hebrew, Rashi, Sefaria English) and `docs/certification-standard.md`. They reported no S1 and
one doubtful S2 in the write-up (44a, a loose phrase about where two verses stand), and a number
of S3 findings, mostly source links one line off. All of these were fixed. The fixed text was not
reviewed again, no errors were planted, and only one review per page was made. This is less than
the measured certification in `docs/certification-standard.md` and must not be described as it.

## Files

- `source_store.js`: built by `scripts/init_source_store.py` from the stored Sefaria snapshots
  (`verification/kiddushin/sefaria/`) and the printed lines (`assets/talmuddev/`). Never hand-edit.
- `assets/learning/kiddushin/<daf>.learning.json`: the write-up and the helper English for Rashi.
- `learning_data.js`: generated. Rebuild with `npm run build:kiddushin`.
- `assets/literal_en/`, `assets/daftexts/`, `assets/tosafot/`: literal layer, printed text, Tosafot.
- `scripts/`: ports of the Yoma gates. All baselines and allowlists are empty: no known debt.

## Gates

```bash
npm run validate:offline:kiddushin              # every offline gate; also in CI and pre-commit
npm run test:browser:kiddushin                  # every field and every Rashi link, six pages
npm run snapshot:sefaria:compare:kiddushin      # has Sefaria changed since the snapshot?
cd modules/kiddushin && python3 scripts/validate_sefaria.py && python3 scripts/validate_en.py   # live
```

Changes after this first pull request need the ordinary worker task types. The `tractate-onboarding`
type works only for a module that does not exist on the base branch yet.

## Notes on Sefaria's text

The Gemara Hebrew is Sefaria's, unchanged. The English is Sefaria's with one correction the owner
approved on 2026-12-22, shown as an overlay marked "Corrected" (`assets/en_corrections.json`):
44b l41, her father "married her off to a man", not "betrothed her"
(`docs/reports/english-correction-kiddushin-44b.md`). Further corrections follow
`docs/sefaria-english-corrections.md`. The blind reviewers also raised these, not changed:

| Place | Finding | Weight |
|---|---|---|
| 43b l26 | "in a baraita" for a Hebrew term that cites a mishna | minor |
| 44a l31 | cites 46b for a mishna clause that is probably on 46a; not confirmed | minor |
| 42a l32, 44a l17 | bold marks do not match the Hebrew words | minor |

Recorded differences between our Rashi (printed lines) and Sefaria's Rashi: 5, all abbreviations
or tractate names in citations. Tosafot: 13 (catchwords, abbreviations, section letters, and one
comment that Sefaria continues on 43a). See `verification/kiddushin/*_differences.json`.

## Decisions made without the owner

- "42, 43 and 44" was read as both sides of each leaf, six amudim.
- 42a opens in the middle of a sentence from 41b and 44b ends mid-discussion. The pages are shown as
  printed; the first sugya says what came before, and 45a is not shown.
- `validate_rashi_lemma.py` now accepts a quoted phrase with a one-letter prefix in the linked line
  (42b line 29). This removed four entries from Yoma's known-finding list and added none.
- The module is published while "Not yet checked", as Yoma's unchecked pages are.
