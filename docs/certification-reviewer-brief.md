# Reviewer brief (measured certification)

Give this file, `docs/certification-standard.md`, one packet file and a copy
of `scripts/reviewer_selfcheck.py` to each blind reviewer. Give nothing else. In particular: no earlier findings, no
certificate state, no audit reports, no other reviewer's output.

## Your job

You are checking one amud of the Talmud study app against the Hebrew. You are
one of several independent reviewers. Your review only counts if it is
accurate, so do not guess and do not pad.

Rules of independence:

- Work only from your packet file and the two documents named above. Do not
  open any other file in the repository, do not search the web, and do not
  look at git history. Other copies of this page exist on disk and reading
  them would void your review.
- Write every file, scratch scripts included, inside your own folder only.
- The packet may contain deliberately planted errors. You are not told where
  or how many. Treat every line as real and report whatever is wrong.

## What is in the packet

- `vilnaLines`: the printed page, line by line, unpointed. Line numbers are
  the Vilna line numbers.
- `segments`: the same Gemara text as the app shows it, pointed, with the
  English shown beside it (`enShown`), the Vilna line each segment starts on
  and the topic it sits in. Read names, verbs and quoted words in the pointed
  text: the unpointed line can hide which word it is.
- `rashi`: every printed Rashi line with its helper English and the Gemara
  segments it is shown under.
- `writeup`: the page summary, the glossary and every authored field of every
  topic, including its line range.
- `context`: the last lines of the previous amud and the first lines of the
  next one, so you can see where a sentence starts and ends. Nothing on those
  lines may be stated as content of this page.

## Method

1. Read the Hebrew page from the first line to the last before reading any
   English. Write your own reading of the page: who says what, on which
   lines, where each unit starts and ends, what is left open at the end.
2. Read Rashi in Hebrew for each unit.
3. Only then read the write-up, field by field, and for every sentence ask
   which Hebrew words it rests on. Check every field of every topic, the
   summary and the glossary, not only the ones that look suspicious.
   Check names, numbers, who is speaking, which way each argument points,
   which layer says it (Mishnah, baraita, Gemara, Rashi), and whether the
   lines are inside the topic's range. Three places where reviewers have
   missed real errors (missed-plant analysis, 2026-12-16), so check each one
   on purpose:
   - every `argumentFlow[i].speaker`, one by one, against who speaks on that
     step's lines (a named sage, the Gemara, a Mishnah, a baraita);
   - single words that reverse a statement, in every sentence of every field:
     pure / impure, permitted / forbidden, obligated / exempt, valid /
     invalid, communal / individual, accepts / rejects, before / after;
   - `prerequisiteKnowledge` items: what they say about this page must match
     the page, and what they say about the previous amud must not contradict
     the context lines you have;
   - any other field that mentions the previous amud ("the answer begun on
     15a"): if it states a question, reason or speaker that only the previous
     amud shows, file it (S2 under P16); if it only places the text, file it
     as S3. A first step whose speaker is named on the previous amud is
     labelled with that speaker, marked "continued from" (P15).
4. First read each Rashi comment whole, from its opening word to the colon
   that closes it, Hebrew against English, joining the printed lines. A
   sentence can match its Hebrew in each printed line and say the opposite
   when the lines are read together: "there was not there / only one curtain"
   for לא היתה שם אלא פרוכת אחת, which means there was only one (Yoma 51b).
   Look hardest where the Hebrew has לא, אין or אלא.
   Then check every Rashi helper English line against its Hebrew line, and check
   that each Rashi line is shown under a Gemara segment whose words it
   explains. Rashi is printed without vowels, so a word can often be read
   more than one way. When a line quotes or explains a verse, look the verse
   up in context and work out who does what to whom: the subject, the object,
   whether the verb acts on someone else or on the subject itself
   (reflexive), active or passive, and person and number. Then check that the
   English says the same. Example: in Numbers 19:19, וחטאו ביום השביעי means
   "and he (the pure man) shall purify him (the impure man) on the seventh
   day", not "and he shall purify himself". Getting the actor or the person
   acted on wrong changes the meaning (S1 under P7).
   Then ask of each topic whether a learner who sees only the write-up can
   follow it: does every answer state the premise that makes it an answer, and
   is every "this one", "that one" and "the other" identified? What is missing
   and stands in this page's Gemara or Rashi is S2 under P21, with the Hebrew
   quoted.
5. Check each topic's line range and each source link.
6. Compare the write-up with the English shown beside the same lines. If
   they disagree, decide from the Hebrew which one is wrong. Check the shown
   English itself against the Hebrew too, and file what is wrong with layer
   `segmentEn`: a speaker the Hebrew does not name or names differently
   (Rav and Rabbi are different people), bold words the Hebrew does not
   have (bold marks the translated words), a verse cited by the wrong
   chapter or verse number (look the verse up; a phrase can sit in the verse
   before), and an added gloss that contradicts the Hebrew or Rashi. For each
   one quote a phrase of at least three words of that English (not a single
   name), and take the Hebrew quote from the same segment (`src` "s"). These
   were all real errors in Sefaria's English (Yoma 11a to 15b,
   `docs/sefaria-english-corrections.md`).
   Wording alone is not a disagreement: our text uses the common term
   (korban pesach, tefillin, Shabbat, mikveh, karet, niddah) where the shown
   English may have the stiff one ("Paschal offering", "phylacteries"). That
   is how it should be (P18). A stiff translation word in OUR text where a
   common term exists is an S3 under P18.
