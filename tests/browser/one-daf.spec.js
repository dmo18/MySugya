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

test('another tractate\'s data is refused, never shown under this one\'s name', async ({ page }) => {
  await page.route('**/modules/yoma/learning_data.js*', async route => {
    await route.fulfill({ response: await route.fetch({ url: route.request().url().replace('/yoma/', '/kiddushin/') }) });
  });
  await page.goto(url('2a', '&data=full'));
  await expect(page.getByText('received the data of another tractate')).toBeVisible();
  await expect(page.locator('.sugya')).toHaveCount(0);
  await page.goto('/index.html?module=yoma&view=data');
  await expect(page.getByText('belongs to another tractate')).toBeVisible();
});

test('a page file from another version never reloads by itself when nothing can be remembered', async ({ page }) => {
  await page.addInitScript(() => Object.defineProperty(window, 'sessionStorage', { get() { throw new Error('blocked'); } }));
  await page.route('**/daf/21a.json*', async route => {
    const response = await route.fetch();
    await route.fulfill({ response, json: { ...(await response.json()), v: 'newer' } });
  });
  let loads = 0;
  page.on('load', () => { loads += 1; });
  await page.goto(url('21a'));
  await expect(page.getByText('This daf did not load.')).toBeVisible();
  expect(loads).toBe(1);
});

test('the Vilna page refuses another page\'s printed text and marks corrected English', async ({ page }) => {
  await page.route('**/talmuddev/3a.json*', async route => {
    await route.fulfill({ response: await route.fetch({ url: route.request().url().replace('3a.json', '2a.json') }) });
  });
  await page.goto(url('3a'));
  const marks = page.locator('.en-corrected');
  await expect(page.locator('.sugya').first()).toBeVisible();
  const want = await marks.evaluateAll(els => els.map(e => e.title));
  expect(want.length).toBeGreaterThan(0);
  await page.getByRole('button', { name: 'Vilna page' }).click();
  await expect(page.locator('.vpage-en .en-corrected')).toHaveCount(want.length);
  expect(await marks.evaluateAll(els => els.map(e => e.title))).toEqual(want);
  await expect(page.locator('.vp-wording')).toHaveAttribute('data-print-ready', '0');
  expect(await page.evaluate(() => document.querySelector('.vp-body').textContent.includes('שבעת ימים קודם'))).toBe(false);
});
