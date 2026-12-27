import { build } from 'esbuild';
import { cp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { existsSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { splitModule } from './split_module_data.mjs';

const root = new URL('..', import.meta.url).pathname;
const require = createRequire(import.meta.url);
const { listModules, resolveModule } = require('../shared/module_resolver.js');

// --module <key>: build only modules/<key> instead of the whole modules/
// tree. Repeat it to build a named set (the deploy workflow names every
// published tractate). --out <path>: write output to an isolated directory instead of the
// default production dist/. --search-root <path> (or the
// MYSUGYA_MODULE_SEARCH_ROOT env var, same convention worker_pipeline.py
// established in Phase 3 Step 3A): resolve --module's descriptor from a
// directory other than modules/ - the only way to build a module (e.g.
// the Phase 3 Step 5 fixture) that intentionally lives outside modules/
// so the modules/*/module.json glob never discovers it. Only legal
// together with --module; there is no "search every module under an
// alternate root" mode. A module whose module.json declares
// publishable:false may never build into the default dist/ path (see the
// publishable-flag guard below) - this is the defense-in-depth backstop
// that keeps a non-publishable (e.g. synthetic fixture) module from ever
// landing where GitHub Pages deploys from, in addition to the fixture's
// own planned location outside modules/ entirely.
function parseArgs(argv) {
  const args = { modules: [], out: null, searchRoot: null };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--module') args.modules.push(argv[++i]);
    else if (arg.startsWith('--module=')) args.modules.push(arg.slice('--module='.length));
    else if (arg === '--out') args.out = argv[++i];
    else if (arg.startsWith('--out=')) args.out = arg.slice('--out='.length);
    else if (arg === '--search-root') args.searchRoot = argv[++i];
    else if (arg.startsWith('--search-root=')) args.searchRoot = arg.slice('--search-root='.length);
  }
  if (args.modules.some((key) => !key)) throw new Error('build.mjs: --module needs a module key');
  args.modules = [...new Set(args.modules)];
  return args;
}

const cli = parseArgs(process.argv.slice(2));
const searchRootRaw = cli.searchRoot ?? process.env.MYSUGYA_MODULE_SEARCH_ROOT ?? null;
if (searchRootRaw && cli.modules.length !== 1) {
  throw new Error('build.mjs: --search-root is only legal together with exactly one --module - there is no "search every module under an alternate root" mode.');
}
const searchRootAbs = searchRootRaw ? resolve(process.cwd(), searchRootRaw) : null;
const defaultDist = join(root, 'dist');
const dist = cli.out ? resolve(process.cwd(), cli.out) : defaultDist;
const isDefaultDist = resolve(dist) === resolve(defaultDist);

if (resolve(dist) === resolve(root)) {
  throw new Error(`build.mjs: --out must not resolve to the repository root (${root})`);
}

const version = (await readFile(join(root, 'VERSION'), 'utf8')).trim();
const appPath = resolve(root, 'app.jsx');
const dataScriptPattern = /^modules\/[a-z0-9_-]+\/learning_data\.js$/;

function validateManifestDataScripts(source) {
  const matches = [...source.matchAll(/dataScript\s*:\s*"([^"]+)"/g)];
  if (!matches.length) {
    throw new Error('manifest.js does not declare any module dataScript values');
  }
  for (const match of matches) {
    const dataScript = match[1];
    if (!dataScriptPattern.test(dataScript)) {
      throw new Error(`manifest.js has unsafe module dataScript path: ${dataScript}`);
    }
  }
}

validateManifestDataScripts(await readFile(join(root, 'manifest.js'), 'utf8'));

// A tractate that is added page by page (modules/<id>/assets/pages/) is not
// built before its first finished page is there: it has nothing to show yet.
const withoutPages = searchRootAbs ? [] : listModules(root).filter((key) => {
  const pages = join(root, 'modules', key, 'assets', 'pages');
  return existsSync(pages) && !readdirSync(pages).some((name) => name.endsWith('.json'));
});
for (const key of withoutPages) console.log(`build.mjs: ${key} has no page yet, not built`);

if (cli.modules.length && cli.modules.every((key) => withoutPages.includes(key))) {
  throw new Error(`build.mjs: nothing to build, no page yet in ${cli.modules.join(', ')}`);
}

const selected = [];
if (cli.modules.length) {
  for (const key of cli.modules) {
    if (withoutPages.includes(key)) continue;
    const descriptor = resolveModule(key, root, searchRootAbs ?? undefined);
    if (descriptor.publishable === false && isDefaultDist) {
      throw new Error(
        `build.mjs: module ${JSON.stringify(key)} has publishable=false in its module.json ` +
        `- refusing to build it into the default production dist/ directory. Pass --out <path> to ` +
        `build it to an isolated, non-production output directory instead.`
      );
    }
    selected.push({
      key,
      descriptor,
      physicalDir: searchRootAbs ? join(searchRootAbs, key) : join(root, 'modules', key),
    });
  }
} else {
  const nonPublishable = listModules(root).filter(
    (key) => resolveModule(key, root).publishable === false
  );
  if (nonPublishable.length && isDefaultDist) {
    throw new Error(
      `build.mjs: refusing an unqualified build - non-publishable module(s) present under ` +
      `modules/: ${nonPublishable.join(', ')}. Pass --module <key> to build a single module, or ` +
      `--out <path> to build all modules to an isolated (non-production) output directory.`
    );
  }
}

await rm(dist, { recursive: true, force: true });
await mkdir(dist, { recursive: true });

const bundleName = `assets/app-${version}.js`;
await mkdir(join(dist, 'assets'), { recursive: true });

const homeLinkPlugin = {
  name: 'home-link',
  setup(build) {
    build.onLoad({ filter: /app\.jsx$/ }, async (args) => {
      let contents = await readFile(args.path, 'utf8');
      if (resolve(args.path) === appPath) {
        let before = contents;
        // Replace only the first brand div (Chrome component) with a home-link anchor.
        // LandingPage has an identical div that intentionally stays as a div.
        contents = contents.replace(
          /<div className="brand">([\s\S]*?)<\/div>/,
          (_, inner) => `<a className="brand" href="./" title="Back to index" aria-label="Back to index" style={{ color: "inherit", textDecoration: "none" }}>${inner}</a>`
        );
        if (contents === before) {
          throw new Error('homeLinkPlugin: brand div not found in app.jsx - check for source drift');
        }
      }
      return { contents, loader: 'jsx' };
    });
  },
};

await build({
  entryPoints: [join(root, 'scripts/build-entry.jsx')],
  bundle: true,
  minify: true,
  sourcemap: true,
  format: 'iife',
  outfile: join(dist, bundleName),
  inject: [join(root, 'scripts/build/react-shim.js')],
  jsx: 'transform',
  target: ['es2019'],
  logLevel: 'info',
  plugins: [homeLinkPlugin],
  define: { '__MYSUGYA_PLATFORM_VERSION__': JSON.stringify(version) },
});

for (const file of ['styles.css', 'favicon.svg', 'daf.html', 'about.html']) {
  await cp(join(root, file), join(dist, file));
}
// Self-hosted Hebrew typefaces (Frank Ruhl Libre for the Gemara, Noto Rashi
// Hebrew for Rashi script). styles.css loads them by relative URL, so the
// page never depends on a third-party font host.
await cp(join(root, 'fonts'), join(dist, 'fonts'), { recursive: true });
if (searchRootAbs) {
  // An isolated build of a module resolved outside modules/ (the Step 5/6
  // fixture) can never appear in the real, committed manifest.js - that
  // file is never touched. Without SOME manifest entry naming it, the
  // app shell's `?module=` lookup (app.jsx's MYSUGYA_MANIFEST.find) would
  // fall through to the landing page, making an isolated fixture build
  // unrenderable and therefore untestable. Synthesize a manifest.js
  // containing only this one module's entry, from fields already present
  // on its own resolved (and independently validated) descriptor - not
  // hand-maintained, not written to the real manifest.js, and never
  // reachable unless --search-root is explicitly passed.
  const { descriptor: selectedDescriptor, physicalDir } = selected[0];
  const learningDataText = await readFile(join(physicalDir, 'learning_data.js'), 'utf8');
  const dataVersionMatch = learningDataText.match(/const DATA_VERSION = "([^"]+)"/);
  const isolatedManifest = `const MYSUGYA_MANIFEST = ${JSON.stringify([{
    id: selectedDescriptor.key,
    title: selectedDescriptor.displayNameEn,
    title_he: selectedDescriptor.displayNameHe ?? '',
    seder: selectedDescriptor.seder ?? '',
    dafRange: selectedDescriptor.dafRange,
    totalDaf: selectedDescriptor.totalDaf,
    dataScript: `modules/${selectedDescriptor.key}/learning_data.js`,
    dataVersion: dataVersionMatch ? dataVersionMatch[1] : '1.0',
  }], null, 2)};\n`;
  await writeFile(join(dist, 'manifest.js'), isolatedManifest);
} else {
  await cp(join(root, 'manifest.js'), join(dist, 'manifest.js'));
}
await mkdir(join(dist, 'shared'), { recursive: true });
await cp(join(root, 'shared/rashi_association.js'), join(dist, 'shared/rashi_association.js'));
await cp(join(root, 'shared/printed_line_kinds.js'), join(dist, 'shared/printed_line_kinds.js'));
// Field descriptions for the raw data view (?view=data), fetched only there.
await cp(join(root, 'shared/schema_map.js'), join(dist, 'shared/schema_map.js'));
if (selected.length) {
  for (const { key, physicalDir } of selected) {
    await cp(physicalDir, join(dist, 'modules', key), { recursive: true });
  }
} else {
  await cp(join(root, 'modules'), join(dist, 'modules'), { recursive: true });
  for (const key of withoutPages) await rm(join(dist, 'modules', key), { recursive: true, force: true });
}

