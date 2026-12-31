# Certification standard (measured certification)

Standard version: 1.2 (1.1 plus provenance, independent rulings, an
append-only history and real-error recall; section "Standard 1.2" below).
Records assembled under 1.1 keep the meaning they were validated with. Owner request, 2026-12-10: "Every time you certify and
then I ask you to check again, you find more errors. Find the cause and fix it
permanently."

The cause is recorded in `docs/reports/certification-root-cause-2026-12.md`.
This document is the fix. It applies on top of `docs/semantic-self-heal.md`
(the schema-2.0 registry and its CI ratchet stay in force) and it wins where
the two differ on process. Tooling: `scripts/measured_cert.py`. Reviewer
instructions: `docs/certification-reviewer-brief.md`.

## What a certificate means, and what it never means

A certificate is a measurement, not a promise. It says:

1. which layers of the page were checked,
2. against which fixed, written bar,
3. and by how many independent reviewers who each proved, on that same page,
   that they catch planted errors.

Nobody may describe a page as "perfect", "error free" or "fully verified".
The honest sentence is: "Measured at standard 1.2: no known error above the
bar, N clean reviews. Reviewers caught X of Y planted errors; of the real
errors on ten test pages one reviewer caught about 7 in 10."

Zero errors cannot be promised for text this size, and no chance that an
error is left is published (see "Published numbers"). If rechecks keep finding
errors above the bar, the process itself is failing and must be fixed before
more pages are certified.

## Layers

Every amud has these layers. A certificate covers all of them or says which
one it does not cover.

| Layer | What it is | Who may change it |
|---|---|---|
| `writeup` | page summary, glossary, every authored topic field | certification repair |
| `rashiEn` | Rashi helper English | certification repair (`rashi-translation-review`) |
| `rashiLink` | which Gemara line each Rashi line shows under | certification repair (Rashi task types) |
| `sourceRef` | source line links on steps and quiz answers | certification repair |
| `lineRange` | which lines each topic owns | certification repair |
| `segmentEn` | the Gemara English shown (Sefaria, plus owner-approved corrections) | owner only |
| `layout` | Hebrew segments, their line breaks and topic placement | owner only |

Findings in the two owner-only layers never get fixed by a reviewer. They are
listed in the certificate as "flagged for the owner" and do not block it.
Under standard 1.2 the tool enforces this for the Gemara English shown
(2026-12-17): a confirmed S1 or S2 is counted as owner-flagged, not as S1 or
S2, only when its layer is `segmentEn`, every path is `segments[<id>].en` of a
segment on the reviewed packet whose English is Sefaria's own (not a project
correction), the English it quotes is in that segment's shown English and
nowhere in the write-up or the Rashi English, its Hebrew is quoted from that
segment or from a Rashi line linked to it (Yoma 30a, 2026-12-22), the reviewer filed it as S1 or S2 (a lead cannot raise an S3 into
this class; a reviewer S3 that the lead left at S3 and the independent
adjudicator raised to S1 or S2 with `"ownerLayer": true` is in the class,
Yoma 30a, 2026-12-22), and an independent adjudicator on another model confirmed it
with `"ownerLayer": true`; without that ruling it counts in full as an S1 or
S2. The record lists it under
`ownerFlaggedFindings` and stays incomplete until `ownerLayerFlags` has an
entry that opens with `<reviewId> <findingId>`. Layout findings still count
in full, because the layout fingerprint also carries topic placement, which
overlaps the line ranges the certification repairs.

## Severity: the fixed bar

Every finding gets exactly one level. The test questions are applied in order.

**S1, false.** Would a learner who trusts this text state something that the
Hebrew on the page (or the Rashi on those lines) contradicts? Wrong speaker,
wrong number, wrong direction of an argument, wrong ruling, a mistranslation
that changes the meaning, a quotation whose grammatical form changes its
sense, a Rashi line whose English says the opposite of the Hebrew.

**S2, misleading or beyond the page.** Not contradicted, but would a learner
come away believing the page says something it does not say? An added reason,
a single case turned into a general rule, an undecided dispute presented as
decided, the wrong layer (Mishnah, baraita, Gemara, Rashi) credited, a claim
that rests on lines outside the topic's range or on another amud, a Rashi
line shown under a Gemara line it does not explain, two parts of the same
screen contradicting each other, or a step that cannot be followed because
the premise that carries it is missing (P21). The twelve rules of
`docs/reports/semantic-nothing-beyond-the-page.md` name the kinds.

**S3, minor.** Everything else that could be better but would not change what
a careful learner believes about the page: wording, emphasis, a step type or
tag that fits loosely, a secondary detail left out (not a premise a step
depends on, P21), a strawman misconception,
a source link that lands on the right Vilna line but the neighbouring segment,
transliteration style.

**Not a finding.** A reading that Rashi on the page supports; a tool
convention listed under Precedents; anything the reviewer "remembers" from
another edition or commentary but cannot show on the page.

### The bar

A page passes when there is **no confirmed S1 and no confirmed S2** in the
five layers we author. S3 findings are logged in the certificate and fixed in
batches. They never fail a page and never reopen a certificate. This is what
stops a recheck from "finding more errors" simply by being pickier than the
last one.

