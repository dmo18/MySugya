# Correcting Sefaria's Gemara English (any tractate)

The Gemara English shown beside each line is Sefaria's William Davidson
(Steinsaltz) English, stored verbatim. It has real errors. This is the one
procedure for finding and fixing them. It was first run on Yoma 11a to 15b on
2026-12-17 (`docs/reports/sefaria-english-outside-check-2026-12-17.md`) and
written down so every later page and tractate gets the same treatment.

## Where candidates come from

1. **Program.** `python3 scripts/sefaria_en_audit.py --module <id>
   [--range <from> <to>]` reads the stored Sefaria snapshots and lists four
   kinds of candidate a program can see: a Rabbi/Rav title that disagrees
   with the Hebrew, a speaker the translator added who is not in the Hebrew,
   a bold (translated) name the Hebrew does not have, and a verse citation
   that does not exist or shares no word with the Hebrew while a
   neighbouring verse does. Run it over a batch before the batch is
   measured, and over a whole new tractate once its snapshots exist. A
   candidate is not a ruling, and a page with no candidate is not thereby
   correct. Tests: `npm run test:sefaria-en-audit`. The first full run
   over Yoma (2026-12-17) gave 62 candidates on 173 pages, stored in
   `docs/reports/data/sefaria-en-candidates-yoma-2026-12-17.json`; the ones
   on pages not yet measured are ruled when their batch is measured.
2. **Reviewers.** Blind reviewers check the shown English as part of every
   measured review (step 6 of `docs/certification-reviewer-brief.md`) and file
   what they find with layer `segmentEn`. These are the errors a program
   cannot see: a gloss that says the opposite of the Hebrew or of Rashi
   (Yoma 13a l29a, 15b l09), or a verse number that points to a verse which
   also shares a word (Yoma 14b l28, Exodus 30:8 for 30:7).
3. **Gloss by gloss.** `python3 scripts/gloss_packet.py build` numbers every
   explanation the translator added, and one reader gives each a verdict and
   a reason (`check` proves none was skipped). Whole-page readers skim these
   words: on Kiddushin 42a to 50b (2026-12-30) two of them together saw 11 of
   19 known errors, and this pass flagged all 19 and found 7 more lines that
   an outside checker confirmed. Tell the reader that some lines are known to
   be wrong, and use `--restore` on pages that have corrections so the catch
   rate can be counted. Most other flags are readings that Steinsaltz holds.
   On 18 random pages (2026-12-30) the same pass flagged 12 of 15 known
   lines, and one sonnet reader did as well as opus and sonnet together. It
   cannot see words the English leaves out. Reader brief and results:
   `docs/reports/note-check-pilot-2026-12-30.md`.

## How a candidate is ruled

1. **Five outside sources.** Check the line in at least five independent,
   trustworthy sources and record what each says. The set used on Yoma:
   Soncino English; Goldschmidt German; Rashi on the line; Kollel Iyun Hadaf
   (dafyomi.co.il) outlines; Wikisource or mechon-mamre Hebrew; the Tanakh
   text for verses; the Steinsaltz Hebrew commentary on Sefaria, which tells
   a copying slip in the English from Steinsaltz's own reading. A reading
   that one recognised commentator holds (Yoma 14a l10, Tosafot Yeshanim)
   is not an error: rule it minor and leave it.
2. **Two blind outside checkers on two models.** Give each only the Hebrew,
   the current English and the proposed English, and ask them to find their
   own sources and say CONFIRMED or REJECTED. Keep their files (the Yoma run:
   `docs/reports/data/sefaria-english-check-2026-12-17/`). Both must confirm.
   **A held reading that clashes with the page's own Rashi** (added from Yoma
   81a to 88a, 2026-12-22). When a recognised commentator holds the reading of
   the shown English, but the Rashi printed on the same screen says otherwise,
   the checkers may answer IMPROVE: the old wording is not an error, the new
   wording is right on every reading they found (or states that Rashi
   correctly) and removes the clash. Such a line may be corrected only while
   its page is being measured anyway, and only when neither checker rejects the
   new wording and each finds it right. The reason must say that the old
   wording is a held reading, and the approval must give both verdicts. A
   finished page is not reopened for it: rule it minor and list it as an
   owner-layer flag.
3. **Write the ruling** in a dated report under `docs/reports/`, one row per
   candidate: finding, sources, ruling, action.

The owner's standing approval (decision card 2026-12-09) covers a correction
that two blind outside checks confirm; on 2026-12-17 the owner handed these
calls to Claude ("I am not the expert on this"). Do not leave confirmed
errors on the owner's to-do list.

4. **Settle the label.** A flagged line shows "Translation in doubt" in the
   reader until it is corrected or settled. When the ruling is "not an error",
   minor or a recognised reading, add the line to
   `verification/<module>/english_rulings.json`. When the two checkers split,
   leave it out: the doubt is open and the label stays.

## How a confirmed error is fixed

1. If the page has a `MEASURED` assurance record, withdraw it first in a
   docs-tooling pull request (`withdrawn: {date, reason}`), because the shown
   English is part of the measured page and a correction would make the
   record `STALE`. Several pages may be withdrawn in one pull request.
2. One `english-correction` pull request, for up to 120 daf at once: for each
   error add the entry to
   `modules/<id>/assets/en_corrections.json` (lineId, Sefaria's exact
   English, corrected English, reason, the sources, approval), rebuild,
   and add `docs/reports/english-correction-<daf>.md`. Manifest:
   `worker_pipeline.py manifest --type english-correction --module <id>
   --range <daf or from-to> --authorize ownerApprovedEnglishCorrection`. Sefaria's own
   text in `source_store.js` stays verbatim; the app marks the line
   "Corrected".
3. Measure the page again (blind reviews of the corrected page) and record
   it in its own pull request. Fix any write-up the correction exposes
   through the one-daf semantic repair path first.
4. A fresh review of the corrected page can find another English error
   (Yoma 18a l10, 2026-12-18). Check it the same way (outside sources, two
   blind outside checkers), add it to the same daf's correction pull request
   if that is still open, and measure again. Each corrected version counts
   toward the page's version limit; past four, use the standard's blind
   escalation adjudicator on a model that did not review the page, which
   needs no owner decision. To save versions, check every flag on a page
   before correcting any of it.

## The print wording is different

A wrong word in the stored Vilna print wording (`assets/talmuddev/`, Yoma 5b
line 11) is not an English correction. It goes through the Gemara layout
repair path and needs fresh certification of its page; list it in
`docs/reports/open-items.md` until done.