// Sugya images. modules/<id>/assets/images/images.json lists, by sugya id,
// { file, alt, width, height, approved }. Only entries with approved: true are
// built into the page (TRACTATE_META.sugyaImages), each with a cache key from
// the picture's own bytes. The list is kept out of the learning files, so
// adding a picture never touches certified text. A malformed entry or a
// missing picture fails the build. A module without the list has no images.
async function sugyaImages(key, dataText) {
  const dir = join(dist, 'modules', key, 'assets', 'images');
  let listed;
  try { listed = JSON.parse(await readFile(join(dir, 'images.json'), 'utf8')); } catch (e) {
    if (e.code === 'ENOENT') return {};
    throw new Error(`build.mjs: modules/${key}/assets/images/images.json is not valid JSON: ${e.message}`);
  }
  const out = {};
  for (const [id, img] of Object.entries(listed)) {
    const bad = why => { throw new Error(`build.mjs: image for ${key} ${id}: ${why}`); };
    if (!/^[a-z0-9-]+$/.test(id) || !dataText.includes(`"${id}"`)) bad('no such sugya');
    if (!img || !/^[a-z0-9-]+\.(webp|png|jpg)$/.test(img.file || '')) bad('file must be a plain .webp, .png or .jpg name');
    if (typeof img.alt !== 'string' || !img.alt.trim()) bad('alt text is missing');
    if (![img.width, img.height].every(n => Number.isInteger(n) && n > 0)) bad('width and height must be whole numbers');
    if (img.approved !== true) continue;
    let bytes;
    try { bytes = await readFile(join(dir, img.file)); } catch { bad(`${img.file} is missing`); }
    out[id] = { file: img.file, alt: img.alt, width: img.width, height: img.height, v: contentHash(bytes) };
  }
  return out;
}

