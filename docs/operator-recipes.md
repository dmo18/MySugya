# Operator recipes and known traps

Read this before any pipeline work. It holds the rules that sessions kept
rediscovering from commit messages and failed CI rounds. It was written from
the process review of 2026-12-10 (`docs/reports/process-review-2026-12-10.md`),
which also lists the defects that are still open.

## Where the truth is

- What is certified and what is next: only the tools.
  `python3 scripts/validate_semantic_certification.py --module yoma --report`
  and `python3 scripts/semantic_self_heal.py --module yoma status`.
  `docs/PLAN.md`, `docs/STATUS.md` and `docs/TAKEOVER.md` are dated history.
- Measured assurance (the newer bar): `docs/certification-standard.md` and
  `python3 scripts/measured_cert.py validate --module yoma`. A page counts as
  checked for the owner only when it is both CERTIFIED and MEASURED.
- A tool that prints "CERTIFIED" after a transition has not re-checked the
  whole record. Always run the status command afterwards and believe that.
- `npm run worker:queue` needs full git history. In a shallow clone it
  proposes work that is already done. Run `git fetch --unshallow` first.

## Which path for which change

| Change | Legal path | Cost |
|---|---|---|
| Write-up field on a certified page (hint, quiz, summary, glossary, steps) | Semantic repair PR for that daf: `scripts/make_semantic_repair_manifest.py`, first pass on the unedited file, edit, rebuild, `repaired`, independent second pass, final audit. Shared fields (daf summary, glossary) need `--all-sugyot`. | Full re-review of the touched sugyot |
| Write-up field on an uncertified page | The same path. There is no cheaper one: the ratchet rejects any changed sugya that is not freshly CERTIFIED in the same PR. | Full certification of that page |
| Worker types `glossary-edit`, `summary-edit`, `learning-copy-edit`, `quiz-edit`, `display-only-edit`, `gemara-learning`, `structural-repair` | Not usable alone. Preflight refuses them. `audited-sugya-enrichment-repair` hits the same ratchet in CI. Fold the change into the page's certification. | - |
| Sefaria English line that is wrong | `english-correction` (overlay in `modules/yoma/assets/en_corrections.json`; the stored Sefaria text stays verbatim). Owner approval plus 2 blind outside sources. | Up to 120 daf in one PR (`--range`), one report file per daf. Procedure, sources and the candidate finder: `docs/sefaria-english-corrections.md`. |
| Hebrew source text | `source-correction`, one daf per PR, `--authorize ownerApprovedSourceCorrection`, owner approval per correction plus 2 blind outside sources. Any change to `modules/yoma/source_store.js` now requires a manifest in CI. | One PR per daf |
| Rashi or page-view Gemara Hebrew that differs from the scanned Vilna page (`docs/printed-page-check.md`), on one or many pages | Two PRs. First the approved list, `verification/<module>/print_corrections.json` (page, layer, line, word before and after, the owner's decision, the pages measured again), in a docs-tooling PR. Then `print-correction` with `--range <first page>-<last page>` (the list, not the range, decides which pages may change) and `--authorize ownerApprovedPrintCorrection`: `scripts/check_print_correction.py` rebuilds every file from that list and refuses any other difference. A listed measured page goes stale, and so does a neighbour whose packet shows a changed line, so measure them again and carry their records in the second PR. A page that was never certified and whose Gemara word changes goes in the list's `certifiedHere`: the ratchet wants its topics certified in the same PR, so its finished page folder lands there and not in a page batch. A record from before standard 1.2 is withdrawn in the first PR. On a page of a partial tractate that is not in the reader yet, only its print files change; the page is then measured on the corrected text and lands in a page batch. | One PR for all pages |
| Displayed row breaks in the wrong place (the break inside `he`, no word or label change) | `vilna-line-breaks`, `--authorize ownerApprovedLineBreaks`, no `--range`. Find candidates with `npm run audit:line-breaks:yoma`, confirm every moved break on a scan of the printed page, apply with `python3 scripts/vilna_break_audit.py --module yoma --apply --daf <pages>`, rebuild, and list the confirmations in `docs/reports/vilna-line-breaks-<date>.md`. The scope check runs `scripts/check_line_break_only.py`, which fails on any change other than break positions, so no fingerprint or certificate moves. Not for a segment whose `vilna_line` label is wrong, and not for a page with a MEASURED record unless that page is being re-measured anyway. | Many pages in one PR |
| Tosafot column for the Vilna page view | `tosafot-layer`, `--authorize ownerApprovedTosafotLayer`, no `--range`. Files under `modules/yoma/assets/tosafot/` are written only by `modules/yoma/scripts/fetch_tosafot.py`; never edit one by hand. Report the word agreement from `validate_tosafot.py --compare <dir of Sefaria responses>`. The layer is text only and outside every fingerprint. | One PR for the tractate |
| Missing printed catchword row (first word of the next amud under the last line) | Semantic repair PR for that daf with `make_semantic_repair_manifest.py --all-sugyot --catchword-row <line> --authorize ownerApprovedCatchwordRow --approval "<owner decision>"`. The PR adds exactly one two-line segment with empty English to `source_store.js`, extends the last topic's line range, and carries fresh certificates. Owner approval per page plus outside witnesses for the word. | Full certification of that page |
| Whole Gemara segment that Sefaria has and our page lacks. Used once, for Yoma 48a; since then the exact text gate accepts no missing segment at all, so main cannot hold one. For a page that listed it as `missing-segment` in `verification/yoma/source_exceptions.json` | Semantic repair PR for that daf with `make_semantic_repair_manifest.py --all-sugyot --missing-segment <ref>=<printed line> --authorize ownerApprovedMissingSegment --approval "<owner decision>"`, or the plan key `missingSegment` of `measured_pr.py batch` with the changed `source_store.js` in the work folder. The scope check requires exactly one two-line segment with the Hebrew and English of the stored Sefaria snapshot of the base branch, the listing present before and removed after, and no other change on any daf. When the segment becomes the last line of the page, the page-end Rashi catchword alone may move its link to it (standard P1, P14). The PR carries fresh certificates and a new record for the page. Owner approval per page. | Full certification of that page |
| Gemara segment under the wrong topic, labelled with the wrong printed line, or with a wrong display break (the Hebrew and English themselves are right) | Semantic repair PR for that daf with `make_semantic_repair_manifest.py --all-sugyot --placement-change "<what moves>" [--rename-line-id OLD=NEW] --authorize ownerApprovedSegmentPlacement --approval "<owner decision>"`. In `source_store.js` the segment may move between topics, change its `vilna_line` or its `\n` breaks; the scope check proves that no Hebrew or English letter, no other daf and no topic header changed. The learning file follows (`lines`, `lineRange`, renamed line ids in `sourceRefs` and in Rashi `linkedGemaraLineIds` only), and the PR carries fresh certificates for every topic. Two report files that store line ids, `docs/reports/data/rashi-translation-quality-inventory.json` and the frozen `docs/reports/data/rashi-pilot-cohort.json` (owner decision 2026-12-16), may change in the same PR by the declared renames and nothing else. So may `modules/<id>/assets/en_corrections.json`, which names its lines by id. For the cohort, `check_rashi_pr_scope.py` accepts the file only when the manifest carries an authorized placement with renames. Owner approval per page. Not for adding or removing a segment or a line. | Full certification of that page |
| A topic whose line range runs past the end of the page (13 pages as of 2026-12-10: 20a, 20b, 21a, 21b, 22a, 23b, 24a, 24b, 67a, 68a, 68b, 69a, 71b) | Part of that page's certification. The packet shows it as `boundaryDefect`. Record the first pass as `REPAIR_REQUIRED` on the page as found (`VERIFIED` is refused), fix the range in the repair with `--all-sugyot`, then `repaired`. Any other state on such a record computes INVALID. | Full certification of that page |
| Printed line break (raw Vilna layout) | `gemara-layout-repair`. It changes the source fingerprint, so the same PR must carry fresh certificates for the affected sugyot. Only for a fix that keeps the line count and every lineRange. | One PR per daf |
| Chapter table (chapter names, chapter of each daf) | `chapter-table-correction`. The scope check proves nothing but the PERAKIM block and `perek:` numbers changed in the source store. Name the outside witnesses in the PR. | One PR |
| Daf topic line (`topic:` in `DAF_INDEX`, shown in the page list, in search and on the continue card) | `daf-topic-lines`, no `--range`. Write and check the line as `docs/daf-topic-lines.md` says, then `python3 scripts/validate_daf_topics.py --module <m> --record <check.json> --check <name>`. The scope check proves that only topic lines changed and that each one is the line a blind checker rated OK. No fingerprint or certificate moves. | Whole tractate in one PR |
| A finished new page in a partial tractate (`partial: true`) | `module-page-addition`: see "Adding pages to a partial tractate" below. | Many pages in one PR |
| Printed text, outside witnesses or shared tooling for pages the reader does not list yet | `module-source-extension`. The check proves the reader shows the same pages with the same values. | One PR |
| Rashi helper English | `rashi-translation-review`. Also update `docs/reports/data/rashi-translation-quality-inventory.json` by hand for the changed lines (do not rerun its generator). | One PR per amud |
| Split, merge or remove a topic (sugya) on one daf | Semantic repair PR for that daf. Record the first pass (`REPAIR_REQUIRED`) on the page as found. Then regroup the same segments under the new topic headers in `source_store.js` (no segment may change, move or be renumbered), edit the learning file to the new topic set (`sugyaNumber` 1..n, ranges in order and inside the page, new ids follow `<daf prefix>-sNN`), run `npm run build:yoma`, and only then write the manifest: `make_semantic_repair_manifest.py --all-sugyot --structure-change --add-sugya ID --remove-sugya ID --authorize sugyaStructureChange --reason "<why, from the source>"`. Retire each removed id's record with `semantic_review_state.py retire --sugya ID`. A new topic gets `first --verdict VERIFIED` on its new text, then the normal second pass and final audit; every topic on the daf must end CERTIFIED in the same PR. When merging, keep the id that other pages or `ruling_holds.json` point to; a removed id that is still referenced anywhere under `modules/<module>/assets/` fails the scope check. No owner approval per page is required (decision recorded in the PR that added this path, 2026-12-10): the check proves the text is unchanged and the reason is printed in CI. | Full certification of that page |
| A line fix that changes the line count; a Sefaria line that already has a correction and then changes upstream | No legal path yet. Stop and flag it. Do not improvise. | Open defect |

## Order of operations that avoids the known loops

1. Record the first pass on the ORIGINAL file, before any edit. A first pass
   recorded after the repair produces "no repair delta" and the certificate
   can never become valid, but the tools only show that three reviews later.
2. If the daf summary or glossary will change, do not record any sibling
   sugya as VERIFIED first. Record every sugya on the daf in the same round.
3. Rebuild with BOTH steps: `npm run build:yoma` (it runs
   `build_learning_data.py` then `build_literal_layer.py --apply`). The
   first step alone strips the literal layer and the gates fail.
4. Commit before `repaired`, `second` and `final-audit`: two gates and two
   recorded fields read commits, not the working tree.
5. A new repair round on a daf needs a new first review id. An identical
   `.semantic-repair-manifest.json` does not count as part of the PR and CI
   then sends the PR to the wrong checker.
6. After every transition run the status command and confirm the state.
7. Never hand-format or re-dump the certification registry. Every tool
   writes one canonical form; if a check says it is not canonical run
   `python3 scripts/validate_semantic_certification.py --module yoma --normalize-registry`.
8. Bump `VERSION`, then run `python3 scripts/sync_version.py`. It also
   regenerates the Rashi audit doc, which an offline gate compares.
9. Run `npm ci` before `npm run lint`. Lint is the first required CI check.

## Measuring a range of pages: what saved time on 81a to 88a

1. Have every agent write its closing message to a file before sending it. All
   hand-backs of 15 pages were kept that way.
2. Run a claim ledger on the draft before the first final reviews. It costs one
   agent and found the defects that would have cost a whole version. A ledger
   of a version nobody reviewed cannot enter the record: say so in the notes.
3. Run the Rashi grammar sweep and the outside check of the Sefaria English
   before the final reviews too. Every later change to the page means two new
   reviews, a new ledger and a new adjudicator.
4. Compare the Hebrew letters with the printed page first. Three pages had to
   be measured again because a letter was wrong in our Rashi file.
5. Read a ledger's checker result after its defects are ruled, not before. An
   entry with an open defect used to hide a quote problem on the same entry
   (87a, one extra version).
6. Give the independent adjudicator every finding on the final page: planted,
   S3, and also each S2 on the Sefaria English that the lead confirms. Without
   that last group the finding counts against the page. For ledger defects the
   ruling fields are `verdict`, `severity` and `reason`.
7. A reviewer S3 on the Sefaria English needs its Hebrew quoted. If the
   adjudicator raises one without a quote to S2, it counts against the page.
8. Build the work folder and run `measured_pr.py batch` on it as soon as a page
   passes. It finds gaps in the evidence that no single check reports.
9. At most 32 agents run at once. More are refused, not queued.
10. A page whose line labels change carries a `placement` block in `plan.json`
    (see `scripts/measured_pr.py`); its English corrections are filed under the
    old line id and follow the rename.
11. Give every step of one topic its own id. Two steps with one id pass the
    reviews and the ledger, and only the last certification gate refuses them:
    83b had to be measured again.
12. Check a late addition against the precedents before it goes to reviewers. A
    background item from 83a was put on a topic that starts at line 4, which P9
    forbids, and cost 83b a fifth version. A page past four versions names its
    escalation in `plan.json` (`meta.escalation`), with `<id>.json` and
    `<id>.handback.txt` in the work folder. When the open S2 of the escalated
    version was found by its claim ledger, keep that draft in the work folder as
    `earlier-ledger-<ledger id>.json`, name it with `earlierLedger` on the
    `independent` entry that confirmed it, and let the escalation rule on
    `<ledger id>/<topic>|<path>` (64b, 2026-12-30).

## Measuring a range of pages: lessons from 61a to 70b (2026-12-22)

1. Before the first confirmation reviews, finish everything that changes a
   packet: Rashi English, Rashi placements and the outside check of every
   flagged Sefaria English line. Each later change costs a full measurement.
   Order: discovery reviews, repair, Rashi sweep on two models, Sefaria check,
   then confirmation.
2. A packet also holds the end of the previous amud and the first three Rashi
   lines of the next. Rebuild all packets of the range before the final
   reviews and again before the pages are handed over, and compare them with
   the reviewed ones.
3. Make the edit script fail loudly, then look for the new words in the built
   packet before any reviewer starts. On 63a a script stopped before saving
   and three reviewers read the old version again. Such reviews are recorded
   under the version they really read.
4. Never name the previous amud in the summary, overview or a step label. Only
   a background item and the first step's speaker may rest on it (P15, P16),
   and the claim check fails on anything else, even when the defect is ruled
   minor (66a, 70b). Run `measured_cert.py ledger-check` with the lead's
   rulings filled in as soon as a ledger comes back, not when landing.
5. A reviewer's finding on Sefaria's English without a Hebrew quote cannot be
   filed in the owner's layer, so if it is raised to S2 the page needs another
   version (62b). Check for it when the findings come back.
6. When Rashi lines are hidden from the reader, read their opening words
   against the page itself. Eighteen lines of 61a were hidden as if their
   Gemara stood on 61b; every one quotes 61a.
7. Try all pages with `measured_pr.py batch` on a private clone whose main
   already holds the range's Rashi and English changes. That finds record
   problems hours before the real landing.

## Landing measured pages: one batch pull request

After the last version of an amud is measured (two clean confirmation
reviews on two models, a passing ledger, every S1/S2 ruled and every lead
rejection, PLANTED ruling and logged S3 ruled independently), it lands in a
batch: one pull request with any number of finished pages, each with its
write-up repair, new certificates and assurance record. Until 2026-12-22
every page took two pull requests, one page at a time.

**In the thread that measures the pages:**

1. Land Rashi helper English first, for the whole range, in one
   `rashi-translation-review` PR, with the inventory updated by hand and a
   `rashi-step6-batch-measured-<range>-report.md`. The batch refuses a page
   whose candidate Rashi English differs from main.
2. Build one work folder per amud. The layout and the plan format are in the
   docstring of `scripts/measured_pr.py`. The folder must be complete by
   itself: owner-layer flags in `plan.json`, escalation files beside it, and
   any known-finding list the repair shortens under `files/`.
3. Try it on a scratch branch, never pushed:
   `python3 scripts/measured_pr.py batch --work WORK/31a --work WORK/31b --branch try-31`.
   It is finished when every check prints `ok` and the page is listed under
   "In the batch". Fix any page listed under "Taken out" and run it again.
4. Copy the folder to `/mnt/project-files/measured/ready/<module>/<daf>/`,
   and add an empty `READY` file last. Never change a folder that has one;
   remove the file first.

**In the one thread that lands them** (one at a time for the whole
repository, so nobody takes turns):

1. `python3 scripts/measured_pr.py batch --ready /mnt/project-files/measured/ready/yoma --branch <branch>`
   takes every folder with a `READY` file that main does not have as
   MEASURED. It builds the pages one after another with the same steps as
   before. A page that fails is taken out whole and reported, and the others
   go on. Then it writes the manifest, bumps VERSION once and runs the pull
   request checks.
2. Push, open the PR, and turn on auto-merge (squash), so it lands the moment
   the checks pass.
3. If main moved first, do not merge or resolve anything. Run the same
   command again with a new branch name; it rebuilds from fresh main in
   minutes.

What CI checks on a batch: everything it checks on a one-daf PR, for each
page separately (`semantic_repair_scope_v2.py`, the certification ratchet,
the Rashi scope check), and also that every page in the manifest is MEASURED
at the PR's own commit, that every topic of each page is named, that no
assurance file belongs to a page outside the manifest, and that no
known-finding list grows. One bad page fails the whole PR. Tests:
`scripts/test_measured_batch.py`.

Several pages of a batch may carry a segment placement change: each proves its
own block of `source_store.js` letter for letter, and any change outside the
declared pages fails. A catchword row, a missing segment or a topic structure change
may be the only source store change in its batch. For such a page, or one
that needs a round-limit waiver or a new known finding, use the two-PR path:
`python3 scripts/measured_pr.py content|record --work WORK/<daf> --branch <b>`,
write-up first, record after it has merged. A line renumbering is described
in the plan's `placement` block (docstring of `scripts/measured_pr.py`): the
script then edits the source store, renames the line ids in the files that
follow it and writes the authorization into the manifest. For the other cases
add the source-store block and its authorization yourself.

Plants in a previous-amud background field (a topic's first
`prerequisiteKnowledge` item, the speaker of a step continued from the
previous amud) test the previous amud, not this one: seed with
`measured_cert.py seed --avoid-path '^sugyot\[0\]\.(prerequisiteKnowledge\[0\]|argumentFlow\[0\]\.speaker)$'`,
which steps the rng seed until no plant touches those fields (a re-roll, as
the standard allows; the key keeps the seed it used, so it recomputes).
Give the two reviewers of one version `--rng` values that are far apart:
with neighbouring values the stepping can end on the same seed, and both
packets then carry the same plants (Yoma 46a and 50b, 2026-12-22, caught
before the packets went out).

A finding on Sefaria's English is placed in the owner's layer by program only
when it quotes a phrase of that English (8 letters or more, not in the
write-up) and Hebrew from the same segment. A one-word quote or a Rashi line
linked elsewhere counts against the page in full, and the page then needs a
new version (the same two amudim). The reviewer brief asks for this now.

A repair can fix a value that a test fixture relied on being wrong. On
19b the write-up PR failed CI because `test_worker_pipeline_integration.py`
check 28 hard-coded `yoma-19b-s03` as a sugya whose `display.hint` still
carried baselined debt. The fix is to choose such samples from the live
data (the first baseline occurrence still present), never to keep a wrong
value so a test passes. When a fixture names a daf you are about to
repair, fix the fixture in its own tooling PR first.

A page removes only its own daf's known findings. A copied
`structure_exceptions.json` can be older than main or come from a worktree
where several pages were repaired, so `measured_pr.py` keeps main's list and
takes from the copy only the removals about the page's own daf (20a carried
20b's lineRange entry on 2026-12-18).

## Adding pages to a partial tractate (Kiddushin, 2026-12-22)

A new page has nothing live to protect, so it lands whole in one pull request: page file, write-up,
Rashi English and links, corrections to Sefaria's English, topic line, certificates and record.

- Work folder: the files of any measured page, with `plan.json` naming the reviews of the last
  version as `firstPass` and `secondPass`, on two different models. Add `page.json` (the page's
  file from `assets/pages/`) and `rows.json`:
  `{"dafTopic": {...}, "enCorrections": [...], "approvedFindings": [...]}`. New reports of the page
  go under `files/docs/reports/`.
- `measured_pr.py batch` builds it. One batch holds only new pages or only existing ones.
- **A page may name only topics that are in the reader or in the same batch** (`relatedSugyot`,
  `requiresUnderstanding`). A name that does not resolve fails the enrichment contract gate, so
  drop it, or land the two pages together. A link to a later page is added when that page is measured
  for another reason.
- A Rashi link the opening-words gate wrongly doubts needs the owner's approval, as every new known
  finding does. The approved rows go into `verification/<module>/approved_page_findings.json` in an
  earlier docs-tooling pull request; `rows.json` then repeats the exact row. A pull request
  cannot approve its own rows.
- The packet of a page shows lines of its neighbours. A change to stored printed text therefore makes
  the records of the pages beside it stale.

- A new tractate starts with its stored text and no page (Bava Kamma, 2026-12-24): `assets/pages/`
  holds a `.gitkeep`, `manifest.js` does not list it, `scripts/offline_gates.py` checks the stored text
  only, and the site is built without it. The first batch of pages is an ordinary
  `module-page-addition`; the build lists the tractate by itself.
- Before that first batch, try a few throwaway pages in a private copy with the browser suites. Tests
  that count tractates break only once the new one is listed, and a page batch may not change tests.

## Lessons from measuring 31a to 40b (2026-12-22)

- **A second full read of every rewrite before the final reviews pays for
  itself.** Another author read each of the 20 rewritten pages against the
  Hebrew before any confirmation reviewer saw it. 19 of the 20 then passed at
  the first confirmation; on 33b one sentence was repaired and the whole page
  measured again. That read is not counted as a review.
- **Run the grammar and placement sweep of the Rashi English over the whole
  range before the final reviews**, so its fixes are in the packets the final
  reviewers read.
- **Line ids can carry any suffix** (39b `l47c`). Match them with
  `l\d+[a-z]*`, never with one optional fixed letter.
- **Step ids must be unique on the page**, not only in their topic. 37a had
  the same step id in two topics; check it before the final packets are built.
- **The lead's PLANTED needs an exact quote.** When a reviewer reports the
  second half of a planted exchange and the scorer does not count it (33a c2
  F9 changed a capital letter), the lead rules REJECTED, "describes only the
  planted change", and the independent adjudicator rules the same.
- **Trying a batch on top of unmerged pull requests** (Rashi English and
  Sefaria corrections not yet on main) needs a clone whose `origin/main` is
  that stack. In a plain worktree the pre-commit Rashi scope check compares
  with the real main and refuses every page. Never push such a clone.
- **Try the first page of a range as a batch before the last reviews are
  ordered.** The record step is the first to read the adjudicators' file
  format and the ledger's quote ranges; 14 of 20 folders needed a format fix
  that one early trial would have shown.

## Many sessions at once: one merge lane

Main needs an up-to-date branch and GitHub runs only a few of our jobs at a
time, so twenty separate pull requests from seven sessions take most of a day.
On 2026-12-22 one session took the lane: the others handed it git bundles and
READY work folders instead of pushing, and it landed one shared pull request
per layer, in this order: tooling, Rashi English, Sefaria English, pages. Every
check still runs on every daf. The lane session reads each change to a gate
before it carries it, applies the bundles as three-way patches and commits with
the hooks on, and leaves out any part that fails.

## Landing a PR while other sessions are landing theirs

Main requires the `build` check and an up-to-date branch, and every PR
rewrites `VERSION`, `package.json`, `package-lock.json`,
`docs/rashi-audit-backlog.md` and a manifest file. So each merge makes
every other open PR stale. Recipe:

1. `git fetch origin main && git merge origin/main`.
2. If your PR also changes npm scripts, put them back into `package.json`
   after this step. Conflicts in `VERSION`, `package.json`, `package-lock.json`,
   `docs/rashi-audit-backlog.md`: take main's side, set `VERSION` to main's
   value plus one, run `python3 scripts/sync_version.py`.
3. Conflict in `.worker-manifest.json` or `.semantic-repair-manifest.json`:
   keep YOUR side (the PR must carry its own manifest).
4. The registry merges by itself when two PRs touch different daf. If it
   still conflicts, take main's file and replay your own daf's review
   transitions with the tools; do not hand-merge JSON.
5. Rebuild if module inputs changed on main, commit, push, wait for CI,
   merge at once when green. If several PRs are ready, land them one at a
   time and tell the other sessions.

Force pushes are refused in the cloud sessions. Use a new branch name
instead of restarting a merged branch.

The scope checks compare against the merge-base, so a PR is no longer
blamed for files that other PRs landed while its CI was running.

## How the pull request checks run

One job, `build`, runs every check. Its two slowest suites, the worker
pipeline integration test and the browser tests, start in the background on
their own copies of the checkout (`scripts/ci_background.sh`), run beside the
gates, and are waited for before the job ends. They are the same commands
that ran one after another for 16 minutes until 2026-12-22. They share one
machine on purpose: separate jobs each wait for a free runner, and that day
only about two ran at a time. `npm test` still runs everything locally.
`scripts/test_ci_workflow.py` fails when a gate is dropped or a background
suite is not waited for.

## Checks that do not prove what their name suggests

- The Rashi and Gemara line lists came from talmud.dev, and no CI gate
  compares them with the printed page. `docs/printed-page-check.md` does,
  outside CI. Run it before a tractate's first page is measured.
- `validate:yoma` and `validate:en:yoma` (live Sefaria comparison) need the
  network and are not in CI. Without network they now fail with NOT
  VERIFIED instead of comparing the data with itself.
- Certification is a record that a review was done, written by the session
  that did it. No gate can prove the review happened or was independent.
  The `rv3` and `mc1` trust labels are text prefixes. Treat a certificate
  as a claim, and the outside-witness audits as the evidence.
- `measured_cert.py validate` exits 0 when there are no records.
- Old `review: "reviewed"` labels in the data mean nothing. In the
  2026-12-10 outside check the pages carrying that label were the worst.
- A local test server left on port 4173 is no longer reused by the tests.

## Lessons from 51a to 60b (2026-12-22)

- Run the Rashi negation check (`docs/rashi-negation-check.md`) on the drafts too, and put
  `negation-check.json` in each work folder. The batch refuses a page without it.
- Do the Rashi grammar sweep and the Sefaria English outside check on the
  DRAFTS, before the final reviews. Every later change to a Rashi line or a
  corrected English line costs that page a new version.
- Fix Rashi placement at the draft stage too, and take the entries it
  resolves out of `verification/<module>/rashi_lemma_exceptions.json` then.
- A finding about the shown Sefaria English must quote its own segment in
  Hebrew and English. Otherwise the record cannot treat it as the owner's
  layer and the page needs another version. Seven pages lost a round to this;
  `scripts/reviewer_selfcheck.py` now refuses such a finding at hand-in.
- An independent adjudicator's ledger ruling is
  `{"verdict", "severity", "reason"}`, the same form as a finding ruling.
- Only background and related-topic fields may quote the previous amud in a
  ledger. Tell the auditor this in the task, or the ledger check fails late.
- Run `measured_pr.py batch` on the folders as soon as the first page is
  ruled, not after the last one: it shows record-form problems early.
- Rulings a script fills in by default must say so in their reason. Never
  write that a person or the lead checked what was not checked.
- A session runs at most 32 subagents at once; plan rounds around that.

## Environment notes for cloud sessions

- Playwright: if the headless shell revision directory is missing, symlink
  the expected name in `/opt/pw-browsers` to the installed revision. Do not
  run `playwright install`.
- `git config core.hooksPath githooks` writes to the shared repository
  config, so it applies to every linked worktree of the same clone.
- `npm test` takes about 7 minutes.
