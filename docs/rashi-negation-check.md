# Rashi negation check

Every Rashi comment with a negative in it is read whole, Hebrew against English, by two readers on two different
models before a page gets its assurance record. `npm run validate:rashi-negation` fails when a measured page holds such
a comment that two models have not read in exactly its present wording,
other than those on the backlog named below.

## Why

The helper English is written printed line by printed line. Yoma 51b had, for לא היתה שם אלא פרוכת אחת ("there was only
one curtain"), "there was not there / only one curtain". Each half looks like its own Hebrew; together they say there
were more. Both final reviewers passed the page, and the owner's spot-check with an outside model found it on
2026-12-22. Three gaps let it through, and each is closed here:

1. The reviewer brief said to check each Rashi line against its line. It now says to read each comment whole as well.
2. No planted error ever tested it: a planted Rashi error was a line exchanged with a distant one or one of a few
   opposite words. `measured_cert.py seed` now also drops a "not" from a Rashi line or adds one before "only"
   (`rashi-negation`, seed scheme 2), so every review shows whether its reader catches this.
3. No step looked for it. This check does, for every page.

The first run read 2,566 pieces on 237 pages of both tractates. It confirmed four more errors: Yoma 4b lines 4 and 5,
and Kiddushin 24a line 36, 42b lines 54 to 56 and 62b lines 5 and 6. Eight more reports were ruled minor by an
independent adjudicator. Evidence: `docs/reports/data/rashi-negation-sweep-2026-12-22/`.

**What the first run did not cover.** Its sheets cut a comment that starts in the middle of a printed line in two, and
left out a piece without a negative. Of the 2,971 comments with a negative, 1,062 were therefore shown without their
first or last printed line, or in two parts. The five corrected pages were
then read again in whole comments by two models, with nothing found. The other 1,047 are listed one by one in
`scripts/baselines/rashi_negation_backlog.json` and still have to be read whole. The list may only get shorter; the
gate fails on a new entry and on an entry whose comment has been read or changed. The tool now joins comments properly.

## Steps

1. `python3 scripts/rashi_negation_check.py sheet --module M --daf D --daf D2 --unread-only --out FOLDER/comments.txt
   --key KEYS/NAME.json`, one sheet for each reader, at most 90 comments. The tool drops a "not" from five of the
   comments and notes them in the key, which stays outside the reader's folder. Give the reader the folder and the
   brief below, and say that some errors were planted. For the backlog use
   `--backlog 90 --model MODEL` in place of `--daf`; `record` takes the comments that two models have read off the list.
2. `python3 scripts/rashi_negation_check.py record --key KEYS/NAME.json --findings FOLDER/findings.json --agent-id ID
   --model MODEL --date YYYY-MM-DD`. A reader who caught fewer than three in four planted errors files nothing. A
   comment whose planted error was missed stays open, and so does every comment the reader reported.
3. A reported S1 or S2 that was not planted is ruled by an independent adjudicator on another model than the lead, who
   writes `rulings.json`. File it with `python3 scripts/rashi_negation_check.py rule --module M --rulings FILE
   --agent-id ID --model MODEL`. REJECTED or S3 closes the report. For a confirmed S1 or S2 the English is corrected,
   and the corrected comment goes back to step 1. Until then the comment counts as unread, even if a later reader finds
   nothing in it.
4. For a page that lands through a work folder add `--work WORK`, which writes `WORK/D/negation-check.json`;
   `measured_pr.py` refuses the page while a comment is unread.
5. Do this before the final reviews, with the grammar sweep. A later change to one comment opens that comment only.

A reading dated 2026-12-24 or later counts only with its planted-error score. The reason: on 2026-12-23 a reader who
got 176 comments in one sitting caught 3 of 6 planted errors, and one who got the first unplanted sheet answered "no
findings" after 26 seconds, with no way to tell whether it had read. Two sheets of 88, with a line written for every
comment, brought the same model to 10 of 12.

## Brief for the reader

You check one thing: does the English of each Rashi comment say the same yes or no as the Hebrew?

Your folder holds comments.txt. Each entry is one whole Rashi comment: the printed Hebrew (HE) and our English
(EN), with " / " where a printed line ends. The English was written line by line, so a sentence can be right in each
half and wrong when the halves are read together. Always read the whole English comment as one continuous text, as a
reader sees it, then compare it with the whole Hebrew comment.

The error that started this check (Yoma 51b): Hebrew "la hayta sham ela parochet achat" (there was not there except one
curtain) means there was ONLY ONE curtain. Our English said "there was not there / only one curtain", which says there
were more. Reviewers missed it because each printed line looked like its Hebrew.

Look for, in every comment:
- la / ein / eino / leika / let ... ela, chutz, bilvad: means "only", "nothing but". The English must not keep the "not"
  together with "only", and must not lose the restriction.
- a negative that is lost, added, doubled, or attached to the wrong verb or clause.
- a rhetorical question (vechi, ha, atu, mi) turned into a flat statement of the opposite, or the reverse.
- "if not", "unless", "even though not", "not that ... but rather", "all the more so" with the direction turned round.
- forbidden / permitted, liable / exempt, valid / invalid, need / need not turned round.

Not errors: stiff or literal style that a careful reader still understands correctly, word order, added explanations in
brackets, wording you would have chosen differently, a comment that starts or ends in the middle of a sentence because
the page ends. Do not report those.

Severity: S1 the English as read says the opposite of the Hebrew or a different ruling. S2 a careful learner would be
seriously confused about the yes or no, or a restriction is lost. When unsure, report it with "doubt": true.

Rules: read only your own folder and this brief. Do not open any repository or other folder, do not search the web, do
not start other agents. Read every entry; do not sample and do not rely on a search script. Open the sheet in pieces of
about 30 comments. After each piece write check1.txt, check2.txt and so on: one line for every comment, with its place,
each Hebrew negative or "only" word and the word it governs, the English that answers to it, and OK or WRONG. Quoted
headings count too. Then write findings.json in your folder: {"read": <number of comments read>, "findings": [{"module","daf","lines":"27-28","severity","hebrew":"<exact words>","english":"<exact words>",
"problem","fix","doubt":false}]}. An empty list is a good answer. Reply in at most three lines: number read, number of
findings, S1 and S2 places.
