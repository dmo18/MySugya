# Open items and current status

One concise, classified inventory of everything the repository still tracks as
open, paused, deferred, historical, completed, or unknown. Produced by a
read-only repository-wide sweep at **VERSION 15.338, commit `ef58878`**,
updated incrementally as each phase closed, most recently through the
Phase 4 Step 1-3 reconciliation at **VERSION 15.395/15.396** (see
`docs/reports/phase4-inventory.md` for that sweep's methodology).

This is the single current source of truth for "what is still outstanding".
Where a longer document disagrees with this one, this one is current and the
other is a historical record; superseded sections in those documents are
labelled in place.

The ordered plan that closes the remaining platform work (production
publishing and repository protection, the argumentFlow/sourceRefs schema
contracts, tractate-agnostic replication, and final closure) is
`docs/platform-closure-plan.md`. This document remains the classified
day-to-day inventory; that one is the phased execution plan.

Classification key:

| Class | Meaning |
|---|---|
| **OPEN-ACTIONABLE** | Real work, authorized, can start now |
| **PAUSED** | Blocked pending authorization or missing tooling |
| **DEFERRED-ROADMAP** | Intentional future scope, not a defect |
| **HISTORICAL** | Superseded record, preserved deliberately |
| **COMPLETED** | Done and verified |
| **UNKNOWN-OPERATOR** | Needs an operator/admin decision or action |

---

## Second module: Kiddushin 42a to 44b (added 2026-12-22)

Six pages, 17 sugyot, published; measured certification started 2026-12-22 (live state: `npm run measured:status:kiddushin`). The Sefaria English at 44b l41 was corrected
on 2026-12-22 with the owner's approval. Details: `modules/kiddushin/MODULE.md`. The rest of this document is about Yoma.

---

## Current verified platform state (VERSION 15.357, `main`)

- Corpus: Yoma, 173 daf (2a-88a), 492 sugyot, 8,854 `rashiTranslations` and
  8,854 runtime `rashiLines`.
- Associations: 10,047 declared `linkedGemaraLineIds` (7,648 single-link,
  1,186 multi-link, 279 Mishnah, 447 suffixed-id, 0 sparse, 20 boundary;
  boundary is 2 since the measured certification of 61a, and the link counts
  move with every certified page),
  **0 broken, 0 cross-daf**.
- Renderer: **linked is the only renderer.** It became the production
  default at VERSION 15.338 and the legacy renderer plus the `?rashiAssoc`
  selector were removed at VERSION 15.346. A leftover `?rashiAssoc` value of
  any kind, including the retired `legacy`, is ignored and renders linked.
  Nothing about renderer choice is persisted.
- Renderer readiness: **8/8**.
- Deployment: **GitHub Pages (https://dmo18.github.io/MySugya/) is the
  authoritative beta deployment**, serving VERSION 15.338.

### Cutover evidence (recorded here as the durable record)

| Item | Value |
|---|---|
| Cutover VERSION | 15.338 |
| Merge commit | `ef58878fd5c8ad4593909786edf02ac984bc365c` |
| Cutover PR | #331 |
| Browser shard workflow run | `30403330781` |
| Combined artifact | `rashi-browser-shard-result`, id `8705825544` |
| Shards | 8 |
| Daf coverage | 173/173, zero missing, zero duplicate |
| Rashi entries | 8,854 |
| Tests | **215 passed, 0 failed** |
| Readiness gate | 8/8 READY at the exact merge commit |

The pre-cutover 8/8 authorization run was workflow `30399334278` / artifact id
`8704117259` at commit `d1e4715` (173/173 daf, 8,854 entries, 183 passed, 0
failed). Both artifacts were verified independently: zip digest, exact commit
SHA, `ci=true`, per-shard union equal to the authoritative daf list, and
per-shard test-count arithmetic reproduced from first principles.

---

## OPEN-ACTIONABLE

| Item | Detail |
|---|---|
| Yoma tail-enrichment semantic repair campaign | **82 queued records** from the merged tail-enrichment audit (PR #476): 24 SUBSTANTIVE_REPAIR_NEEDED, 9 MINOR_EDIT_NEEDED, and 53 carrying a mechanical `finalRuling` defect. Contracts are finalized in `docs/reports/yoma-enrichment-contract-decision.md`; the actionable state lives in `docs/reports/data/yoma-tail-enrichment-repair-queue.json` and `docs/reports/yoma-tail-enrichment-repair-plan.md`. Owner: `audited-sugya-enrichment-repair`, one daf per PR, independent review required. **Blocked on the two migrations below**, because no sugya can pass target-clean while the removed `concepts` field is still present. Starts at `yoma-082b-s01`. |
| Enrichment contract migrations | Mechanical, owner `enrichment-schema-migration`: `requiresUnderstanding` prose to the new `prerequisiteKnowledge` (404 sugyot, exact wording preserved, 43 genuine ids stay), `visualizableElements` shape normalization to `{item, type?, label?, role?, priority?}` (432 sugyot missing `item`), and `difficulty` `introductory` to `intro` (112 sugyot). **DATA_SCHEMA_VERSION must be bumped in the first migration PR that writes `prerequisiteKnowledge` into `learning_data.js`.** `topicTags` slug migration (428 sugyot) is deliberately deferred pending a curated pass because normalization can collide. |
| Legacy `concepts` purge | `sugyot[*].concepts` is a `removed` field still populated on **all 492 sugyot** and read by no consumer. Disposition is corpus-wide mechanical **deletion**, not repair, owner `legacy-concepts-purge`. Must prove only that path is deleted and that the deleted count matches a deterministic preflight inventory. |
| Yoma 5b print wording, line 11 | The stored Vilna print line (`modules/yoma/assets/talmuddev/5b.json`, Vilna page view only) reads אותם; the printed page reads אתם (Vilna photograph, Sefaria Aramaic, mechon-mamre, Exodus 29:1). Fix with `gemara-layout-repair` the next time 5b is opened, with its logged S3 findings, because it changes the source fingerprint and needs a fresh measurement. Evidence: `docs/reports/sefaria-english-outside-check-2026-12-17.md`. |
| Rashi placement closure | Separate future campaign, not part of the enrichment work. The independent audit left 4 confirmed placement defects (`rashi-yoma-070b-003`, `-050a-052`, `-050a-053`, `rashi-yoma-086b-056`) plus a bounded 73-entry no-boundary multi-link set to adjudicate. Requires its own contract decision on whether a secondary cross-referenced line may receive a link. **No Rashi work is authorized under the enrichment task types.** |

Nothing else is currently blocked on code. The Rashi translation-quality audit
coverage item formerly listed here is resolved; see COMPLETED below.

---

## PAUSED

| Item | Why paused | Unblocking condition |
|---|---|---|

Nothing currently paused. `argumentFlow.sourceRefs` normalization, the
last item held here, is fully resolved - see COMPLETED below.

---

## OUT-OF-SCOPE (intentional, not paused, not backlog)

These are settled decisions. They are not work waiting for a trigger, and no
worker or agent should treat them as incomplete.

| Item | Decision |
|---|---|
| Nekudot / vowelization of `he:` fields | **Intentionally out of project scope.** Not paused work, not a backlog item, and not a gap in the Yoma campaign. No nekudot audit, no nekudot validator design, and no unpausing of the `nekudot` task type is authorized. The type remains `paused: true` in `scripts/worker_task_types.json` as a guard, not as a queued item. `validate_rashi.py` checks Hebrew alignment only and that is the intended scope. No `rashiTranslations[*].he` edit is authorized on vowelization grounds. Reopening this requires an explicit operator decision that changes project scope. |
| mysugya.com / Cloudways deployment | GitHub Pages is the authoritative beta deployment. The custom domain serving an older bundle is **not** stale deployment debt and is not to be repaired by this campaign. |

---

## DEFERRED-ROADMAP

| Item | Detail |
|---|---|
| Additional tractates (all non-Yoma) | Product roadmap, **not** incomplete Yoma work. No module exists for any other tractate and none should be started without operator selection. Prerequisites are listed in `docs/new-tractate-onboarding.md`; the definitive, evidence-backed checklist is `docs/reports/replication-readiness.md`. |

---

## UNKNOWN-OPERATOR

| Item | Observed state | Action owner |
|---|---|---|

Nothing currently requires operator/admin action. Both items previously
listed here (`main` branch protection, the GitHub Pages dual-publisher race)
were resolved by the repository owner at VERSION 15.357 and moved to
COMPLETED below.

---

## COMPLETED

| Item | Evidence |
|---|---|
| `argumentFlow.sourceRefs` normalization (Phase 2B) | **Resolved at VERSION 15.376** (Phase 2 of `docs/platform-closure-plan.md`). Contract formalized (`docs/reports/sourcerefs-contract-decision.md`); the canonical discriminated union is three shapes (same-daf object, legacy string, proven cross-daf object - `docs/reports/sourcerefs-crossdaf-schema-decision.md`), enforced by `validate_source_refs.py`. Of the original 550 defective refs: 412 mechanical repairs, 105 of 138 judgment-required repairs by textual evidence, then all 33 of the classified residue (`docs/reports/sourcerefs-blocker-classifications.json`) resolved - 2 `QUALIFIED_CROSS_DAF` migrated, 29 `ABSENT_OR_UNANCHORED` removed, and the final 2 `TIED_CANDIDATES` (`yoma-044b-l01`, `yoma-063a-l03a`) repaired in a final re-adjudication pass (PRs #368-#369) using the compound-step multi-ref shape and the step's own `speaker` field, respectively - evidence the prior five-way classification had not fully exploited. `validate_source_refs.py --strict` now reports **0 defects** across all 1,953 refs (1,620 same-daf object, 331 sound string, 2 cross-daf). The 331 string refs remain in string form permanently by decision, not by default. |
| Phase 4: final repository closure | **Resolved at VERSION 15.397** (`docs/platform-closure-plan.md`'s Phase 4, terminal record `docs/reports/platform-readiness.md`). Repository-wide status/debt inventory (`docs/reports/phase4-inventory.md`) found 0 real code-debt markers and 12 stale-documentation defects, all fixed (PR #389). Full terminal verification re-ran every Yoma/Rashi/fixture/CI gate fresh, including dispatching the exhaustive `rashi-browser-shards.yml` workflow for genuine current-commit CI-artifact evidence (renderer readiness 8/8 READY). Platform status: **READY**. |
| Phase 3: tractate-agnostic replication (all 38 acceptance rows) | **Resolved at VERSION 15.395** (`docs/platform-closure-plan.md`'s Phase 3, `docs/reports/phase3-inventory.md`'s full acceptance matrix). Step 8 closed 32/38 rows; a six-row closure campaign (PRs #383-#388) then closed the remaining 6: row 17 and row 26 by `scripts/validate_module_schema.mjs` (generic capability-aware schema validator, proves both literal-translation enabled and disabled paths); row 30 by re-exercising the `<module>`-templating worker-scope mechanism literally against the committed `demotractate` fixture; row 29 by `scripts/generate_module_docs.py` (generic status-doc generator); row 23 by `scripts/scaffold_module.py` + `scripts/test_module_scaffold.py` (module scaffolded from an empty directory, proven for both capability states); row 34 by wiring both fixture proofs into `deploy-pages.yml`'s required `build` check. Yoma's tree confirmed byte-unchanged across the entire six-PR span. No real second tractate started. |
| `argumentFlow.type` category coverage | **Resolved at VERSION 15.358** (Phase 2A of `docs/platform-closure-plan.md`). `category` is derived from `shared/argument_step_taxonomy.json`, a versioned registry mapping all 119 observed `type` values (13 original + 106 more, evidence-reviewed) to 21 discourse-function categories - never stored per step, so zero content files were touched. `validate_argument_taxonomy.py` proves 100% coverage, zero malformed values, and app.jsx/registry byte-parity. The renderer shows every step's own type name; category only supplies Hebrew/symbol where genuinely established (`ruling`->פְּסָק, `dispute`->מַחֲלוֹקֶת, `narrative`->אַגָּדָה, plus the 13 original terms). See `docs/reports/argumentflow-category-decision.md`. |
| Scaffold-fabrication remediation campaign | 0 debt entries across 0 daf; `audit_rashi_scaffold.py` clean; content allowlist empty. |
| `linkedGemaraLineIds` association layer | 0 broken, 0 cross-daf across 10,047 associations. |
| Linked-renderer cutover | VERSION 15.338 at `ef58878`; see the evidence table above. |
| `takeaway.type` normalization | **0 non-canonical values remain.** All corpus values are within the canonical set (`logical_principle`, `derivation_principle`, `legal_principle`, `conceptual`, `open_question`). The "57 sugyot carry non-canonical values" statement in `docs/yoma-perek-review.md` describes the pre-Phase-4 state and is superseded. |
| Worker queue `.worker-queue.json` (rashi-reconstruction 79b-88a) | **All 18 targets have merged reconstruction commits on `main`.** See the note below on why the derived status reads "none". |
| 61a, 67b, 68a, 68b, 70a, 71b | All six daf named in `docs/reports/rashi-lookalike-shift-audit.md` as needing reconstruction/realignment were repaired and now classify **ALIGNED** with `lineLevelSafe=true` and no recommended task type. That report's remediation instructions are historical. |
| `docs-tooling` scope gap for `modules/yoma/MODULE.md` | **Resolved at VERSION 15.340** (PR #333): the single documentation path was added to `allowedFiles`, with regression tests pinning that every corpus path stays refused. |
| Legacy renderer retirement | **Done at VERSION 15.346** by explicit operator decision. The legacy vilnaLine branch, the `?rashiAssoc` selector, and the legacy map/state were removed; `linkedGemaraLineIds` is the only association mechanism. A leftover `?rashiAssoc` value of any kind is ignored and renders linked. See `docs/reports/legacy-renderer-retirement-policy.md` (now closed). |
| 7a, 9b corrections | 7a realignment (53 entries, PR #326); 9b full reconstruction (41 entries, PR #327). |
| `main` branch protection | **Resolved at VERSION 15.357** (Phase 1 of `docs/platform-closure-plan.md`, operator-configured). Confirmed by direct API read-back of repository ruleset `19991220`: applies to `refs/heads/main`, enforcement active, PR required, 0 mandatory approving reviews (none added beyond what the owner configured), squash/merge/rebase all still allowed, required status check exactly `build`, strict/up-to-date enforcement true, force pushes and branch deletion both blocked, `current_user_can_bypass: "never"` with no bypass actors listed. Full table in the plan document's Phase 1 completion record. |
| Rashi translation-quality audit coverage (Step 6 full-corpus review) | **Resolved at VERSION 15.481.** The 8,854-entry corpus-wide translation-quality audit (distinct from scaffold remediation and from association/renderer readiness) is complete: 41 batch-review PRs plus the Step 4 pilot (200 entries) and the `rashi-yoma-009b-001` source-repair follow-up (1 entry) bring every entry to `reviewStatus: REVIEWED`, 0 `UNREVIEWED` remaining. Final disposition breakdown: 8,222 VERIFIED, 614 MINOR_EDIT, 16 SUBSTANTIVE_REPAIR, 2 RETRANSLATE, 0 DUPLICATION_OR_CONTAMINATION, 0 BLOCKED. Every batch's blind QA found 0 escalations. Full terminal record: `docs/reports/rashi-step6-full-corpus-completion-report.md`. This was real, ongoing Yoma content-quality work, distinct from and independent of the Phase 3/4 platform-closure campaign (never a Phase 4 completion criterion). |
| GitHub Pages dual-publisher race | **Resolved at VERSION 15.357** (Phase 1 of `docs/platform-closure-plan.md`, operator-configured). The Pages configuration endpoint itself remains unreadable from any session (environment proxy blocks `/repos/.../pages` unconditionally), so this is confirmed behaviorally and via live checks rather than by reading the setting's value directly: five cache-busted public checks spaced across a 9-minute window all served the identical `assets/app-15.356.js` at HTTP 200 with zero development-loader tokens, and the merge of the Phase 1 evidence PR (a real push to `main`) produced no competing `pages build and deployment` run against the merge commit. See the plan document's Phase 1 completion record for the full evidence chain, including the prior directly-observed defect this resolves (VERSION 15.352-15.353, both outcomes of the race caught live). |

### Worker queue: completed and terminal

`npm run worker:queue` derives progress from the durable history of worker
manifest snapshots at integration states reachable from `origin/main`, not
only the current manifest. It therefore reports all targets done and prints
`Queue complete.` with no actionable next target.

Independent verification shows every one of the 18 targets (79b, 80a, 80b,
81a, 81b, 82a, 82b, 83a, 83b, 84a, 84b, 85a, 85b, 86a, 86b, 87a, 87b, 88a) has
a merged reconstruction commit on `main`. The campaign is **complete**.

The queue definition remains tracked and unmodified on purpose: it is an
immutable record of what that campaign committed to. `--advance` is retired by
design, progress is never written back, and rewriting or deleting the
definition would destroy the audit trail. Each target requires its own exact
task-type/module/single-target evidence, so later unrelated manifests cannot
erase completion or cause one target to complete another.

---

## HISTORICAL (preserved, superseded sections labelled in place)

| Document | Status |
|---|---|
| `docs/reports/rashi-lookalike-shift-audit.md` | Historical. Its "needs reconstruction" / "MUST NOT run rashi-repair" instructions for 61a and 67b-71b were acted on and are complete. |
| `docs/yoma-perek-review.md` | Historical perek-by-perek review. Its non-canonical `takeaway.type` counts are superseded (now 0). |
| `docs/yoma-completion-report.md` | Historical phase record (VERSION 14.43-14.66). |
| `docs/reports/rashi-association-audit.md` | Carries a current section at the top plus the historical VERSION 15.157 introduction record. |
| `docs/reports/yoma-rashi-scaffold-audit.md` | Historical description of the scaffold gate and ratchet; debt is now zero. |
| `docs/worker-pipeline.md` readiness matrix | Historical VERSION 15.80 snapshot, labelled as such. |

---

## Standing constraints (not open items, but binding)

- **The 2 boundary entries (4b L61; 61a L64) are authorized and
  intentionally unrendered.** They are recorded in
  `modules/yoma/scripts/allowlists/rashi_boundary_authorizations.json` and
  validated by `validate_rashi_boundary_authorizations.py` (ratchet 2/2, 0
  stale, 0 duplicate, 0 unauthorized). Each is a single word at the foot
  of the page whose comment is completed on the next daf, where cross-daf
  linking is prohibited. They are **not** a defect and **not** a
  backlog item.
- **The 14 semantic findings are advisory and do not authorize content
  edits.** All 173 daf classify with zero SHIFTED, zero
  FABRICATION-SUSPECT, and zero recommended task types. The 14 remaining
  findings sit on otherwise ALIGNED (or INSUFFICIENT-ANCHORS) daf and are
  reported in full by the readiness gate every run, never suppressed. They
  become actionable only if a fresh audit promotes one.
- **Daf 24b is a benign Unicode-normalization finding, not a content
  defect.** A direct comparison against the live Sefaria API found only a
  combining-mark ordering difference (dagesh/tsere sequence) between the
  local talmud.dev-derived text and Sefaria's; the consonantal and
  vocalization content is identical. No source-text change is warranted, and
  24b source text must not be edited on the strength of this finding.
- **GitHub Pages is the authoritative beta deployment.** mysugya.com and
  Cloudways/custom-domain configuration are out of scope.

---

## Branch protection: recommended vs actual (VERSION 15.357, resolved)

**Superseded.** As of VERSION 15.341 every recommendation below was
unenforced; as of **VERSION 15.357** the repository owner configured
ruleset `19991220` and every recommendation is now enforced, confirmed by a
direct API read-back rather than inferred:

| Recommendation | State at 15.341 | State at 15.357 |
|---|---|---|
| Require a pull request before merging | Not enforced (`protected: false`) | **Enforced** (`pull_request` rule active) |
| Require status checks to pass (`build`) | Not enforced (enforcement `off`, zero contexts) | **Enforced** (`required_status_checks`, context exactly `build`) |
| Require branches up to date before merging | Not enforced | **Enforced** (`strict_required_status_checks_policy: true`) |
| Block force pushes | Not enforced | **Enforced** (`non_fast_forward` rule) |
| Restrict deletions | Not enforced | **Enforced** (`deletion` rule) |
| Restrict who can bypass | Not enforced (zero rulesets) | **Enforced** (`current_user_can_bypass: "never"`, no bypass actors) |

**Classification: COMPLETED.** This was an operator/admin action; no
repository code change was possible or made. Full ruleset detail in
`docs/platform-closure-plan.md`'s Phase 1 completion record.

## Legacy renderer retirement

**Completed at VERSION 15.346** by explicit operator decision. The legacy
renderer, its selector, and its rollback path no longer exist;
`linkedGemaraLineIds` is the only association mechanism.
`docs/reports/legacy-renderer-retirement-policy.md` is retained as the
closed historical record.

## Next tractate

**DEFERRED-ROADMAP.** All non-Yoma tractates are product roadmap, not
incomplete Yoma work. Prerequisites and gate list:
`docs/reports/next-tractate-roadmap.md`. No module may be created without
explicit operator selection.

## Cross-references

Current-status documents that point here: `README.md`, `CLAUDE.md`,
`modules/yoma/MODULE.md`, `docs/rashi-audit-backlog.md`,
`docs/reports/rashi-association-audit.md`, `docs/yoma-completion-report.md`,
`docs/yoma-perek-review.md`, `docs/worker-pipeline.md`.
