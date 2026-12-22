# Daf topic lines

Each study page has one line in `DAF_INDEX` (`modules/<module>/source_store.js`) that names its subjects. The app shows it in the page list, in search and on the continue card. It is in no semantic or source fingerprint, so no certificate covers it and changing it voids none.

## Why this exists

On 2026-12-22 all 173 Yoma lines and the six Kiddushin lines were read against the printed Hebrew. 156 of the 179 lines were false in some way, most because they described a different amud. The lines had been written before the pages were checked, and no gate or review packet contained them.

## Steps

1. `python3 scripts/validate_daf_topics.py --module <m> --packet items.json` writes the pages with their printed Hebrew. Give the writer these and the page's certified summary.
2. A writer writes every line by the rules below.
3. A blind checker on another model gets only the line and the Hebrew. Plant some old false lines among them; a checker who misses more than a quarter of the plants does not count.
4. A line rated WRONG or MINOR is corrected and goes to a different blind checker.
5. Put each checked line in the file as `"topic"` beside its verdict and run `--record <check.json> --check <name>`. Only lines rated OK get a record.
6. Open the pull request with the task type `daf-topic-lines`.

## Rules for the writer

1. Every phrase must be about something that stands on this amud's Hebrew lines, and must be true to them. Nothing from Rashi alone, from another amud or from general knowledge.
2. Name the page's main subjects in the order they appear, as two to four short phrases separated by semicolons. 60 to 140 characters. Leave small points out rather than cram.
3. Name a speaker only if the Hebrew of this amud names that speaker for that view. If the page opens mid-discussion, describe what these lines discuss.
4. Do not state as settled what the page leaves open, and do not state a question as a ruling. A question may be written as a question.
5. Plain English a learner understands: "High Priest", "Yom Kippur", "red heifer", "Rabbi Yehuda", "Rav Chisda". Write "Rabbi", not "R.". Spell names as the summary does otherwise. No abbreviations such as KG, no arrows.
6. No em dash, no en dash, no double hyphen. Capital at the start, no final period. No double quotes; single quotes are fine.
7. If the current line is already right by all these rules, keep it unchanged and say so.

## Questions for the checker

For every phrase of the line ask: does this stand on these lines? Is it the right subject, the right speaker, the right direction (permitted or forbidden, valid or invalid, who says what to whom)? Is anything stated as settled that the page leaves open? Is a main subject of the amud, one that fills a large part of it, missing so that the line misdescribes the page?

Verdict per page: "OK"; "WRONG" (a false or unsupported phrase, wrong name, reversed meaning, or from another amud); "MINOR" (true but loose, or a big subject missing). For WRONG and MINOR give `problem` quoting the Hebrew with its line number and a corrected `fix` line (60 to 140 characters, phrases separated by semicolons, no em dash, no en dash, no double hyphen, no double quotes, no final period).
