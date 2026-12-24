/* global TRACTATE_META, DAF_CONTENT */
import { readFileSync } from 'node:fs';
import { test, expect } from '@playwright/test';

// Kiddushin came in page by page. This spec checks what is particular to that, and
// holds both while pages are missing and once the tractate is whole. Which pages there are, and how many topics each has,
// comes from the page files, so a new page is covered the day it lands. Fields
// and Rashi associations are checked on every page by `npm run test:browser:kiddushin`.
const DAFS = JSON.parse(readFileSync('modules/kiddushin/coverage.json', 'utf8')).enrichedDaf;
const topics = daf => JSON.parse(readFileSync(`modules/kiddushin/assets/pages/${daf}.json`, 'utf8')).counts.length;
const PAGES = Object.fromEntries(DAFS.map(daf => [daf, topics(daf)]));
const FIRST = DAFS[0], LAST = DAFS[DAFS.length - 1];
const num = daf => parseInt(daf, 10) * 2 + (daf.endsWith('b') ? 1 : 0);
const name = n => Math.floor(n / 2) + (n % 2 ? 'b' : 'a');
const PAIRS = DAFS.slice(1).map((daf, i) => [DAFS[i], daf]);
const RUN_ENDS = [...PAIRS.filter(([a, b]) => num(b) !== num(a) + 1).map(([a]) => a), LAST];
const RUN_STARTS = [FIRST, ...PAIRS.filter(([a, b]) => num(b) !== num(a) + 1).map(([, b]) => b)];
const SPAN = RUN_STARTS.map((a, i) => (a === RUN_ENDS[i] ? a : `${a}-${RUN_ENDS[i]}`)).join(', ');
// A few pages to a test, so a growing tractate never outgrows one test's time.
const GROUPS = Array.from({ length: Math.ceil(DAFS.length / 6) }, (_, i) => DAFS.slice(i * 6, i * 6 + 6));
const url = (daf) => `/index.html?module=kiddushin&daf=${daf}`;

function collectPageErrors(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error') errors.push(message.text());
  });
  return errors;
}

for (const group of GROUPS) test(`every page shows its topics, Rashi and the right checked status: ${group[0]} to ${group.at(-1)}`, async ({ page }) => {
  const errors = collectPageErrors(page);
  for (const daf of group) {
    await page.goto(url(daf));
    await expect(page.locator('.sugya')).toHaveCount(PAGES[daf]);
    // The notice stands on every topic that the build does not list as checked.
    const unchecked = await page.evaluate(d => {
      const checked = new Set(TRACTATE_META.checkedSugyot || []);
      return DAF_CONTENT[d].sugyot.filter(s => !checked.has(s.id)).length;
    }, daf);
    await expect(page.locator('.sugya').filter({ hasText: 'Not yet checked' })).toHaveCount(unchecked);
    await page.locator('.rashi-badge').first().click();
    await expect(page.locator('.rashi-inline').first()).toBeVisible();
  }
  expect(errors).toEqual([]);
});

for (const group of GROUPS) test(`the Vilna page places every printed line without overlap: ${group[0]} to ${group.at(-1)}`, async ({ page }) => {
  const errors = collectPageErrors(page);
  await page.goto(url(group[0]));
  await expect(page.locator('.line').first()).toBeVisible();
  await page.getByRole('button', { name: 'Vilna page' }).click();
  for (const daf of group) {
    if (daf !== group[0]) await page.goto(url(daf));
    await expect(page.locator('.vpage[data-shaped="1"]')).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    const overlaps = () => page.evaluate(() => {
      const rows = [...document.querySelectorAll('.vp-body .vp-row, .vp-body .vp-rashi-row, .vp-body .vp-tos-row')]
        .map(el => el.getBoundingClientRect());
      let n = 0;
      rows.forEach((a, i) => rows.slice(i + 1).forEach(b => {
        if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2
          && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2) n += 1;
      }));
      return rows.length > 20 ? n : -1;
    });
    await expect.poll(overlaps, { message: daf }).toBe(0);
  }
  expect(errors).toEqual([]);
});

test('a page that is not here yet is never offered', async ({ page }) => {
  if (num(FIRST) > 4) {
    await page.goto(url(name(num(FIRST) - 1)));
    await expect(page.locator('.sugya')).toHaveCount(PAGES[FIRST]);
  }
  await page.goto(url(FIRST));
  await expect(page.getByRole('button', { name: /previous daf/i })).toBeDisabled();
  await page.goto(url(LAST));
  await expect(page.getByRole('button', { name: /next daf/i })).toBeDisabled();
  // The daf picker finds the pages that are here and no other.
  await page.goto('/index.html');
  await expect(page.locator('.landing')).toBeVisible();
  await page.keyboard.press('/');
  const missing = Array.from({ length: num('82b') - 3 }, (_, i) => name(i + 4)).find(daf => !PAGES[daf]);
  for (const [daf, here] of [[LAST, true], [missing, false]]) {
    if (!daf) continue;
    await page.locator('.picker input').fill(`kiddushin ${daf}`);
    if (!here) await expect(page.locator('.picker')).toContainText('Nothing found');
    await expect(page.locator('.picker .modal-row').filter({ hasText: `Kiddushin ${daf}` })).toHaveCount(here ? 1 : 0);
  }
});

// The build drops `partial` from manifest.js when the last page is in.
const WHOLE = DAFS.length === num('82b') - num('2a') + 1;
test(`the home page says that Kiddushin is here ${WHOLE ? 'in full' : 'in part'}`, async ({ page }) => {
  await page.goto('/index.html');
  const button = page.locator('.landing-cta-row a[href="?module=kiddushin"]');
  await expect(button).toContainText(WHOLE ? 'Kiddushin' : `Kiddushin ${SPAN}`);
  await expect(button).toBeInViewport();
  const cell = page.locator('.shas-cell-live[href="?module=kiddushin"]');
  await expect(cell).toContainText(WHOLE ? 'Kiddushin' : SPAN);
  const card = page.locator('.tractate-card[href="?module=kiddushin"]');
  await expect(card).toContainText(RUN_STARTS[0]);
  const note = page.locator('.landing-beta-note');
  if (WHOLE) {
    await expect(card).not.toContainText('In part');
    await expect(note).toContainText(/All of Yoma\b.*\bKiddushin\b.* are live/);
  } else {
    await expect(card).toContainText('In part');
    await expect(note).toContainText('All of Yoma is live.');
    await expect(note).toContainText('is here too');
  }
});

test('the Kiddushin button at the top of the home page opens its first page, on a phone too', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/index.html');
  const button = page.locator('.landing-cta-row a[href="?module=kiddushin"]');
  await expect(button).toBeInViewport();
  await button.click();
  await expect(page.locator('.sugya')).toHaveCount(PAGES[FIRST]);
});
