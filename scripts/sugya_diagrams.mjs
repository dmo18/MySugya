#!/usr/bin/env node
// Draws the sugya diagrams in scripts/diagrams/<module>.mjs and lists them in
// modules/<id>/assets/images/images.json (see "Sugya images" in CLAUDE.md).
//
//   node scripts/sugya_diagrams.mjs --build [sugya id ...]   draw (all, or the named ones)
//   node scripts/sugya_diagrams.mjs --approve <checker> <sugya id ...>
//                                               after a blind check against the Hebrew
//   node scripts/sugya_diagrams.mjs --check                  offline gate, no browser
//
// --build refuses a drawing whose text leaves the canvas or touches other text.
// Each entry records a digest of its drawing and of the sugya's Hebrew. --check
// fails when either changed since the picture was made, so a picture is always
// looked at again after its source or its drawing changes. A picture reaches the
// site only when approved; drawing it again after a change takes that away.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import { svg } from './diagrams/kit.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const digest = s => createHash('sha256').update(s).digest('hex').slice(0, 16);
const modules = readdirSync(join(root, 'scripts/diagrams')).filter(f => f !== 'kit.mjs' && f.endsWith('.mjs')).map(f => f.slice(0, -4)).sort();

function hebrewBySugya(module) {
  const box = vm.createContext({ window: {} });
  vm.runInContext(readFileSync(join(root, 'modules', module, 'learning_data.js'), 'utf8') + '\n;globalThis.__daf = DAF_CONTENT;', box);
  const out = {};
  // Letters only, so a moved line break is not a change of text.
  for (const daf of Object.values(box.__daf)) for (const s of daf.sugyot) out[s.id] = s.lines.map(l => l.he.replace(/\s+/g, ' ')).join('\n');
  return out;
}

const args = process.argv.slice(2);
const mode = args.shift();
const checker = mode === '--approve' ? args.shift() : null;
if (!['--build', '--check', '--approve'].includes(mode) || (mode === '--approve' && (!checker || !args.length))) {
  console.error('usage: sugya_diagrams.mjs --build [id ...] | --approve <checker> <id ...> | --check');
  process.exit(2);
}

const problems = [];
let page, browser, count = 0;
if (mode === '--build') {
  const { chromium } = await import('playwright');
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
  page = await browser.newPage({ viewport: { width: 1200, height: 800 } });
}

// Runs in the page: text off the canvas, or two texts touching.
const layoutProblems = () => {
  const t = [...document.querySelectorAll('text')].map(e => ({ s: e.textContent, b: e.getBoundingClientRect() }));
  const bad = t.filter(({ b }) => b.left < 20 || b.right > 1180 || b.top < 4 || b.bottom > 796).map(({ s }) => `off the canvas: ${s}`);
  t.forEach((p, i) => t.slice(i + 1).forEach(q => {
    const w = Math.min(p.b.right, q.b.right) - Math.max(p.b.left, q.b.left), h = Math.min(p.b.bottom, q.b.bottom) - Math.max(p.b.top, q.b.top);
    if (w > 0 && h > 8) bad.push(`touching: ${p.s} / ${q.s}`);
  }));
  return bad;
};

for (const module of modules) {
  const drawings = (await import(`./diagrams/${module}.mjs`)).default;
  const hebrew = hebrewBySugya(module);
  const dir = join(root, 'modules', module, 'assets/images'), listPath = join(dir, 'images.json');
  const list = existsSync(listPath) ? JSON.parse(readFileSync(listPath, 'utf8')) : {};
  for (const [id, { alt, draw }] of Object.entries(drawings)) {
    const body = svg(draw()), file = `${id}.webp`, bad = why => problems.push(`${id}: ${why}`);
    if (!hebrew[id]) { bad('no such sugya'); continue; }
    const drawn = digest(body + '\n' + alt), source = digest(hebrew[id]);
    count++;
    if (mode !== '--build') {
      const e = list[id];
      if (!e) bad('drawn but not listed; run --build');
      else {
        if (e.drawing !== drawn || e.alt !== alt) bad('the drawing changed after the picture was made; run --build and look at it');
        if (e.hebrew !== source) bad('the Hebrew of this sugya changed; compare the picture with it, then run --build');
        if (!existsSync(join(dir, e.file))) bad(`${e.file} is missing`);
        if (args.includes(id) && !problems.length) Object.assign(e, { approved: true, checkedBy: checker });
        if (e.approved && !e.checkedBy) bad('approved without a named checker');
      }
      continue;
    }
    if (args.length && !args.includes(id)) continue;
    await page.setContent(`<style>body{margin:0}</style>${body}`);
    (await page.evaluate(layoutProblems)).forEach(bad);
    const url = await page.evaluate(async src => {
      const img = new Image();
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(src);
      await img.decode();
      const c = Object.assign(document.createElement('canvas'), { width: 1800, height: 1200 });
      c.getContext('2d').drawImage(img, 0, 0, 1800, 1200);
      return c.toDataURL('image/webp', 0.9);
    }, body);
    const kept = list[id]?.approved && list[id].drawing === drawn && list[id].hebrew === source;
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, file), Buffer.from(url.split(',')[1], 'base64'));
    list[id] = { file, alt, width: 1800, height: 1200, approved: false, drawing: drawn, hebrew: source, ...(kept ? { approved: list[id].approved, checkedBy: list[id].checkedBy } : {}) };
  }
  if (mode === '--build' || (mode === '--approve' && !problems.length)) writeFileSync(listPath, JSON.stringify(Object.fromEntries(Object.entries(list).sort()), null, 1) + '\n');
}
await browser?.close();
if (problems.length) { console.error(problems.join('\n')); process.exit(1); }
console.log(`OK: ${count} sugya diagrams ${mode === '--build' ? 'ready' : 'match their drawings and their Hebrew'}.`);
