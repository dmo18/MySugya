# Printed page check

Compares the Hebrew we ship with photographs of the printed Vilna page, letter
by letter. It covers the Gemara line list (`lines`) and the Rashi (`rashi`) in
`modules/<id>/assets/talmuddev/<daf>.json`. That copy came from talmud.dev. The
other gates compare it with itself or list its differences from Sefaria as
facts, so none of them says which reading is on the page. First run: all of Yoma and Kiddushin 42a to 44b, 2026-12-22.

**When.** Once per tractate, after the talmud.dev cache is fetched and before
the first page is measured. A Hebrew fix on a measured page voids its reviews,
and those of a neighbour whose packet shows the changed line.

## What the first run found

179 pages and 16,162 printed lines. 12 pages had a wrong word or a missing
space: Yoma 5b, 23a, 25a, 26a, 42a, 71b, 77b, 78b, 80b, 86b, 87b and 88a.
Ten are in Rashi, two in the page-view Gemara. The usual slip is one letter for
another of the same shape (חרם for חרס, עהורים for טהורים). The words and the
owner's decision belong in each fix's evidence report, not here.

The first run on all three tractates through GitHub is reported in
`docs/reports/accuracy-phase1-2026-12-27.md`.

## Scans

| Copy | Where | Notes |
|---|---|---|
| Romm Vilna, Duke University | Internet Archive item `Talmud_Bavli_Vilna_images`, one zip of jp2 pages per volume | 3361 px wide, the reader's native size. In the Yoma volume, leaf = 118 + 2 x (daf - 2), plus 1 for amud bet. Find the offset again for each tractate from the page headers. |
| Romm Vilna, National Library of Israel | `https://manuscripts.sefaria.org/vilna-romm/<Tractate>_<daf>.jpg` | Smaller. Use it as the second copy, or with `--scale` (2.42 for Kiddushin) when the first is missing. |
| Bomberg, Venice 1523 | Image links from `https://www.sefaria.org/api/manuscripts/<Tractate>.<daf>` | Outside witness for doubtful words. |

Convert each page to `<daf>.png` in one folder. Look at the page headers of the
whole set before reading: one wrong leaf number shifts every page after it.
Never commit scans.

## On GitHub (the normal way)

Add the tractate to `scripts/vilna_scan/sources.json`. The pull request that
does so runs the "Printed page check" workflow for it (it can also be started
by hand with the tractate's id). GitHub fetches both copies, reads
every page, plants test letters and runs `triage.py`, which keeps only the
places a second witness supports: the other copy was read the same way, or
Sefaria has the scan's word in the same setting. The run's summary lists them;
only those are looked at by eye. A misprint copied into both our text and
Sefaria's, on a page with one scan, is counted under "one scan only" and not
looked at: say so in the report. The steps below are the same check by hand.

## Steps

Needs `torch`, `opencv-python` and `numpy`, which the build does not install.

```bash
python3 scripts/vilna_scan/vilna_scan.py read  --module yoma --scans SCANS --work WORK
python3 scripts/vilna_scan/vilna_scan.py sheet --work WORK --second SCANS2
python3 scripts/vilna_scan/vilna_scan.py plant --work WORK
```

1. `read` finds each printed line, reads it with a letter reader and lists every
   place where the reading differs from ours. Lines it could not find are
   printed as NOT CHECKED: read those by eye. Split the pages over a few runs to
   go faster.
2. `sheet` draws every listed place, with the same place on the second copy.
   Look at every one. Most are smudges, note marks or a word moved to the next
   line. For a first run on a new tractate, have blind readers judge the sheets
   too, mixed with places where the answer is known.
3. `plant` changes single letters inside the scan and counts how many the reader
   notices. Report the number with the results. It was 724 of 737 (98.2%) on
   Yoma 2a to 30b and Kiddushin. It was not repeated in full for 31a to 88a.
4. A difference is not yet our error. Decide in this order:
   - Do both Vilna copies agree against us? The two copies are different
     printings and sometimes disagree with each other.
   - What do Bomberg and Sefaria have? The print has its own misprints
     (ארוריו for אחוריו on Yoma 37a, Rashi 13). Where an older source and the
     sense support ours, leave it. Four such places on Yoma 2a to 10b (4a Rashi
     49, 5a Rashi 4, 5b Rashi 56, 6b Rashi 11) are the owner's corrections of
     2026-12-16.
   - Is it only spelling or an abbreviation? Log it. It never opens a page.
5. Send each confirmed error to whoever is measuring that page, before the final
   reviews. Check that the Rashi English follows the right word.
6. Hebrew fixes need the owner's approval, word by word. Ask once, with the whole
   list. Then use `rashi-source-repair` for Rashi and `gemara-layout-repair` for
   the page-view Gemara, each with an evidence report (example:
   `docs/reports/rashi-source-repair-vilna-print-2026-12-16.md`).

## Limits

- Not checked: vowels, punctuation, bold, Tosafot, margin notes, and whether a
  Rashi comment sits on the right Gemara line. The reader handles abbreviations
  and brackets less reliably, and the planted test leaves them out.
- About one single-letter slip in fifty can be missed.
- The vocalized study text follows Sefaria and is a different edition. Compare it
  with Sefaria (`validate:source-exact`), not with the print.
- The two reader files were trained on Yoma. `reader-even-unseen.pt` never saw an
  even-numbered Yoma daf and `reader-odd-unseen.pt` never saw an odd one, and
  the tool picks by daf number, so Yoma is never read by a reader that was taught
  that page. Any other tractate is new to both.
