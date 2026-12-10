# Process review, 2026-12-10

Requested by the owner: five separate reviews of the entire process and
three external reviews, to find every remaining loop, dead end and glitch.

This report never says "no more errors". It says what was checked, what
was found, what was fixed and verified, and what is still open.

## How it was done

Eight reviewers, each a fresh session that saw none of the others'
findings. All eight full reports, with reproduction commands, are in
`docs/reports/data/process-review-2026-12-10/`.

| Id | Kind | Angle | Findings |
|---|---|---|---|
| R1 | internal | Loops and dead ends in review, certification and repair, treated as a state machine | 19 |
| R2 | internal | CI, merging in parallel, deploy and caching | 15 |
| R3 | internal | Contradictory, stale or unfollowable rules; handoff between sessions | 20 |
| R4 | internal | Gates that pass when they should fail (deliberate tampering, 14 kinds) | 18 |
| R5 | internal | Path from source data to the learner's screen (all 173 daf rendered and compared) | 16 |
| E1 | external | Published data on 14 amudim against Sefaria, Mechon Mamre and Wikisource, with no project documents | 14 |
| E2 | external | A newcomer following only the documents through eight dry runs | 19 |
| E3 | external | The live site as a visitor gets it, all 175 pages, against ordinary web standards and Sefaria | 16 |

Limits of "external": the three external reviewers are separate Claude
sessions that were given no project rationale and judged only against
outside witnesses. They are not human scholars and not a different vendor's
model. A human reader or a second model family would be a stronger check.

Statuses below: FIXED = changed in the pull request that carries this
report and verified by re-running the reproduction. SENT = handed to the
thread that owns that tooling. OWNER = needs the owner's decision.
OPEN = real, not yet fixed.

## What held up

- Gemara Hebrew: 0 word differences from Sefaria on all 173 pages (E3),
  and 0 in 4,216 words on the 14 sampled amudim (E1), apart from the
  page-end catchwords and one missing phrase on 48a listed below.
- English alignment: 0 misaligned of 164 segments (E1).
- Build: rebuilding reproduces the committed data byte for byte (R2, R5).
- Screen equals data: 492 sugyot, 2,300 lines, 10,061 Rashi pairs and 764
  quiz questions rendered on all 173 daf with 0 mismatches against the
  authored files, 0 console errors (R5). All 413 held rulings are hidden.
- The live site matched a local build of main (R2), loads on all 175
  pages with no errors, and resisted 26 hostile URLs (E3).
- On 2b, 3a, 5b, 6b, 8b, 9b, 10a and 17a the outside check found 0
  substantive wrong claims in 461 checked (E1). This is a sample result,
  not a guarantee.
- CI does catch: boundary shifts, write-up edits without a certificate,
  hand edits to generated data, empty required fields, allowlist growth.

## A. Wrong content that is live now

| # | Sev | Finding | Source | Status |
|---|---|---|---|---|
| A1 | BLOCKER | On pages not yet re-certified the study notes often describe a different passage than the one printed with them. 61a: 0 of 53 claims supported. 24b: 0 of 47. 54b: 0 of 36 (shifted one sugya, quiz marks the wrong blood). 35b: 15 wrong of 46 (invented opinion, wrong verse). Also seen on 56a, 66b, 59a, 45a, 72a, 74b. A word-overlap estimate puts it mostly in 20a to 76b (118 of 307 sections flagged). | E1-01..04, E3-01 | LABELLED (owner chose "Label only" on 2026-12-10: every section that is not CERTIFIED shows a "Not yet checked" notice). The wrong notes themselves stay until each page is certified. |
| A2 | HIGH | The old `review: "reviewed"` label is inversely related to accuracy: 38% of claims wrong on the 4 "reviewed" amudim against 2% on the others sampled. | E1-05 | Label is not shown to readers; documented as meaningless |
| A3 | HIGH | Nothing on screen tells a reader which pages were checked. | E3-03, R5-10 | FIXED ("Not yet checked" notice, computed at build time from the live registry, tested in `tests/browser/check-status.spec.js`) |
| A4 | HIGH | The ruling hold hides only the bottom-line field. The same unsupported ruling often stays visible in the steps, takeaways and quiz answers. | E1-06 | LABELLED (same notice); the text stays visible by the owner's choice |
| A5 | BLOCKER | Chapter names for chapters 4 and 5 are swapped, 47a to 47b and 58a to 61b carry the wrong chapter, and the 1b title page lists a third, partly invented set of names. The app's own Hebrew ("hadran alakh" lines on 46b and 62a), Sefaria and Mechon Mamre all agree against it. About 45 daf. | R5-01, E3-02, E1-10 | FIXED (chapter table corrected to the Sefaria chapter index and the pages' own closing lines, through the new `chapter-table-correction` task type whose scope check proves no Gemara text changed; the 1b title page now reads the same table) |
| A6 | MEDIUM | 30 amudim end with a one-word catchword line that belongs to the next amud, so it shows twice. | E1-11 | OPEN (protected source layout, needs owner approval) |
| A7 | MEDIUM | Rashi Hebrew misspellings on 88a (six) and 61a; "בעי רב פפא" missing at the end of 48a. | E3-04, E1-12 | OPEN (protected source, flag for owner) |
| A8 | MEDIUM | 12a misstates the tzaraat argument; 88a reverses Rashi's identification of Rabbi Yosei; 61a has 19 Rashi entries attached to no line though their words are on the page. | E1-07..09 | OPEN (certification queue) |
| A9 | MEDIUM | Quiz source references are not validated; 13 on 13a to 15b are broken and show as dead text. | R5-09 | OPEN |

