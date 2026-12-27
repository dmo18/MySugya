# MySugya - Universal Talmud Study Companion

A React-based web application for studying the Talmud with rich enrichment, literal translations, and Vilna edition reference markers.

**Current Version:** see `VERSION`  
**Status:** Beta. The app shell is production-ready and all 173 daf of Yoma and all 162 pages of Kiddushin are live. Yoma's learning notes are being re-verified from the Hebrew source, daf by daf; see `docs/STATUS.md` for how far that has reached.

---

## Quick Start

### Prerequisites

- Node.js 20+ recommended
- npm
- Python 3.6+ for validation scripts and local static serving
- Git

### Setup

```bash
# Clone the repository
git clone https://github.com/dmo18/MySugya.git
cd MySugya

# Configure git hooks, one time only
git config core.hooksPath githooks

# Install dependencies
npm ci

# Run smoke tests
npm test
```

### Run Locally

```bash
npm run serve
# Open http://localhost:4173 in your browser
```

`npm run serve` builds the production `dist/` output and serves that directory locally.

### Build for Production

```bash
python3 scripts/sync_version.py
npm run build
npm run check:deploy-html
```

Production output is written to `dist/`. Deploy `dist/` as the web root. Do not deploy the repository root as the production site, because root `index.html` is a development shell that loads Babel and React development UMD scripts.

---

## Autonomous Rabbi and source-first verification

Rabbi is MySugya's autonomous project operator inside OpenClaw. GitHub holds its public operating instructions, not credentials or private runtime state. See [`docs/source-first-autonomous-development.md`](docs/source-first-autonomous-development.md) for the source-only comparison workflow and [`docs/openclaw-rabbi-recovery.md`](docs/openclaw-rabbi-recovery.md) for sanitized rebuilding and safety-stop recovery. The [Rabbi runtime admission gate](docs/rabbi-runtime-admission.md) explains model-free quota checks, bounded scheduled starts, and the separately protected operator stop.

Offline source-only daf evidence (does not certify anything or modify content):

```bash
python3 scripts/campaign_packet.py --module yoma --daf 2a --mode source
```

## Project Structure

```text
MySugya/
  index.html                    Development app shell
  app.jsx                       React app, multi-module support
  manifest.js                   Module registry
  package.json                  Scripts and dependencies
  package-lock.json             Locked npm dependency graph
  VERSION                       Canonical repository version
  styles.css                    Universal styles
  tweaks-panel.jsx              Settings UI, generic
  daf.html                      Legacy redirect shim
  favicon.svg                   App icon
  fonts/                        Self-hosted Hebrew typefaces (OFL)
  dist/                         Production build output, generated and ignored
  .github/workflows/
    deploy-pages.yml            Build, verify, test, and deploy dist to Pages
  scripts/
    build.mjs                   Production esbuild pipeline
    build-entry.jsx             Build entry ordering
    check-deploy-html.mjs       Deploy HTML safety check
    sync_version.py             Version sync from VERSION
    build/react-shim.js         React injection for esbuild
  modules/
    yoma/                       Yoma module, 173 daf, protected content
      learning_data.js          Runtime data, generated, canonical data payload
      source_store.js           Retired transitional source store
      assets/                   Protected enrichment and layout data
      scripts/                  Build and validation tools
  tests/
    smoke/render_check.py               Production build smoke test
    unit/rashi-association.test.mjs     Rashi grouping + renderer selection unit tests
    unit/rashi-browser-shards.test.mjs  Shard slicing/merging/artifact validation unit tests
    browser/yoma-smoke.spec.js          Playwright Yoma browser smoke test
    browser/runtime-guards.spec.js      Playwright runtime guard smoke test
    browser/rashi-association.spec.js   Playwright linked-association rendering spec
    browser/daf-features.spec.js        Playwright reader feature spec
  githooks/
    pre-commit                  Version sync plus smoke tests
  shared/
    schema_map.js               Data schema contract
  docs/
    reports/open-items.md       CURRENT STATUS: classified open/paused/deferred inventory
    vilna-breaks.md             Vilna edition reference
    (plus build-process, worker-pipeline, audit, and report documents)
```