### Confirmed

Reviewers propose a severity. The lead sets it, and may raise or lower it with
a written reason. A finding counts only when both hold:

- the reviewer quoted the Hebrew words it rests on and the program found
  those words on the cited lines (`measured_cert.py check-findings`), and
- the lead adjudicated it against the page and this standard and recorded
  CONFIRMED with the severity and, where one applies, the precedent.

An adjudication may reject a finding only with a written reason that cites
the Hebrew or a precedent. Rejections are published with the certificate.

## Precedents

Recurring questions get one written answer, used by every reviewer and every
recheck from then on. A new kind of question is decided once by the lead,
added here in the same pull request, and applies to all later pages.

- **P1 Catchword.** The Vilna prints the first word of the next amud at the
  foot of the page. A last Gemara line or last Rashi entry that is only that
  word is the catchword. Its presence is not a finding. Rashi helper English
  that says a comment "breaks off" there when the previous Rashi line ends
  with a closing colon is S2. In the write-up, saying that a sentence or a
  citation is cut off at the end of the page and continues is fine. Saying
  what the continuation is (a reason, an answer, a response) is S2, because
  only the next amud shows that.
- **P2 Source link on a shared line.** When the Vilna line is right and the
  link names the segment that begins later on that same line, it is S3 (the
  source-reference checker requires that id; tooling debt, see the root-cause
  report). A wrong Vilna line is S2. A link that names the right segment and
  gives a line inside that segment, but the segment's first line instead of
  the line the quoted words stand on, is S3: the app shows the segment, so
  the learner lands on the right text (ruled on 4a, 5a and 6a). The same
  holds for any other line inside the named segment when the words stand on
  the segment's last line and that line is shared with the next segment: the
  source-reference checker refuses that line for this segment (ruled on 7b,
  2026-12-16; tooling debt, the checker should learn each segment's printed
  rows). A line outside the named segment stays S2.
- **P3 Bottom line.** `finalRuling` may hold only a ruling that the topic's
  own lines state in so many words (a Mishnah's rule, an amora's "therefore"),
  named as that source's ruling. It must be empty when the topic's
  `learning.resolution` says the discussion is unresolved or cut off on this
  amud, and when the topic is narrative or purely analytical. One side of an
  undecided dispute, or a ruling the write-up derives itself, is S2.
- **P4 Types and tags.** A step type, takeaway type or topic tag that fits
  loosely is S3. One that claims a resolution the page does not reach is S2.
- **P5 Entailed inference.** Something that follows logically but is not
  stated: S3 when worded as the write-up's inference, S2 when put in the
  mouth of the Gemara or a named speaker.
- **P6 Transliteration.** A transliteration that changes the meaning through
  its grammatical form or its word (active for passive, one name for
  another) is S1. A variant form with the same sense (mishmar for the
  printed mishmeret, an absolute form for a construct) is S3. Spelling
  style is not a finding. Reviewers must read quoted words in the pointed
  segment text, not only in the unpointed Vilna line.
