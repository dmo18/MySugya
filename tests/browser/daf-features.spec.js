/* global DAF_CONTENT, DAF_INDEX, TRACTATE_META */
import { test, expect } from '@playwright/test';

// Feature checks for the daf reader: each test covers one feature the app
// advertises, and reads expected values from the loaded module data rather
// than hard-coding learning content.
const DAF = (id) => `/index.html?module=yoma&daf=${id}`;
// The complete data file, for checks that read the whole tractate at once.
const DAF_FULL = (id) => DAF(id) + '&data=full';

function collectPageErrors(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error') errors.push(message.text());
  });
  return errors;
}

test.describe('Daf header', () => {
  test('shows the daf summary and lets the reader bookmark and mark complete', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('3b'));
    await expect(page.locator('.sugya').first()).toBeVisible();

    const summary = await page.evaluate(() => DAF_CONTENT['3b'].summary);
    expect(summary && summary.length).toBeTruthy();
    await expect(page.locator('.daf-head .daf-summary')).toHaveText(summary);
    // A long overview starts clamped and expands on request.
    const toggle = page.locator('.daf-summary-toggle');
    if (summary.length > 280) {
      await expect(page.locator('.daf-summary.is-clamped')).toHaveCount(1);
      await toggle.click();
      await expect(toggle).toHaveAttribute('aria-expanded', 'true');
      await expect(page.locator('.daf-summary.is-clamped')).toHaveCount(0);
    }
    await expect(page.locator('.daf-head .daf-title-en')).toHaveText('Yoma 3b');

    const complete = page.locator('.daf-head').getByRole('button', { name: /mark complete/i });
    await complete.click();
    await expect(page.locator('.daf-head').getByRole('button', { name: /completed/i })).toHaveAttribute('aria-pressed', 'true');
    expect(await page.evaluate(() => JSON.parse(localStorage.getItem('yoma:completed')))).toEqual(['3b']);

    await page.locator('.daf-head').getByRole('button', { name: /^.?bookmark$/i }).click();
    expect(await page.evaluate(() => JSON.parse(localStorage.getItem('yoma:bookmarks')))).toEqual(['3b']);
    await expect(page.getByRole('button', { name: 'Remove bookmark' })).toBeVisible();

    // The jump picker reflects both states.
    await page.keyboard.press('Control+k');
    await expect(page.getByRole('button', { name: 'Yoma 3b, finished, bookmarked' })).toBeVisible();
    expect(errors).toEqual([]);
  });
});

test.describe('Sugya position indicators', () => {
  test('timeline, pip dots and bottom dock label every sugya by its heading', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.addInitScript(() => {
      localStorage.setItem('mysugya:tweaks', JSON.stringify({ timeline: true, pipDots: true, bottomDock: true, gaugeBar: true }));
    });
    await page.goto(DAF('2a'));
    await expect(page.locator('.sugya').first()).toBeVisible();
    const titles = await page.evaluate(() => DAF_CONTENT['2a'].sugyot.map(s => s.display.title));
    expect(titles.length).toBeGreaterThan(1);

    await expect(page.locator('.tl-btn')).toHaveCount(titles.length);
    await expect(page.locator('.pip-dot')).toHaveCount(titles.length);
    await expect(page.locator('.dock-btn')).toHaveCount(titles.length);
    for (let i = 0; i < titles.length; i++) {
      const short = titles[i].split(':')[0];
      await expect(page.locator('.tl-btn').nth(i)).toHaveAttribute('title', titles[i]);
      await expect(page.locator('.tl-btn .tl-label').nth(i)).toHaveText(short);
      await expect(page.locator('.pip-dot').nth(i)).toHaveAttribute('aria-label', titles[i]);
      await expect(page.locator('.dock-btn .dock-label').nth(i)).toHaveText(short);
    }
    await expect(page.locator('.amud-gauge')).toBeVisible();
    expect(errors).toEqual([]);
  });
});

