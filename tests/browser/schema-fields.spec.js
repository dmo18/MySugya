/* global DAF_CONTENT */
import { readFileSync } from 'node:fs';
import { test, expect } from '@playwright/test';

// Rendered-site check for the schema fields that used to be authored but
// never shown: difficulty, topicTags, display.shortSummary, learning.coreMove,
// learning.resolution, learning.learningBlocker, learning.reasoningPattern,
// learning.takeaway.type, prerequisiteKnowledge, requiresUnderstanding,
// alternateAngles, argumentFlow[].sourceRefs, quizSeeds type / distractors /
// sourceRefs, misconceptions[].correctedByStepId and visualizableElements
// type / label.
//
// Every expected value is read from the loaded module data and compared with
// what the page actually renders, sugya by sugya. Nothing is hard-coded.
//
// Scope: a small sample by default so the normal browser run stays fast.
//   SCHEMA_FIELDS_DAF=all npx playwright test schema-fields   (all daf)
//   SCHEMA_FIELDS_DAF=2a,45b npx playwright test schema-fields
const MODULE_ID = process.env.SCHEMA_FIELDS_MODULE || 'yoma';
// The module's own page range, for example 2a to 88a.
const { first: FIRST, last: LAST } = JSON.parse(readFileSync(`modules/${MODULE_ID}/module.json`, 'utf8')).dafRange;

function allDaf() {
  const out = [];
  for (let n = parseInt(FIRST, 10); n <= parseInt(LAST, 10); n += 1) out.push(`${n}a`, `${n}b`);
  return out.slice(out.indexOf(FIRST), out.indexOf(LAST) + 1);
}

// Outside Yoma the default is every page: the other modules are small.
const SAMPLE = MODULE_ID === 'yoma' ? ['2a', '3b', '5a', '12b', '20a', '45b', '72b', '88a'] : allDaf();
const scope = (process.env.SCHEMA_FIELDS_DAF || '').trim();
const DAF_LIST = scope === 'all' ? allDaf() : scope ? scope.split(',').map(s => s.trim()).filter(Boolean) : SAMPLE;

function collectPageErrors(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error') errors.push(message.text());
  });
  return errors;
}

