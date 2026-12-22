# Kiddushin Module - partial tractate, 42a to 44b

Six pages of perek 2 (Haish Mekadesh): 42a, 42b, 43a, 43b, 44a, 44b. 17 sugyot, 134 argument
steps, 83 Gemara segments plus 6 page-end catchwords, 348 Rashi lines, and the Tosafot column
for the Vilna page view. The owner asked for exactly these pages on 2026-12-22 ("Add kiddushin.
42, 43 and 44 only."). Do not add other pages without a new request. `coverage.json` and
`module.json` hold the range; `partial: true` in `manifest.js` makes the app say "In part".

## Status: measured certification from 2026-12-22

The owner asked to certify these pages on 2026-12-22 ("Certify them"). They go through the same
measured process as Yoma (`docs/certification-standard.md`), two pull requests per page. A sugya
shows "Not yet checked" until its page is both `CERTIFIED` in the registry and `MEASURED` in its
assurance record. Live state, never this file:

```bash
npm run measured:status:kiddushin
npm run measured:validate:kiddushin             # also in CI, with the ratchet and history check
python3 scripts/validate_semantic_certification.py --module kiddushin --report
```

Only `mc1` review ids are trusted for this module (`scripts/semantic_trust_policy.json`). Records
and evidence: `docs/reports/data/semantic-assurance/kiddushin/`. Before that date each page had
had one blind review with no planted errors, which is less than this process and is no evidence.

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

The Gemara Hebrew is Sefaria's, unchanged. The English is Sefaria's with the corrections listed in
`assets/en_corrections.json`, each shown as an overlay marked "Corrected" and explained in
`docs/reports/english-correction-kiddushin-<daf>.md`. The owner approved the first one (44b l41) on
2026-12-22; later ones need two blind outside checkers who both confirm the error
(`docs/sefaria-english-corrections.md`). Points raised by reviewers and left as they are:

| Place | Finding | Outcome |
|---|---|---|
| 43b l26 | "in a baraita" for ותנן, a term that cites a mishna | both outside checkers keep it: the text quoted is a baraita |
| 43b l14 | a compressed added gloss on the father's right | both outside checkers keep it |
| 44b l37 | says Ulla first spoke only of a match that was not arranged | both outside checkers keep it: Tosafot and others read so |
| 42a l16, 42a l32, 44a l17 | bold marks do not match the Hebrew words | minor, left |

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
- "Certify them" was read as the six Kiddushin pages, by the measured process.
- 41b is not in the app, so the reviewers of 42a saw no lines of it. The two statements on 42a that
  rest on 41b were checked against Sefaria's Hebrew of 41b by the lead and an independent adjudicator.
