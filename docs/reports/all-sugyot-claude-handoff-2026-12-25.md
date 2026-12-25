# MySugya — Full-Corpus Claude Review Handoff

Date: 2026-12-25 UTC. Repository: https://github.com/dmo18/MySugya. Baseline commit: `7c29dd40272abe38d7398185ee8187dd5044cfee`.

## Evidence and status

This document records directory-level reconnaissance, **not a completed sugya-by-sugya audit**. No individual sugya was independently certified and no local test commands were run. Exact active sugya IDs and counts remain to be extracted from source data. Do not interpret an existing report filename as proof of a passing check.

## Exhaustive scope

Inspect every active sugya in **all three** module directories: `modules/yoma/`, `modules/kiddushin/`, `modules/bavakamma/`. Each contains `MODULE.md`, `module.json`, `coverage.json`, `learning_data.js`, `source_store.js`, `assets/`, and `scripts/`. Yoma also has `archive/`; establish whether any archive entries are active. Corresponding verification directories exist under `verification/{yoma,kiddushin,bavakamma}/`.

## Read first

`CLAUDE.md`, `README.md`, `SOURCES.md`, `docs/PLAN.md`, `docs/STATUS.md`, `docs/TAKEOVER.md`, `docs/certification-standard.md`, `docs/claude-semantic-campaign-runbook.md`, `docs/tractate-build-process.md`, `docs/semantic-self-heal.md`, `docs/worker-pipeline-sop.md`, `docs/printed-page-check.md`, `docs/rashi-workflow.md`, `docs/terminology.md`, each module's `MODULE.md`, `.semantic-repair-manifest.json`, `.worker-manifest.json`, `.worker-queue.json`, `.worker-self-review.json`, and `docs/reports/open-items.md`.

Review historical evidence critically, especially `docs/reports/certification-root-cause-2026-12.md`, `docs/reports/certification-measurements.md`, `docs/reports/schema-coverage-matrix.md`, `docs/reports/sugya-schema-readiness.md`, `docs/reports/rashi-step6-full-corpus-completion-report.md`, `docs/reports/yoma-tail-enrichment-audit.md`, `docs/reports/terminology-sweep-2026-12-22.md`, and the numerous daf-specific English, Rashi, and source-check reports.

## Procedure — every sugya, no sampling

1. Pin the baseline commit. Extract all active sugya IDs from each `learning_data.js` and any additional runtime-loaded sources. Reconcile with `module.json`, `coverage.json`, verification records, source stores and archive membership; identify duplicates, omissions and orphans.
2. For **each ID**, review daf boundaries, headings, primary Hebrew/Aramaic text, English completeness and accuracy, speaker attribution, argument flow, negation, legal outcomes, source citations and claims unsupported by the cited page.
3. Check commentary association (Rashi/Tosafot where applicable), source-to-commentary mapping, commentary translations and missing or spurious links for **each ID**.
4. Validate schema, source reference integrity, cross-daf continuations, app rendering, RTL display, navigation and print behavior as applicable.
5. Run documented validators and tests; retain exact commands, exit statuses and output paths. Differentiate machine checks from scholarly semantic adjudication.
6. Produce one ledger row per active sugya: tractate, stable ID, daf/range, source paths, checks, each dimension's PASS/FAIL/NOT_REVIEWED/NOT_APPLICABLE state, defect IDs, severity, evidence and reviewer.
7. Reconcile totals per module and globally: discovered = passed + failed + blocked + not reviewed, using mutually exclusive final dispositions. Track missing source and other dimensions separately to avoid double counting.
8. Record proposed fixes versus applied changes, rerun affected checks, and secure independent review when required by the certification standard.

## Risk questions

Do the numerous English correction reports correspond to fixes in active data? Do Rashi batch completion claims actually cover each active sugya association? Are historical counts based on daf, segment or sugya, and are they comparable? Are Yoma archives excluded from runtime? Do all three verification directories cover the actual current active corpus? Check, do not assume.

## Required Claude deliverables

Commit a reproducible full ID inventory script; a CSV or JSON `all-sugyot-ledger` with one row per active ID; validator logs; a defect register with exact evidence and priority; a module-by-module narrative report with verifiable totals; and a closure decision listing blockers and independent review status. No whole-corpus PASS claim unless every active ID is accounted for and its evidence satisfies the project's certification standard.

**Current disposition: inventory partial; content audit not performed; certification pending.**
