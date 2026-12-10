# Tosafot page-view layer, 2026-12-10

Task type `tosafot-layer`. Adds `modules/yoma/assets/tosafot/<daf>.json` for all 173 pages: the printed Tosafot column line for line, text only. The owner chose an exact Vilna replica including Tosafot on 2026-12-10. The layer feeds the Vilna page view alone. It is not part of `learning_data.js`, of any fingerprint or of any certificate, and it carries no translation or enrichment.

## Source

`modules/yoma/scripts/fetch_tosafot.py` wrote every file from talmud.dev (`/api/daf/Yoma/<daf>`, field `tosafot.hebrew`, which follows the HebrewBooks Vilna pages). No file was edited by hand. One upstream markup slip is tolerated by the parser: on 9b the opening "<" of the first heading span is missing.

## Numbers

- 173 page files, 8,881 printed lines, 522 comments, 128 catchwords.
- 9 pages have no Tosafot in the source and get an empty list: 28b, 38a, 58b, 72b, 75a, 75b, 83b, 86b, 87a. Sefaria also has no Tosafot for 58b, 72b, 75a, 75b, 83b, 86b and 87a. Sefaria has Tosafot text on 28b and 38a that this layer does not (see below).
- Wording against a second source (`validate_tosafot.py --compare`, Sefaria "Tosafot on Yoma", Vilna Edition, whole tractate, letters only, parenthesized references ignored): 77,304 words here, 77,026 in Sefaria. 75,290 agree in place (97.39%); 1,606 more agree but sit in a different order, mostly a comment the two sources assign to neighbouring pages (99.47% in all). 408 words here (0.53%) have no match in Sefaria.

## Not checked

- The line breaks come from one source. One page (16b, first six lines) was compared with the e-daf scan of the printed page and agrees. No other page's Tosafot line breaks were compared with a scan.
- The 408 unmatched words and the passages in a different order were counted, not read one by one. Some are spelling or abbreviation differences between the two editions.
- Whether 28b and 38a should carry Tosafot lines: Sefaria has text there, talmud.dev does not. Not resolved; the page view shows no Tosafot column on those two pages.
- Tosafot Yeshanim and the other marginal texts of the printed page are not part of this layer.