// Checked-content list. In dist/ only, append to each module's data file the
// ids of the sugyot whose certification computes as CERTIFIED right now
// (TRACTATE_META.checkedSugyot). The app labels every other sugya "Not yet
// checked". It is computed here, at build time, and never committed, so no
// review transition can leave a committed file stale. A module with no
// certification data gets an empty list: everything is labelled unchecked.
// Runs before the cache-key step so the data hash covers the list.
{
  const { readdir } = await import('node:fs/promises');
  const { spawnSync } = await import('node:child_process');
  const builtModules = await readdir(join(dist, 'modules')).catch(() => []);
  for (const key of builtModules) {
    const dataPath = join(dist, 'modules', key, 'learning_data.js');
    let dataText;
    try { dataText = await readFile(dataPath, 'utf8'); } catch { continue; }
    let checked = [];
    const hasRegistry = await readFile(
      join(root, 'docs', 'reports', 'data', `${key}-semantic-certifications.json`), 'utf8'
    ).then(() => true, () => false);
    if (hasRegistry) {
      const r = spawnSync('python3',
        ['scripts/measured_cert.py', 'list-checked', '--module', key],
        { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
      if (r.status !== 0) {
        throw new Error(`build.mjs: could not compute the checked-sugya list for ${key}:\n${r.stdout}\n${r.stderr}`);
      }
      checked = JSON.parse(r.stdout.trim().split('\n').pop());
      if (!Array.isArray(checked) || !checked.every(x => typeof x === 'string')) {
        throw new Error(`build.mjs: malformed checked-sugya list for ${key}`);
      }
    }
    // English lines with an open serious doubt (owner decision 2026-12-27: label
    // them, hide nothing). Computed like the checked list, so it is never stale.
    const d = spawnSync('python3', ['scripts/english_doubts.py', 'list', '--module', key], { cwd: root, encoding: 'utf8' });
    if (hasRegistry && d.status !== 0) throw new Error(`build.mjs: could not list the English doubts of ${key}:\n${d.stderr}`);
    const doubts = hasRegistry ? JSON.parse(d.stdout) : [];
    await writeFile(dataPath,
      dataText.replace(/\s*$/, '\n') +
      `TRACTATE_META.checkedSugyot = ${JSON.stringify(checked)};  // computed at build time: CERTIFIED in the registry and on a MEASURED page\n` +
      `TRACTATE_META.englishDoubts = ${JSON.stringify(doubts)};  // computed at build time by scripts/english_doubts.py\n` +
      `TRACTATE_META.sugyaImages = ${JSON.stringify(await sugyaImages(key, dataText))};  // approved images only, from assets/images/images.json\n`);
  }
}

// Cache keys for data and styles. The app loads each module's data as
// `<dataScript>?v=<dataVersion>`, but dataVersion is a hand-managed label
// that content PRs do not bump, so browsers and the Pages CDN could keep
// serving an old learning_data.js after new content merged. In dist/ only,
// append a short content hash of the built data file to every manifest
// dataVersion, so the cache key changes exactly when the data changes. The
// committed manifest.js keeps its human label untouched.
function contentHash(text) {
  return createHash('sha256').update(text).digest('hex').slice(0, 10);
}
{
  const distManifestPath = join(dist, 'manifest.js');
  const manifestText = await readFile(distManifestPath, 'utf8');
  const entryRe = /dataScript(\s*["']?\s*:\s*)"([^"]+)"(\s*,\s*["']?dataVersion["']?\s*:\s*)"([^"]+)"/g;
  let stamped = 0;
  const pending = [];
  for (const m of manifestText.matchAll(entryRe)) pending.push(m);
  let out = manifestText;
  for (const m of pending) {
    const [whole, sep1, dataScript, sep2, label] = m;
    if (!dataScriptPattern.test(dataScript)) {
      throw new Error(`build.mjs: unsafe dataScript in built manifest: ${dataScript}`);
    }
    let dataText;
    try {
      dataText = await readFile(join(dist, dataScript), 'utf8');
    } catch {
      continue; // module not part of this build (e.g. --module selection)
    }
    const baseLabel = label.replace(/\+[0-9a-f]{10}$/, '');
    // One file per daf for the reader (scripts/split_module_data.mjs). It runs
    // here, after the checked list and the images were added, so both forms hold
    // the same labels; `split` tells the app that the parts exist.
    const split = await splitModule(join(dist, dirname(dataScript)));
    const replacement = `dataScript${sep1}"${dataScript}"${sep2}"${baseLabel}+${contentHash(dataText)}", split: "${split}"`;
    out = out.replace(whole, replacement);
    stamped++;
  }
  if (!stamped) {
    throw new Error('build.mjs: no manifest dataVersion was stamped with a data content hash');
  }
  await writeFile(distManifestPath, out);
}
const stylesKey = contentHash(await readFile(join(dist, 'styles.css'), 'utf8'));

let html = await readFile(join(root, 'index.html'), 'utf8');
html = html
  .replace(/href="styles\.css(?:\?v=[^"]*)?"/g, `href="styles.css?v=${stylesKey}"`)
  .replace(/manifest\.js(?:\?v=[^"]*)?/g, `manifest.js?v=${version}`)
  .replace(/\n\s*<script src="https:\/\/unpkg\.com\/react[^\n]+<\/script>/g, '')
  .replace(/\n\s*<script src="https:\/\/unpkg\.com\/react-dom[^\n]+<\/script>/g, '')
  .replace(/\n\s*<script src="https:\/\/unpkg\.com\/@babel[^\n]+<\/script>/g, '')
  .replace(/shared\/rashi_association\.js(?:\?v=[^"]*)?/g, `shared/rashi_association.js?v=${version}`)
  .replace(/shared\/printed_line_kinds\.js(?:\?v=[^"]*)?/g, `shared/printed_line_kinds.js?v=${version}`)
  .replace(/\n\s*<script type="text\/babel" src="tweaks-panel\.jsx(?:\?v=[^"]+)?"><\/script>/g, '')
  .replace(/\n\s*<script type="text\/babel" src="shared\/(?:raw_data_view|daf_picker)\.jsx(?:\?v=[^"]+)?"><\/script>/g, '')
  .replace(/\n\s*<script type="text\/babel" src="app\.jsx(?:\?v=[^"]+)?"><\/script>/g, `\n  <script src="${bundleName}"></script>`);

await writeFile(join(dist, 'index.html'), html);
const distLabel = isDefaultDist ? 'dist/' : dist;
const moduleLabel = selected.length ? ` (module: ${selected.map((m) => m.key).join(', ')})` : '';
console.log(`Built static site in ${distLabel} with ${bundleName}${moduleLabel}`);
