# MySugya — all-sugyot independent review handoff

Date: 2026-12-25 UTC
Repository: `dmo18/MySugya`
Prepared for: David Moadab and Claude

## Evidence status — read this first

**THIS IS NOT A COMPLETED ALL-SUGYOT CONTENT AUDIT.** The requesting reviewer had GitHub MCP repository browsing/search, PR metadata, and CI check visibility, but no repository checkout, terminal execution, or automated traversal of every JSON record. No claim of having read, compared, or certified every sugya is made. This document is the audit handoff and reproducible acceptance contract for Claude to perform the requested exhaustive review. Do not report this handoff as a clean bill of health or as completion of the corpus audit.

The reviewed evidence includes listings of `modules/`, `scripts/`, `.github/workflows/`, and `docs/reports/`; GitHub search results for code and documented historic defects; the latest 15 commits; the two open PRs; and PR #1058 details and checks. Some direct file reads (README, CLAUDE.md, package.json, deployment workflow) returned attachment references without extractable text in the agent, so those contents were **not** examined here. The historical defect reports mentioned below are leads, not proof that the issue remains on current `main`.

## Project-wide observations

- Three modules are present: `yoma`, `kiddushin`, `bavakamma`.
- The December 24 Bava Kamma import commit (#1057) states all 236 pages from 2a to 119b include printed text, Rashi, Tosafot, and Sefaria witnesses; it stated none were yet in the reader at that point. Later PR #1059 claims 38 newly measured Bava Kamma pages in the 42a–61b range. Verify current reader/asset inventories instead of assuming either historical statement remains current.
- The December 25 change (#1060, version 15.978) reports print corrections, Rashi links, faster batching, and standard changes. Preserve evidence-to-content fingerprint binding when checking such updates.
- Existing scripts include `measured_cert.py`, `measured_pr.py`, `semantic_certification.py`, `validate_semantic_certification.py`, `validate_source_exact.py`, `validate_structure_exact.py`, `validate_commentary_witness.py`, `validate_rashi_lemma.py`, `sefaria_en_audit.py`, `rashi_negation_check.py`, and many associated tests. Existing test presence does not establish they have run or passed on the target commit.
- PR #1058 (`Android app: the website's reader with every page stored in it`) is open, touches 49 files, and currently reports `mergeable_state: dirty`. Its description claims 335 published pages bundled offline and four emulator tests. GitHub check-run metadata returned successful `app` and `build` jobs, with `deploy` skipped. Resolve the conflict and verify all claims on the eventual merge commit; owner approval is needed for permanent app ID `com.mysugya.app`, Android support floor, versioning, privacy contact, and distribution decisions. PR #736 also remains open.
- The historic December 10 process review (`docs/reports/data/process-review-2026-12-10/r2.md`) describes a source integrity CI scope bypass involving `modules/yoma/source_store.js` and `learning_data.js`. Investigate whether the bypass remains on current `main`, with a regression test, before describing it as current.
- Another historic process review (`.../e3.md`) describes an indefinite Loading screen from missing versioned bundles; verify current deployment artifact retention and fallback behavior.
- An older Rashi/semantic audit documents real examples of invented page-level claims and misplaced content (for example Yoma 60b). Do not count past certification as independent proof; recheck the current record and evidence state.

## Exhaustive audit mandate for Claude

### 0. Establish a frozen scope and inventory

1. Check out a clean clone of `main` and record the full HEAD SHA, UTC timestamp, `git status`, dependency lockfile hashes, and exact commands/tool versions. No edits during first-pass discovery.
2. Enumerate every module and every page/sugya from canonical module manifests and authored learning JSON; do **not** equate printed pages with published pages or sugyot. Count the `sugyot` array per page, assign a stable `module/daf/sugya-id`, and detect duplicate IDs, absent expected pages, unreferenced records, or missing source data.
3. Write a machine-readable complete inventory (`docs/reports/data/all-sugyot-audit-2026-12-25/inventory.jsonl`) with one row per canonical sugya; include path, record ID, source range, content hash, displayed/published status, Rashi/Tosafot links where applicable, semantic certification state, and audit state. Report denominators for each module; every inventory row must have a disposition.
4. Produce a SHA-bound coverage summary: total module pages, pages carrying learning records, total sugyot, published sugyot, audited, confirmed incorrect, corrected and re-reviewed, blocked, and not independently reviewed. Never silently drop empty or malformed records.

### 1. Independently inspect **every** sugya (not a sample)

For each row, compare the actual authored record directly against its **own** primary Hebrew text, current English witness and Rashi/Tosafot text when relevant; use neighboring source lines for boundaries, but do not infer claims from adjacent dapim. Check:

- Correct identification and ordering of speakers, objections, answers, rejected arguments, unresolved questions, rulings, and narrative chronology.
- Every summary, `shortSummary`, topic, hint, `argumentFlow`, takeaway, `finalRuling`, glossary, quiz question/answer, misconception/correction, prerequisite, diagram label, caption and cross-reference against the relevant line(s); forbid extra unstated reasons, generalized rules, evaluative claims, or assertions of a ruling where none is stated.
- Hebrew/English line identity, omissions, negation, scope, pronoun referents, names, numbers, line ranges and sourceRefs. Explicitly distinguish the Gemara's own assertion from what Rashi or Tosafot explains.
- Commentary anchor/lemma placement, linked line IDs, translations and alignment. Test visual presentation for representative anchor-boundary cases, and record any limitation where printed witness cannot be checked.
- All substantive claims require exact source locations; put `NOT_VERIFIED` rather than inventing a citation or marking a page clean. A first author/model's prior report is not independent source evidence.

Write one append-only findings entry per issue with `{module, daf, sugyaId, path, severity, preciseClaim, sourceExcerptOrRef, sourceLayer, evidenceHash, finding, proposedFix, adjudication, reviewer, verificationStatus}`. Store source language in the evidence files as needed. Keep the overall handoff in English.

### 2. Test the audit mechanism itself

Execute documented offline validators and the complete JS/Python test suite using the actual project scripts discovered in `package.json`, `CLAUDE.md`, and CI workflows; do not assume `npm test` exists. Run browser tests and required emulator/offline checks where environments allow. Save exit statuses, command lines, logs, run URLs, and artifacts. Identify tests skipped in required CI and gates that can be bypassed by changes to generator inputs, manifests, configuration or semantic review evidence. Include injected-fault/mutation tests for missing line references, swapped Rashi links, lost negations, false final rulings, and tampered `source_store.js`/`learning_data.js`; confirm that expected gates fail for each mutation. Revert test mutations and verify a clean working tree.

### 3. Reconcile certificates with independently established evidence

Do not treat `CERTIFIED`/`MEASURED` as synonymous with correct. For every sugya, record its actual certificate state and binding to the exact content revision, evidence reviewer identity, reviewer independence, final whole-record audit, and freshness. If state is stale, missing, blocked, or based solely on self-review, record the problem rather than silently upgrading it. Confirm whether recent print/terminology/diagram changes invalidate relevant records. Publish a per-module confusion/escape analysis using independently adjudicated defects, not merely planted-error recall.

### 4. Code and deployment security

Run complete-history secret scanning (for example Gitleaks), dependency scans (`npm audit`, OSV-Scanner), source scanning (Semgrep/CodeQL where available), and repository/CI permission review. Exclude ignored vendor files as appropriate and avoid placing secrets in audit artifacts. Investigate HTML ingestion/sanitization rather than assuming an `innerHTML` usage is exploitable. Verify hashed/versioned bundle retention, browser boot failure messaging, privacy/licensing compliance and offline Android behavior. Make no claim of zero vulnerabilities unless scan coverage is demonstrated.

### 5. Artifacts and acceptance criteria

Produce:

- `docs/reports/all-sugyot-audit-results-2026-12-25.md` — actual executive assessment with frozen SHA, scope, per-module denominators, verified findings, unknowns, CI/scan results, and ranked next tasks.
- `docs/reports/data/all-sugyot-audit-2026-12-25/inventory.jsonl` — one record for **every** canonical sugya.
- `docs/reports/data/all-sugyot-audit-2026-12-25/findings.jsonl` — independently evidenced findings, plus separate dispositions for genuinely clean and blocked records; don't pad with invented findings.
- `docs/reports/data/all-sugyot-audit-2026-12-25/commands.md` — reproducibility commands, versions, exit codes, outputs and links.

A report may say **100% inventoried** only when the inventory exactly matches canonical source manifests. It may say **100% independently reviewed** only if each inventory row contains independently checked evidence and an explicit final disposition. If the review is too large for one session, persist progress by SHA and continue over multiple sessions, clearly marking partial coverage until every row is complete. Do not fabricate review evidence to meet a deadline. Do not modify or merge production content without the existing approval and certification process.

## Immediate priority order

1. Freeze commit and build the exact all-sugyot inventory; report the real denominators before doing edits.
2. Audit all current published sugyot, then the remaining authored/unpublished ones; preserve per-sugya evidence and never silently skip.
3. Verify current CI guard coverage, especially source-store changes, and certificate fingerprint freshness.
4. Finish independent Rashi/translation/source-ref and ruled/unruled checks on all inventory rows.
5. Resolve and revalidate Android PR #1058 only after owner choices; separately run full browser/security tests.

## Instruction for Claude

> Treat this document as an **audit plan and evidence handoff**, not as proof the requested all-sugyot review was already performed. Review every single canonical sugya across Yoma, Kiddushin and Bava Kamma. Produce independently verifiable, SHA-bound evidence and accurate denominators for every module. Continue until every sugya has an explicit clean, finding, or blocked disposition. State limitations precisely; prioritize scholarly correctness and CI integrity over new content generation. Deliver the four artifacts above, and report any missing evidence as outstanding rather than passing it.

No repository files were modified by the initial browsing review. This handoff is intentionally placed on a dedicated audit branch for owner review rather than merged into `main`.