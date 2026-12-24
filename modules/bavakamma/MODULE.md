# Bava Kamma Module

The owner asked for Bava Kamma on 2026-12-24, after Yoma and Kiddushin. The tractate is 236 pages,
2a to 119b. It grows page by page exactly as Kiddushin did: see "How pages were added" in
`modules/kiddushin/MODULE.md` and "Adding pages to a partial tractate" in `docs/operator-recipes.md`.

The printed text and the outside witnesses of all 236 pages are stored from the start. A page is in
the reader when its file is in `assets/pages/`, and it gets there only finished and `MEASURED`, in a
pull request of the type `module-page-addition`. Until the first page lands, the folder holds only a
`.gitkeep`, `manifest.js` does not list the tractate, and the site is built without it. The build
adds the manifest entry with the first page and drops `partial` with the last.

## Status

Live state, never this file:

```bash
npm run measured:status:bavakamma
npm run measured:validate:bavakamma
python3 scripts/validate_semantic_certification.py --module bavakamma --report
```

Only `mc1` review ids are trusted for this module (`scripts/semantic_trust_policy.json`).

## Names

- Module id `bavakamma` (folder, line ids, `?module=`), title "Bava Kamma".
- Sefaria line references are written `Bava_Kamma.2a.1`, which is also Sefaria's address.
- talmud.dev knows the printed page only as `Bava%20Kamma`. Any other spelling answers with
  Sefaria's text in one line and no Rashi; the fetch scripts refuse that answer.

## Writing a page

From this folder:

1. `python3 scripts/page_tools.py packet <daf> --out packet.json`
2. Write the draft (form: docstring of that script), then
   `python3 scripts/page_tools.py assemble <daf> --draft draft.json`
3. From the root: `npm run build:bavakamma`, then `npm run validate:offline:bavakamma`.
4. Certify by the measured process and hand over a work folder for `measured_pr.py batch`.

## Gates

```bash
npm run validate:offline:bavakamma    # the stored text; every page gate too once a page is there
npm run test:browser:bavakamma
npm run snapshot:sefaria:compare:bavakamma
```

`scripts/offline_gates.py` chooses: with no page file, no learning file and no manifest entry it
checks the stored text only; a mixture of these fails. All known-finding lists and baselines are empty.

## Facts about the pages

- Chapters: 2a, 17a, 27a, 36a, 46a, 55b, 62b, 83b, 93b, 111b (`scripts/pages.py`).
- 55a, 83a, 93a, 111a and 119b end with the close of a chapter, so they have no catchword row.
- 77a holds two lines of Gemara and a catchword; the rest of the printed page is Tosafot.
- 119a has a page number and no Tosafot, 119b has none.
- 19 places where the program could not place a word on its printed line are settled by hand, each with
  its reason, in `assets/print_placements.json`. In 28a one abbreviation is spelled out ("expand"),
  because the page has the same sentence three times. After placing, every printed line was compared
  with the words put on it; the only differences left are the censor's wording and abbreviations.
- Recorded differences from Sefaria's Rashi: 365. From its Tosafot: 856. Nearly all are citations,
  comments in another order, and spelling. Real word differences to look at on the scan of the page
  (`docs/printed-page-check.md`) before that page is measured: 13b Rashi 16, 23b Rashi 33, 29b Rashi 29,
  49b Rashi 9, 50a Rashi 53, 67b Rashi 8, 71b Rashi 17, 93b Rashi 42, 101b Rashi 3 and 26.

## Decisions made without the owner

- "Do bava kama" was read as the whole tractate, by the same measured process.
- The stored text lands first, with no page in the reader, so all page ranges can be written at once.
- The tractate appears on the site with its first finished pages, marked as in part, as Kiddushin did.
