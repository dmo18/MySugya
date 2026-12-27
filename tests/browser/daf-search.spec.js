/* global MYSUGYA_MANIFEST */
/* global DAF_INDEX, DAF_CONTENT */
import { readFileSync } from 'node:fs';
import { test, expect } from '@playwright/test';

// The daf picker (shared/daf_picker.jsx): one dialog for the home page and the
// reader, with a grid of daf numbers and a search across every tractate.
const KIDDUSHIN = JSON.parse(readFileSync('modules/kiddushin/coverage.json', 'utf8')).enrichedDaf;
const DAF = (id) => `/index.html?module=yoma&daf=${id}`;
const box = (page) => page.locator('.modal-search input');
const rows = (page) => page.locator('.modal-row');

function collectPageErrors(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  return errors;
}

async function openPicker(page, daf = '2a') {
  await page.goto(DAF(daf));
  // Wait for the page to listen for keys before pressing them.
  await expect(page.locator('.sugya').first()).toBeVisible();
  await page.keyboard.press(`${process.platform === 'darwin' ? 'Meta' : 'Control'}+k`);
  await expect(box(page)).toBeVisible();
}

test.describe('Daf grid', () => {
  test('lists every page once, opens on the current perek and shades finished pages', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.addInitScript(() => {
      localStorage.setItem('yoma:completed', '["22a","22b"]');
      localStorage.setItem('yoma:bookmarks', '["23a"]');
    });
    await openPicker(page, '24a');
    const want = await page.evaluate(() => DAF_INDEX.filter(d => d.status !== 'title').map(d => d.id));
    const cells = page.locator('.picker-daf');
    expect(await cells.evaluateAll(els => els.map(el => el.firstChild.textContent))).toEqual(want);
    await expect(page.locator('.picker-perek[open]')).toHaveCount(1);
    await expect(page.locator('.picker-perek[open] summary')).toContainText('2 of 13 done');
    await expect(page.locator('.picker-daf[aria-current="page"]')).toHaveText('24a');
    await expect(page.locator('.picker-daf[data-done]')).toHaveCount(2);
    await expect(page.getByRole('button', { name: 'Yoma 23a, bookmarked' })).toBeVisible();
    // The title page and the list of chapters are still reachable.
    await expect(page.locator('.picker-front button')).toHaveCount(2);
    expect(errors).toEqual([]);
  });

  test('changes tractate and opens a page there; Back returns to the page before', async ({ page }) => {
    await openPicker(page);
    await page.getByRole('button', { name: 'Kiddushin', exact: true }).click();
    await expect(page.locator('.picker-daf')).toHaveText(KIDDUSHIN);
    // Chapters are folded; open the one that holds the page.
    const chapter = page.locator('details').filter({ has: page.getByRole('button', { name: 'Kiddushin 43a', includeHidden: true }) });
    if (!await chapter.evaluate(el => el.open)) await chapter.locator('summary').click();
    await page.getByRole('button', { name: 'Kiddushin 43a' }).click();
    await expect(page).toHaveURL(/module=kiddushin&daf=43a/);
    await expect(page.locator('.sugya').first()).toBeVisible();
    await page.goBack();
    await expect(page).toHaveURL(/module=yoma&daf=2a/);
  });

  test('Back, Escape, the cross and a click outside all close it and stay on the page', async ({ page }) => {
    await openPicker(page, '3a');
    const closers = [
      () => page.goBack(),
      () => page.keyboard.press('Escape'),
      () => page.getByRole('button', { name: 'Close' }).click(),
      () => page.locator('.modal-backdrop').click({ position: { x: 5, y: 5 } }),
    ];
    for (const close of closers) {
      if (!await box(page).isVisible()) await page.getByRole('button', { name: 'Open daf picker' }).click();
      await expect(box(page)).toBeVisible();
      await close();
      await expect(page.locator('.modal-backdrop')).toHaveCount(0);
      await expect(page).toHaveURL(/daf=3a/);
    }
    // No history step is left behind: one page forward, one Back.
    await page.getByRole('button', { name: 'Next daf' }).click();
    await expect(page).toHaveURL(/daf=3b/);
    await page.goBack();
    await expect(page).toHaveURL(/daf=3a/);
  });
});

