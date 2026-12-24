// Builds the reader that ships inside the Android app: the same site the
// website publishes (same script, same tractate list), minus everything the
// reader never asks for, plus the bridge to the phone (native.js).
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { cp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = fileURLToPath(new URL('.', import.meta.url));
const root = join(here, '..');
const www = join(here, 'www');
const full = join(here, 'www-full');

// The tractates are the ones the website publishes: read them from build:site.
const buildSite = JSON.parse(await readFile(join(root, 'package.json'), 'utf8')).scripts['build:site'];
const modules = [...buildSite.matchAll(/--module (\S+)/g)].map((m) => m[1]);
if (!modules.length) throw new Error('build-www: no --module in the build:site script');

// Nothing is copied unless it is named here, so a new working file in a
// module folder can never end up in the app by accident.
const SHELL = ['index.html', 'about.html', 'manifest.js', 'styles.css', 'favicon.svg', 'fonts', 'assets', 'shared'];
const PER_MODULE = ['index.json', 'words.json', 'daf', 'assets/talmuddev', 'assets/tosafot', 'assets/images'];

await rm(www, { recursive: true, force: true });
await rm(full, { recursive: true, force: true });
try {
  execFileSync(process.execPath, ['scripts/build.mjs', ...modules.flatMap((m) => ['--module', m]), '--out', full],
    { cwd: root, stdio: 'inherit' });
  for (const name of SHELL) await cp(join(full, name), join(www, name), { recursive: true, filter: (p) => !p.endsWith('.map') });
  for (const mod of await readdir(join(full, 'modules'))) {
    for (const name of PER_MODULE) {
      const from = join(full, 'modules', mod, name);
      if (existsSync(from)) await cp(from, join(www, 'modules', mod, name), { recursive: true });
      else if (name !== 'assets/images') throw new Error(`build-www: ${mod} has no ${name}`);
    }
  }
} finally {
  await rm(full, { recursive: true, force: true });
}

await build({ entryPoints: [join(here, 'native.js')], bundle: true, minify: true, format: 'iife', target: ['es2019'], outfile: join(www, 'native.js') });
for (const page of ['index.html', 'about.html']) {
  const path = join(www, page);
  const html = await readFile(path, 'utf8');
  const out = html.replace('</head>', '  <script src="native.js"></script>\n</head>');
  if (out === html) throw new Error(`build-www: no </head> in ${page}`);
  await writeFile(path, out);
}
console.log('Built android-app/www');
