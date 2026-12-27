# MySugya - Sources

## Primary Text Sources

The credits shown to readers are in `about.html`. Keep the two in step.

### Hebrew Talmud Text
- **Source:** Sefaria (sefaria.org)
- **API:** `https://www.sefaria.org/api/texts/Yoma.Xa?context=0` - `he[]` array
- **Basis:** The Vilna edition of the Babylonian Talmud (Romm Publishing House, Vilna, 1880-1886)
- **Edition and license:** William Davidson digital edition of the Koren Noé Talmud, copyright Koren Publishers Jerusalem, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Vowels by Dicta: The Israel Center for Text Analysis.
- **All `he:` fields** in `learning_data.js` are copied verbatim from Sefaria's `he[]` array, sourced through the Yoma data pipeline and verified programmatically via validation scripts.

### English Translation
- **Source:** Sefaria (sefaria.org)
- **Translation:** William Davidson Talmud (Koren Publishers Jerusalem), English translation by Rabbi Adin Even-Israel Steinsaltz
- **API:** same call - `text[]` array, parallel indices to `he[]`
- **All `en:` fields** in `learning_data.js` are copied verbatim from Sefaria's `text[]` array at matching indices.

## Layout Reference

### Vilna Edition Line Positions
- **Source:** talmud.dev API (`https://www.talmud.dev/api/daf/Yoma/<daf>`)
- **Upstream:** the API names HebrewBooks.org as its source. Its Rashi and Tosafot are used too.
- **Tool:** `modules/yoma/scripts/fetch_talmuddev.py` fetches Gemara text in exact Vilna print order with line breaks and caches it to `modules/yoma/assets/talmuddev/<daf>.json`.
- **The Vilna edition** (Romm, Vilna, 1880-1886) is the standard printed edition used in Talmud study; its pagination is the universal reference.
- Line positions are stored as `vilna_line` fields in `learning_data.js` and rendered as margin numbers in the app.

## Technology

| Component | Source / License | Use |
|-----------|------------------|-----|
| React | Meta, MIT license | npm dependency, bundled into production output by esbuild; development shell also loads React UMD from CDN |
| ReactDOM | Meta, MIT license | npm dependency, bundled into production output by esbuild; development shell also loads ReactDOM UMD from CDN |
| Babel Standalone | Babel team, MIT license | development shell only, for in-browser JSX during local/dev root serving |
| esbuild | Evan Wallace and contributors, MIT license | production bundle generation in `scripts/build.mjs` |
| Playwright | Microsoft, Apache-2.0 license | browser smoke tests |
| Python HTTP server | Python standard library | local static serving for `dist/` |
| cwebp | Google WebP tools | image optimization tooling where applicable |

## Talmud Attribution Note

The Babylonian Talmud was compiled by the Amoraim and Stammaim in Babylonia, redacted approximately 200-600 CE. The Vilna edition printing (1880-1886) is in the public domain. Rashi (Rabbi Shlomo Yitzchaki, 1040-1105 CE) wrote his commentary in France; it is also in the public domain. The William Davidson Talmud English translation is © Koren Publishers Jerusalem; it is reproduced here via Sefaria under CC BY-NC 4.0, which requires credit and allows non-commercial use only. Changes made by MySugya are listed in `about.html`.

## Typefaces

- **Frank Ruhl Libre** (Gemara and Mishnah Hebrew), Copyright 2015 The Frank Ruhl Libre Project Authors, SIL Open Font License 1.1. Self-hosted in `fonts/`.
- **Noto Rashi Hebrew** (Rashi script in the Vilna page view), Copyright 2022 The Noto Project Authors, SIL Open Font License 1.1. Self-hosted in `fonts/`.