---

## Modules

### Yoma

- **Corpus Status:** Scope is fixed (173 daf, 492 sugyot). Learning content is protected and is being re-certified from the source; it is not semantically frozen until `validate_semantic_certification.py --strict` passes 492/492
- **Current App Version:** see `VERSION`
- **Daf Range:** 2a-88a, 173 daf
- **Sugyot:** 492
- **Chapters:** 8
- **Access:** `?module=yoma`, default module

### Kiddushin (in part)

- **Daf Range:** 42a-44b only, 6 pages, 17 sugyot; a sugya shows "Not yet checked" until its page has a measured record
- **Access:** `?module=kiddushin&daf=42a`
- **Details and gates:** `modules/kiddushin/MODULE.md`, `npm run validate:offline:kiddushin`

Do not hand-edit these files unless explicitly approved:

- `learning_data.js`, generated runtime data
- `source_store.js`, retired transitional source store
- `assets/`, protected enrichment and layout data

---

## Development Workflow

### Universal Rules

1. Work on a branch and merge by pull request. Never push to `main` directly: the scope and certification checks run only on pull requests.
2. Keep `VERSION` as the canonical repository version.
3. Run `python3 scripts/sync_version.py` after changing `VERSION`.
4. Run smoke tests before pushing.
5. No em dashes or en dashes in project-authored output and commits. Use plain hyphen.

### Version Sync

`VERSION` is the only human-edited global platform version source. After editing it, run:

```bash
python3 scripts/sync_version.py
```

This propagates the platform version to:

- `package.json` and `package-lock.json` - npm metadata only; not authoritative

`index.html` cache busters and `manifest.js` `dataVersion` are no longer updated by this script. Cache busters are injected at build time by `scripts/build.mjs`. `manifest.js` `dataVersion` tracks the data layer and is managed independently. It is not required to match the platform version in `VERSION`.

Do not hand-edit `package.json` or `package-lock.json` to change the version. Edit `VERSION`, then run `sync_version.py`.

---

## Validation and Testing

### Production Smoke Test

```bash
npm test
```

This builds `dist/`, serves it locally, verifies the production bundle, checks that built HTML does not contain development-only Babel or React loaders, checks the legacy redirect, checks responsive CSS guardrails, validates `manifest.js` structure (required fields including non-empty `dataVersion`), and asserts that runtime guard strings survive minification in the bundle (dataScript allowlist, module descriptor validation, globals check, HTML-entity escaping, safe anchor attributes).

### Browser Smoke Test

```bash
npm run test:browser
```

Four Playwright specs run against built `dist/`:

- `tests/browser/yoma-smoke.spec.js` - Yoma 2a rendering, Rashi, navigation, mobile overflow, dark mode.
- `tests/browser/runtime-guards.spec.js` - Landing page featured preview load, unknown module fallback, invalid daf fallback, clipboard rejection handled silently.
- `tests/browser/rashi-association.spec.js` - Rashi linked-association rendering (the only renderer): every declared `linkedGemaraLineIds` association renders under exactly its declared targets with exact text, multi-link comments appear under every target, authorized boundary entries render nowhere, and a leftover `?rashiAssoc` value of any kind (including the retired `legacy`) is ignored and still renders linked.
- `tests/browser/daf-features.spec.js` - Reader features: daf header with overview, bookmark and mark complete; sugya timeline, pip dots and bottom dock labels; shared sugya links; quiz with hidden answers; bottom line, common mistakes and related sugyot.

Node unit tests (run by `npm test`, not Playwright): `tests/unit/rashi-association.test.mjs` (grouping plus renderer selection) and `tests/unit/rashi-browser-shards.test.mjs` (shard slicing, merging, artifact validation).

### Deploy HTML Check

```bash
npm run check:deploy-html
```

Run this after `npm run build`. It fails if `dist/index.html` contains development-only loader tokens such as `text/babel`, `babel.min.js`, or React development UMD scripts.

### Yoma Module Validation