test.describe('Shared sugya links', () => {
  test('a link to a sugya opens the daf scrolled to that sugya', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('6a') + '#yoma-006a-s03');
    await expect(page.locator('#yoma-006a-s03')).toBeVisible();
    await expect.poll(async () => page.evaluate(() => {
      const top = document.getElementById('yoma-006a-s03').getBoundingClientRect().top;
      return top >= -5 && top < window.innerHeight / 2;
    })).toBe(true);

    // Moving to another daf drops the stale sugya hash.
    await page.getByRole('button', { name: 'Next daf' }).click();
    await expect(page).toHaveURL(/daf=6b$/);
    expect(errors).toEqual([]);
  });

  test('the share button copies a link that resolves back to the same sugya', async ({ page, context }) => {
    await context.grantPermissions(['clipboard-read', 'clipboard-write']);
    await page.addInitScript(() => { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); });
    await page.goto(DAF('6a'));
    await page.locator('#yoma-006a-s02 .share-btn').click();
    const url = await page.evaluate(() => navigator.clipboard.readText());
    expect(url).toMatch(/\?module=yoma&daf=6a#yoma-006a-s02$/);
    await page.goto(url.replace(/^https?:\/\/[^/]+/, ''));
    await expect.poll(async () => page.evaluate(() => {
      const top = document.getElementById('yoma-006a-s02').getBoundingClientRect().top;
      return top >= -5 && top < window.innerHeight / 2;
    })).toBe(true);
  });
});

test.describe('Quiz', () => {
  test('each sugya quiz lists its questions and reveals answers on request', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('2a'));
    await expect(page.locator('.sugya').first()).toBeVisible();
    const quiz = await page.evaluate(() => DAF_CONTENT['2a'].sugyot[0].quizSeeds);
    expect(quiz.length).toBeGreaterThan(0);
    const sugya = page.locator('article.sugya').first();
    await sugya.getByRole('button', { name: /quiz/i }).click();
    await expect(sugya.locator('.quiz-item')).toHaveCount(quiz.length);
    await expect(sugya.locator('.story-a')).toHaveCount(0);
    await expect(sugya.locator('.quiz-item .story-q').first()).toContainText(quiz[0].question);
    await sugya.locator('.quiz-reveal').first().click();
    await expect(sugya.locator('.quiz-item .story-a').first()).toContainText(quiz[0].answer);
    await expect(page.getByText('Stories')).toHaveCount(0);
    expect(errors).toEqual([]);
  });
});

test.describe('Learning panel extras', () => {
  test('study tabs switch panels, and a mistake links to its argument step', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('2a'));
    const sugya = page.locator('article.sugya').first();
    await expect(sugya.locator('.sg-overview')).toBeVisible();
    await expect(sugya.locator('.sg-panel[data-panel="explain"]')).toBeVisible();
    await expect(sugya.locator('.sg-panel[data-panel="steps"]')).toBeHidden();
    await sugya.getByRole('button', { name: /mistakes/i }).click();
    await expect(sugya.locator('.sg-panel[data-panel="mistakes"]')).toBeVisible();
    await expect(sugya.locator('.sg-panel[data-panel="explain"]')).toBeHidden();
    const link = sugya.locator('.learn-mistake-step button').first();
    if (await link.count()) {
      await link.click();
      await expect(sugya.locator('.sg-panel[data-panel="steps"]')).toBeVisible();
    }
    await sugya.getByRole('button', { name: 'Show all' }).click();
    await expect(sugya.locator('.sg-panel[hidden]')).toHaveCount(0);
    expect(errors).toEqual([]);
  });

  test('a held ruling shows no bottom line; the rest of the panel still shows', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF_FULL('8b'));
    const held = await page.evaluate(() => {
      const ids = (TRACTATE_META.rulingHolds || []);
      for (const [daf, d] of Object.entries(DAF_CONTENT)) {
        const s = (d.sugyot || []).find(x => ids.indexOf(x.id) !== -1);
        if (s) return { daf, id: s.id, hasRuling: !!(s.finalRuling || '').trim() };
      }
      return null;
    });
    test.skip(!held, 'no ruling is held in this build');
    expect(held.hasRuling).toBe(true);
    await page.goto(DAF(held.daf));
    const sugya = page.locator('#' + held.id);
    await expect(sugya.locator('.sg-study')).toHaveCount(1);
    await expect(sugya.locator('.learn-ruling')).toHaveCount(0);
    expect(errors).toEqual([]);
  });

  test('shows the bottom line, common mistakes and related sugyot from the record', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('8b'));
    await expect(page.locator('.sugya').first()).toBeVisible();
    const rec = await page.evaluate(() => {
      const s = DAF_CONTENT['8b'].sugyot.find(x => (x.finalRuling || '').trim() && (x.misconceptions || []).length && (x.relatedSugyot || []).length);
      return s && { id: s.id, ruling: s.finalRuling.trim(), mistakes: s.misconceptions, related: s.relatedSugyot.length };
    });
    expect(rec).toBeTruthy();
    const sugya = page.locator('#' + rec.id);
    const panel = sugya;
    await expect(panel.locator('.learn-ruling p')).toHaveText(rec.ruling);
    await expect(panel.locator('.learn-mistake')).toHaveCount(rec.mistakes.length);
    await expect(panel.locator('.learn-mistake-wrong').first()).toContainText(rec.mistakes[0].misconception);
    await expect(panel.locator('.learn-mistake-right').first()).toContainText(rec.mistakes[0].correction);

    await sugya.getByRole('button', { name: /see also/i }).click();
    const links = sugya.locator('.related-list a');
    expect(await links.count()).toBeGreaterThan(0);
    const href = await links.first().getAttribute('href');
    expect(href).toMatch(/^\?module=yoma&daf=\d+[ab]#yoma-\d{3}[ab]-s\d+$/);
    await links.first().click();
    const target = decodeURIComponent(href.split('#')[1]);
    await expect.poll(async () => page.evaluate(id => {
      const el = document.getElementById(id);
      if (!el) return false;
      const top = el.getBoundingClientRect().top;
      return top >= -5 && top < window.innerHeight / 2;
    }, target)).toBe(true);
    expect(errors).toEqual([]);
  });
});

