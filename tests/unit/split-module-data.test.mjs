import { test } from 'node:test';
import assert from 'node:assert/strict';
import { compareSplit, hebrewWords, readModuleData, splitData } from '../../scripts/split_module_data.mjs';

const TEXT = `
const DATA_VERSION = "1";
const TRACTATE_META = { id: "demo", checkedSugyot: ["s1"], enCorrections: { l2: { sefariaEn: "b", en: "B", reason: "r" } } };
const PERAKIM = [{ n: 1 }];
const DAF_INDEX = [{ id: "1a", status: "title" }, { id: "2a" }, { id: "2b" }];
const DAF_CONTENT = {
  "2b": { sugyot: [{ id: "s2", display: { title: "Two" }, lines: [{ id: "l3", he: "אמר רבא", kind: "gemara", en: "c" }] }], rashiLines: [] },
  "2a": { sugyot: [{ id: "s1", daf: "2a", display: { title: "One" }, lines: [{ id: "l1", he: "מַתְנִי׳ א", kind: "mishna", en: "a" }, { id: "l2", he: "ב", kind: "gemara", en: "b" }] }], rashiLines: [{ id: "r1" }] },
};`;
const copy = x => JSON.parse(JSON.stringify(x));
const make = (text = TEXT) => { const full = readModuleData(text); return { full, ...copy(splitData(full)) }; };

test('the parts hold everything, and the split leaves the data as it was', () => {
  const { full, index, files } = make();
  compareSplit(full, index, files);
  assert.deepEqual(full, readModuleData(TEXT));
  assert.equal(index.meta.enCorrections, undefined);
  assert.deepEqual(files['2a'].enCorrections, { l2: { sefariaEn: 'b', en: 'B', reason: 'r' } });
  assert.deepEqual(index.dapim['2a'].sugyot, [['s1', 'One']]);
  assert.deepEqual(index.counts, { sugyot: 2, rashiLines: 1 });
});

test('a Mishnah running over the foot of a page is handed to the next daf', () => {
  const { files } = make();
  assert.equal(files['2a'].startKind, null);
  assert.equal(files['2b'].startKind, 'mishna');
});

test('any difference between the parts and the complete file is refused', () => {
  const changes = {
    'a changed word': (i, f) => { f['2b'].content.sugyot[0].lines[0].en = 'x'; },
    'a missing daf': (i, f) => { delete f['2b']; },
    'a missing index row': i => { delete i.dapim['2b']; },
    'a changed label list': i => { i.meta.checkedSugyot = []; },
    'a lost correction': (i, f) => { f['2a'].enCorrections = {}; },
    'a stale cache key': (i, f) => { f['2a'].v = 'old'; },
    'a page that names another daf': (i, f) => { f['2a'].daf = '3b'; },
    'a changed start kind': (i, f) => { f['2a'].startKind = 'mishna'; },
    'a changed line number': i => { i.dapim['2a'].lines[0][1] = 99; },
    'a changed sugya title': i => { i.dapim['2a'].sugyot[0][1] = 'x'; },
    'a changed count': i => { i.counts.sugyot = 9; },
    'a changed topic': i => { i.dafIndex[1].topic = 'x'; },
  };
  for (const [name, change] of Object.entries(changes)) {
    const { full, index, files } = make();
    change(index, files);
    assert.throws(() => compareSplit(full, index, files), /differs/, name);
  }
});

test('bad input stops the split', () => {
  assert.throws(() => make(TEXT.replaceAll('"2b"', '"../x"')), /not a daf id/);
  assert.throws(() => make(TEXT.replace('l2: {', 'l9: {')), /lines that do not exist: l9/);
  assert.throws(() => make(TEXT.replace(', { id: "2b" }', '')), /without an index entry: 2b/);
  assert.throws(() => make(TEXT.replace('daf: "2a"', 'daf: "3a"')), /stored under 2a/);
});

test('the search text is the Hebrew of each sugya without vowels', () => {
  assert.deepEqual(hebrewWords(readModuleData(TEXT)), { s1: 'מתני׳ א ב', s2: 'אמר רבא' });
});
