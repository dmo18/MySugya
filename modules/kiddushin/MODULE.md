# Kiddushin Module

The whole tractate, all 162 pages from 2a to 82b, is in the reader since VERSION 15.952. The owner
asked for 42a to 44b on 2026-12-22 and for the rest later the same day ("All of kiddushin").
Every script, gate and npm command takes its page list from the files in `assets/pages/`. The
build writes `partial: true` and the page ranges in `manifest.js` only while pages are missing.

## How pages were added

Kept as the working example for the next tractate that grows page by page.

A page lands finished, in one pull request of the type `module-page-addition`:

1. Read it: `python3 scripts/page_tools.py packet <daf> --out packet.json` (from this folder).
2. Write a draft in the form given in that script's docstring, then
   `python3 scripts/page_tools.py assemble <daf> --draft draft.json`, which writes
   `assets/pages/<daf>.json` (chapter, topic boundaries, topic line) and the learning file.
3. `npm run build:kiddushin`, then `npm run validate:offline:kiddushin` from the root.
4. Certify it by the measured process, then hand over a work folder; `measured_pr.py batch` builds
   the pull request (`docs/operator-recipes.md`, "Adding pages to a partial tractate").

`scripts/check_module_pages.py` refuses a pull request that changes a page already in the reader,
or adds a page that is not `MEASURED`. New printed text or shared tooling uses the type
`module-source-extension`, which may not change what the reader shows.

## Status: measured certification from 2026-12-22

The owner asked to certify 42a to 44b on 2026-12-22 ("Certify them"). They go through the same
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

- `assets/pages/<daf>.json`: one file per page in the reader. `assets/print_placements.json`: five words
  of the print placed by hand.
- `source_store.js`: built by `scripts/init_source_store.py` from the stored Sefaria snapshots
  (`verification/kiddushin/sefaria/`) and the printed lines (`assets/talmuddev/`). Never hand-edit.
- `assets/learning/kiddushin/<daf>.learning.json`: the write-up and the helper English for Rashi.
- `learning_data.js`: generated. Rebuild with `npm run build:kiddushin`.
- `assets/literal_en/`, `assets/daftexts/`, `assets/tosafot/`: literal layer, printed text, Tosafot.
- `scripts/`: ports of the Yoma gates. All baselines and allowlists are empty: no known debt.

## Gates

```bash
npm run validate:offline:kiddushin              # every offline gate; also in CI and pre-commit
npm run test:browser:kiddushin                  # every field and every Rashi link, every page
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
- When 42a and 44b were first measured, 41b and 45a were not stored, so their reviewers saw no lines of
  them. Both records are withdrawn until two new final reviews see the neighbouring lines. For 42a: the two statements on 42a that
  rest on 41b were checked against Sefaria's Hebrew of 41b by the lead and an independent adjudicator.
