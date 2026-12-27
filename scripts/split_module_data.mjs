// Splits a built learning_data.js into a small index and one file per daf, so
// the reader downloads only the pages it opens:
//
//   dist/modules/<id>/index.json       meta, perakim, daf index, and for every
//                                      daf its sugya titles and line ids (what
//                                      search and links to other pages need)
//   dist/modules/<id>/words.json       the Hebrew of every sugya without vowels, for
//                                      a Hebrew search
//   dist/modules/<id>/daf/<daf>.json   everything stored for that daf
//
// The complete learning_data.js stays beside them for the raw data view and for
// ?data=full. The parts are read back from disk and compared with the complete
// file, value for value; any difference fails the build.
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import vm from 'node:vm';

const { applyPrintedLineKinds } = createRequire(import.meta.url)('../shared/printed_line_kinds.js');
const DAF_ID = /^\d+[ab]$/;
const hash = text => createHash('sha256').update(text).digest('hex').slice(0, 10);

export function readModuleData(text) {
  const json = vm.runInNewContext(
    `${text}\n;JSON.stringify({ meta: TRACTATE_META, perakim: PERAKIM, dafIndex: DAF_INDEX, dafContent: DAF_CONTENT, dataVersion: DATA_VERSION });`,
  );
  return JSON.parse(json);
}

// The Hebrew of each sugya as a reader types it: no vowels, marks or line breaks.
export function hebrewWords(full) {
  const words = {};
  for (const { id } of full.dafIndex) {
    for (const s of (full.dafContent[id]?.sugyot || [])) {
      words[s.id] = (s.lines || []).map(l => (l && l.he) || '').join(' ')
        .replace(/<[^>]*>/g, '').replace(/\u05BE/g, ' ').replace(/[\u0591-\u05C7]/g, '').replace(/\s+/g, ' ').trim();
    }
  }
  return words;
}

export function splitData(full) {
  const { enCorrections, ...meta } = full.meta;
  const corrections = enCorrections || {};
  const index = {
    format: 1, dataVersion: full.dataVersion, meta, perakim: full.perakim, dafIndex: full.dafIndex,
    counts: { sugyot: 0, rashiLines: 0 }, dapim: {},
  };
  const files = {};
  const unused = new Set(Object.keys(corrections));
  // In the order of DAF_INDEX, which is the order of the print.
  const order = full.dafIndex.map(d => d.id).filter(id => full.dafContent[id]);
  const extra = Object.keys(full.dafContent).filter(id => !order.includes(id));
  if (extra.length) throw new Error(`split: daf content without an index entry: ${extra.join(', ')}`);
  let running = null;
  for (const id of order) {
    if (!DAF_ID.test(id)) throw new Error(`split: "${id}" is not a daf id`);
    const content = full.dafContent[id];
    const own = {};
    const lines = [];
    for (const s of (content.sugyot || [])) {
      if (s.daf && s.daf !== id) throw new Error(`split: sugya ${s.id} says daf ${s.daf} but is stored under ${id}`);
      for (const l of (s.lines || [])) {
        if (!l || !l.id) continue;
        lines.push([l.id, l.vilna_line ?? null, l.sefaria_ref ?? null]);
        if (Object.prototype.hasOwnProperty.call(corrections, l.id)) { own[l.id] = corrections[l.id]; unused.delete(l.id); }
      }
    }
    const body = { daf: id, startKind: running, enCorrections: own, content };
    running = applyPrintedLineKinds(content, running, false);
    const v = hash(JSON.stringify(body));
    files[id] = { v, ...body };
    index.dapim[id] = {
      v, lines,
      sugyot: (content.sugyot || []).map((s, i) => [s.id, (s.display && s.display.title) || `Sugya ${i + 1}`]),
    };
    index.counts.sugyot += (content.sugyot || []).length;
    index.counts.rashiLines += (content.rashiLines || []).length;
  }
  if (unused.size) throw new Error(`split: English corrections for lines that do not exist: ${[...unused].join(', ')}`);
  return { index, files };
}

// Rebuilds the complete data from the parts and names the first difference.
export function compareSplit(full, index, files) {
  const same = (a, b, what) => {
    if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(`split: ${what} differs from learning_data.js`);
  };
  same(index.dataVersion, full.dataVersion, 'dataVersion');
  same(index.perakim, full.perakim, 'PERAKIM');
  same(index.dafIndex, full.dafIndex, 'DAF_INDEX');
  const { enCorrections = {}, ...meta } = full.meta;
  same(index.meta, meta, 'TRACTATE_META');
  same(Object.keys(files).sort(), Object.keys(full.dafContent).sort(), 'the list of daf files');
  same(Object.keys(index.dapim).sort(), Object.keys(full.dafContent).sort(), 'the list of daf in the index');
  // What the reader takes from the index and the page headers, worked out again from the complete file.
  const expected = splitData(full);
  same(index.counts, expected.index.counts, 'the counts in the index');
  const joined = {};
  for (const [id, f] of Object.entries(files)) {
    same(f.content, full.dafContent[id], `daf ${id}`);
    same(f.v, index.dapim[id].v, `the cache key of daf ${id}`);
    same(index.dapim[id], expected.index.dapim[id], `the index row of daf ${id}`);
    same([f.daf, f.startKind], [expected.files[id].daf, expected.files[id].startKind], `the header of daf ${id}`);
    Object.assign(joined, f.enCorrections);
  }
  const sorted = o => Object.keys(o).sort().map(k => [k, o[k]]);
  same(sorted(joined), sorted(enCorrections), 'TRACTATE_META.enCorrections');
}

// Writes the parts under moduleDir, checks them, and returns the index's key.
export async function splitModule(moduleDir) {
  const full = readModuleData(await readFile(join(moduleDir, 'learning_data.js'), 'utf8'));
  const { index, files } = splitData(full);
  await mkdir(join(moduleDir, 'daf'), { recursive: true });
  const indexText = JSON.stringify(index);
  await writeFile(join(moduleDir, 'index.json'), indexText);
  const wordsText = JSON.stringify(hebrewWords(full));
  await writeFile(join(moduleDir, 'words.json'), wordsText);
  await Promise.all(Object.entries(files).map(([id, f]) => writeFile(join(moduleDir, 'daf', `${id}.json`), JSON.stringify(f))));
  const back = {};
  await Promise.all(Object.keys(files).map(async id => { back[id] = JSON.parse(await readFile(join(moduleDir, 'daf', `${id}.json`), 'utf8')); }));
  compareSplit(full, JSON.parse(await readFile(join(moduleDir, 'index.json'), 'utf8')), back);
  return hash(indexText + wordsText);
}
