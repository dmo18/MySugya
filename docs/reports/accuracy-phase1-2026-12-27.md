# Accuracy pipeline, phase 1: result (2026-12-27)

Owner decisions: Claude only, no outside models; label doubtful content, hide
nothing; keep token use low and do the work on GitHub where possible.

## 1. Doubt labels: done

24 Gemara lines (Yoma 5, Kiddushin 8, Bava Kamma 11) show "Translation in
doubt". `scripts/english_doubts.py` works the list out at every build.

## 2. Printed page check: every page read, no error that changes a meaning

Workflow "Printed page check", run 52170140201, on GitHub's machines.

| Tractate | Pages read on the Duke scan | Pages read on the National Library scan | Test letters noticed (both) |
|---|---|---|---|
| Yoma | 173 of 173 | 173 of 173 | 5,753 of 5,852 (98.3%) |
| Kiddushin | 75 of 162 | 161 of 162 | 2,154 of 2,206 (97.6%) |
| Bava Kamma | 236 of 236 | 236 of 236 | 8,407 of 8,545 (98.4%) |

`triage.py` kept 673 word changes with a second witness: 323 in Yoma, 63 in
Kiddushin, 287 in Bava Kamma. Yoma's were not opened again: every spot there
was looked at in the first run (2026-12-22). For the other two tractates the
word lists were read, and 22 places that could be real were looked at on the
scan. The rest were words cut at a margin, words moved to the next line,
spelling, and letters the reader confuses in this type.

Real differences between our copy and the print:

| Place | Ours | Print | Ruling |
|---|---|---|---|
| Bava Kamma 9b, page view, line 1 | ילימא | אילימא | S3, ours lost a letter |
| Bava Kamma 25b, page view, line 47 | אינן | אינו | S3, same meaning |
| Bava Kamma 98b, page view, line 39 | ושיבר את האבנים | ושיבר האבנים | S3, same meaning |
| Bava Kamma 109b, Rashi 1 | זקפי | זקפו | S3, one letter, same meaning |
| Kiddushin 62b, Rashi 47 | פירש | פריש | S3, same meaning |
| Bava Kamma 37a, last word of Rashi | חמור | שור | ours is right: 37b opens with חמור |
| Bava Kamma 66b, Rashi 42 | שנו | שני | ours is right: the Gemara quoted has שנו |
| Kiddushin 20a, Rashi 38 | בכורות נח | בכורות כח | ours is right |
| Kiddushin 64a, Rashi 52 | לקמן סו | לעיל סו | ours is right: 66 comes after 64 |

The five S3 places are logged, not fixed: any edit sends its page back through
the full measurement, and none changes what the text says. Fix them, with the
owner's approval, when the page is opened for another reason.

Not covered: 88 Kiddushin pages (29b, 30a, 33b, 36b and 41a to 82b) were read on
one scan only, so there a misprint that our copy
shares with Sefaria was counted but not looked at. About one changed letter in
fifty is missed. Vowels, punctuation, Tosafot and margin notes are not read.

## 3. Cheap English check: tested, stopped

It caught 6 of 42 known errors. See `english-line-check-test-2026-12-27.md`.

## Go or stop

- Stop: the English pass over all 571 pages. The only version cheap enough to
  run misses most known errors, and nothing cheaper than the full-page reviews
  has been shown to work.
- Go: keep the full-page reviews with two Claude models for new pages, the
  doubt label, and the printed page check before writing starts on a tractate.
- Stated limit: in past reviews either of two reviewers flagged 74% of the
  English lines later corrected. Some errors in Sefaria's English therefore
  remain on the site without a label. No scholar has reviewed the content.