## B. Loops and dead ends in the process

| # | Sev | Finding | Source | Status |
|---|---|---|---|---|
| B1 | HIGH | The scope check compared a PR with the tip of main. When another PR landed during the run, the PR was failed for the other PR's files ("outside one-daf semantic scope"), and worker PRs could be sent to the wrong checker. | R2-02 | FIXED (merge-base in the workflow and the checker) |
| B2 | HIGH | Each merge makes every other open PR stale, and every PR rewrites the same five files. Measured: 18 CI runs for 7 landings, 5 green runs thrown away. | R2-03, R3-11 | PARTLY FIXED (registry no longer conflicts, version bump is one command, recipe written). Removing the rest is OWNER: turn off "branch must be up to date" (main re-runs every gate before deploy) or move the repo to an organization for a merge queue. |
| B3 | HIGH | The certification registry was one 5.4 MB line, so any two certification PRs conflicted on the whole file, and the official tool wrote a different format than the file was in. | R2-04, E2-10, R4-11 | FIXED (one canonical writer, one key per line, CI check, `--normalize-registry`) |
| B4 | HIGH | Seven worker task types (glossary-edit, quiz-edit and others) pass their own verifier and then can never merge. | R1-04, R3-01, E2-05 | FIXED for seven (preflight refuses them at once with the legal path); `audited-sugya-enrichment-repair` and its 82-record queue still OPEN |
| B5 | HIGH | Worker SOP step 1 wrote the manifest and step 2 then failed on a "dirty tree"; following the error message validated the previous PR's manifest. | R3-06, E2-06 | FIXED (preflight ignores the manifest it was given) |
| B6 | HIGH | A second repair round on a daf with the same first review id is sent to the wrong gate and told to make a Rashi manifest. | R3-07 | PARTLY FIXED (error message now explains it; recipe written) |
| B7 | HIGH | `second` and `final-audit` print CERTIFIED on records whose first pass is invalid; the real state shows only after three reviews. Root cause of "no repair delta". | R1-03, E2-04 | FIXED in PR 757 (first-pass rules apply at the second pass; each transition confirms the effective state) |
| B8 | BLOCKER | 13 daf (20a, 20b, 21a, 21b, 22a, 23b, 24a, 24b, 67a, 68a, 68b, 69a, 71b) have a sugya whose line range runs past the page end. The packet and first-pass tools crashed on them. | R1-01, R4-16 | FIXED (tools): the packet marks the sugya with a boundaryDefect, a first pass can record REPAIR_REQUIRED on the page as found, and any other state on such a record computes INVALID, so it can never be certified. The 13 ranges themselves are write-up defects (an end line of 49 or similar on a shorter page) and are fixed in each page's certification repair. |
| B9 | BLOCKER | Splitting, merging or removing a sugya has no legal path; two gates point to processes that do not exist. A line fix that changes the line count has none either. | R1-02, R1-12 | FIXED for split, merge and removal: a declared `sugyaStructure` block on a whole-daf semantic repair (see docs/operator-recipes.md). The scope check proves the same segments stay in the same order letter for letter, the ratchet requires every topic on the page to be freshly certified and the removed id's record retired. Still OPEN: a line fix that changes the line count. |
| B10 | BLOCKER | Measured certification: on 21 daf fewer than the required 8 errors can be planted, so those pages can never be MEASURED. | R1-06 | FIXED by the certification thread in PR 759 (seeding fills short pages, fails under 8) |
| B11 | HIGH | The measured loop has no round limit or arbiter, and fixing any minor item stales the record, against "S3 never reopens a certificate". Four different round limits exist across the documents; none is enforced. | R1-07, R3-04 | FIXED in PR 759 (standard 1.1: at most 4 versions, then held for the owner) |
| B12 | HIGH | BLOCKED or REPAIR_REQUIRED cannot be merged for a sugya that holds a certificate, and BLOCKED has no exit. | R1-05 | SENT, OPEN |
| B13 | HIGH | A Sefaria English line that already has a correction cannot be updated in one legal PR when Sefaria changes it. | R5-03 | OPEN |
| B14 | HIGH | The documented rebuild ran half the sequence and deleted 2,270 literal translations. | R5-04, E2-09 | FIXED (`npm run build:yoma` runs both; MODULE.md corrected) |
| B15 | MEDIUM | A version bump broke an offline gate whose printed fix command did not work. | R3-10, E2-11 | FIXED (`sync_version.py` regenerates the doc) |
| B16 | MEDIUM | `.gitignore` `assets/` hid every new file under `modules/yoma/assets/`. | R2-12, R4-15, E2-18 | FIXED |
| B19 | HIGH | Found while landing this PR: the pre-commit hook refused every merge of main into a branch when main carried another daf's changes (it compared the merged tree with the old merge-base). | this PR | FIXED (hook leaves the scope check to CI while a merge is being concluded) |
| B17 | MEDIUM | `npm run worker:queue` in a shallow clone proposes finished work. | R3-02 | Documented; OPEN in code |
| B18 | MEDIUM | The sourceRefs gate rejects the correct segment for words at the head of a shared printed line (the convention reviewers keep flagging). | R1-13 | OPEN |

