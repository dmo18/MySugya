# Why certified pages kept failing rechecks

Date: 2026-12-10. Owner question: "Every time you certify and then I ask you
to check again, you find more errors. Find the cause and fix it permanently."

Evidence used: the independent audit of 2a to 10b
(`docs/reports/independent-audit-yoma-2a-10b.md` and its data files), the
review files of the run that certified those pages
(`docs/reports/data/semantic-yoma-*-rv3-*.json`, `rv3-held/`), and a first
round of the new process on six pages (results at the end).

## Short answer

The certificate was never a measurement. It recorded that a set of steps had
been performed, and it stopped as soon as one reviewer said "clean". Nothing
in it said how strict the check was, which parts of the page it covered, or
how many errors a reviewer of that kind misses. So every later check that was
a little stricter, or looked at a part the certificate did not cover, or was
simply a different reviewer, found "new" errors. That will happen forever
under that design. The loop was built in.

## The eight causes, each with its evidence

### 1. The certificate covered one layer of the page out of seven

The audit's 77 serious findings (false or misleading) fall in these layers:

| Layer | Serious findings | Covered by the certificate? |
|---|---|---|
| Write-up (authored fields) | 22 | yes |
| Topic line ranges | 3 | yes |
| Rashi helper English | 24 | no (one separate single-pass review) |
| Source line links | 11 | form only; the checker's own rule forces the wrong segment (cause 8) |
| Gemara English shown (Sefaria) | 8 | no |
| Rashi placement | 5 | no |
| Hebrew layout and queries | 4 | no |

52 of the 77 (68%) sit where the semantic certificate never looked. The
word "certified" was read as "the page", and it meant "the write-up".

### 2. The process stopped at the first reviewer who said "clean"

The rule was: repair, then ask a fresh reviewer; if they confirm, certify.
One reviewer's "clean" is weak evidence, and "keep asking until one says
clean" selects for the reviewer who missed things. The run's own files show
it: across 57 second-pass reviews of 18 pages, **17 of 55 topics were
confirmed clean by one reviewer and then rejected by a later reviewer of the
same content** (pages 2a, 2b, 3a, 4a, 4b, 8a, 9b). On 9b a reviewer
confirmed all six topics and the next rejected all six. Each of those
confirmations would have been a certificate if the run had stopped there. The
last confirmation was no more reliable than the ones that were overturned.

### 3. The acceptance bar was not written down

The checklist (`semantic-nothing-beyond-the-page.md`) lists twelve kinds of
defect. It does not say how serious each is, and it has no level below which
a finding does not block. Every reviewer therefore applied a personal bar.
The independent audit introduced its own three levels (A, B, C) and found 125
minor findings. A recheck with a stricter eye will always find more of
those, and with no written bar nobody can say whether the page "failed".
The first round of the new process shows this directly: on 8b one reviewer
skipped the "bottom line" field on purpose, judging it acceptable, where the
audit had called it misleading. Same page, same field, two bars.

### 4. The evidence a reviewer had to give could not be checked

The final audit required one entry per field with "supporting lines" and a
note. Of 2,711 "supported" entries in the final audits of 2a to 10b, 1,622
(60%) carry a note that is repeated word for word five or more times in the
same audit, such as "Checked sentence by sentence against Hebrew lines and
Hebrew Rashi". The validator accepted any line numbers inside the topic's
range. The form was complete and proved nothing about any single claim.
The false "Rabba" on 4b, in a dozen fields, passed with such notes.

### 5. Reviewers were not shown what the reader sees

The review packet held the unpointed Vilna lines, the Rashi helper English
and the write-up. It did not hold the pointed Hebrew or the Gemara English
that the app shows beside the write-up, and it did hold the current
certification state of each topic. On 5b the unpointed line reads
כאשר צויתי. All five reviewers of that page, working separately, wrote
"ka'asher tzuveiti" in their own reading of the page. The pointed text, which
the app shows, has צִוֵּיתִי (tziviti). Five independent reviews shared one
blind spot because they shared one packet. The same gap let the write-up
contradict the English on the same screen (4b: "Rabba" beside "Rabbi Musya
the Great").

### 6. Nobody measured how many errors a reviewer catches

No step tested the reviewers. Without that number, "three passes" sounds
strong and means little: if one review misses a third of the misleading
statements, three reviews of three different versions of the text (each
after a repair) do not add up to one page checked three times.

### 7. Repairs brought in new errors, and repaired text was checked least

Each rejection led to a rewrite, and the rewritten text was then seen by
fewer reviewers than the old text. The 4b phrase "Rabba (the printed text
adds a parenthetical alternative chain of names)" entered in the repair of
the certifying run itself (PR 699). A repair limit of four rounds then
pushed pages toward acceptance.

### 8. One gate requires a wrong answer

`validate_source_refs.py` requires a source link on a shared Vilna line to
name the segment that begins on that line, even when the cited words belong
to the segment that ends there. About 25 links on 2a to 10b are wrong for
the reader because the gate demands it. A reviewer who suggested the right
segment was overruled by the gate (recorded in `docs/STATUS.md`, daf 2b).
This is logged as tooling debt T1 below and not yet changed.

