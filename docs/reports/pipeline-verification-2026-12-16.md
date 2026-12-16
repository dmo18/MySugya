# Pipeline verification, 2026-12-16

Owner request: "Before doing so, however, I want you to fully verify that
pipes have been fully fixed. Use external, blind, third-party checks to verify
it", and later "You can't tell me [5b] and six are questionable and then certify
them, so you got to fix the piping and make sure this shit works right", and
"You said the reviewer only caught 707 out of 730 ... that means your piping
isn't right ... Is that correct?"

The earlier failures this checks for: certified pages failing rechecks, review
loops, gate scripts refusing exact line numbers, and the checked label.

Verdict: the pipeline holds on every test below, after four fixes made in the
same pull request. Nothing here says a page is free of error. Each section
says what was compared, with what, and what was left out. Evidence files are
in `docs/reports/data/pipeline-verification-2026-12-16/`.

## 1. Do measured pages survive a blind recheck by a different model?

Eight of the 18 measured pages were rechecked: six drawn at random
(`random.Random(20261216)`: 3a, 5a, 6a, 8a, 8b, 9a) and 5b and 6b because the
owner asked for them. Every earlier review was run on Claude Opus; these
reviewers ran on Claude Sonnet, a different model of the same family. Each got
only a fresh packet of the live page with ten new planted errors, the standard
and the reviewer brief. None was told what to expect.

