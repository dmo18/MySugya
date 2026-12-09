# External source verification

`scripts/external_source_check.py` compares one amud's stored source layers
against Sefaria and against independent third-party sources, and writes a
side-by-side report to `docs/reports/external-verification/<module>-<daf>.md`
(with a matching `.json`). It changes no module data. Any mismatch is
reported for the owner, never fixed automatically.

```bash
python3 scripts/external_source_check.py --module yoma --daf 3a \
  --reviewer-packet /tmp/3a-ext-packet.json
python3 scripts/external_source_check.py --module yoma --daf 3a \
  --merge-review /tmp/3a-ext-review.json
```

## Sources (researched 2026-12-09)

| Source | What it gives | Used for | Reachable here |
|---|---|---|---|
| Sefaria API, several versions | Wikisource Talmud Bavli, William Davidson Aramaic, Vocalized Aramaic and English, Rashi (Vilna Edition) | Primary comparison for every layer | Yes |
| Mechon Mamre Talmud Bavli | Independent unvocalized edition, one page per perek | Second Hebrew witness | Yes |
| Kollel Iyun Hadaf point-by-point outline (dafyomi.co.il) | Independent outline of each daf that quotes the Gemara section by section, with English | Third Hebrew witness; independent check of the topic write-ups | Yes |
| Soncino English translation (halakhah.com PDF) | Independent English translation | Meaning check of our English | Yes |
| he.wikisource.org | Talmud and Rashi | Not used directly: rate limited here (HTTP 429). Its Talmud text is compared through Sefaria's imported Wikisource version | No |
| HebrewBooks Vilna scan | Page images and text | Blocked by a Cloudflare challenge | No |
| Al HaTorah | Tanakh with commentaries; no Bavli text found | Not used | Partly |

Third-party pages are cached outside the repository and never committed.
Reports quote only short diff excerpts.

## What the report contains

1. Mechanical, consonant-level word diffs of the Gemara Hebrew against four
   witnesses, the vocalized Hebrew against Sefaria, our English against
   Sefaria's William Davidson English, the literal layer against that
   English's bold text, and the Hebrew Rashi against Sefaria's Rashi.
2. Every difference is classed: FLAG (ours differs from Sefaria in the same
   version family, a possible repository error), VARIANT (another edition
   reads differently, with whether Sefaria sides with us), or BENIGN
   (abbreviation, plene spelling, heading label, reordering, or the Vilna
   catchword at the foot of the page).
3. Reader checks, merged from an isolated reviewer who reads the Hebrew
   first and then the independent witnesses: our English against the
   Soncino translation, our learning write-ups against the independent
   outline, our Rashi English against the Hebrew Rashi, and a verdict on
   each Hebrew variant.

Source-text errors found this way are flagged for the owner, who decides
each correction through the `source-correction` task type.
