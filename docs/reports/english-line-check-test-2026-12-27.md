# Test: can a cheap check of single lines find errors in Sefaria's English?

Question: could a short, English-only check of every line replace part of the
full-page reviews. Answer: no. It is not to be run over the corpus.

- Packet: 84 Gemara lines in random order, 14 lines later corrected and 14 never
  flagged from each tractate, in Sefaria's original wording. Only the Hebrew and
  the English were shown, without Rashi or the lines around them.
- Reader: one blind Claude model that knew only that some lines had errors.
- Result: it flagged 6 of the 42 corrected lines (14%) and 1 of the 42 others.
  In past full-page reviews one reviewer flagged 54% of such lines, and either
  of two flagged 74%.
- Why, from the correction records: many of these errors show only against
  Rashi or the neighbouring lines.

Limits: 42 lines and one reader. Some corrected lines were held readings that
clash with Rashi, not plain mistakes. A line nobody flagged is not proven clean.
