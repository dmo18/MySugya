# All-sugyot runtime reconnaissance — 2026-12-25

Baseline commit `7c29dd40272abe38d7398185ee8187dd5044cfee`. This is a code-index and documentation cross-check, **not** direct extraction of all sugya IDs or certification.

## Findings grounded in indexed repository text

- `modules/yoma/MODULE.md`, `README.md` and `CLAUDE.md` independently **state** Yoma scope is 173 daf and 492 sugyot. These are reported counts, not a freshly computed inventory. `docs/reports/sugya-schema-readiness.md` reports 492/492 field coverage historically, while describing a historical semantic blocker affecting 417 sugyot; it notes the original blocker status was later updated. Do not equate schema completeness with semantic certification.
- `docs/reports/open-items.md` states Kiddushin had six published pages and 17 sugyot at the document's snapshot; this is not evidence for the tractate's full range or an independently reconciled current count.
- Root `manifest.js` has runtime `dataScript` entries targeting `modules/yoma/learning_data.js` and `modules/kiddushin/learning_data.js` (verified by indexed code fragments). `CLAUDE.md` says the build and app restrict module data paths to `modules/<id>/learning_data.js`, and `scripts/build.mjs` constructs that path from selected module descriptors.
- `CLAUDE.md` describes production build outputs split by daf: `dist/modules/<id>/index.json`, `dist/modules/<id>/daf/<daf>.json`, and `words.json`. The complete `learning_data.js` remains available for fallback/full-data view. An all-sugyot extraction must use the complete input or all split daf outputs, not only pages loaded in the reader.
- `modules/yoma/MODULE.md` labels `archive/build_phase_tools/` **disaster recovery only**. The archive directory lists `README.md`, `build_daf.py`, `fix_coverage.py`, `fix_en.py`, `fix_order.py`, `fix_unmatched_alignment.py`, and `validate_alignment.py`; no archive sugya data files were found at those paths. Code-index search for `archive/build_phase_tools` yielded only its README and Yoma's MODULE.md at baseline. This strongly suggests these are archived tools, but does not prove every dynamic runtime path is excluded.
- `docs/reports/tosafot-layer-2026-12-10.md` states Yoma's page-view Tosafot is stored in `modules/yoma/assets/tosafot/<daf>.json` and is outside `learning_data.js` and the certificates. Therefore an all-layer content review cannot be satisfied solely by examining the sugya records in `learning_data.js`.
- `README.md` calls Yoma's `source_store.js` a **retired transitional source store**, while `modules/yoma/MODULE.md` calls it Sefaria-validated and `docs/tractate-build-process.md` describes it as source of truth. This documentation conflict must be resolved by tracing the current build scripts and live imported data before claiming source reconciliation.

## New audit risks

1. `AUDIT-006` (**BLOCKER**) — historical 492 Yoma count and Kiddushin snapshot count are not reconciled to live IDs; no verified Bava Kamma count.
2. `AUDIT-007` (**OPEN**) — source_store role conflicts between current README and build-process documentation.
3. `AUDIT-008` (**OPEN**) — Tosafot print layer lies outside sugya certificates; separate source and rendering coverage required.
4. `AUDIT-009` (**OPEN**) — per-daf lazy loading can produce false incomplete counts if inventory uses only loaded runtime pages.

## Unchanged certification disposition

**NOT CERTIFIED.** No all-sugyot ID ledger, executable test logs, or page-by-page independent semantic review has been produced. Do not convert indexed documentation statements into PASS results.