// Runs in the page. Shows every study tab ("Show all"), reveals every answer,
// then compares each sugya's data with its rendered DOM. Returns
// { problems: string[], counts: { field: number of sugyot checked } }.
async function auditDaf(page, daf) {
  // Show every study panel and reveal every answer.
  for (const btn of await page.locator('.sugya .sg-tab[data-tab="all"]').all()) await btn.click();
  await expect(page.locator('.sugya .sg-panel[hidden]')).toHaveCount(0);
  await page.evaluate(() => {
    for (const b of document.querySelectorAll('.sugya .quiz-reveal')) b.click();
  });
  await expect(page.locator('.sugya .quiz-reveal')).toHaveCount(0);

  return page.evaluate((dafId) => {
    const norm = v => String(v == null ? '' : v).replace(/\s+/g, ' ').trim();
    const problems = [];
    // Defects in the authored data itself (not in how the app shows it).
    // Reported, never hidden, but they do not fail the display check.
    const dataIssues = [];
    const counts = {};
    const count = f => { counts[f] = (counts[f] || 0) + 1; };
    const content = DAF_CONTENT[dafId];
    const allSugyaIds = new Set();
    const lineDaf = new Map();
    const sefariaLine = new Map();
    for (const [d, c] of Object.entries(DAF_CONTENT)) {
      for (const s of (c.sugyot || [])) {
        allSugyaIds.add(s.id);
        for (const l of (s.lines || [])) {
          if (!l || !l.id) continue;
          lineDaf.set(l.id, s.daf || d);
          if (l.sefaria_ref && !sefariaLine.has(l.sefaria_ref)) sefariaLine.set(l.sefaria_ref, l.id);
        }
      }
    }
    const pageLineIds = new Set([...document.querySelectorAll('[data-gemara-line-id]')].map(el => el.getAttribute('data-gemara-line-id')));

    // Number of distinct source links a sourceRefs array should render.
    const expectedRefs = (refs, where) => {
      const seen = new Set();
      const out = [];
      for (const r of (Array.isArray(refs) ? refs : [])) {
        let key = null; let note = ''; let lineId = null; let refDaf = null;
        if (typeof r === 'string') {
          if (!r.trim()) continue;
          key = 's:' + r.trim();
          lineId = sefariaLine.get(r.trim()) || null;
          refDaf = lineId ? lineDaf.get(lineId) : null;
        } else if (r && typeof r === 'object' && r.refType === 'crossDaf') {
          if (!r.targetDaf) continue;
          key = 'x:' + r.targetDaf + ':' + (r.targetLineId || '') + ':' + (r.targetVilnaLine == null ? '' : r.targetVilnaLine);
          note = norm(r.note); lineId = r.targetLineId || null; refDaf = r.targetDaf;
        } else if (r && typeof r === 'object' && (r.lineId || r.vilnaLine != null)) {
          key = 'l:' + (r.lineId || '') + ':' + (r.vilnaLine == null ? '' : r.vilnaLine);
          note = norm(r.note); lineId = r.lineId || null;
          if (lineId && !lineDaf.has(lineId)) { dataIssues.push(`${where}: source ref names line id ${lineId}, which does not exist`); lineId = null; }
          refDaf = lineId ? lineDaf.get(lineId) : dafId;
        } else continue;
        if (seen.has(key + '|' + note)) continue;
        seen.add(key + '|' + note);
        out.push({ note, lineId, samePage: !!lineId && refDaf === dafId, vilnaLine: r && r.vilnaLine });
      }
      return out;
    };

    const checkRefs = (where, host, refs, field) => {
      const exp = expectedRefs(refs, where);
      const box = host ? host.querySelector(`.src-refs[data-field="${field}"]`) : null;
      if (!exp.length) {
        if (box) problems.push(`${where}: ${field} rendered but no refs authored`);
        return;
      }
      count(field);
      if (!box) { problems.push(`${where}: ${field} not rendered (${exp.length} authored)`); return; }
      const shown = [...box.querySelectorAll('.src-ref')];
      if (shown.length !== exp.length) problems.push(`${where}: ${field} shows ${shown.length} of ${exp.length} refs`);
      exp.forEach((e, i) => {
        const el = shown[i];
        if (!el) return;
        if (e.note && norm(el.querySelector('.src-ref-note')?.textContent) !== e.note) problems.push(`${where}: ${field} note mismatch on ref ${i + 1}`);
        if (e.samePage) {
          const btn = el.querySelector('button[data-ref-line-id]');
          if (!btn) problems.push(`${where}: ${field} ref ${i + 1} is not a jump link`);
          else if (btn.getAttribute('data-ref-line-id') !== e.lineId) problems.push(`${where}: ${field} ref ${i + 1} points at the wrong line`);
          else if (!pageLineIds.has(e.lineId)) problems.push(`${where}: ${field} ref ${i + 1} targets a line that is not on the page`);
          if (e.vilnaLine != null && btn && norm(btn.textContent) !== 'Line ' + e.vilnaLine) problems.push(`${where}: ${field} ref ${i + 1} label is "${norm(btn.textContent)}", expected "Line ${e.vilnaLine}"`);
        } else if (el.querySelector('button')) problems.push(`${where}: ${field} ref ${i + 1} is a jump link with no line to jump to`);
      });
    };

    // Every instance of a text field (desktop panel and mobile panel) must
    // carry exactly the authored text, and at least one must exist.
    const checkText = (where, root, field, value) => {
      const els = [...root.querySelectorAll(`[data-field="${field}"]`)];
      const want = norm(value);
      if (!want) {
        if (els.length) problems.push(`${where}: ${field} rendered though empty in data`);
        return;
      }
      count(field);
      if (!els.length) { problems.push(`${where}: ${field} not rendered`); return; }
      for (const el of els) if (norm(el.textContent) !== want) problems.push(`${where}: ${field} text differs from data`);
    };

    for (const s of (content.sugyot || [])) {
      const where = s.id;
      const root = document.getElementById(s.id);
      if (!root) { problems.push(`${where}: sugya not rendered`); continue; }
      const display = s.display || {};
      const learning = s.learning || {};
      const desk = root.querySelector('.sugya-body');

      // difficulty
      const level = root.querySelector('[data-field="difficulty"]');
      if (norm(s.difficulty)) {
        count('difficulty');
        if (!level) problems.push(`${where}: difficulty not rendered`);
        else {
          if (level.getAttribute('data-value') !== s.difficulty) problems.push(`${where}: difficulty value differs`);
          const label = { intro: 'Intro', intermediate: 'Intermediate', advanced: 'Advanced' }[s.difficulty];
          if (label && norm(level.textContent) !== label) problems.push(`${where}: difficulty label is "${norm(level.textContent)}"`);
        }
      } else if (level) problems.push(`${where}: difficulty rendered though empty`);

      // topicTags
      const tags = [...new Set((Array.isArray(s.topicTags) ? s.topicTags : []).filter(t => typeof t === 'string' && t.trim()))];
      const tagEls = [...root.querySelectorAll('[data-field="topicTags"] .sugya-tag')];
      if (tags.length) {
        count('topicTags');
        const shown = tagEls.map(el => el.getAttribute('data-value'));
        if (JSON.stringify(shown) !== JSON.stringify(tags)) problems.push(`${where}: topicTags differ (${shown.length} shown, ${tags.length} authored)`);
        tagEls.forEach((el, i) => {
          if (norm(el.textContent) !== norm(String(tags[i]).replace(/[_-]+/g, ' '))) problems.push(`${where}: topic tag "${tags[i]}" shown as "${norm(el.textContent)}"`);
        });
      } else if (tagEls.length) problems.push(`${where}: topicTags rendered though empty`);

      // plain text fields
      checkText(where, root, 'display.shortSummary', display.shortSummary);
      checkText(where, root, 'learning.coreMove', learning.coreMove);
      checkText(where, root, 'learning.resolution', learning.resolution);
      checkText(where, root, 'learning.learningBlocker', learning.learningBlocker);

      // takeaway.type
      const tk = learning.takeaway;
      const tkEls = [...root.querySelectorAll('[data-field="learning.takeaway.type"]')];
      if (tk && tk.text && tk.type) {
        count('learning.takeaway.type');
        if (!tkEls.length) problems.push(`${where}: takeaway type not rendered`);
        for (const el of tkEls) if (el.getAttribute('data-value') !== tk.type || !norm(el.textContent)) problems.push(`${where}: takeaway type differs`);
      }

      // reasoningPattern
      const rp = learning.reasoningPattern;
      const rpEls = [...root.querySelectorAll('[data-field="learning.reasoningPattern"]')];
      if (rp && typeof rp === 'object' && (rp.id || rp.notes)) {
        count('learning.reasoningPattern');
        if (!rpEls.length) problems.push(`${where}: reasoningPattern not rendered`);
        for (const el of rpEls) {
          if (rp.id && el.querySelector('[data-part="id"]')?.getAttribute('data-value') !== rp.id) problems.push(`${where}: reasoningPattern id differs`);
          if (rp.category && el.querySelector('[data-part="category"]')?.getAttribute('data-value') !== rp.category) problems.push(`${where}: reasoningPattern category differs`);
          if (rp.notes && norm(el.querySelector('[data-part="notes"]')?.textContent) !== norm(rp.notes)) problems.push(`${where}: reasoningPattern notes differ`);
        }
      } else if (rpEls.length) problems.push(`${where}: reasoningPattern rendered though empty`);

      // prerequisiteKnowledge
      const prereqs = (Array.isArray(s.prerequisiteKnowledge) ? s.prerequisiteKnowledge : []).filter(p => typeof p === 'string' && p.trim());
      const prereqLists = [...root.querySelectorAll('[data-field="prerequisiteKnowledge"]')];
      if (prereqs.length) {
        count('prerequisiteKnowledge');
        if (!prereqLists.length) problems.push(`${where}: prerequisiteKnowledge not rendered`);
        for (const ul of prereqLists) {
          const shown = [...ul.querySelectorAll('li')].map(li => norm(li.textContent));
          if (JSON.stringify(shown) !== JSON.stringify(prereqs.map(norm))) problems.push(`${where}: prerequisiteKnowledge differs`);
        }
      } else if (prereqLists.length) problems.push(`${where}: prerequisiteKnowledge rendered though empty`);

      // requiresUnderstanding
      const reqIds = [...new Set((Array.isArray(s.requiresUnderstanding) ? s.requiresUnderstanding : []).filter(id => typeof id === 'string'))];
      const reqLists = [...root.querySelectorAll('[data-field="requiresUnderstanding"]')];
      if (reqIds.length) {
        count('requiresUnderstanding');
        for (const id of reqIds) if (!allSugyaIds.has(id) || id === s.id) problems.push(`${where}: requiresUnderstanding id ${id} does not resolve`);
        if (!reqLists.length) problems.push(`${where}: requiresUnderstanding not rendered`);
        for (const ul of reqLists) {
          const shown = [...ul.querySelectorAll('a[data-sugya-id]')];
          if (JSON.stringify(shown.map(a => a.getAttribute('data-sugya-id'))) !== JSON.stringify(reqIds)) problems.push(`${where}: requiresUnderstanding links differ`);
          for (const a of shown) {
            const id = a.getAttribute('data-sugya-id');
            const href = a.getAttribute('href') || '';
            if (!href.endsWith('#' + id) || !href.includes('daf=')) problems.push(`${where}: requiresUnderstanding link to ${id} is malformed`);
          }
        }
      } else if (reqLists.length) problems.push(`${where}: requiresUnderstanding rendered though empty`);

      // alternateAngles (sugya level, plus the stray learning level copy)
      const angleTexts = [];
      for (const a of [].concat(Array.isArray(s.alternateAngles) ? s.alternateAngles : [], Array.isArray(learning.alternateAngles) ? learning.alternateAngles : [])) {
        if (typeof a === 'string') { if (a.trim()) angleTexts.push(norm(a)); continue; }
        if (!a || typeof a !== 'object') continue;
        const text = [a.text, a.desc, a.description].find(v => typeof v === 'string' && v.trim());
        const angle = typeof a.angle === 'string' ? a.angle.trim() : '';
        if (text || angle) angleTexts.push(norm((angle && text) ? `${angle}: ${text}` : (angle || text)));
      }
      const angleBoxes = [...root.querySelectorAll('[data-field="alternateAngles"]')];
      if (angleTexts.length) {
        count('alternateAngles');
        if (!angleBoxes.length) problems.push(`${where}: alternateAngles not rendered`);
        for (const box of angleBoxes) {
          const shown = [...box.querySelectorAll('li')].map(li => norm(li.textContent));
          if (JSON.stringify(shown) !== JSON.stringify(angleTexts)) problems.push(`${where}: alternateAngles differ`);
        }
      } else if (angleBoxes.length) problems.push(`${where}: alternateAngles rendered though empty`);

      // argumentFlow sourceRefs
      const steps = Array.isArray(s.argumentFlow) ? s.argumentFlow : [];
      const stepIds = new Set(steps.map(st => st.id));
      const stepEls = [...root.querySelectorAll('.arg-step')];
      if (stepEls.length !== steps.length) problems.push(`${where}: ${stepEls.length} argument steps shown, ${steps.length} authored`);
      if (stepIds.size !== steps.length) dataIssues.push(`${where}: argument steps share a step id`);
      steps.forEach((st, i) => {
        const li = stepEls[i];
        if (!li || li.getAttribute('data-step-id') !== st.id) { problems.push(`${where}: argument step ${i + 1} (${st.id}) not rendered in order`); return; }
        checkRefs(`${where} step ${i + 1}`, li, st.sourceRefs, 'argumentFlow.sourceRefs');
      });

      // misconceptions.correctedByStepId
      const mistakes = (Array.isArray(s.misconceptions) ? s.misconceptions : []).filter(m => m && m.misconception && m.correction);
      const stepLinks = desk ? [...desk.querySelectorAll('[data-field="misconceptions.correctedByStepId"]')] : [];
      const wantSteps = [];
      for (const m of mistakes) {
        if (!m.correctedByStepId) continue;
        if (!stepIds.has(m.correctedByStepId)) { problems.push(`${where}: correctedByStepId ${m.correctedByStepId} names no argument step`); continue; }
        wantSteps.push(m.correctedByStepId);
      }
      if (wantSteps.length) count('misconceptions.correctedByStepId');
      if (JSON.stringify(stepLinks.map(el => el.getAttribute('data-value'))) !== JSON.stringify(wantSteps)) problems.push(`${where}: correctedByStepId links differ`);
      stepLinks.forEach((el, i) => {
        const n = steps.findIndex(st => st.id === wantSteps[i]) + 1;
        if (!norm(el.textContent).startsWith(`See argument step ${n}`)) problems.push(`${where}: correctedByStepId shows the wrong step number`);
      });

      // quiz type, distractors, sourceRefs
      const quiz = (Array.isArray(s.quizSeeds) ? s.quizSeeds : []).filter(q => q.question && q.answer);
      const quizEls = [...root.querySelectorAll('.quiz-item')];
      if (quizEls.length !== quiz.length) problems.push(`${where}: ${quizEls.length} quiz items shown, ${quiz.length} authored`);
      quiz.forEach((q, i) => {
        const el = quizEls[i];
        if (!el) return;
        const kind = el.querySelector('[data-field="quizSeeds.type"]');
        if (q.type) {
          count('quizSeeds.type');
          if (!kind || kind.getAttribute('data-value') !== q.type || !norm(kind.textContent)) problems.push(`${where}: quiz ${i + 1} type not shown`);
        } else if (kind) problems.push(`${where}: quiz ${i + 1} type shown though empty`);
        const distractors = (Array.isArray(q.distractors) ? q.distractors : []).filter(x => typeof x === 'string' && x.trim());
        const choices = [...el.querySelectorAll('[data-field="quizSeeds.distractors"] .quiz-choice')].map(c => norm(c.textContent));
        if (distractors.length) {
          count('quizSeeds.distractors');
          const want = [q.answer, ...distractors].map(norm).sort();
          if (JSON.stringify([...choices].sort()) !== JSON.stringify(want)) problems.push(`${where}: quiz ${i + 1} choices differ`);
          if (el.querySelectorAll('.quiz-choice.is-answer').length !== 1) problems.push(`${where}: quiz ${i + 1} does not mark exactly one answer`);
        } else if (choices.length) problems.push(`${where}: quiz ${i + 1} choices shown though none authored`);
        checkRefs(`${where} quiz ${i + 1}`, el, q.sourceRefs, 'quizSeeds.sourceRefs');
      });

      // visualizableElements type and label
      const scenes = (Array.isArray(s.visualizableElements) ? s.visualizableElements : []).filter(v => v.item || v.description);
      const sceneEls = [...root.querySelectorAll('.scene-item')];
      if (sceneEls.length !== scenes.length) problems.push(`${where}: ${sceneEls.length} scenes shown, ${scenes.length} authored`);
      scenes.forEach((v, i) => {
        const el = sceneEls[i];
        if (!el) return;
        const type = el.querySelector('[data-field="visualizableElements.type"]');
        if (v.type) {
          count('visualizableElements.type');
          if (!type || type.getAttribute('data-value') !== v.type) problems.push(`${where}: scene ${i + 1} type not shown`);
        }
        const label = el.querySelector('[data-field="visualizableElements.label"]');
        if (v.label && v.label !== (v.item || v.description)) {
          count('visualizableElements.label');
          if (!label || norm(label.textContent) !== norm(v.label)) problems.push(`${where}: scene ${i + 1} label not shown`);
        }
      });

      // On a desktop viewport, with every study panel shown, the fields in the
      // overview, the study panel and the sugya header must actually be laid
      // out, not just present in the DOM.
      const mustBeVisible = [level, root.querySelector('[data-field="topicTags"]')]
        .concat(desk ? [...desk.querySelectorAll('[data-field]')] : [])
        .filter(Boolean);
      for (const el of mustBeVisible) {
        const r = el.getBoundingClientRect();
        if (!(r.width > 0 && r.height > 0)) problems.push(`${where}: ${el.getAttribute('data-field')} is in the page but not visible`);
      }
    }
    return { problems, dataIssues, counts, sugyot: (content.sugyot || []).length };
  }, daf);
}

