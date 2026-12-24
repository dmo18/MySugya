// The app's copy of the reader is complete and carries nothing it should not.
import { readFile, readdir, stat } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const www = fileURLToPath(new URL('./www', import.meta.url));
const problems = [];
const json = async (...p) => JSON.parse(await readFile(join(www, ...p), 'utf8'));

let pages = 0;
const manifest = await readFile(join(www, 'manifest.js'), 'utf8');
for (const mod of await readdir(join(www, 'modules'))) {
  const index = await json('modules', mod, 'index.json');
  const entry = manifest.slice(manifest.indexOf(`"${mod}"`));
  if (!/split: "[0-9a-f]+"/.test(entry.split('dafRange')[1] || '')) problems.push(`${mod}: the manifest does not point at the separate page files`);
  for (const [daf, want] of Object.entries(index.dapim)) {
    const part = await json('modules', mod, 'daf', `${daf}.json`).catch(() => null);
    if (!part || part.v !== want.v || !part.content) problems.push(`${mod} ${daf}: page file missing or from another version`);
    for (const layer of ['talmuddev', 'tosafot']) {
      await stat(join(www, 'modules', mod, 'assets', layer, `${daf}.json`)).catch(() => problems.push(`${mod} ${daf}: no ${layer} file`));
    }
    pages++;
  }
  for (const [id, img] of Object.entries(index.meta.sugyaImages || {})) {
    await stat(join(www, 'modules', mod, 'assets', 'images', img.file)).catch(() => problems.push(`${id}: picture ${img.file} is missing`));
  }
}
if (!pages) problems.push('no pages at all');

for (const file of await readdir(www, { recursive: true })) {
  if (/learning_data|source_store|\.learning\.json|\.map$|\.py$|\.md$/.test(file)) problems.push(`working file in the app: ${file}`);
}
for (const page of ['index.html', 'about.html']) {
  const html = await readFile(join(www, page), 'utf8');
  if (!html.includes('<script src="native.js">')) problems.push(`${page}: native.js is not loaded`);
  if (/<(script|link)[^>]+(src|href)="https?:/.test(html)) problems.push(`${page}: loads something from the internet`);
}

if (problems.length) {
  console.error(problems.join('\n'));
  process.exit(1);
}
console.log(`android-app/www is complete: ${pages} pages, all stored in the app.`);
