# Rashi grammar sweep, Yoma 2a to 15b (2026-12-17)

Started after the owner's spot-check of 8a found "and he shall purify
himself" for וחטאו (Numbers 19:19), which should be "and he shall purify
him". Two blind reviewers and a ledger audit had passed the page.

- Scope: every Rashi helper English line on 2a to 15b, 1,276 lines.
- Reviewers: eight blind agents in four page groups, one opus (g1A to g4A)
  and one sonnet (g1B to g4B) per group, each given only `brief.md`, the
  Hebrew line, its English and the cited verses.
- `all-findings.json`: all 26 findings the eight reviewers handed back.
- `rulings.json`: the independent ruling on every S1 or S2 candidate, by a
  sonnet adjudicator (agent `a5e7b5d5276fdc9e8`).

Result:

| Page | Rashi | Ruling | Fix |
|---|---|---|---|
| 8a | 11 | S1 | "and he shall purify him" |
| 8a | 18 | S1 | "and this 'and he shall purify him'" (and "we expound") |
| 8b | 19 | S2 | "it turns out that he was not sprinkled on the third" |
| 3b | 37 | S3, logged | "allowing the burning priest to be made impure deliberately" |
| 14a | 8 | rejected | "about to die" is right |

Both models caught 8a Rashi 11 on their own. No S1 or S2 was confirmed on
11a to 15b. The other findings in `all-findings.json` are S3 and are logged,
to be fixed when their page is next opened (standard: a logged S3 on a
measured page is not fixed alone).

Root cause: Rashi is unpointed, and the brief asked reviewers to check each
English line against its own Hebrew without asking them to work out the
grammar of a quoted verse in context. The brief (step 4) and the standard
(P7 and "Rashi grammar sweep") now require it.
