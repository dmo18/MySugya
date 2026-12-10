# Certification measurements

Running record of how well the measured certification process
(`docs/certification-standard.md`) actually performs. Updated whenever pages
are measured or rechecked. Numbers only, with what they do not show.

## Round 1, 2026-12-10 (discovery reviews, before any repair)

| Review | Page | Planted | Reported S1/S2 | Reported S3 | Missed |
|---|---|---|---|---|---|
| mc1-2b-d1 | 2b | 10 | 9 | 0 | 1 |
| mc1-2b-d2 | 2b | 10 | 10 | 0 | 0 |
| mc1-6b-d1 | 6b | 10 | 9 | 1 | 0 |
| mc1-6b-d2 | 6b | 10 | 10 | 0 | 0 |
| mc1-8b-d1 | 8b | 10 | 10 | 0 | 0 |
| mc1-8b-d2 | 8b | 10 | 10 | 0 | 0 |
| mc1-4b-bench | 4b at 84ffd15 | 10 | 10 | 0 | 0 |
| mc1-5b-bench | 5b at 84ffd15 | 10 | 9 | 0 | 1 |
| mc1-10a-bench | 10a at 84ffd15 | 10 | 10 | 0 | 0 |
| Total | | 90 | 87 | 1 | 2 |

Against real, previously audited errors (round 1): all four known false
statements on the benchmark pages were found. Of the audit's known misleading
statements a single reviewer found roughly two in three. Two real S2 items on
8b were missed by both discovery reviewers and came from the earlier audit
and a lint (the bottom line on an unresolved topic, one Rashi line). So real
errors are harder than planted ones, and the planted catch rate is a ceiling.

## Round 2, 2026-12-10 (confirmation reviews of the first repaired pages)

| Review | Page | Planted | Caught | Real S1/S2 confirmed | S3 logged |
|---|---|---|---|---|---|
| mc1-2b-c1 | 2b | 10 | 10 | 0 | 2 |
| mc1-2b-c2 | 2b | 10 | 10 | 0 | 1 |
| mc1-6b-c1 | 6b | 10 | 10 | 0 | 3 |
| mc1-6b-c2 | 6b | 10 | 10 | 0 | 2 |
| mc1-8b-c1 | 8b | 10 | 9 | 0 | 1 |
| mc1-8b-c2 | 8b | 10 | 10 | 0 | 1 |
| Total | | 60 | 59 | 0 | 10 |

Blind rechecks of the same pages, no planted errors: 2b 0 S1, 0 S2, 6 S3;
6b 0 S1, 0 S2, 7 S3; 8b 0 S1, 0 S2, 5 S3.

8b stopped here and is `MEASURED`. On 6b the final audit derived from the
ledger exposed a line-range edge (the first topic's last word stands on the
line the next topic starts on), and on 2b the last printed row was missing
from the page. Both pages were edited, so by the standard their count started
again.

## Round 3, 2026-12-10 (confirmation reviews of the final 6b and 2b pages)

| Review | Page | Planted | Caught | Real S1/S2 confirmed | S3 logged |
|---|---|---|---|---|---|
| mc1-6b-c3 | 6b | 10 | 10 | 0 | 1 |
| mc1-6b-c4 | 6b | 10 | 10 | 0 | 2 |
| mc1-2b-c3 | 2b | 10 | 10 | 0 | 1 |
| mc1-2b-c4 | 2b | 10 | 10 | 0 | 1 |
| Total | | 40 | 40 | 0 | 5 |

Blind rechecks: 6b 0 findings at any level; 2b 0 S1, 0 S2, 4 S3. Ledgers: 6b
149 entries and 549 quotes, 2b 241 entries and 500 quotes, 8b 176 entries and
529 quotes, every quote found by program on its cited line, no recorded
defect.

## What the numbers show, and what they do not

- The loop the owner saw has stopped on these three pages by measurement: five
  blind rechecks after repair found no S1 and no S2. Before the fixed bar,
  every recheck of the same pages reported new failures.
- Pooled planted-error catch rate so far: 186 of 190 reported at S1 or S2.
- Rechecks still report minor (S3) items, 4 to 7 per page, and different
  reviewers report different ones. Under the standard these are logged and do
  not fail a page. A page with zero findings of any level is not promised.
- All reviewers are one model family. An error that family reads the same way
  every time passes every review.
- Planted errors are mechanical. The two real S2 items missed in round 1 show
  that the catch rate on real misleading statements is lower.
- Not checked on any page: the Hebrew letters against a printed Vilna page
  (apart from single rows checked by eye for a specific question), the shown
  Sefaria English, and whether ids pointing to other amudim resolve rightly.
- 2b's numbers are for its final candidate, which is not shipped yet (it
  waits on a guard decision about its last printed row).
- Three pages are a small sample. The other pages of 2a to 10b hold `rv3`
  certificates and are not measured.

## Cost

Counted as each helper's final context size, which is a floor on tokens
processed: round 1 nine helpers, about 0.85M; round 2 twelve helpers, about
1.2M; round 3 eight helpers, about 0.77M. Roughly 0.4M per review round per
amud, so a page that settles in one repair costs about 0.8M and one that
needs a second repaired version about 1.2M.
