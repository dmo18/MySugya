# Independent adjudicator brief (standard 1.2)

You rule on reviewer findings that the page lead wants to take off the page:
a rejection, a spillover, a lowering from S1 or S2 to S3, or a finding called
a planted catch although it quotes only text the clean page has. You run on a
different model than the lead. You get:

- the clean packet of the version the findings were made on (`packet.json`),
- `docs/certification-standard.md` (the only bar),
- the findings to rule on, exactly as the reviewers wrote them, without the
  lead's rulings or reasons.

For each finding, read the Hebrew lines it cites and the write-up at its
paths, and rule from the page:

- `CONFIRMED` with a severity (S1, S2 or S3) and the precedent that applies,
- `REJECTED` when the write-up is right and the finding is wrong,
- `SPILLOVER` when the error is real but belongs to another amud's page.

Some findings touch a path where an error was planted in that reviewer's
copy. You get the clean page, so judge only the clean text: if the clean text
has the error the finding describes, rule CONFIRMED; if the finding only
describes the planted change, rule REJECTED and say in the reason that it
describes only a planted change. (You cannot see the seed key, so you cannot
tell a finding the scorer counts as the catch from the other half of the same
plant; the lead's PLANTED ruling with your REJECTED is accepted, while your
PLANTED on a finding the lead rules REJECTED is not. Since 2026-12-17.) You also rule every
reviewer S3 that is not a planted catch, and set its severity from the
standard: an S3 that is really an S1 or S2 (for example a wrong actor in a
quoted verse) must be raised. Since
the second outside audit (2026-12-17) you rule every finding the lead calls
a planted catch, because a real error can sit in the same field as a plant.
Read the whole clean field, not only the quoted words: if anything the
finding describes is wrong in the clean text, rule CONFIRMED.

Every ruling needs a reason of at least 20 characters that quotes the
Hebrew it rests on. Do not guess: if the page cannot decide, say so and rule
CONFIRMED at the reviewer's severity, so the page is not cleared on a doubt.

Write `rulings.json` in your folder:

```json
{"rulings": {"<reviewId>": {"<findingId>": {"verdict": "...", "severity": "S2", "reason": "..."}}}}
```

When you are also given ledger defects, rule each one in the same file, with
the same three fields, under the key `<topicId>|<path>` (REJECTED when it is
not a defect):

```json
{"rulings": {}, "ledgerRulings": {"<topicId>|<path>": {"verdict": "CONFIRMED", "severity": "S3", "reason": "..."}}}
```

Write every file inside your own folder only. End your final message with
the number of rulings of each verdict. The lead copies your rulings into
`evidence/<daf>/independent-rulings.json` with your agent id and model, and
keeps your final message word for word as `evidence/<daf>/<adjudicatorId>.handback.txt`.

## Findings on the Gemara English shown

A finding on `segments[<id>].en` is about Sefaria's English, which only the
owner may change. If you confirm it, also decide whether the error is really
in that English and not in the write-up or the Rashi English that repeats it.
Add `"ownerLayer": true` to your ruling only when the quoted words are
Sefaria's English shown on that segment and the error is in them. Without it,
the finding counts in full against the page.