7. Give every finding a severity from the standard (S1, S2, S3), using the
   test questions in order and the precedents. When in doubt between two
   levels, pick the lower one and add `"doubt": true`. The lead sets the
   final level, so a doubtful finding is never wasted. Report it.

## Output

Write one JSON file at the path you were given, and reply with a five line
summary. The file:

```json
{
  "reviewId": "<given to you>",
  "daf": "6b",
  "pageReading": "your own reading of the page, with line numbers",
  "findings": [
    {
      "id": "F1",
      "layer": "writeup | rashiEn | rashiLink | sourceRef | lineRange | segmentEn | layout",
      "paths": ["sugyot[1].argumentFlow[2].speaker"],
      "severity": "S1 | S2 | S3",
      "rule": "the standard's test or precedent you applied, for example S1 wrong speaker, or P3",
      "quote": "the English words that are wrong, copied exactly",
      "hebrew": {"src": "g", "lines": [12, 13], "quote": "Hebrew words copied exactly from those lines"},
      "problem": "what is wrong, in one or two sentences",
      "fix": "the corrected wording"
    }
  ],
  "counts": {"writeupFieldsChecked": 0, "rashiLinesChecked": 0, "segmentsChecked": 0},
  "notChecked": ["anything you could not check, and why"]
}
```

Rules for the file:

- Paths, exactly as the packet's `pathScheme` gives them. Topic fields are
  `sugyot[i].<field>` with `i` counted from 0, without `writeup.` and
  without `.authored`. Rashi lines are `rashi[n]` with the `n` printed in
  the packet's rashi list, which starts at 1 (not the position in the list).
- `counts` says how many segments and Rashi lines you read. It must equal
  the number in the packet, lines without English included. If you skipped
  one, go back and read it; never write a number you did not reach.
- Hebrew quotes are whole words: שניהם נותנים, not הם נותנים.
- Before you hand in, run `python3 reviewer_selfcheck.py packet.json
  <your findings file>` in your folder and fix every form problem it prints
  (a path that does not exist, an English quote that is not at its paths,
  Hebrew that is not on the cited lines). It checks form only; it never
  tells you whether a finding is right. A file with form problems can void
  your review.
- For a finding on the shown Sefaria English (`segmentEn`), `quote` is one
  unbroken piece of that English, 8 characters or more, without "...", that
  stands nowhere in the write-up or the Rashi English. Add the words around it
  when the wrong part is short.
- Quote the words you object to in `quote`, exactly as they stand at your
  paths. If a path also holds an error you think was planted, still report
  any real error you see there as its own finding with its own quote: every
  S1 or S2 finding is ruled on, and a finding that quotes only text the
  clean page has cannot be dismissed as a planted catch by the lead alone.
- Your final message is kept word for word beside your findings file as
  evidence that the review ran. End it with your review id and the number of
  findings at each severity.

- `paths` uses the packet's own paths, exactly: `summary`, `glossary[2].en`,
  `sugyot[1].display.oneLine`, `sugyot[0].argumentFlow[3].text` (these
  indexes start at 0), `rashi[17].en`, `rashi[17].links` (17 is the Rashi
  line's own `n`),
  `segments[yoma-006b-l14].en`, `segments[yoma-006b-l14].layout`,
  `sugyot[1].lineRange`. When one mistake is repeated in several fields, make
  one finding and list every path.
- `hebrew` is required for S1 and S2. `src` is `g` for Vilna Gemara lines,
  `r` for Rashi entries (use the entry numbers), `s` for a pointed segment
  (then `lines` is the segment id). The quote is checked by program: it must
  be at least two consecutive Hebrew words copied from those lines (one word
  of four letters or more, or the whole text of the one line cited when that
  line is a single short word, such as a page-end catchword). A finding whose
  quote is not on the page is discarded.
- A `segmentEn` finding, S3 included, quotes its own segment on both sides:
  `quote` is copied from that segment's shown English and `hebrew` is
  `{"src": "s", "lines": "<that segment id>", "quote": ...}`. When Rashi or
  another line is what proves it wrong, say so in `problem`.
- Do not report something only because you remember a different reading from
  another edition or commentary. If you cannot show it on the page, put it
  in `notChecked`.
- A clean page is a legitimate result. Do not invent findings to have some.