## C. Checks that pass when they should fail

| # | Sev | Finding | Source | Status |
|---|---|---|---|---|
| C1 | BLOCKER | The Gemara Hebrew and English the reader sees could be changed in a PR with every gate green and no manifest, and the page stayed CERTIFIED. | R2-01, R4-01, R5-02 | PARTLY FIXED (any change to the source store now needs a manifest in CI). Still OPEN: the certificate fingerprint does not cover the displayed text, and the live Sefaria comparison is not in CI. |
| C2 | BLOCKER | Truncated Hebrew (first letter or last 6 characters removed) passes the live Sefaria comparison. | E2-02 | OPEN |
| C3 | BLOCKER | Certification is self-attested. A 60 line script moved the count from 55 to 476 "CERTIFIED" with every gate green; a page reached CERTIFIED in 9 seconds with placeholder text; trust is the text prefix `rv3`. | R4-02, E2-03, R1-16, R3-12 | PARTLY MITIGATED: the ratchet now fails when new or rewritten certificates compute as CERTIFIED on a page the pull request does not declare in its own manifest (stops bulk and stray certificates), the trusted prefix list is pinned by a test, and a semantic repair PR may change only the version in package.json. A forged one-page certificate still passes. OPEN by nature. No gate can prove a review took place. Mitigations are OWNER: a required human or second-party approval on certification PRs, or periodic outside-witness audits like E1. |
| C4 | HIGH | A PR may rewrite the npm scripts CI calls, the trust policy, validators and baselines; 0 approvals are required. | R4-03, R4-04 | OWNER (branch rule: require a review for `scripts/`, `.github/`, `package.json`) |
| C5 | HIGH | Measured bar can be met with no measurement: `validate` exits 0 with no records, a hand-typed record shows MEASURED, one catch-all finding scores full recall, an auto-filled ledger passes, the documented `record` command does not exist. | R4-05, R1-08, R1-09, R3-05 | FIXED in PR 759 (`record` command builds records from evidence; `validate` recomputes and fails on INVALID or INCOMPLETE). Still open there: the quote test needs only two consecutive words; the content-PR guard does not admit the assurance folder. |
| C6 | HIGH | With no network the Sefaria validators compared the data with itself and printed success; an unknown daf id verified 0 fields and wrote a whole-tractate stamp. | R4-06, E2-07 | FIXED (fail with NOT VERIFIED; fail on zero fields; no stamp on partial runs) |
| C7 | HIGH | A daf that renders as a blank page passed every validator and the sampled browser run. | R4-07 | FIXED (CI runs the field check on all 173 daf) |
| C8 | HIGH | Tests used fixed port 4173 and silently tested whatever was already listening. | R2-09, R4-08, E2-08 | FIXED (free port for the smoke test; no server reuse in Playwright) |
| C9 | BLOCKER | The scope and certification checks run only on pull requests; documents said "Commit to main". | E2-01, R3-08 | FIXED in documents. A ruleset on main requires a PR (R2, R3); E2 read the older protection API. |
| C10 | MEDIUM | No gate enforces the no-dash rule or sourceRefs integrity; Rashi English "TODO" passes; no validator knows the corpus is 173 daf and 492 sugyot; two scope checks skip with exit 0 when the base cannot be resolved; three gates are red on main but not in CI (renderer readiness 7 of 8). | R4-09, R4-10, R4-12, R4-13, R4-14, R1-17 | OPEN |
| C11 | MEDIUM | A ruling hold lapses silently on a one-character edit; the Rashi translation inventory goes stale with CI green. | R5-07, R5-11 | OPEN |
| C12 | HIGH | Nothing records or verifies what is live; a flaky install step on main once skipped a deploy silently. | R2-06, R2-11 | PARTLY FIXED (install step retries). Commit marker and post-deploy check OPEN. |

