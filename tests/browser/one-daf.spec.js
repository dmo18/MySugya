/* global DAF_CONTENT */
import { test, expect } from '@playwright/test';

// The reader downloads a small index and one file per daf, never the complete
// learning_data.js (scripts/split_module_data.mjs).
const url = (daf, more = '') => `/index.html?module=yoma&daf=${daf}${more}`;

function watch(page) {
  const seen = [];
  page.on('request', r => { const m = r.url().match(/modules\/(.+?)(\?|$)/); if (m) seen.push(m[1]); });
  return seen;
}

test('opening, turning the page and following a link load only daf files', async ({ page }) => {
  const seen = watch(page);
  await page.goto(url('19a'));
  await expect(page.locator('.sugya').first()).toBeVisible();
  // The neighbours are fetched ahead.
  await expect.poll(() => ['yoma/daf/18b.json', 'yoma/daf/19b.json'].every(f => seen.includes(f))).toBe(true);
  await page.getByRole('button', { name: 'Next daf' }).click();
  await expect(page.locator('.daf-title-en')).toHaveText('Yoma 19b');
  await expect(page.locator('.sugya').first()).toBeVisible();

  // A related sugya on another daf: its title comes from the index.
  await page.goto(url('8b'));
  const tab = page.locator('.sg-tab[data-tab="related"]').first();
  await tab.click();
  const link = page.locator('.related-list a:visible').first();
  const target = decodeURIComponent((await link.getAttribute('href')).split('#')[1]);
  await link.click();
  await expect(page.locator('#' + target)).toBeInViewport();

  expect(seen.some(f => f.endsWith('learning_data.js'))).toBe(false);
  expect(new Set(seen.filter(f => f.startsWith('yoma/daf/'))).size).toBeLessThan(12);
});

test('a daf reads exactly the same from its own file as from the complete file', async ({ page }) => {
  // 53b, 58b and 67a: a Mishnah running over the foot of a page. 54b: corrected English.
  for (const daf of ['2a', '53b', '54b', '58b', '67a', '88a']) {
    const shown = [];
    for (const more of ['', '&data=full']) {
      await page.goto(url(daf, more));
      await expect(page.locator('.vilna-row[data-vmode]').first()).toBeAttached();
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(150);
      shown.push(await page.evaluate(() => document.querySelector('main.daf').innerHTML.replaceAll('&amp;data=full', '')));
    }
    expect(shown[0].length).toBeGreaterThan(5000);
    expect(shown[0] === shown[1], `${daf} differs`).toBe(true);
  }
});

test('a daf that fails to download says so and can be tried again', async ({ page }) => {
  let fail = true;
  await page.route('**/daf/20a.json*', route => (fail ? route.abort() : route.continue()));
  await page.goto(url('20a'));
  await expect(page.getByText('This daf did not load.')).toBeVisible();
  fail = false;
  await page.getByRole('button', { name: 'Try again' }).click();
  await expect(page.locator('.sugya').first()).toBeVisible();
});

test('without the index the complete file still opens the daf', async ({ page }) => {
  await page.route('**/modules/yoma/index.json*', route => route.fulfill({ status: 500, body: '' }));
  await page.goto(url('2a'));
  await expect(page.locator('.sugya')).toHaveCount(6);
});

test('a daf file from a newer version reloads the page once instead of mixing versions', async ({ page }) => {
  await page.route('**/daf/21a.json*', async route => {
    const response = await route.fetch();
    await route.fulfill({ response, json: { ...(await response.json()), v: 'newer' } });
  });
  let loads = 0;
  page.on('load', () => { loads += 1; });
  await page.goto(url('21a'));
  await expect(page.getByText('This daf did not load.')).toBeVisible();
  expect(loads).toBe(2);
});

test('a daf name outside the pattern never becomes a request', async ({ page }) => {
  const seen = watch(page);
  await page.route('**/modules/yoma/index.json*', async route => {
    const response = await route.fetch();
    const index = await response.json();
    index.dafIndex.splice(index.dafIndex.findIndex(d => d.id === '2a'), 0, { id: '../../x', perek: 1, status: 'rich', topic: 'x' });
    index.dapim['../../x'] = { v: '1', lines: [], sugyot: [] };
    await route.fulfill({ response, json: index });
  });
  await page.goto(url('2a'));
  await expect(page.locator('.sugya').first()).toBeVisible();
  await page.getByRole('button', { name: 'Previous daf' }).click();
  await expect(page.getByText('This daf did not load.')).toBeVisible();
  expect(seen.filter(f => /(^|\/)x\b/.test(f))).toEqual([]);
  expect(await page.evaluate(() => Object.keys(DAF_CONTENT).every(k => /^\d+[ab]$/.test(k)))).toBe(true);
});