test.describe('Schema fields are shown on the rendered page', () => {
  for (const daf of DAF_LIST) {
    test(`${MODULE_ID} ${daf}: every authored field renders with its exact value`, async ({ page }) => {
      const errors = collectPageErrors(page);
      await page.setViewportSize({ width: 1280, height: 900 });
      await page.goto(`/index.html?module=${MODULE_ID}&daf=${daf}&data=full`);
      await expect(page.locator('.sugya').first()).toBeVisible();

      const result = await auditDaf(page, daf);
      expect(result.sugyot).toBeGreaterThan(0);
      expect(result.problems, `problems on ${daf}`).toEqual([]);
      if (process.env.SCHEMA_FIELDS_REPORT) {
        console.log('SCHEMA_FIELDS ' + JSON.stringify({ daf, sugyot: result.sugyot, counts: result.counts, dataIssues: result.dataIssues }));
      }
      for (const issue of result.dataIssues) test.info().annotations.push({ type: 'data issue', description: issue });

      // Phone width: the new rows must not push the page sideways.
      await page.setViewportSize({ width: 390, height: 844 });
      const overflow = await page.evaluate(() => {
        const wide = [];
        const limit = document.documentElement.clientWidth + 1;
        for (const el of document.querySelectorAll('.sugya-meta, .sugya-meta *, .src-refs, .src-refs *, .learn-list, .quiz-choices')) {
          const r = el.getBoundingClientRect();
          if (r.width > 0 && r.right > limit) wide.push(el.className || el.tagName);
        }
        return { wide: wide.slice(0, 5), scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth };
      });
      expect(overflow.wide, `elements wider than the phone screen on ${daf}`).toEqual([]);
      expect(overflow.scroll).toBeLessThanOrEqual(overflow.client + 1);
      expect(errors).toEqual([]);
    });
  }

  test('a source link jumps to its Gemara line', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.goto(`/index.html?module=${MODULE_ID}&daf=${FIRST}&data=full`);
    await expect(page.locator('.sugya').first()).toBeVisible();
    await page.locator('.sugya').first().getByRole('button', { name: /argument/i }).click();
    const link = page.locator('.arg-step .src-ref-link[data-ref-line-id]').first();
    const lineId = await link.getAttribute('data-ref-line-id');
    await link.click();
    const line = page.locator(`[data-gemara-line-id="${lineId}"]`);
    await expect(line).toHaveClass(/line-ref-flash/);
    await expect(line).toBeInViewport();
    expect(errors).toEqual([]);
  });
});