```bash
npm run validate:yoma
npm run validate:en:yoma
npm run validate:daftext:yoma
npm run validate:rashi:yoma
npm run audit:order:yoma
npm run validate:literal:yoma
npm run validate:schema:yoma
npm run validate:rashi:boundary:yoma
```

Or run from the module directory:

```bash
cd modules/yoma
python3 scripts/validate_sefaria.py
python3 scripts/validate_en.py
python3 scripts/validate_daftext.py
python3 scripts/validate_rashi.py
python3 scripts/order_audit.py
python3 scripts/validate_literal.py
python3 scripts/validate_schema_completeness.py
```

The first six gates check the Gemara source text layer (he/en/Vilna alignment). `validate_schema_completeness.py` checks a different layer: whether each sugya's enrichment JSON carries the `display`/`learning` fields that `shared/schema_map.js` declares required, not source text alignment. A sugya can pass every other gate and still fail this one if its enrichment predates the canonical display/learning schema.

---

## Deployment

The live site must serve generated `dist/`, not the source repository root. The root `index.html` is kept as a development shell and intentionally references Babel and React development scripts. `npm run build` rewrites the production HTML in `dist/index.html` to use the bundled app asset.

### GitHub Pages is the authoritative deployment

**https://dmo18.github.io/MySugya/ is the authoritative beta deployment.**
mysugya.com and its Cloudways/custom-domain configuration are intentionally
out of scope: mysugya.com may lag the current `VERSION`, and that staleness is
not a release blocker and is not repaired by repository work. Verify releases
against GitHub Pages only.

This repository includes a GitHub Actions workflow at `.github/workflows/deploy-pages.yml` that runs on pull requests, pushes to `main`, and manual dispatch. The workflow:

1. Runs `npm ci`.
2. Installs Playwright Chromium.
3. Runs `npm run build`.
4. Runs `npm run check:deploy-html`.
5. Runs `npm test`.
6. Runs `npm run test:browser`.
7. On pushes to `main`, configures Pages, uploads `dist/`, and deploys.

The workflow uses minimal permissions. Top-level `permissions: contents: read` is the default for all jobs. The deploy job uses only `pages: write`, `id-token: write`, and `deployments: write` so the OIDC Pages deploy can proceed. The Pages artifact is uploaded under `name: github-pages` and deployed with `artifact_name: github-pages`.

### Manual Hosting

For any other static host, build locally or in CI and configure the host's publish directory to `dist/`:

```bash
npm ci
python3 scripts/sync_version.py
npm run build
npm run check:deploy-html
```

If a hosting provider can only serve from the repository root, do not point it at this source tree. Use a separate deploy branch, generated artifact, or provider setting that publishes the contents of `dist/` as the site root.

---

## Literal Translation Pipeline

Extract and inject literal translations from William Davidson Edition:

```bash
npm run fetch:literal:yoma
npm run build:literal:yoma
npm run validate:literal:yoma
npm run status:literal:yoma
```

For faster literal translation fetches, split daf ranges across agents:

```bash
cd modules/yoma
python3 scripts/fetch_literal_en.py --range 2a 30b --skip-existing
python3 scripts/fetch_literal_en.py --range 31a 60b --skip-existing
```

---

## Common Tasks

### Add a Single Sugya

Yoma learning content is protected. Only modify Yoma learning assets with explicit approval or through the source-first recertification campaign. If approved, edit `modules/yoma/assets/learning/yoma/<daf>.learning.json`, rebuild, validate, sync version, and commit.

### Deploy to Production

Merge a pull request into `main`. GitHub Actions will build, test, verify deploy HTML, and deploy `dist/` to GitHub Pages if Actions are enabled for the repository.

### Check Current Status

Start with `docs/reports/open-items.md`, the single classified inventory of
everything open, paused, deferred, or operator-owned. Then, for live numbers:

