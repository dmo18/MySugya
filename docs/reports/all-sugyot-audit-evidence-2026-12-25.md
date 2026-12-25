# MySugya corpus audit — evidence and blockers (2026-12-25)

Baseline: `7c29dd40272abe38d7398185ee8187dd5044cfee`. Scope: Yoma, Kiddushin, Bava Kamma. This is a **partial remote repository inventory**, not an executed full-corpus audit.

## Confirmed directory findings

All three module roots expose `MODULE.md`, `module.json`, `coverage.json`, `learning_data.js`, `source_store.js`, `assets/`, and `scripts/`. All three verification roots expose `daf_topics.json`, `rashi_differences.json`, `rashi_lemma_exceptions.json`, `source_exceptions.json`, `structure_exceptions.json`, `tosafot_differences.json`, plus `sefaria/`, `sefaria-rashi/`, and `sefaria-tosafot/`. Kiddushin and Bava Kamma additionally expose `approved_page_findings.json`; Yoma and Bava Kamma expose `print_corrections.json`. This inventory confirms **existence only**, not coverage or validity.

Yoma's `archive/` contains `build_phase_tools/`. No archived sugya data files were identified in the archive's first-level listing. **Runtime exclusion remains unverified** because import and runtime references were not traced. Do not assume archive contents are inactive without checking `app.jsx`, `manifest.js`, `scripts/build-entry.jsx`, `scripts/build.mjs`, and module imports.

The `scripts/` directory contains relevant entry points: `module_resolver.py`, `check_module_pages.py`, `validate_module_schema.mjs`, `validate_source_exact.py`, `validate_structure_exact.py`, `validate_rashi_lemma.py`, `validate_commentary_witness.py`, `validate_daf_topics.py`, `validate_enrichment_contracts.py`, `validate_semantic_certification.py`, `semantic_certification.py`, `content_lints.py`, `terminology_lint.py`, `sefaria_en_audit.py`, and corresponding `test_*.py` files. Their behavior, parameters, output and success state were not tested in this remote session.

## Evidence not obtained

The GitHub file-content tool returned downloadable file references, rather than inline readable content, for `README.md`, `.semantic-repair-manifest.json` and each module's `module.json`; file contents were not available for inspection in this session. No large `learning_data.js` file was parsed, so **no complete or reliable sugya count can be stated**. No primary text was adjudicated. No test execution interface is available among the connected GitHub tools, and no runtime or browser test was executed. The corpus-level ledger, validator logs, semantic findings and independently confirmed PASS results are therefore outstanding.

## Required next execution

1. On a checked-out clone at the pinned SHA, inspect the repository's project documents and module descriptors; resolve authoritative active-sugya sources and archive inclusion rules.
2. Extract stable IDs from active runtime data (not grep-only source text), join by module and daf to coverage and verification data, and write one record for **every** active ID. If the runtime uses additional files beyond `learning_data.js`, include them.
3. Execute the repository's documented commands for source, structure, commentary, enrichment, schema, terminology, and semantic certification checks. Capture actual command, exit code and artifact path for each run.
4. Independently inspect Gemara and commentary semantics **for every ID** and label any unreviewed IDs as `NOT_REVIEWED`, never `PASS`.
5. Reconcile per-module counts and report every defect with precise corpus reference, source evidence, severity, and disposition. Obtain required independent certification before closure.

## Open defect / blocker register

- `AUDIT-001` — **BLOCKER**: Active sugya inventory not yet extracted; per-ID ledger and totals cannot be proven.
- `AUDIT-002` — **BLOCKER**: Existing coverage and certification report claims not independently checked against active records.
- `AUDIT-003` — **BLOCKER**: Validators and application/browser tests not executed; no exit codes or logs.
- `AUDIT-004` — **BLOCKER**: Every-sugya primary text, translation, commentary and argument-flow adjudication still outstanding.
- `AUDIT-005` — **OPEN**: Yoma archive runtime membership unverified.

**Closure decision: NOT CERTIFIED.** The above blockers are audit incompleteness, not proven defects in particular sugyot. No sugya is marked passing or failing on this evidence alone.