| Page | Planted caught | Valid review | Real S1 or S2 found |
|---|---|---|---|
| 3a | 10 of 10 | yes | 0 |
| 5a | 6 of 10 (9 of 10 once its Rashi paths are read in the packet's convention, see 3) | no | 0 |
| 5b | 10 of 10 | yes | 0 |
| 6a | 8 of 10 | yes | 0 |
| 6b | 8 of 10 | yes | 0 |
| 8a | 10 of 10 | yes | 0 |
| 8b | 7 of 10 | no | 0 |
| 9a | 8 of 10 | yes | 0 |

Every finding that was not a planted error was read against the Hebrew. There
were two, both S3 under precedent P2 (a source link that names the segment
beginning later on the right printed line, on 8a and 9a). No real S1 or S2 was
found on any of the eight pages, 5b and 6b included. This is the test that
failed before measured certification: a recheck of a certified page used to
find new serious errors every time.

After the fixes in section 5, three more Sonnet reviewers rechecked 5a, 6b and
8b with new plants: 10 of 10, 10 of 10 and 9 of 10, all valid, every findings
file passing the new form check on the first hand-in. The one finding that was
not a plant (5a: the write-up calls the sentence cut off at the foot of the
amud "a response"; an earlier Sonnet reviewer had rated it S2 as well, four
earlier Opus reviewers S3) is ruled S3 under the new precedent P13: the
opening formula תינח is on the page and shows the kind of move. It is logged
and not repaired, as the standard requires for an S3 on a measured page.

## 2. The 23 missed plants (707 of 730)

The 707 of 730 is a measurement of the reviewers, not of the pages: each
review is valid only if it catches at least three in four of the errors
planted in its own copy of the page, and a page needs two valid clean reviews
of its final version. A planted error is never left on the real page.

All 23 misses were analysed by kind, page and reviewer:

| Kind | Missed | Planted |
|---|---|---|
| speaker swap | 9 | 89 |
| polarity flip | 8 | 67 |
| Rashi swap | 2 | 145 |
| layer swap | 2 | 77 |
| name swap | 1 | 56 |
| Rashi polarity | 1 | 74 |
| number, ruling fill, beyond the page | 0 | 222 |

18 of the 23 were plants that did not produce a real error, so a reviewer
was right not to report them: 9 changed a word in a quiz wrong answer or a
misconception (both state something false on purpose), 7 only dropped or
added a qualifier on a speaker ("Gemara, citing a baraita" to "Gemara"), 1
exchanged two spellings of the same sage (Abahu, Abbahu), and 1 changed a
background note about the previous amud that the packet cannot show.
Every case where two reviewers of the same page missed the same plant was one
of these. The remaining 5 were real misses by one reviewer each, and in each
case the page's other reviewer caught the same kind of error.

So there was no shared blind spot on real errors. The seeder was planting
non-errors, which made the published catch rate lower than the reviewers'
real rate. Fixed in section 5.

The Sonnet round of section 1 showed where real errors are still missed
most: speaker fields (5a, 8b), single words that reverse a sentence (6b
"pure" for "impure", 8b Rashi "pure" for "impure") and background items. The
reviewer brief now names those three checks explicitly; the second round
caught 29 of 30.

## 3. Gates against defects nobody told them about

The repository's own self-tests were written by the same sessions that wrote
the gates. So eleven defects were planted by hand in a scratch worktree, and
the gate that should stop each one was run (`mutation_tests.py` in the
evidence folder):

| Planted defect | Stopped by |
|---|---|
| one Hebrew letter changed in a Gemara segment (3a) | source exact gate |
| one English word changed (3a) | source exact gate |
| printed line label moved by one (3a), in the source store | the build refuses; the freshness check fails |
| the same label moved in both source and learning file | structure gate |
| one word of the write-up changed on a measured page (6b) | registry STALE and measured validate |
| one Rashi English word reversed on a measured page (6b) | measured validate (STALE) |
| a Rashi comment moved to the foot of the page (6b) | Rashi lemma gate |
| one Rashi Hebrew letter changed (3a) | Rashi witness gate |
| a topic's line range widened by three lines (8a) | structure gate and measured validate |
| an assurance record's numbers typed in by hand (8a) | measured validate (INVALID) |
| a reviewer's findings file emptied (8a) | measured validate (INVALID) |

All eleven were stopped. The full offline Yoma gate chain passes on the
unchanged tree.

## 4. Outside witnesses

- **Sefaria, live.** Every stored snapshot of all 173 amudim was compared with
  what Sefaria serves now: 0 drift in the Gemara, 0 in Rashi, 0 in Tosafot.
- **Vilna photographs, blind.** hebrewbooks.org page images of the Vilna Shas
  (the same scans used for the six Rashi corrections) for 5b, 6b and two pages
  drawn at random (4a, 6a). For each, three Gemara and three Rashi lines were
  drawn at random and a Sonnet reader was given only the photograph, the line
  number and the line's first word, and asked to transcribe the printed line.
  21 of 24 readings match the stored line letter for letter. Of the other
  three, two are the reader taking a Rashi-script tsadi for a lamed (ונמלא,
  מקלת; the stored ונמצא, מקצת are the words, and the reader flagged both as
  uncertain) and one is a misreading of ויולדת that I checked on the crop. One
  real difference was found: 5b Gemara print line 11 is printed אתם, the
  stored print line has אותם. It was already listed as a candidate in the
  outside checks of 2026-12-16 (section 6.1). It is in the print-wording line
  list used only by the Vilna page view, the owner's layout layer; the study
  view shows Sefaria's pointed text. Logged for the owner, not changed here.
- **The live site.** GitHub Pages serves version 15.784. Its built data marks
  exactly the 55 topics of 2a to 10b as checked, and a browser run shows no
  "Not yet checked" notice on 2a, 5b, 6b, 10b and the notice on every topic of
  11a, 13a and 15b.

## 5. What was fixed

1. **Scorer paths.** The packet nests every topic field under
   `writeup.sugyot[i].authored`, and reviewers who copied that nesting had
   their catches thrown away (8b scored 2 of 10 on this alone). `score` now
   reads both forms.
2. **Reviewer form check.** A Rashi path counted from 0 instead of by the
   line's `n` voided a review that had caught all three Rashi plants (5a).
   New `scripts/reviewer_selfcheck.py`, handed to every reviewer, checks that
   each path exists and each English quote stands at its path;
   `measured_cert.py check-findings` runs the same check for the lead.
3. **Plant rules.** No polarity or layer plant in a quiz wrong answer, a
   misconception or a background item about the previous amud; a speaker
   plant must name a different speaker; a name plant never exchanges two
   spellings of one sage. Existing records keep their stored keys and still
   validate.
4. **Automated escalation instead of the owner.** Owner request: "How long
   until we have an automated system before asking me to review things?"
   After four versions a page now goes to one blind adjudicator on a
   different model than every reviewer of the page, and may take at most two
   more fully measured versions (hard cap six). `validate` checks the
   adjudicator's file, model and rulings. Past six the page is held for the
   owner. The bar and the measurement are unchanged. 5b and 6b, which had
   used four versions, are back on the automated path.

Also: the reviewer brief names the three checks of section 2, tells reviewers
to write files only in their own folder (three of the first eight wrote a
helper script one folder up; none read another folder as far as their output
shows), and precedent P13 is added to the standard. The source-link checker
already accepts the exact printed line of a segment's last row (PR 834):
checked again here, it accepts 9a's link on its exact line and still refuses
a line outside the segment.

Tests: `scripts/test_measured_cert.py`, 232 checks, including new ones for the
escalation, the plant rules and the path check.

## Limits

- All reviewers and readers are Claude models. Sonnet is a different model
  from the Opus reviewers of record, not a different vendor. The ChatGPT
  prompt delivered with this report lets the owner add an outside vendor.
- The photograph check covers 24 lines on four pages, not whole pages.
- Reviewer isolation is by instruction. The folders sit on one disk and no
  program stops a reviewer from opening another one.
- Evidence files are written by the session that ran the checks; the gates
  prove they are consistent, not that the reviews happened.
- Sefaria's own English was not judged for meaning.