test.describe('Search', () => {
  test('a daf number, in English or Hebrew, finds exactly that daf', async ({ page }) => {
    const errors = collectPageErrors(page);
    await openPicker(page);
    for (const [q, want] of [['19b', ['19b']], ['yoma 19', ['19a', '19b']], ['daf 19a', ['19a']], ['Kiddushin 43b', ['43b']], ['perek 8', null]]) {
      await box(page).fill(q);
      if (want) await expect(rows(page).locator('.n')).toContainText(want);
      else await expect(rows(page).first()).toContainText('74a');
    }
    for (const q of ['יט:', 'י״ט ע״ב', 'יומא יט:', 'דף יט עמוד ב']) {
      await box(page).fill(q);
      await expect(rows(page).first().locator('.n')).toContainText('Yoma 19b');
    }
    expect(errors).toEqual([]);
  });

  test('every page number reads back in Hebrew, and no two pages of a tractate share one', async ({ page }) => {
    await page.goto('/index.html?module=bavakamma&daf=102a');
    await expect(page.locator('.chrome-daf-he').first()).toHaveText('קב.');
    await page.goto('/index.html?module=bavakamma&daf=115b');
    await expect(page.locator('.chrome-daf-he').first()).toHaveText('קטו:');
    await openPicker(page);
    for (const [q, want] of [['ב.', 'Yoma 2a'], ['דף ט עמוד ב', 'Yoma 9b'], ['בבא קמא קב.', 'Bava Kamma 102a'], ['ק.', 'Bava Kamma 100a'], ['קטז:', 'Bava Kamma 116b']]) {
      await box(page).fill(q);
      await expect(rows(page).first().locator('.n')).toContainText(want);
    }
    // Each row shows its own page number in Hebrew: read all of them back.
    const wrong = [];
    for (const [mod, name] of await page.evaluate(() => MYSUGYA_MANIFEST.map(m => [m.title_he, m.title]))) {
      for (const n of [2, 9, 10, 15, 16, 80]) {
        await box(page).fill(`${mod} ${n === 2 ? 'ב' : n === 9 ? 'ט' : n === 10 ? 'י' : n === 15 ? 'טו' : n === 16 ? 'טז' : 'פ'}`);
        const got = await rows(page).locator('.n').allTextContents();
        if (got.length < 2 || !got[0].startsWith(`${name} ${n}a`) || !got[1].startsWith(`${name} ${n}b`)) wrong.push([name, n, got.slice(0, 3)]);
      }
    }
    expect(wrong).toEqual([]);
  });

  test('a topic word finds pages and sugyot in every tractate; choosing one opens its daf', async ({ page }) => {
    await openPicker(page);
    await box(page).fill('agent');
    await expect(rows(page).filter({ hasText: 'Kiddushin' }).first()).toBeVisible();
    await box(page).fill('lottery');
    const texts = await rows(page).allTextContents();
    expect(texts.length).toBeGreaterThan(5);
    for (const t of texts) expect(t.toLowerCase()).toContain('lotter');
    await box(page).fill('19b');
    await rows(page).first().click();
    await expect(page.locator('.modal-backdrop')).toHaveCount(0);
    await expect(page).toHaveURL(/daf=19b/);
    await page.goBack();
    await expect(page).toHaveURL(/daf=2a/);
  });

  test('a sugya title opens the daf at that sugya', async ({ page }) => {
    await openPicker(page);
    const title = await page.evaluate(() => DAF_CONTENT['2a'].sugyot[3].display.title);
    await box(page).fill(title);
    await expect(rows(page)).toHaveCount(1);
    await page.keyboard.press('Enter');
    await expect(page.locator('#yoma-002a-s04')).toBeInViewport();
  });

  test('Hebrew words are found without vowels, and only then is the Hebrew list downloaded', async ({ page }) => {
    const seen = [];
    page.on('request', r => { if (r.url().includes('words.json')) seen.push(r.url()); });
    await openPicker(page);
    await box(page).fill('lottery');
    await expect(rows(page).first()).toBeVisible();
    expect(seen).toEqual([]);
    await box(page).fill('שבעת ימים קודם יום הכפורים');
    await expect(rows(page).first().locator('.n')).toContainText('Yoma 2a');
    await expect(rows(page).first().locator('.picker-he')).toContainText('שבעת ימים קודם יום הכפורים');
    // One list for each tractate in the app.
    expect(seen.length).toBe(await page.evaluate(() => MYSUGYA_MANIFEST.length));
  });

  test('no match says so', async ({ page }) => {
    await openPicker(page);
    await box(page).fill('zzz-no-such-daf-or-topic-zzz');
    await expect(page.getByText('Nothing found. Try a daf number or another word.')).toBeVisible();
    await expect(rows(page)).toHaveCount(0);
  });
});