## How each audit finding slipped through

| Audit finding | Why the three passes missed it |
|---|---|
| 4b "Rabba" said the "lemor" teaching (false) | Introduced by the run's own repair (7); passed with stock notes (4); displayed English that names the real speaker was not in the packet (5) |
| 5b "ka'asher tzuveiti" (false) | Unpointed packet; all five reviewers made the same reading (5) |
| 10a "the response begins with 'perhaps'" (false) | One reviewer's confirmation ended the process (2); the claim rests on the next amud and the note "amud ends on 'perhaps'" was accepted as support (4) |
| Bottom line filled on 2a and 8b | No written rule for what counts as a stated ruling (3) |
| "Festival lasts seven days", missing step on 2b, loose step types, strawman misconceptions (most of the 19 misleading and 125 minor) | No written bar: the certifying reviewers did not treat them as defects, the auditor did (3) |
| Rashi helper English: 3 wrong, 21 misleading | Outside the certificate; a single review pass (1) |
| Catchword line described as "the comment breaks off" on 17 pages | Outside the certificate (1); the same stock sentence was generated for every page |
| 5 Rashi comments under the wrong line | Outside the certificate (1) |
| About 25 source links naming the next segment | The gate requires it (8) |
| 7 Sefaria English lines that contradict the Hebrew | Outside the certificate and owner-only (1) |
| Two misplaced segments (5b, 6a) and the 4b line range | Layout outside the certificate (1); no mechanical continuity check |

## The fix, cause by cause

All of it is in `docs/certification-standard.md` and `scripts/measured_cert.py`.

| Cause | Fix |
|---|---|
| 1 Scope | The packet and the certificate cover all seven layers. Owner-only layers are flagged, never silently skipped. |
| 2 Stopping rule | Two clean reviews of the exact final page, by reviewers who each proved themselves on planted errors. Any edit resets the count. |
| 3 No bar | Three written severity levels with test questions, a pass line (no S1, no S2), and precedents that settle recurring questions once. Minor findings are logged and never fail a page. |
| 4 Uncheckable evidence | Every blocking finding and every ledger claim must quote the Hebrew words it rests on. A program checks that those words are on the cited lines and inside the topic's range. The old final audit is now derived from that ledger. |
| 5 Packet | Pointed Hebrew, the English shown on screen, Rashi Hebrew beside its English, and neighbouring lines are in the packet. Certification state is not. |
| 6 No measurement | About ten planted errors per packet. A review that catches fewer than 75% does not count. The catch rate, the benchmark against real audited errors and the results of blind rechecks are published. |
| 7 Repairs | After any edit, two fresh reviewers read the whole page again. |
| 8 Gate | Not fixed yet (T1). Until then such links are level S3 by precedent P2, so they are counted and do not block. |

Regression checks (`scripts/content_lints.py`, `npm run lint:content:yoma`)
keep six fixed defect classes from returning: the catchword sentence, a
bottom line on an unresolved topic, an alternative answer typed as an
objection, an unbracketed verse number added to Rashi, overlapping topic
ranges, and a segment whose start line does not follow the previous
segment's line breaks. The last one currently flags 19 segments in the
whole tractate (layout layer, owner only), including the 5b segment the
audit found by eye.

## First round of the new process (2026-12-10)

Nine blind reviewers, one packet each, about ten planted errors per packet.

- Planted errors: 87 of 90 reported as S1 or S2, and the other three found
  but reported as S3 (97% at the failing level). Every review passed the 75%
  rule.
- Known false statements: all four on the benchmark pages were found
  (4b "Rabba", 5b "tzuveiti", 10a "response", 5b Rashi "from Scripture").
  The benchmark pages were read at the audited commit, before any repair.
- Known misleading statements: mixed. Of the audit's misleading write-up and
  Rashi findings on the six pages, a single reviewer found roughly two in
  three, and several that both reviewers left out were items the written bar
  rates as minor. Two real ones were missed by both reviewers of 8b: the
  bottom line on the unresolved bakers topic (now precedent P3 and a lint
  rule) and Rashi's "they went back to calling it".
- Agreement: where both reviewers of a page reported the same item they
  proposed the same level in all but two cases.

What this shows: planted errors are easier than real ones, so the planted
catch rate is a ceiling. One review is not enough for misleading statements,
which is why the standard needs two clean reviews after the last edit and
counts the discovery reviews as well. Current numbers are kept in
`docs/reports/certification-measurements.md`.

## Open items

- **T1** Change the source-reference checker so a link names the segment
  that contains the words, then migrate the links.
- **T2** Rashi placement has no mechanical check that a comment's opening
  words occur in the Gemara segment it is shown under.
- **T3** All reviewers are one model family. Planted errors and a richer
  packet reduce a shared blind spot; they cannot rule one out. A second
  model family or a human spot check is the only real test of that.
- **T4** Pages 2a to 10b other than the ones measured so far still carry
  the old certificates. They are not `MEASURED` until each has its own
  assurance record.