```bash
cat VERSION                                    # canonical platform version
grep DATA_VERSION modules/yoma/learning_data.js # data-layer version (independent)
npm test                                       # unit + smoke suite
npm run test:browser                           # four Playwright specs
npm run validate:offline:yoma                  # all offline Yoma gates
npm run audit:rashi-association:yoma -- --exhaustive-corpus  # 0 broken / 0 cross-daf
npm run audit:rashi:semantic:yoma              # advisory semantic report
npm run validate:rashi:boundary:yoma           # boundary authorization registry
npm run audit:rashi-renderer-readiness:yoma    # 8-condition renderer readiness gate
```

### Verify a Deployment

GitHub Pages is the authoritative beta deployment. After a merge to `main`,
confirm the live bundle matches the merged `VERSION`:

```bash
curl -s "https://dmo18.github.io/MySugya/?cb=$(date +%s)" | grep -o 'app-[0-9.]*\.js'
```

### Rashi Rendering

Rashi comments are attached to Gemara/Mishnah lines solely through
`linkedGemaraLineIds`. The legacy vilnaLine-coincidence renderer and the
`?rashiAssoc` selector were removed at VERSION 15.346; there is no renderer
selection and no rollback path.

---

## Documentation

- **docs/platform-closure-plan.md** - **The plan for finishing the platform**: production publishing and repository protection, the argumentFlow/sourceRefs schema contracts, tractate-agnostic replication, and final closure
- **docs/reports/legacy-renderer-retirement-policy.md** - Closed: the record of how the legacy Rashi renderer was retired
- **docs/reports/next-tractate-roadmap.md** - Prerequisites for the next tractate (roadmap, not outstanding work)
- **docs/reports/open-items.md** - **Current status**: one classified inventory of everything open, paused, deferred, historical, or operator-owned. Start here.
- **CLAUDE.md** - Complete maintainer guide, universal rules, module system
- **SOURCES.md** - Source attribution and technology stack
- **docs/vilna-breaks.md** - Vilna edition line reference
- **modules/yoma/MODULE.md** - Yoma-specific freeze status and validators
- **modules/kiddushin/MODULE.md** - Kiddushin scope, status and gates

---

## Source Attribution

### Talmud Text

- **Hebrew and English:** William Davidson digital edition of the Koren Noé Talmud, with commentary by Rabbi Adin Even-Israel Steinsaltz, copyright Koren Publishers Jerusalem, via Sefaria, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (non-commercial use only)
- **Vowels:** Dicta: The Israel Center for Text Analysis
- **Printed page, Rashi and Tosafot:** Vilna edition, Romm, 1880-1886, via talmud.dev, which names HebrewBooks.org as its source

The text is divided into topics and printed lines, and some Hebrew and English lines are corrected. The credits readers see are in `about.html`, linked from every page.

### Technologies

- **Development shell:** React and ReactDOM development UMD plus Babel standalone from CDN
- **Production build:** esbuild bundles npm `react`, npm `react-dom`, `tweaks-panel.jsx`, and `app.jsx` into `dist/assets/app-<version>.js`
- **Local server:** Python HTTP server from the standard library
- **Browser tests:** Playwright Chromium

See `SOURCES.md` for full attribution.

---

## Troubleshooting

### Pre-commit hook not running?

```bash
git config core.hooksPath githooks
ls -la githooks/pre-commit
```

### Version mismatch?

```bash
cat VERSION
python3 scripts/sync_version.py
```

### Smoke tests failing?

```bash
npm test
```

### Browser smoke test failing locally?

```bash
npx playwright install --with-deps chromium
npm run test:browser
```

### Validation failing?

```bash
cd modules/yoma
python3 scripts/validate_sefaria.py
```

---

## License and Attribution

Copyright (c) dmo18. All rights reserved. The MySugya application code, tooling, and authored learning content may not be copied, modified, or redistributed without the owner's written permission.

This notice covers only the project's own work. The source texts below keep their own terms.

The Babylonian Talmud, Vilna edition, and Rashi commentary are public domain. The William Davidson edition (English translation and vowelized Hebrew) is copyright Koren Publishers Jerusalem and is used under CC BY-NC 4.0, which requires the credits in `about.html` and bars commercial use.

See `SOURCES.md` for complete attribution.

---

## Version History

- See git log for detailed change history