- **P7 Rashi helper English.** It translates what that printed line says.
  A correct clarification in square brackets is fine. Without brackets: a
  correct clarifying word, or a correct verse number added to Rashi's chapter
  reference, is S3. An added fact that the line does not contain (a reason,
  a case, a ruling) is S2. Anything added that is wrong is S1. A line may
  start or stop mid sentence, because entries follow the printed lines.
  Rashi is unpointed, so a quoted or explained verse is read by its grammar
  in context: subject, object, reflexive or not, active or passive, person
  and number. English that gives the wrong actor or the wrong person acted
  on is S1 (precedent: Yoma 8a Rashi 11, where וחטאו in Numbers 19:19 was
  given as "and he shall purify himself" for "and he shall purify him",
  missed by two blind reviewers and a ledger audit and caught by the
  owner's spot-check on 2026-12-17). Since then every batch also gets a
  standing two-model blind sweep of all Rashi helper English for this class
  before its records are built (see "Rashi grammar sweep" below).
- **P8 Names and titles.** A speaker must be named as the Hebrew names them.
  A title such as "the Great" is not the amora Rabba (S1).
- **P9 Background from the previous amud.** Allowed only as a
  background-only `prerequisiteKnowledge` item on a topic that starts at
  line 1 (see the continuation rule in `docs/semantic-self-heal.md`).
- **P10 Same-screen agreement.** When the write-up and the English shown for
  the same lines disagree, the reviewer decides from the Hebrew which is
  wrong and files the finding on that layer.
- **P11 Line range edges.** Two neighbouring topics may share one Vilna line
  when the break falls mid line. A topic that owns a whole line with none of
  its words on it is S2. A topic whose last word or two stand at the head of
  the next topic's first line, without the range declaring the shared line,
  is S3: a coordinate point, not a claim that rests outside the range.
  The same holds for a longer run of words when they are the end of a segment
  that begins inside the topic's range: the topic owns that segment, and the
  range counts the lines its segments begin on (ruled on 3b, where the last
  eight words of a report stand at the head of the next topic's first line).
- **P12 Unshown boundary Rashi entry.** An authorized boundary entry (listed
  in `modules/<id>/scripts/allowlists/rashi_boundary_authorizations.json`) is
  drawn nowhere in the app, in either view. Helper English on such an entry
  that breaks P1 (it says the comment is cut off, or says what follows on the
  next amud) is S3, not S2, because no learner sees it. It is logged and is
  corrected when the entry's authorization is next revised. P1 stays S2 for
  every Rashi entry the app shows (ruled on 4b, entry 61).

- **P13 Kind of a cut-off sentence.** When the opening formula of a sentence
  cut off at the foot of the amud is on the page (for example תינח, an
  objection opener), naming the kind of move that formula signals ("the
  Gemara begins a response", step type `challenge`) is S3: the page shows the
  kind. Saying what the continuation argues or concludes stays S2 under P1
  (ruled on 5a, 2026-12-16, after two blind rechecks rated the 5a note S2
  and four earlier reviewers rated it S3).

- **P14 Rashi on the next amud's Gemara.** Cross-daf links are prohibited,
  so a printed Rashi line that explains Gemara words standing on the next
  amud shows under this amud's last Gemara line before the catchword. A
  printed line that ends a comment on this amud and begins such a comment
  keeps its own link and adds that last line. Placed that way, it is not a
  finding; placed anywhere else, it is S2 (owner decision on 12b,
  2026-12-17). The catchword row (the next amud's first word printed alone
  at the foot of the page, such as הלכה at the foot of 12b) is not a Gemara
  line for this rule: the last Gemara line is the one before it (on 12b,
  l41, the line the owner chose). An independent ruling on 12b that read the
  catchword row as the last line led to this clarification. P14 is about
  comments. The Rashi catchword (the next amud's first Rashi word printed
  alone at the foot of the page) is not a comment; it shows under the
  Gemara catchword row, as on every measured page (2a l39, 3a l20, 8b l32,
  16a l35), and that placement is not a finding. Two independent rulings
  (11b, 13a) read P14 this way and one (12b, mc1-12b-i8) did not; this
  sentence settles it for later reviews (2026-12-18).
- **P15 Speaker of a continued statement.** When an amud opens inside a
  statement whose speaker is named on the previous amud (no new speaker
  formula such as אמר, תנא or איתיביה stands between), the first step's
  speaker names that speaker, marked as continued (for example "Abaye
  (continued from 17b)"), and the background item says the same (P9).
  Labelling such a step "Gemara" is S3 when nothing else on the screen names
  the speaker, and S2 when another field of the topic says the words are
  that speaker's, because the screen then contradicts itself (ruled on 18a,
  2026-12-17, by independent adjudicator mc1-18a-i3; the next amud's reply
  to that speaker, such as Rava's on 18a line 7, confirms the reading).

- **P16 The previous amud named outside background.** A field other than a
  background-only `prerequisiteKnowledge` item, and other than the
  continued-speaker label that P15 calls for, that mentions the previous
  amud is always repaired when the page is next opened. It is S3 when it only
  places the text ("the amud opens mid-ruling", "begun on 12a") and states
  nothing that the Hebrew of this amud does not show. It is S2 when it states
  content found only on the previous amud, such as a question, a reason or a
  speaker given without P15's "continued from" mark (13a: a speaker named
  only at the foot of 12b, given as if he spoke on 13a). Before this rule the
  same kind of sentence was ruled S3 on 12b and S2 on 13a. The 13a repair
  (2026-12-18) labelled that step "Unnamed on this amud"; under P15 that is
  an S3, logged on 13a and fixed when the page is next opened.

- **P17 Mishnah and Gemara labels.** The app labels every line from the
  printed headings (`applyPrintedLineKinds` in `app.jsx`): from מתני׳ on a line
  is Mishnah until גמ׳ opens the Gemara, also across the foot of a page. The
  stored segment `kind`, which the packet shows, is often "gemara" on the later
  segments of a long Mishnah (44 lines across Yoma, found 2026-12-22). A stored
  `kind` that differs from the printed headings does not reach the reader and
  is S3. A wrong label on the screen, or a write-up that calls Mishnah text
  Gemara or the reverse, is rated on its own as before (S2 for a wrong layer).
  Before the app read the headings, the same tag was ruled S3 on 25a and 26b
  and S2 on 58b.

- **P18 Common terminology.** In our own text (write-up, glossary, topic
  tags, Rashi helper English) the term learners commonly use is the right
  one, in every tractate: korban pesach, not "Paschal offering"; tefillin,
  not "phylacteries"; Shabbat, Yom Kippur, mikveh, karet, niddah, terumah,
  nazir. The list is `docs/terminology.md`. A stiff word from that list, or
  one stiff in the same way that the list does not have yet, is S3: it is
  fixed when the page is next opened, and a word not yet listed is added to
  the list in the same pull request. `npm run lint:terminology` fails any
  new one on a page that did not already carry it. A stiff word in
  parentheses straight after the common term is a gloss and not a finding.
  The common term in our text beside the stiff word in the shown Sefaria
  English is not a disagreement between the two, and the Sefaria English is
  never a finding for its wording. A common term that names the wrong thing
  (Pesach, the festival, where the offering is meant) is judged like any
  other wrong word (owner decision 2026-12-22, after Kiddushin 42a).
  The owner's test for any word, listed or not: would a Modern Orthodox
  reader who is not a learned person clearly understand it? The test cuts
  both ways. Church or old translation words fail it (Paschal, phylacteries,
  Sabbath, excision). Plain English that such a reader knows passes and is
  not swapped for learned Hebrew: High Priest, priest, sin offering, burnt
  offering, bill of divorce, agent, betrothal, leper and deaf-mute stay, and
  Kohen Gadol, kohen, get, kiddushin and metzora are just as clear and stay
  where they are written. A Hebrew term that reader may not know (chatat,
  olah, shaliach, cheresh) is not a finding, but it takes a short gloss at
  its first use on the page.

- **P19 "Baraita" where the print has a Mishnah formula.** When the Hebrew
  opens a quotation with תנן or כדתנן and a gloss calls it a baraita, the
  page alone cannot decide which is right: the Gemara sometimes quotes a
  baraita with that word. The gloss is right, and not a finding, only when
  the outside check of that very line searched the Mishnah, did not find the
  passage there, and is written up in the page's English correction report.
  Lines settled this way so far: Kiddushin 80a l29 (dough, creeping animals
  and frogs; four blind outside checkers on two models, 2026-12-22, found it
  in no Mishnah, and the Ritva quotes the line with דתניא). In Bava Kamma, each
  by two blind outside checkers on two models, 2026-12-24, none of them in any
  Mishnah: 25a l34b (the semen of a zav; Nazir 66a quotes it with דתניא), 30b
  l10 (straw put out in the public domain, with the clauses about robbery; the
  Tosefta to Bava Kamma 2 has them), 49a l31b, 86a l29 (Rabbi Meir, Rabbi
  Yehuda and Rabbi Shimon on humiliation), 88b l49 (witnesses that he divorced
  her and gave the ketubah; Tosafot there call it a baraita) and 99b l32 (a
  broken jug and a fallen camel; 28b and Bava Metzia 82b quote it as a
  baraita). Any other line is
  rated as before: a wrong layer is S2, and the line goes to the outside
  check.
- **P20 A name the print spells differently from the pointed text.** The
  study view shows the pointed Hebrew; the Vilna page view shows the print's
  own wording. Where the two name different people, the page alone cannot
  decide which is right. A write-up that follows the pointed text is right,
  and not a finding, only when outside witnesses for that very line were
  checked and are listed here. Lines settled this way so far: Kiddushin 36b
  line 8, where the pointed text has רבי אלעזר and the print רבי אליעזר.
  Elazar is right: the same exchange has רבי אלעזר in Sotah 19a and in the
  Yalkut Shimoni (Torah 708), Rashi on Sotah 19a dates this Rabbi Yoshiya to
  the generation of ר"א בן פדת, the amora Rabbi Elazar, and Seder HaDorot
  quotes the Kiddushin line itself with ר' אלעזר. The Steinsaltz Hebrew
  commentary on 36b keeps the print's spelling. A comparison by program of
  every place in Kiddushin and Yoma where both texts spell the name out
  (2026-12-24) found no other line where one has Eliezer and the other
  Elazar. Bava Kamma 12a printed line 30, where the pointed text has רב
  איקא בריה דרב אמי and the print דרב אידי: Ami is right. Manuscript Munich 95
  and the Soncino read so, Hyman calls the print's spelling a copying error,
  and the page itself later quotes this version in the name of the son of Rav
  Ami. Bava Kamma 82a l29, where the pointed text has רבי יהודה and the print
  וא"ר יהודה: the speaker is Rav Yehuda, by Rashi on the line, Ketubot 62b, the
  Rif, manuscript Munich 95 and the Venice print, and the write-up says so.
  Bava Kamma 119a line 2, where the pointed text has רבא and the print רב:
  Rava is right over Rav. Manuscript Munich 95, the Ramban and the Rashba on
  Bava Metzia 22 and the Beit Yosef (Choshen Mishpat 369) have רבא, the Rif and
  the Rosh have רבה, and Rav died before Abaye, who answers him, was born.
  Any other such line goes to the outside check first, and a name
  that matches neither text is S1 as before (P8).
- **P21 Missing premise or unnamed person.** S2 when a step, answer or
  resolution cannot be followed from the topic's write-up because the premise
  that makes it work is absent from every field of the topic, and this page's
  own Gemara or Rashi states that premise. Also S2 when "this one", "that
  one", "the other" or "his father" stands for someone the topic never
  identifies, or changes from one person to another without saying so. The
  finding must quote the Hebrew that supplies the premise or the name; without
  that quote it is not a finding, so a wish for more explanation is never one.
  A premise that is in another field of the same topic is at most S3. Found by
  two critics on 2026-12-30, after the usual reviewers had passed both pages:
  Kiddushin 35a, "three verses do not teach", never said that women are
  obligated in matzah, rejoicing and assembly (Rashi 42 to 43); Yoma 8b
  contrasted "this one" and "that one" without naming the two priests, and
  then used "this one" for the other of them. Applies to every page reviewed
  from then on; a page already measured is not stale because of it.

## The process for one amud

1. **Mechanical checks first.** `npm run lint:content:yoma`, `npm run lint:terminology` and all existing
   gates. They cost nothing and catch the defect classes already seen.
2. **Discovery, two blind reviewers.** Each gets its own packet
   (`measured_cert.py packet` then `seed`): everything the reader sees, the
   pointed Hebrew, the Vilna lines, Rashi Hebrew and English, the write-up,
   five lines of the neighbouring amudim, and about ten planted errors it is
   not told the location of. No certificate state, no earlier review. The reviewer
   writes its exact closing message to `<reviewId>.handback.txt` before it
   sends it, and the lead checks that the file exists as soon as the reviewer
   finishes: on 71a to 80b (2026-12-22) all 40 discovery hand-backs were lost
   because they were only in the conversation.
3. **Adjudication.** The lead scores the planted errors
   (`measured_cert.py score`), removes them, and confirms or rejects every
   other finding against the Hebrew. Every reviewer S1 or S2 that is not a
   planted error gets a written ruling (CONFIRMED, REJECTED or SPILLOVER, with
   the reason) in `evidence/<daf>/adjudication.json`;
   `measured_cert.py adjudication-template` lists them. An S3 with no ruling
   counts as logged.
4. **Repair** every confirmed S1 and S2 in one pass, with the cheap S3s.
5. **Confirmation, two fresh blind reviewers** on the repaired page, new
   planted errors, new contexts. A separate auditor with a clean, unseeded
   packet writes the claim ledger (`docs/certification-ledger-brief.md`).
   Certification needs **two clean, valid reviews of the exact final page**.
   A confirmed S1 or S2 means repair and two new reviewers. The count never
   carries over an edit. The stop rule below limits how often.
6. **Claim ledger.** For every authored field the ledger lists its claims,
   each with the Hebrew words that support it and the line they stand on.
   `measured_cert.py ledger-check` verifies every quote is really on that
   line and inside the topic's range. Background items may quote the previous
   amud by its own line numbers. A defect the ledger auditor records fails
   the check until it is repaired or the lead rules it S3 or not a defect,
   with the reason kept in the ledger. A quote given by segment must be a
   segment of that topic. A ledger that rests most of a topic on one quote,
   one claim text or one note fails as a stock answer. The schema-2.0 final
   audit is derived from the checked ledger, so it can no longer be filled
   with a stock note.
7. **Record.** `measured_cert.py record` assembles the assurance record
   `docs/reports/data/semantic-assurance/<module>/<daf>.json` from the
   evidence kept beside it: each reviewer's findings file and seed key and the
   lead's rulings under `evidence/<daf>/`, and the ledger under `ledgers/`.
   No number in a record is typed. `measured_cert.py validate` rescores the
   planted errors, recounts the confirmed findings, checks that the planted
   errors were planted in this very page, runs the ledger check again and
   requires the registry to show every topic `CERTIFIED`. States: `MEASURED`,
   `STALE` (a covered layer changed), `INCOMPLETE` or `INVALID`. `validate`
   fails on `INVALID`, on `INCOMPLETE`, and when more than one page carries
   `mc1` certificates without a `MEASURED` record (one page may be in flight:
   the certificates land in a content pull request and the record in the next
   docs pull request). `validate --strict` also fails on any `STALE` or
   missing record; it is the completion gate.

### Rules that make the result stable

- **A review is valid only if it caught at least 75% of at least 8 planted
  errors.** A reviewer who misses planted errors cannot vouch for a page.
- **Stopping rule.** Two clean valid reviews of the same final page, never
  "the first reviewer who says clean".
- **Stop rule for a page that does not settle, with automated escalation
  (amended 2026-12-16).** At most four versions of one page go in front of
  reviewers on the normal path: the page as found and three repaired
  candidates. A version is a text of the page: the same page read again
  with other lines of a neighbouring amud in the packet is not one more
  version (Kiddushin 42a, 2026-12-22), though each such review still counts
  toward the limit of four reviews of one version. If the third repaired candidate still has a confirmed S1 or
  S2, the page is escalated instead of waiting for the owner: one
  independent blind adjudicator, on a different model than every reviewer
  of the page, gets the packet of that version, this standard and the open
  S1/S2 findings (a reviewer S3 that an independent adjudicator raised to S1
  or S2 and that counts against the page is one, 71b, 2026-12-22) without the lead's rulings, and rules on each from the
  Hebrew (CONFIRMED, REJECTED or SPILLOVER, with a reason). Its file is kept
  as `evidence/<daf>/<adjudicatorId>.json` and named in the record's
  `escalation` block (`adjudicatorId` `mc1-<daf>-x<n>`, `adjudicatorModel`,
  `reviewerModels`, `file`); `measured_cert.py validate` checks it. The page
  may then take at most two more repaired versions (hard cap: six versions
  in all), each measured in full with two fresh blind reviewers and new
  planted errors, exactly as before. Nothing about the bar changes. If the
  sixth version is still not clean, the page is held: its open findings are
  listed for the owner, the registry keeps its honest state, and work moves
  on. A held page is taken up again only on the owner's written go-ahead,
  quoted in the record (`roundLimitWaiver`). This is the only round limit;
  older ones in plans and status notes no longer apply. A reviewer who fails the planted-error test
  is replaced by a fresh reviewer on the same candidate and does not use up a
  version, but under 1.2 one version takes at most four confirmation reviews
  in all, and every one of them stays in the record.
- **S3 findings wait for the next real change.** Fixing an S3 changes the page,
  and a changed page needs the full measurement again. So a logged S3 on a
  measured page is not fixed alone. It is fixed when the page is opened for
  another reason (a confirmed S1 or S2, a source correction, an owner
  request), together with every other S3 logged for that page, and the page is
  then measured once. The owner may ask for an S3 batch at any time.
- **One finding cannot catch every planted error.** A finding whose paths
  reach more than two planted errors is a catch-all and catches none.
- **Same bar for every recheck.** A later audit uses this standard, these
  precedents and the same confirmation rule. Its S3 findings are logged; only
  a confirmed S1 or S2 reopens the page.
- **Every repair is reviewed as new text.** Two fresh reviewers read the
  whole page after any change, because repairs are where new errors enter.
- **Reviewers see the pointed Hebrew and the English shown on screen**, so
  two parts of the screen cannot contradict each other unnoticed.

## Planted errors

`measured_cert.py seed` plants about ten errors in every reviewer's packet.
What kinds, and where they may not go, is in `docs/planted-errors.md`. That
file is for the lead and is never given to a reviewer (2026-12-30: this
document used to list the kinds, and every reviewer reads this document).

Planted errors are cruder than real ones, so the catch rate is an upper
estimate of how well reviewers catch real errors. Two further measurements
keep it honest: the catch rate against real, previously audited errors
(benchmark pages), and what blind rechecks of measured pages actually find.
Both are published in `docs/reports/certification-measurements.md` and
updated as pages are measured.

## Published numbers

Each record publishes, and every status message to the owner quotes:

- planted errors caught and planted, for this page and pooled for the module,
- the number of clean valid reviews of the final page, and their models,
- real-error recall, separately: how many of the real errors on pages as
  first written one blind reviewer reports, and how many either of two
  reports (`docs/reports/data/real-error-benchmark/summary.json`). Planted
  recall is a ceiling and is never quoted alone,
- confirmed S3 findings left open, and findings flagged for the owner in the
  protected layers,
- what was not checked.

No probability that a page is error free, or that an error survived, is
published (amended 2026-12-17). Planted errors are cruder than real ones and
reviewers' misses are not independent, so the old `(1 - r)^k` figure
overstated what the reviews show.

## Standard 1.2 (2026-12-17)

An outside audit of the pipeline by another vendor's model (2026-12-16) and a
real-error benchmark on Yoma 11a to 15b found these gaps. Each rule below is
checked by `measured_cert.py validate` for records that declare standard 1.2,
or by `measured_cert.py history-check` on every pull request.

- **Who reviewed.** Every review names the harness agent id of the session
  that did it (`agentId`, also its `contextId`) and its model
  (`reviewerModel`). No two reviews share a session. The reviewer's final
  report, exactly as the harness delivered it, is kept beside its findings
  (`evidence/<daf>/<reviewId>.handback.txt`). The two clean reviews of the
  final page come from two different models.
- **Every S1 or S2 finding gets a ruling.** That includes findings matched to
  a planted error: the lead rules PLANTED (it reports only the planted
  error) or CONFIRMED (it also reports a real error in the clean text). In
  the benchmark, 28 real errors had been reported only by a finding the
  scorer filed as a planted catch, so the lead never saw them. The
  adjudication template now lists them.
- **The lead cannot take a reviewer's S1 or S2 off the page alone.** A
  REJECTED or SPILLOVER ruling, a lowering to S3, or a PLANTED ruling on a
  finding that quotes no planted text needs a ruling by an independent blind
  adjudicator on a different model than the lead (`leadModel` in
  `adjudication.json`), kept in `evidence/<daf>/independent-rulings.json`
  with its own agent id and hand-back. Its ruling, not the lead's, counts.
  This covers subjective downgrades under any precedent (P5, P11 and the
  rest).
- **The history only grows.** Every review whose evidence is committed must
  be in the record, and every committed seed key counts as a version, so a
  version cannot fall out of the count. On every pull request, against the
  base branch: no record is deleted, no review or version a record listed is
  dropped, no committed findings, key or hand-back file changes, and no
  committed lead or independent ruling changes.
- **Reviewers are not replaced without limit.** One version takes at most four
  confirmation reviews; past that the page is held.
- **Waivers name the owner's decision.** `roundLimitWaiver` is
  `{ownerDecision: <the owner's message or decision card id>, date, reason}`,
  and a new or changed waiver fails the pull request unless its manifest
  carries `ownerApprovedRoundLimitWaiver`. Since the second outside audit
  (2026-12-17) a pull request that adds or changes a waiver was left open
  for the owner to merge, so the merge itself was the owner's approval. The
  owner overrode that rule the same day ("Don't ask me to merge, you are
  supposed to auto merge"; "Override the rule that wouldn't let you merge a
  waiver", messages cmsg_01S9Qp6SdGLURg9CpaL7vX2KVtu5ZwdL5tbkVkJQkwv4A1 and
  cmsg_01S9Qp6SdGLURg9CpaL7vX2KAq9HUEe947fzqWhuc8uAkS): Claude merges a
  waiver pull request once its checks pass, and the waiver must still cite
  the owner's own decision. The repository still cannot authenticate the
  owner.

- **Every planted catch is ruled independently (second outside audit,
  2026-12-17).** A real error can sit in the same field as a plant, and a
  finding that quotes only the plant would hide it. Every reviewer S1 or S2
  the lead rules PLANTED now needs an independent adjudicator's ruling on the
  clean text (PLANTED or REJECTED clears it as a planted catch; CONFIRMED
  counts it in full), whatever `reports_plant` says.

- **Owner spot-check.** After each batch the owner picks one measured page at
  random (Claude does not choose it) and has it checked by an outside model
  the owner controls, with only the final Hebrew and English. Any S1 or S2 it
  finds that the record missed is logged in
  `docs/reports/owner-spot-checks.md` and counts against the batch.

- **No way back to 1.1.** A record below 1.2 is accepted only while it is
  exactly a record frozen in `scripts/baselines/measured_v11_pins.json`;
  any new or rewritten record declares 1.2, and pins may only be removed.
- **Version labels are bound to packets.** Reviews built from one packet
  carry one version label and one label covers one packet, so reviews of the
  final page cannot be relabelled as other versions. Model names are compared
  by family (`claude-opus-4-1` is opus). Agent ids are unique across
  reviewers, independent adjudicators and the escalation adjudicator, every
  hand-back names its own id and no two are the same text, a severity other
  than exactly S1, S2 or S3 is refused, a finding id is used once, and one
  finding gets at most one independent ruling. A defect that the claim ledger
  of the escalated version found, and that an independent adjudicator confirmed
  as S1 or S2, is open like a reviewer's finding. Under 1.2 the escalation
  adjudicator also has an agent id and hand-back, and its model is checked
  against the models the reviews actually record. Every committed evidence
  file except `adjudication.json` and `independent-rulings.json` (both
  append-only) is immutable.

- **Second red-team, same day.** Every evidence file must be exactly the
  findings, key or hand-back of a listed review, the hand-back of a listed
  adjudicator, or the escalation file; a review with no seed key is counted
  on the final page; the per-version limit counts every review but the
  ledger, whatever its role label; a seed key must carry its packet digest,
  hold at most 12 planted errors and void at most 2, each with a written
  reason; model names must be plain ASCII and name exactly one known family;
  the lead may rule PLANTED alone only when every quoted piece is planted
  text within 60 characters of the change; an escalation rules on exactly
  the open S1/S2 findings of the version it escalates; and the role, version
  label, agent id and model of a committed review never change.

- **Third red-team, same day.** The clean packet of every reviewed version
  is stored in the evidence (`measured_cert.py store-packet`), and every seed
  key must be exactly what `seed_packet` makes from that packet and the key's
  rng seed, so plants cannot be hand-picked, duplicated or voided (a plant
  that is not a real error is re-rolled before the packet goes out). A
  review listed as a ledger audit may have no findings or key, at most two
  ledger audits per version count, and on the live page a review whose
  packet is the final page cannot carry another version's label.

- **Fourth red-team, same day.** A finding catches a planted error only if
  it also quotes the planted text (on 11a to 15b this kept 182 of 185
  catches and every review valid). Each ledger audit keeps its own immutable
  copy (`<reviewId>.ledger.json`), the page's ledger must equal the final
  audit's copy, and a ledger defect the lead leaves on the page needs an
  independent ruling. When the final page has two ledger audits (2026-12-17,
  11a: the first auditor cited a segment's tail by a printed line outside
  the topic and marked it in its sweep), the page's ledger is the last one,
  and every defect the earlier one recorded needs a lead ruling of S3 or
  NONE and an independent ruling, because nothing was repaired after it.
  The lead never edits an auditor's ledger beyond adding lead rulings.
  An owner's `roundLimitWaiver` also covers a third or later ledger audit of
  an earlier, superseded version, never of the final version (owner decision
  on 8a and 15b, 2026-12-17, decision card
  cmsg_01S9Qp6SdGLURg9CpaL7vX2KXybsFgazUyFBHFrmDpDpa8): every audit stays
  listed in the record. An escalation block is allowed only past the version
  limit, is always validated, and its file is `<adjudicatorId>.json`. Reviews
  frozen with the 1.1 records must still be listed and still count in a 1.2
  record of their page; they never count as clean final reviews.

- **Fifth red-team, same day.** Every defect anywhere in a ledger is seen:
  each topic id must be a topic of the page, each path appears once per
  topic, and any recorded defect needs a repair or a lead ruling of S3 or
  NONE (then an independent ruling under 1.2), whatever the path. The lead
  may rule PLANTED alone only on exact planted paths, not a container. A
  findings file must hold a findings list and passes the findings rules
  against its stored packet. A waiver authorization counts only on a
  manifest the pull request itself wrote.

- **Sixth red-team, same day.** Review ids must be `mc1-<daf>-<letters><digits>`
  (no path characters), a reviewer with more than five S1/S2 findings
  rejected (by the independent adjudicator) is not a clean review, and the
  ledger's previous-amud flag is honoured only on background and
  related-topic fields.

- **Reviews made before 1.2 kept session ids.** A discovery review of an
  earlier version whose agent id and hand-back were not kept may be listed
  with `provenance: "not-recorded"` and a `provenanceNote`. It still counts
  as a version, its findings are still ruled on, and it can never be a clean
  final review. Every review of the final page needs full provenance.

What 1.2 still cannot do: every evidence file is written by the lead's own
session, so no check in this repository can prove that a review took place or
that a hand-back is genuine. These rules make a missing or invented review
something that must be forged consistently in several places, and they let an
outside auditor test it. Proof of independence comes only from outside: a
blind recheck or audit by a party the lead does not control, such as the
owner's own check with another vendor's model. Owner authorizations on a pull
request manifest (a waiver, like the known-findings authorization) are
written by the session that opens the pull request, so they record the
owner's decision rather than prove it. Likewise a lead could store a forged
"earlier version" of a page and label reviews of the final page with it;
that forged version stays in the committed history, where an outside
auditor can compare it with the final page. Planted errors land only in the write-up and
the Rashi helper English; Rashi placement, source links and line ranges are
covered by the claim ledger and the structure gates, not by the
planted-error test. A lead who does not read can also fill a claim ledger
by script (each quote is checked to be on its cited line, not to support the
claim), and a real error in the same sentence as a plant can still be ruled
PLANTED by the lead alone when the reviewer quotes only the planted words.
These are the same class as "no check proves a review took place": they are
answered by outside audits, not by the code.

## What this standard does not do

- It does not check the Hebrew letters against a printed Vilna. That is the
  job of `scripts/external_source_check.py` and the owner-approved source
  correction types.
- It does not prove reviewer independence or that a review took place (see
  "Standard 1.2"). Reviewers on two models of one family can still share a
  blind spot. Planted errors, the pointed text, two models and outside
  audits reduce that risk and do not remove it.
- It does not certify the pages measured before it. A page is `MEASURED`
  only when it has its own assurance record.

## A correction on the neighbouring amud (from 2026-12-22)

A packet shows some lines of the previous and the next amud. When one of
those lines is corrected, the packet changes and the page's own layers do
not, so the version label (the hash of those layers) stays the same. Until
2026-12-22 `measured_cert.py` refused two packets under one label in every
case, so such a page could never be measured again (24b, when the first
Rashi line of 25a was corrected). Now two packets may share a label only
when both are stored in the evidence and are identical in everything except
`context`. The reviews of the older packet stay in the record, with their
findings and their share of every limit, but they never count as clean final
reviews: the page needs two new clean reviews, on two models, of the exact
packet the live page builds. Test: `test_neighbour_correction`.

## Rashi grammar sweep (from 2026-12-17)

Before the assurance records of a batch are built, every Rashi helper
English line on every page of the batch is read by two blind reviewers on two
different models, each with the Hebrew line, the cited verse in context and
this standard, and asked only for errors of who does what to whom (P7). Each
S1 or S2 either reports gets an independent ruling on another model. A
confirmed S1 or S2 is fixed and its page re-measured before its record is
built. The first sweep (2a to 15b, 1,276 lines) confirmed 8a Rashi 11 and 18
(S1) and 8b Rashi 19 (S2), all on pages measured before the rule, and found
none on 11a to 15b.

## Rashi negation check (from 2026-12-22)

Every Rashi comment with a negative is read whole, across its printed lines,
by two readers on two different models before a page gets its record, and a
measured page fails `validate:rashi-negation` while one is unread in its
present wording. Steps, brief and the first run: `docs/rashi-negation-check.md`.
It was added after the owner's spot-check found Yoma 51b saying "not ... only
one curtain" for "only one curtain" on a page two final reviewers had passed.
Planted errors now include a "not" dropped from a Rashi line or added before
"only" (seed scheme 2); keys made earlier keep scheme 1.

## Every reviewer S3 is ruled independently (from 2026-12-17)

The 8a error the owner found had already been caught on 2026-12-11: a blind
reviewer reported "and he shall purify himself" for וחטאו, explained that it
should be "him", and rated it S3. The lead logged it as S3 on its own word,
so it stayed on a measured page. Under standard 1.2 every reviewer finding
rated S3 that is not a planted catch therefore needs a lead ruling and an
independent ruling on another model, like an S1 or S2 the lead takes off the
page. The independent severity decides: an S3 the adjudicator rates S1 or S2
blocks the page. `measured_cert.py` enforces this for every 1.2 record
(tests: `test_s3_needs_independent`).

## Sefaria English findings are ruled, not left to the owner (from 2026-12-17)

A confirmed `segmentEn` finding still does not block its page (the layers
table above). But it no longer waits on the owner: on 2026-12-17 the owner
handed these calls to Claude. Every such finding, and every candidate from
`scripts/sefaria_en_audit.py` (run over each batch before it is measured),
goes through `docs/sefaria-english-corrections.md`: five outside sources, two
blind outside checkers on two models, a written ruling, and an
`english-correction` pull request for each confirmed error, with the page's
record withdrawn before and the page measured again after. The first run
(Yoma 11a to 15b) confirmed six errors: two wrong speakers, an added bold
name, a wrong verse number and two glosses that contradicted Rashi.