## D. Documents and handoff

| # | Sev | Finding | Source | Status |
|---|---|---|---|---|
| D1 | HIGH | Six sources gave four different answers to "what is certified and what is next". | R3-03, E2-12 | FIXED (PLAN, STATUS, TAKEOVER marked historical; CLAUDE.md names the tools as the only live status) |
| D2 | HIGH | Recipes that sessions kept rediscovering lived only in commit messages. | R3 handoff list, E2 | FIXED (`docs/operator-recipes.md`) |
| D3 | MEDIUM | CLAUDE.md still describes certification as two passes and omits the final audit and lint; baseline file name wrong; "not wired" claim about the schema gate is false; SOP says nine gates, there are 14; Cloudways steps stale. | R3-13, R3-18, R3-20, E2-13, E2-19 | OPEN (certification sections belong to the certification thread) |
| D4 | MEDIUM | `source_store.js` is called retired in two places and is the live source in two others; owner approval for a source correction is a flag the operator types. | R3-17, E2-16, R3-19 | OPEN |

## E. App and site

| # | Sev | Finding | Source | Status |
|---|---|---|---|---|
| E1 | MEDIUM | Corrected English has no "Corrected" marker in the Vilna page view and is not applied on the landing page. | R5-05, R5-06 | OPEN |
| E2 | MEDIUM | Vilna page view shrinks to about 10 px on 15 daf at desktop width. | R5-08 | SENT to the Vilna thread |
| E3 | MEDIUM | Stored bookmarks or progress of the wrong shape give a blank page; a failed bundle load leaves "Loading..." for ever. | E3-05, E3-06 | OPEN |
| E4 | MEDIUM | 2.4 MB download before first render; Back button skips Next/Previous; every page titled "My Sugya"; contrast 3.52:1 and 9 to 11 px text; keyboard and lang gaps. | E3-07..11 | OPEN |
| E5 | LOW | No dark mode though a test and CLAUDE.md say it is tested; stray glyph on the Rashi button; quiz gives the answer away by punctuation; MODULE.md publicly served. | R5-14, E3-13..16 | OPEN |

## Not reviewed

- 159 of 173 amudim were not content-checked against outside witnesses.
- No Vilna page scan was used in this review; Soncino and dafyomi.co.il
  were not consulted.
- The Rabbi runtime, quota gates and Cloudways deploy.
- The full 173-daf Rashi browser shard run; `worker:verify --full`.
- Browsers other than Chromium, real phones, screen readers.
- Rashi line placement beyond 61a; the `en_lit` layer.
- Several long documents were skimmed, not read in full (listed in R3).
