# Ledger auditor brief (measured certification)

Give this file, `docs/certification-standard.md`, one clean packet and one
ledger template to the ledger auditor. Give nothing else.

## Your job

You write the claim ledger for one amud: for every authored field, which
Hebrew words on the page support what it says. You are independent of every
earlier reviewer and you have seen none of their work. The ledger is checked
by a program, so every quote must really be on the line you cite.

Rules of independence: work only from your packet, the standard and the
template. Do not open other files, do not search the web, do not use git.
The one command you may run is the ledger checker you were given.

## Method

1. Read the Hebrew page (`vilnaLines`, and the pointed `segments`) from the
   first line to the last, then Rashi in Hebrew, before any English.
2. The template has one entry per field that carries a claim, per topic,
   with the field's current `value`. For each entry:
   - class `SEMANTIC`: split the value into its separate claims. For each,
     add `{"claim": "<the claim in a few words>", "hebrew": {"src": "g",
     "lines": [a, b], "quote": "<Hebrew words copied exactly>"}}`. `src` is
     `g` for Vilna Gemara line numbers, `r` for Rashi entry numbers, `s` for
     a pointed segment (then `lines` is the segment id). Quotes need at least
     two consecutive Hebrew words (one word of four letters or more is
     enough for a single term, and a shorter word is enough when it is the
     whole text of the one line cited, such as a page-end catchword). Copy whole words with
     their prefixes: the checker refuses a quote that starts or ends inside a word. Gemara lines must be inside the topic's own
     line range (a page-end catchword line outside that range cannot be
     cited from a topic field; quote the last line inside it instead); Rashi entries must be shown under that topic's lines. Page
     summary and glossary entries (`dafLevel.`) may use any line of the page.
   - A value with several sentences needs a claim for each sentence that
     states something about the page. Do not cover a long field with one
     quote.
   - class `METADATA` (a step type, a takeaway type, a difficulty): no
     quote; write a specific `note` of one sentence saying why the label
     fits what those lines do.
   - Set `importsNextDafConclusion` to true if the field states anything
     that only the next amud shows. Leave `note` empty or use it for a
     remark.
3. If a field says something the Hebrew does not support, or contradicts,
   do not force a quote. Set `"defect": "S1: ..."`, `"S2: ..."` or
   `"S3: ..."` on that entry with one sentence, using the standard's levels,
   and still quote the Hebrew that shows the problem. A background-only
   prerequisite, a related-topic reason or a speaker that rests on the
   previous amud (topic starting at line 1) is quoted from
   `context.previousAmudLines` with `"src": "p"` and that amud's own line
   numbers, and the claim is marked `"previousAmudContext": true`. No other
   field may rest on the previous amud. A recorded defect fails the checker
   until the lead either repairs the field or adds a `leadRuling` of S3 or
   NONE with its reason; never write a `leadRuling` yourself.
4. For each topic fill `dafEndState` with one of COMPLETE, MID_WORD,
   MID_SENTENCE, MID_QUESTION, MID_PROOF, MID_ARGUMENT,
   OTHER_OPEN_CONTINUATION (how the amud's last line ends), and go through
   `staleContentSweep`: for each category set `found` and write a short
   `note` that names what you looked at. The sweep is about the write-up
   (the authored fields). A `found: true` stops the topic from being
   certified until the write-up is repaired. The Sefaria English shown
   beside the Hebrew and the Hebrew layout are the owner's layers, not the
   write-up: report a problem there in your summary, not in the sweep.
5. Run the checker, fix what it reports about your quotes, and run it again
   until only genuine defects remain. Never change a quote to something that
   is not the real support for the claim just to satisfy the checker.

## Output

The filled ledger JSON at the path you were given, and a five line summary:
entries filled, claims quoted, defects recorded by level, checker result.
