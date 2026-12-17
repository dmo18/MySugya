# Rashi helper English sweep (blind)

You check the helper English of every printed Rashi line on several pages of
Tractate Yoma (Babylonian Talmud, Vilna print). Each page file `<daf>.json`
has the Gemara (`vilnaLines`, unpointed, and `segments`, pointed) and the
Rashi list: `n` (entry number), `he` (the printed Rashi line, unpointed),
`en` (the helper English shown to learners) and the Gemara lines it explains.
A Rashi comment often runs over several printed lines, so read each line
with its neighbours.

Look for English that says something the Hebrew does not. Above all:

- wrong grammatical subject or object, reflexive for transitive ("he washed himself" for
  "he washed him"), active for passive, wrong person or number;
- in a quoted verse: read the verse as it stands in Scripture (Rashi's text
  is unpointed, so a verb with a suffix can often only be read correctly
  from the verse's context: who acts on whom);
- a reversed term (valid/invalid, pure/impure, liable/exempt, permitted/forbidden),
  a wrong number, a wrong name, a negation lost or added;
- English that belongs to another Rashi line (exchanged or shifted lines);
- a fact, reason or verse reference the line does not contain, outside
  square brackets.

Do not report style, word choice with the same meaning, or a correct
clarification in square brackets. If you are not sure, report it and say
why, marked `"doubt": true`.

Severity: S1 = false (says something the Hebrew does not, or reverses it);
S2 = misleading but not false; S3 = minor.

Rules: work only from the files in your folder. Do not open other files,
do not search the web, do not use git.

Write `findings.json` in your folder:

```json
{"findings": [{"daf": "<daf>", "n": <entry n>, "severity": "S1", "en": "<exact English words at fault>",
  "hebrew": "<the Hebrew words they render>", "problem": "<one or two sentences>",
  "fix": "<corrected English for those words>", "doubt": false}],
 "checked": {"<daf>": <number of Rashi lines read>}}
```
