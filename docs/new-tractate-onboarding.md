# New tractate/module onboarding checklist

How to bring a second masechta into MySugya without repeating the Yoma
pilot's failures. Content work on the new module may not begin until
every checklist item is done. The build pipeline itself (source store,
daftexts, Vilna breaks, enrichment) is documented in
docs/tractate-build-process.md; this checklist covers the SAFETY layer.

**Prerequisite this checklist relies on**: items 3 and 5 below assume the
shared worker/validator tooling actually generalizes per module. Phase 3
of `docs/platform-closure-plan.md` (see `docs/reports/phase3-inventory.md`
for the full, evidence-backed status) is **complete: all 38
acceptance-matrix rows pass** as of VERSION 15.395. `worker_pipeline.py`,
the worker task-type registry, all 5 Rashi renderer/shard tools, the
generic capability-aware validator, the generic docs generator, and the
generic scaffold-from-empty tool are all genuinely module-aware, not
cosmetic, and a synthetic fixture module is proven to resolve, validate,
build, and render correctly through that generic tooling in complete
isolation from Yoma - both as an existing committed fixture and scaffolded
from nothing. This checklist may now be followed once step 0 below (module
descriptor creation) and the standing operator-selection requirement are
met - it is no longer gated on any remaining Phase 3 work.

## 0. Module descriptor and generic tooling (new, Phase 3)

- [ ] create `modules/<id>/module.json` per
      `docs/reports/module-descriptor-contract.md`'s schema, or scaffold a
      throwaway one with `python3 scripts/scaffold_module.py --key <id>
      --search-root <path>` to see the shape before hand-authoring the real
      one under `modules/<id>/`
- [ ] confirm it resolves cleanly: `python3 scripts/module_resolver.py <id>`
      (Python) and the equivalent JS resolver
- [ ] confirm it passes generic schema/capability validation once content
      exists: `node scripts/validate_module_schema.mjs --module <id>`
- [ ] add the corresponding `modules/<id>/learning_data.js` entry to root
      `manifest.js` (a separate, narrower, browser-runtime contract - see
      `docs/reports/module-descriptor-contract.md` for why the two are not
      merged)

## 1. Data source inventory

- [ ] Sefaria refs and talmud.dev cache fetched for every daf
- [ ] source_store.js populated verbatim (he/en untouched)
- [ ] daf topic lines in `DAF_INDEX` written and blind-checked against the
      printed Hebrew, and recorded in `verification/<id>/daf_topics.json`
      (`docs/daf-topic-lines.md`; `npm run validate:daf-topics` fails for every
      published module without the record)
- [ ] raw Rashi line counts recorded per daf (they become gate baselines)
- [ ] every printed Gemara and Rashi line compared with scans of the Vilna
      page, and confirmed errors fixed, before any page is measured
      (`docs/printed-page-check.md`)

## 2. Schema mapping

- [ ] enrichment JSON follows shared/schema_map.js; any new field goes
      through a schema change (docs-tooling PR) FIRST
- [ ] run the corpus path walk (see scripts/worker_schema_scope.json
      generation) and extend the inventory with any module-specific paths
- [ ] classify every new path (immutable / manifest-editable / judgment-required /
      flag-only / generated-only / deprecated) and assign an owning task
      type; `npm run worker:schema-matrix` must pass
- [ ] argumentFlow: author `type` values freely (the specific discourse
      move); any value not already in shared/argument_step_taxonomy.json's
      typeToCategory needs one registry entry (definition, inclusion/
      exclusion criteria, real evidence-based category, Hebrew only if
      genuinely established) before validate_argument_taxonomy.py passes.
      See docs/reports/argumentflow-category-decision.md.
- [ ] sourceRefs: author the canonical object form from the start
      ({ sourceType, lineId, vilnaLine, note? }), never the legacy string
      form, which exists only as Yoma's historical accommodation. See
      docs/reports/sourcerefs-contract-decision.md.

## 3. Validator adaptation

- [ ] port the module validators (sefaria, en, daftext, rashi structural,
      content, links, repetition, literal, order, schema completeness)
      with module-correct paths and id prefixes
- [ ] wire them into an offline chain and into CI BEFORE any content PR
- [ ] pre-commit hook covers the new module's data paths

## 4. Generated file policy

- [ ] learning_data.js equivalent is generated-only from day one
- [ ] freshness check (regenerate + byte-compare + restore) wired into
      the chain, hook, and CI

## 5. Manifests and task types

- [ ] registry entries reuse the existing task types with module-correct
      allowedFiles (the <daf> patterns and module paths)
- [ ] worker:manifest/preflight/packet/prompt/verify run green in
      --dry-run against the new module

## 6. Baseline allowlists

- [ ] start EMPTY; a new module has no tolerated defects
- [ ] if migration imports known-bad legacy content, document each
      violation in the module backlog and load it as a ratchet baseline
      in the same PR that documents it (RASHI_ALLOWLIST_RESTRUCTURE=1,
      docs-tooling only); the list may only shrink afterwards

## 7. Required first dry runs (no content edits)

- [ ] one repair-type manifest, one reconstruction-type, one audit-only,
      one docs-tooling: manifest + preflight + packet + prompt all green
- [ ] negative tests: illegal field edit, cross-daf edit, allowlist
      growth, workflow edit in a content manifest - all must fail with
      exact pointers

## 8. Branch protection

- [ ] required check `build` (containing the module's offline gates and
      both scope checks), PR-required, up-to-date-required, force pushes
      blocked - configured by an admin before the first worker pass

## 9. First worker task

- [ ] choose the smallest, most mechanical, fully gate-covered task
      (single daf, repair-type, machine-checkable completion)
- [ ] generate the prompt with worker:prompt; never hand-write it
- [ ] one daf per PR until two consecutive green passes; then at most
      the type's maxBatch

## 10. Ongoing discipline

- [ ] write with the common terms of `docs/terminology.md` from the first
      draft (korban pesach, not "Paschal offering"); `npm run
      lint:terminology` covers every module by itself and a new module has
      no allowance in `scripts/baselines/terminology_debt.json`

- [ ] every defect found later: document in the module backlog first,
      allowlist as ratchet baseline second, repair in its own scoped
      pass third; remove entries as the validator reports them stale
- [ ] regenerate reference docs (`npm run worker:docs`) after any
      registry/inventory change
- [ ] declare the module frozen only per CLAUDE.md's freeze definition
