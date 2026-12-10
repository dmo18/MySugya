# Status

> HISTORICAL. This is a dated status note, not the current state. Counts, holds and "next page" statements below are out of date. For live status run `python3 scripts/validate_semantic_certification.py --module yoma --report` and `python3 scripts/semantic_self_heal.py --module yoma status`. For how to work, read `CLAUDE.md` and `docs/operator-recipes.md`.

Updated: 2026-12-09. Version: 15.627.

## Done

- Takeover audit. See `docs/TAKEOVER.md`.
- Safety (PR #669, merged): the Cloudways publish runs tests first
  and one at a time; ESLint 9.39.5 added (`npm run lint`).
- Source text check against live Sefaria, all 173 daf: 5 of 7 gates
  pass, two single-line mismatches (see Known issues).
- Daf 2a re-validated from the Hebrew (PR #670, merged). All 6
  topics carry fresh `rv3-` certificates. The old certificates on 2a
  were not reliable: the fresh first pass found 61 defects, 32 of
  them wrong meaning.
- Daf 2b re-validated from the Hebrew (PR #674, merged). All 5
  topics carry fresh `rv3-` certificates. Evidence:
  `docs/reports/data/semantic-yoma-2b-rv3-*.json`.
- Owner standard recorded:
  `docs/reports/semantic-nothing-beyond-the-page.md`.
- Overnight run 2026-12-09: external verification tool
  `scripts/external_source_check.py` (PR #681; method in
  `docs/external-verification.md`). Reports for 2a to 10b, with an
  isolated reader's verdicts against Sefaria, Mechon Mamre, the
  Kollel Iyun Hadaf outlines and Soncino:
  `docs/reports/external-verification/yoma-<daf>.md`.
- rv3 re-certified and merged one PR each (PRs #682 to #695): 3b,
  4a, 5a, 5b, 6a, 6b, 7a, 7b, 8a, 8b, 9a, 10a, 10b (31 topics; 4a
  topic 2 re-certified again after an outside reader found a wrong
  referent). Evidence: `docs/reports/data/semantic-yoma-<daf>-rv3-*.json`.

## In progress

- Held at the 4-repair limit for the owner's decision on one more
  round (main still carries their old, untrusted certificates):
  - 3a: topics 1 and 2 passed; topic 3 needs one word in a quiz
    answer ("asks" to "notes").
  - 4b: all topics passed, but a later reviewer found topics 1 and 3
    use one line past their ranges (lines 10 and 41); fix is to widen
    the ranges.
  - 9b: the daf summary names Shiloh, which is only on 9a; fixing it
    sends all six topics back through review.
  Their review files are in `docs/reports/data/rv3-held/`.

## Next (needs owner decision)

- The extra repair round for 3a, 4b and 9b, then 11a onward. 53
  certificates outside 2a to 10b predate this run and are not trusted;
  397 topics have no certificate.
- Source flags from the outside check (not changed): 9b line 1 reads
  שהו where Sefaria has ששהו; 10a line 44 (רבא) versus Rabbah;
  stray markers on 6a (line 29 [ג], Rashi 053 א]); Sefaria-derived
  English errors on 2a, 3a, 3b, 4a, 5b, 8b; literal English carrying
  next-amud text on 6a, 10b; and Rashi helper English errors on most
  amudim. Full list in the external reports.

## Measured cost of daf 2b (delegated tokens, same unit as 2a)

| Step | Tokens |
|---|---|
| First pass (2026-11-19) | not recorded (lost in a restart) |
| Repair and checklist sweep | main session, not delegated |
| Second passes (2 whole-daf rounds, 2 rounds on topic 1) | 362k |
| Final audits (whole daf, then topic 1 again) | 252k |
| Total recorded | 614k |

2b took about 40% of 2a's recorded total. What helped: the reviewers
had the checklist from the start, and the repair swept every field
against it, not only the flagged ones. What cost extra: topic 1 went
round twice more, once for a background note that mixed 2a context
with a claim about 2b, and once for a line-segment suggestion that
conflicts with the source-refs gate (rejected; reviewers are now told
the convention).

What 2b's reviews enforced, for the next daf:

- A topic may name the milu'im or the red heifer only where its own
  lines or the Rashi on them do. 2a background goes in a
  background-only `prerequisiteKnowledge` item, on a topic that
  starts at line 1.
- Keep source and target straight: Yom Kippur is derived from the
  milu'im; the offerings, Festivals and Shemini Atzeret are proposed
  targets, not sources.
- A `sourceRefs` `lineId` is the segment the source-refs gate
  resolves the line to; a line where a segment starts belongs to the
  new segment.

## Measured cost of daf 2a (delegated tokens)

| Step | Tokens |
|---|---|
| First pass and all repairs (1 context) | 335k |
| Independent second passes (8 rounds) | 963k |
| Final whole-record audits | 239k |
| Total for 2a | 1,537k |

Run total including safety work: about 1,712k, plus the 2b first
pass, whose usage was lost in a container restart.

Cost check (2026-12-08, from the run transcript):

- The table adds up: 335k + 963k + 239k = 1,537k. Six of the eight
  second-pass rounds are confirmed at 132k, 133k, 133k, 140k, 137k
  and 98k (773k); rounds 3 and 7 left no token record, so their
  190k share is inferred from the total.
- The unit is the size each helper agent's context had reached when
  it finished, not tokens processed. A helper that is resumed or
  runs many steps re-reads its context on every step, so the real
  processing (and spend) is several times higher. Treat 1.54M as a
  floor, not a cost.
- The final audit was one helper resumed three times; its 239k is
  the last reading, not a sum, so it was not double counted.
- Straight-line projection for the other 171 daf at the 2a rate:
  about 263M by this measure. Not a reliable forecast: 2a included
  four rounds spent before the checklist existed. 2b is the first
  measured daf under the checklist, and from now on the run also
  records the session's own spend before and after each daf.

Why 2a cost so much: the acceptance standard was only fixed at
round 5. Rounds 1 to 4 chased reviewer-to-reviewer differences.
After the checklist existed, each review round found less and the
record converged.

## Process lessons for the next daf

1. Give the checklist to the first-pass reviewer and repairer from
   the start, so the first repair already meets it.
2. Sweep for out-of-range content per topic (item 9) before any
   second pass; the final audit is the strictest check of it.
3. Only the Hebrew Rashi counts as Rashi.
4. Re-review only the topics whose own fields changed. A change to
   the shared summary or glossary sends all topics back, so get the
   daf-level fields right first.
5. A content pull request may contain only the daf record, generated
   data, registry and manifest. Evidence files go in a separate
   docs pull request with a docs-tooling manifest.
6. Workflow or tooling edits need a `.worker-manifest.json` of type
   docs-tooling, and new files must sit in an allowed folder.
7. After a version bump, run
   `cd modules/yoma && python3 scripts/generate_rashi_docs.py`.

## Decisions made

| Decision | Reason |
|---|---|
| Work on a branch and merge by pull request | Merging to `main` publishes the live site |
| `githooks/pre-commit` not enabled | It came with the repo; owner has not approved it. Its checks are run by hand |
| Lint config lives in `scripts/` | Project pipeline does not allow new root files |
| 2a topic 6 keeps its line range (ends at line 38) | 136 daf leave trailing lines unowned; a one-daf change would break that convention |
| Nothing beyond the page | Owner decision, 2026-11-19 |
| Up to 4 repair rounds per daf while improving | Owner decision, 2026-11-19 |
| Code license: all rights reserved (notice in README) | Owner decision, 2026-12-09 |
| Cloudways publish is manual only (no run on merge to `main`) | Owner decision, 2026-12-09 |

## Known issues

See "Known issues and risks" in `docs/TAKEOVER.md`.

Source check against live Sefaria, re-run 2026-12-09:

- Fixed at 15.609 (owner approved 2026-12-09): 24b Gemara Hebrew
  line l26 had an extra comma after "וְהַמְמַצֶּה" that no Sefaria
  version has. 24b now matches Sefaria exactly.
- Fixed at 15.610 (owner approved 2026-12-09): 54b English line
  l13 was missing "i.e., from Zion the beauty of the world was
  perfected" after Psalms 50:2; literal layer refreshed. 54b now
  matches Sefaria exactly.
- 2a English Rashi helper text (protected layer) overstates the
  Hebrew Rashi in places ("signals to all", "formally"). Reported
  by a reviewer; not changed.
- `modules/yoma/source_store.js` (a retired file the app does not
  load) says 2a topic 2 ends at line 13; the live learning record
  says 14. Checked 2026-12-08: certification fingerprints and the app
  take line ranges only from the learning record, so this has no
  effect. Left as is
  (protected file, no benefit in editing it).
- `scripts/rabbi_cron_trigger.js` is excluded from lint because it
  is a function body, not a standalone file.
- PR #663 (old 18b attempt) closed 2026-12-08 by owner decision; 18b
  will be redone fresh in order.
- Fixed 2026-12-08: a pull request's checks could cancel a GitHub
  Pages publish already running from `main`. Pull request runs now
  have their own concurrency group.

## Open security findings

- Critical or high: none.
- Resolved: Cloudways publish now runs tests first and cannot
  overlap with another publish run. Since 15.607 it runs only when
  started by hand, so a merge to `main` no longer force pushes the
  `cloudways` branch.
- Info: ESLint 9 is marked deprecated by npm. Plan a move to
  ESLint 10 later.