test.describe('Untranslated lines', () => {
  test('catchword and hadran lines explain themselves instead of showing blank English', async ({ page }) => {
    await page.goto(DAF('2a'));
    const last = page.locator('.line').last();
    await expect(last.locator('.line-note')).toContainText('Catchword');
    await page.goto(DAF('28a'));
    await expect(page.locator('.line-note', { hasText: 'Hadran' })).toHaveCount(1);
    // Every other English line keeps its own translation.
    const blank = await page.locator('.line-en > span:not(.line-note)').evaluateAll(els => els.filter(e => !e.textContent.trim()).length);
    expect(blank).toBe(0);
  });
});

test.describe('Vilna layout', () => {
  // Every printed row the data declares for a daf: a segment's first row is
  // its vilna_line, and each "\n" in its Hebrew starts the next printed row.
  const printedRows = (daf) => {
    const rows = new Set();
    for (const s of DAF_CONTENT[daf].sugyot) {
      for (const l of s.lines.filter(Boolean)) {
        if (l.vilna_line == null) continue;
        l.he.split('\n').forEach((_, i) => rows.add(l.vilna_line + i));
      }
    }
    return [...rows].sort((a, b) => a - b);
  };

  test('every line of a long Mishnah is labelled Mishnah, also across the foot of a page', async ({ page }) => {
    // Segments after the heading's own segment used to be labelled Gemara.
    const expected = {
      '53b': { 'yoma-053b-l33': 'Mishnah', 'yoma-053b-l40': 'Mishnah', 'yoma-053b-l43': 'Gemara' },
      '58b': { 'yoma-058b-l04': 'Mishnah', 'yoma-058b-l05': 'Mishnah', 'yoma-058b-l09': 'Gemara' },
      '67a': { 'yoma-067a-l01': 'Mishnah', 'yoma-067a-l05': 'Mishnah' },
      '2a': { 'yoma-002a-l01': 'Mishnah', 'yoma-002a-l04': 'Mishnah' },
    };
    for (const [daf, lines] of Object.entries(expected)) {
      await page.goto(DAF_FULL(daf));
      for (const [id, label] of Object.entries(lines)) {
        await expect(page.locator(`.line[data-gemara-line-id="${id}"] .line-tag`).first()).toContainText(label);
      }
    }
    // On every page of the tractate, no line between a Mishnah heading and the
    // next Gemara heading carries any other label.
    const wrong = await page.evaluate(() => {
      const bare = h => h.replace(/<[^>]+>/g, '').replace(/[\u0591-\u05C7]/g, '').trim();
      let inMishnah = null;
      const bad = [];
      for (const d of DAF_INDEX) {
        for (const s of ((DAF_CONTENT[d.id] || {}).sugyot || [])) {
          for (const l of (s.lines || []).filter(Boolean)) {
            // Not מתניתין, a Gemara word. A chapter opens its Mishnah with no
            // Hebrew heading; the English carries it.
            if (/^מתני[׳'’]/.test(bare(l.he)) || /^MISHNA:/.test(bare(l.en || ''))) inMishnah = true;
            if (/^גמ[׳'’]/.test(bare(l.he))) inMishnah = false;
            if (inMishnah !== null && (l.kind === 'mishna') !== inMishnah) bad.push(l.id);
          }
        }
      }
      return bad;
    });
    expect(wrong).toEqual([]);
  });

  test('study view labels Mishnah and Gemara and sets whole printed lines to one justified measure', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('2a'));
    await expect(page.locator('.line').first()).toBeVisible();
    await expect(page.locator('.line[data-kind="mishna"] .line-tag').first()).toContainText('Mishnah');
    await expect(page.locator('.line[data-kind="gemara"] .line-tag').first()).toContainText('Gemara');
    await expect(page.locator('.line-tag', { hasText: 'Aside' })).toHaveCount(0);

    // Whole printed lines of one segment share a width and are justified.
    const full = page.locator('.line[data-gemara-line-id="yoma-002a-l08"] .vilna-row[data-vmode="full"] .vilna-row-text');
    await expect(full.first()).toBeVisible();
    const boxes = await full.evaluateAll(els => els.map(el => ({
      w: Math.round(el.getBoundingClientRect().width),
      align: getComputedStyle(el).textAlignLast,
    })));
    expect(boxes.length).toBeGreaterThan(3);
    for (const b of boxes) {
      expect(b.align).toBe('justify');
      expect(Math.abs(b.w - boxes[0].w)).toBeLessThanOrEqual(2);
    }
    // The Hebrew is drawn in the bundled typeface, not a device fallback.
    expect(await page.evaluate(() => document.fonts.check('500 20px "Frank Ruhl Libre"', 'אבג'))).toBe(true);
    expect(errors).toEqual([]);
  });

  test('Vilna page view shows one row per printed line, Rashi beside it, and links a line to its English and Rashi', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('2a'));
    await expect(page.locator('.line').first()).toBeVisible();
    await page.getByRole('button', { name: 'Vilna page' }).click();
    await expect(page.locator('[data-testid="vilna-page"]')).toBeVisible();
    await expect(page.locator('.line')).toHaveCount(0);

    const expected = await page.evaluate(printedRows, '2a');
    const shown = await page.locator('.vp-row').evaluateAll(els => els.map(el => Number(el.dataset.vilnaRow)));
    expect(shown).toEqual(expected);

    // Every linked Rashi line is on the page, in order, in Rashi script.
    const rashiIds = await page.evaluate(() => DAF_CONTENT['2a'].rashiLines.filter(r => (r.linkedGemaraLineIds || []).length).map(r => r.id));
    expect(await page.locator('.vp-rashi-row').evaluateAll(els => els.map(el => el.dataset.vpRashiId))).toEqual(rashiIds);
    expect(await page.evaluate(() => document.fonts.check('400 16px "Noto Rashi Hebrew"', 'אבג'))).toBe(true);

    // On amud alef Rashi takes the right (inner) margin.
    await expect(page.locator('.vpage[data-shaped="1"]')).toBeVisible();
    const rashiBox = await page.locator('.vp-rashi-row[data-slot="col"]').nth(5).boundingBox();
    const rowBox = await page.locator('.vp-row[data-vilna-row="10"]').boundingBox();
    expect(rashiBox.x).toBeGreaterThan(rowBox.x + rowBox.width - 1);

    // Tapping a Hebrew line marks its English and lists its Rashi.
    await page.locator('.vp-piece[data-gemara-line-id="yoma-002a-l08"]').first().click();
    const seg = page.locator('.vpage-en-seg[data-en-for="yoma-002a-l08"]');
    await expect(seg).toHaveClass(/is-sel/);
    const linked = await page.evaluate(() => DAF_CONTENT['2a'].rashiLines.filter(r => (r.linkedGemaraLineIds || []).includes('yoma-002a-l08')).length);
    await expect(seg.locator('.vpage-en-rashi-item')).toHaveCount(linked);
    await expect(page.locator('.vp-rashi-row.is-linked')).toHaveCount(linked);

    // The choice persists, and Study view restores the sugya layout.
    await page.reload();
    await expect(page.locator('[data-testid="vilna-page"]')).toBeVisible();
    await page.getByRole('button', { name: 'Study view' }).click();
    await expect(page.locator('.line').first()).toBeVisible();
    expect(errors).toEqual([]);
  });

  test('Vilna page view shows the print wording line for line, and can switch to the vocalized text', async ({ page }) => {
    const errors = collectPageErrors(page);
    const norm = (t) => t.replace(/\s+/g, ' ').trim();
    for (const daf of ['2a', '2b', '9b']) {
      await page.goto(DAF(daf));
      await expect(page.locator('.line, .vp-row').first()).toBeVisible();
      if (daf === '2a') await page.getByRole('button', { name: 'Vilna page' }).click();
      await expect(page.locator('.vp-wording[data-print-ready="1"]')).toBeVisible();
      // The module's own printed line list, one string per printed line.
      const printed = await page.evaluate(async (d) => (await (await fetch(`modules/yoma/assets/talmuddev/${d}.json`)).json()).lines, daf);
      await expect(page.locator('.vp-row')).toHaveCount(printed.length);
      const shown = await page.locator('.vp-row').evaluateAll(rows => rows.map(r => [...r.querySelectorAll('.vp-piece')].map(x => x.textContent).join(' ')));
      expect(shown.map(norm)).toEqual(printed.map(norm));
      // No vowel points in the print wording.
      expect(shown.join('')).not.toMatch(/[\u05B0-\u05BC]/);
    }
    // 9b line 22 is shared by two segments: each part answers to its own segment.
    const parts = page.locator('.vp-row[data-vilna-row="22"] .vp-piece');
    await expect(parts).toHaveCount(2);
    await expect(parts.nth(1)).toHaveText('שפיכות');
    await expect(parts.nth(1)).toHaveAttribute('data-gemara-line-id', 'yoma-009b-l22');

    await page.getByRole('button', { name: 'Vocalized' }).click();
    await expect(page.locator('.vp-wording[data-print-ready="0"]')).toBeVisible();
    expect(await page.locator('.vp-row').first().innerText()).toMatch(/[\u05B0-\u05BC]/);
    await page.getByRole('button', { name: 'Print wording' }).click();
    await expect(page.locator('.vp-wording[data-print-ready="1"]')).toBeVisible();
    expect(errors).toEqual([]);
  });

  test('Vilna page view shows the Tosafot column line for line on the outer margin', async ({ page }) => {
    const errors = collectPageErrors(page);
    const norm = (t) => t.replace(/\s+/g, ' ').trim();
    await page.goto(DAF('2a'));
    await expect(page.locator('.line, .vp-row').first()).toBeVisible();
    await page.getByRole('button', { name: 'Vilna page' }).click();
    for (const daf of ['2a', '3b']) {
      if (daf !== '2a') await page.goto(DAF(daf));
      const tos = page.getByTestId('vilna-tosafot');
      await expect(tos).toBeVisible();
      const lines = await page.evaluate(async (d) => (await (await fetch(`modules/yoma/assets/tosafot/${d}.json`)).json()).lines, daf);
      const body = lines.filter(l => !l.catchword);
      await expect(tos.locator('.vp-tos-row:not([data-catchword])')).toHaveCount(body.length);
      const shown = await tos.locator('.vp-tos-row:not([data-catchword])').evaluateAll(rows => rows.map(r => r.textContent));
      expect(shown.map(norm)).toEqual(body.map(l => norm(l.runs.map(r => r[1]).join(''))));
      // Outer margin: left of the Gemara on amud alef, right of it on amud bet; Rashi is on the other side.
      await expect(page.locator('.vpage[data-shaped="1"]')).toBeVisible();
      const tb = await tos.locator('.vp-tos-row[data-slot="col"]').nth(5).boundingBox();
      const gb = await page.locator('.vp-row[data-vilna-row="6"]').boundingBox();
      const rb = await page.locator('.vp-rashi-row[data-slot="col"]').nth(5).boundingBox();
      if (daf === '2a') { expect(tb.x + tb.width).toBeLessThanOrEqual(gb.x + 1); expect(rb.x).toBeGreaterThanOrEqual(gb.x + gb.width - 1); }
      else { expect(tb.x).toBeGreaterThanOrEqual(gb.x + gb.width - 1); expect(rb.x + rb.width).toBeLessThanOrEqual(gb.x + 1); }
      // The first comment opens with its large word and heading.
      await expect(tos.locator('.vp-tos-row').first().locator('.vp-tos-big')).toHaveCount(1);
    }
    // The column can be switched off and the choice persists.
    await page.getByRole('button', { name: 'Tosafot' }).click();
    await expect(page.getByTestId('vilna-tosafot')).toHaveCount(0);
    await page.reload();
    await expect(page.locator('.vp-row').first()).toBeVisible();
    await expect(page.getByTestId('vilna-tosafot')).toHaveCount(0);
    await page.getByRole('button', { name: 'Tosafot' }).click();
    await expect(page.getByTestId('vilna-tosafot')).toBeVisible();
    // A page with no Tosafot shows no column and no switch.
    await page.goto(DAF('28b'));
    await expect(page.locator('.vp-row').first()).toBeVisible();
    await expect(page.getByTestId('vilna-tosafot')).toHaveCount(0);
    await expect(page.getByRole('button', { name: 'Tosafot' })).toHaveCount(0);
    expect(errors).toEqual([]);
  });

  test('on amud bet Rashi takes the left margin, and the Gemara widens over each commentary where it ends', async ({ page }) => {
    await page.goto(DAF('3b'));
    await expect(page.locator('.line').first()).toBeVisible();
    await page.getByRole('button', { name: 'Vilna page' }).click();
    // Wait until the page has measured its rows and laid itself out.
    await expect(page.locator('.vpage[data-shaped="1"]')).toBeVisible();
    const box = (sel) => page.locator(sel).boundingBox();
    const rashiCol = page.locator('.vp-rashi-row[data-slot="col"]');
    const tosCol = page.locator('.vp-tos-row[data-slot="col"]');
    const rashi = await rashiCol.nth(5).boundingBox();
    const rashiLast = await rashiCol.last().boundingBox();
    const tosLast = await tosCol.last().boundingBox();
    const narrow = await box('.vp-row[data-vilna-row="10"]');
    const wide = await box('.vp-row[data-vilna-row="45"]');
    const full = await box('.vp-row[data-vilna-row="53"]');
    // Rashi on the left of the Gemara, Tosafot on the right.
    expect(rashi.x + rashi.width).toBeLessThan(narrow.x + 1);
    expect(tosLast.x).toBeGreaterThan(narrow.x + narrow.width - 1);
    // Printed line 40 on: Rashi has ended and the Gemara runs over its column.
    await expect(page.locator('.vp-row[data-vilna-row="45"]')).toHaveAttribute('data-wide', 'inner');
    expect(wide.width).toBeGreaterThan(narrow.width * 1.3);
    expect(Math.abs(wide.x - rashi.x)).toBeLessThan(2);
    expect(wide.y).toBeGreaterThan(rashiLast.y + rashiLast.height - 2);
    // The last lines span the page, below the end of Tosafot.
    await expect(page.locator('.vp-row[data-vilna-row="53"]')).toHaveAttribute('data-full', '1');
    expect(full.width).toBeGreaterThan(wide.width * 1.2);
    expect(full.y).toBeGreaterThan(tosLast.y + tosLast.height - 2);
    // Both commentaries open with wide lines above the Gemara.
    const first = await box('.vp-row[data-vilna-row="1"]');
    for (const sel of ['.vp-rashi-row[data-lead="1"]', '.vp-tos-row[data-lead="1"]']) {
      await expect(page.locator(sel)).toHaveCount(4);
      const lead = await page.locator(sel).last().boundingBox();
      expect(lead.y + lead.height).toBeLessThan(first.y + 2);
      expect(lead.width).toBeGreaterThan(rashi.width * 1.4);
    }
  });

  test('the Vilna page places every printed line without overlap, whatever shape the page takes', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF_FULL('2a'));
    await expect(page.locator('.line, .vp-row').first()).toBeVisible();
    await page.getByRole('button', { name: 'Vilna page' }).click();
    // 2a: boxed opening word. 3a, 10b: commentary carries on under a short
    // Gemara. 4b, 18a: Tosafot ends early. 28b: no Tosafot, Rashi on both sides.
    // VILNA_ALL=1 checks every page of the tractate (run it after changing the solver).
    const all = await page.evaluate(() => Object.keys(DAF_CONTENT));
    const dafs = process.env.VILNA_ALL ? all : ['2a', '3a', '3b', '4b', '10b', '18a', '28b', '56a', '88a'];
    if (process.env.VILNA_ALL) test.setTimeout(600000);
    for (const daf of dafs) {
      if (daf !== '2a') await page.goto(DAF(daf));
      await expect(page.locator('.vpage[data-shaped="1"]')).toBeVisible();
      const measure = () => page.evaluate(() => {
        const body = document.querySelector('.vp-body').getBoundingClientRect();
        const rows = [...document.querySelectorAll('.vp-body .vp-row, .vp-body .vp-rashi-row, .vp-body .vp-tos-row')].map(el => {
          const r = el.getBoundingClientRect();
          // The text itself (not the line number beside a Gemara row) stays inside its box.
          const range = document.createRange();
          const parts = el.classList.contains('vp-row') ? [...el.querySelectorAll('.vp-piece')] : [el];
          let over = 0;
          parts.forEach(part => { range.selectNodeContents(part); const t = range.getBoundingClientRect(); over = Math.max(over, r.left - t.left, t.right - r.right); });
          return { x0: r.left, x1: r.right, y0: r.top, y1: r.bottom, over };
        });
        let overlaps = 0;
        for (let i = 0; i < rows.length; i++) for (let j = i + 1; j < rows.length; j++) {
          const a = rows[i], b = rows[j];
          if (Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) > 2 && Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) > 2) overlaps++;
        }
        const outside = rows.filter(r => r.x0 < body.left - 2 || r.x1 > body.right + 2 || r.y1 > body.bottom + 2 || r.y0 < body.top - 2).length;
        const spill = rows.filter(r => r.over > 3).length;
        return { n: rows.length, overlaps, outside, spill };
      });
      // The page measures again when a late font subset arrives, so let it settle.
      await page.evaluate(() => document.fonts.ready);
      await expect.poll(async () => { const r = await measure(); return r.overlaps + r.outside + r.spill; }, { timeout: 5000 }).toBe(0).catch(() => {});
      const res = await measure();
      expect(res.n, daf).toBeGreaterThan(20);
      expect({ daf, overlaps: res.overlaps, outside: res.outside, spill: res.spill }).toEqual({ daf, overlaps: 0, outside: 0, spill: 0 });
    }
    // 3a: the Gemara is short, so both commentaries carry on beneath it in wide lines.
    await page.goto(DAF('3a'));
    await expect(page.locator('.vpage[data-shaped="1"]')).toBeVisible();
    const lastGem = await page.locator('.vp-row').last().boundingBox();
    const under = page.locator('.vp-tos-row[data-slot="full"]');
    expect(await under.count()).toBeGreaterThan(5);
    expect((await under.first().boundingBox()).y).toBeGreaterThan(lastGem.y + lastGem.height - 2);
    // 28b: the print has no Tosafot here and runs Rashi down both margins.
    await page.goto(DAF('28b'));
    await expect(page.locator('.vpage[data-shaped="1"]')).toBeVisible();
    const inner = await page.locator('.vp-rashi-row[data-side="inner"][data-slot="col"]').nth(3).boundingBox();
    const outer = await page.locator('.vp-rashi-row[data-side="outer"][data-slot="col"]').nth(3).boundingBox();
    const gem = await page.locator('.vp-row[data-vilna-row="10"]').boundingBox();
    expect(inner.x + inner.width).toBeLessThan(gem.x + 1);
    expect(outer.x).toBeGreaterThan(gem.x + gem.width - 1);
    expect(errors).toEqual([]);
  });
});
