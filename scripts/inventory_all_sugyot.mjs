#!/usr/bin/env node
// Read-only inventory. Run on a trusted checked-out baseline: node scripts/inventory_all_sugyot.mjs
// This extracts the complete generated learning_data.js for each module; never infer PASS.
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import vm from 'node:vm';
import { execFileSync } from 'node:child_process';

const root = resolve(import.meta.dirname, '..');
const modules = ['yoma', 'kiddushin', 'bavakamma'];
const output = resolve(root, 'docs/reports/data/all-sugyot-ledger.json');
const baseline = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
const dimensions = ['dafBoundary','heading','hebrew','english','speaker','argumentFlow','negation','legalOutcome','sourceCitations','unsupportedClaims','rashiAssociation','tosafotAssociation','commentaryTranslation','schema','sourceReference','crossDaf','rendering','rtl','navigation','print'];
const rows = [];
const stats = {};
for (const key of modules) {
  const sourcePath = `modules/${key}/learning_data.js`;
  const js = await readFile(resolve(root, sourcePath), 'utf8');
  // Execute only repository-owned generated code at a trusted pinned revision;
  // no require/process/network capability is passed into this context.
  const context = vm.createContext(Object.create(null));
  const data = vm.runInContext(`${js}\n;({index: typeof DAF_INDEX !== 'undefined' ? DAF_INDEX : (typeof dafIndex !== 'undefined' ? dafIndex : null), content: typeof DAF_CONTENT !== 'undefined' ? DAF_CONTENT : (typeof dafContent !== 'undefined' ? dafContent : null)})`, context, { filename: sourcePath, timeout: 30000 });
  if (!data.content || typeof data.content !== 'object' || !Array.isArray(data.index)) throw new Error(`Cannot extract canonical daf index/content for ${key}; refusing partial ledger`);
  const seen = new Set();
  let count = 0;
  for (const page of data.index) {
    const daf = typeof page === 'string' ? page : page.id;
    if (!daf || !Object.hasOwn(data.content, daf)) throw new Error(`${key}: missing indexed daf ${daf}`);
    const sugyot = data.content[daf]?.sugyot;
    if (!Array.isArray(sugyot)) throw new Error(`${key}: daf ${daf} has no sugyot array`);
    for (const sugya of sugyot) {
      if (typeof sugya?.id !== 'string' || !sugya.id) throw new Error(`${key}:${daf}: missing stable ID`);
      if (seen.has(sugya.id)) throw new Error(`${key}: duplicate ID ${sugya.id}`);
      seen.add(sugya.id);
      rows.push({tractate:key,id:sugya.id,daf,range:sugya.dafRange ?? null,sourcePaths:[sourcePath,`modules/${key}/source_store.js`,`verification/${key}/`],checks:[],dimensions:Object.fromEntries(dimensions.map(d=>[d,'NOT_REVIEWED'])),defectIds:[],severity:null,evidence:[],reviewer:null,disposition:'not_reviewed'});
      count++;
    }
  }
  for (const daf of Object.keys(data.content)) if (!data.index.some(page => (typeof page === 'string' ? page : page.id) === daf)) throw new Error(`${key}: orphan daf ${daf}`);
  stats[key] = { discovered:count,passed:0,failed:0,blocked:0,not_reviewed:count };
}
const discovered = rows.length;
const ledger = {baseline,generatedAt:new Date().toISOString(),note:'Inventory only. Dimensions are NOT_REVIEWED until separate adjudication. Source, verification and runtime reconciliation remains outstanding.',totals:{discovered,passed:0,failed:0,blocked:0,not_reviewed:discovered},modules:stats,rows};
await mkdir(resolve(root,'docs/reports/data'),{recursive:true});
await writeFile(output,JSON.stringify(ledger,null,2)+'\n');
console.log(JSON.stringify({baseline,output,modules:stats,discovered},null,2));
