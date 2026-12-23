/* global DAF_CONTENT */
import { test, expect } from '@playwright/test';

// The daf page around the text: what comes before the Gemara, the sugya
// image, side-by-side columns on a wide screen, and the dark theme.
const DAF = (id) => `/index.html?module=yoma&daf=${id}`;
const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64');

test('the question comes first and everything else before the text folds into one line', async ({ page }) => {
  await page.setViewportSize({ width: 412, height: 839 });
  await page.goto(DAF('2a'));
  await expect(page.locator('.sugya').first()).toBeVisible();
  const sugya = page.locator('#yoma-002a-s02');
  const data = await page.evaluate(() => {
    const s = DAF_CONTENT['2a'].sugyot[1];
    return { q: s.learning.learnerQuestion, short: s.display.shortSummary, one: s.display.oneLine, take: s.learning.takeaway.text };
  });
  await expect(sugya.locator('.sg-question')).toContainText(data.q);
  await expect(sugya.getByText(data.short, { exact: true })).toBeHidden();
  // From the title to the first Hebrew line: less than one phone screen.
  const gap = await sugya.evaluate(el => el.querySelector('.line-he').getBoundingClientRect().top - el.querySelector('.sugya-title').getBoundingClientRect().top);
  expect(gap).toBeLessThan(600);
  await sugya.locator('.sg-more > summary').click();
  await expect(sugya.getByText(data.short, { exact: true })).toBeVisible();
  await expect(sugya.locator('.sugya-one-line')).toHaveText(data.one);
  await expect(sugya.locator('.learn-takeaway')).toContainText(data.take);
});

test('an approved image shows under the title and opens full screen; a sugya without one shows no box', async ({ page }) => {
  await page.route('**/modules/yoma/index.json*', async route => {
    const response = await route.fetch();
    const index = await response.json();
    index.meta.sugyaImages = {
      'yoma-002a-s02': { file: 'yoma-002a-s02.png', alt: 'The Stone House chamber', width: 3, height: 2 },
      'yoma-002a-s03': { file: 'missing.png', alt: 'Missing', width: 3, height: 2 },
      'yoma-002a-s04': { file: '../../x.png', alt: 'Outside', width: 3, height: 2 },
    };
    await route.fulfill({ response, json: index });
  });
  await page.route('**/assets/images/yoma-002a-s02.png*', route => route.fulfill({ contentType: 'image/png', body: PNG }));
  await page.route('**/assets/images/missing.png*', route => route.fulfill({ status: 404, body: '' }));
  await page.goto(DAF('2a'));
  const sugya = page.locator('#yoma-002a-s02');
  await sugya.scrollIntoViewIfNeeded();
  await expect(sugya.getByRole('img', { name: 'The Stone House chamber' })).toBeVisible();
  await expect(page.locator('#yoma-002a-s01 .sugya-figure')).toHaveCount(0);
  await expect(page.locator('#yoma-002a-s04 .sugya-figure')).toHaveCount(0);
  await page.locator('#yoma-002a-s03').scrollIntoViewIfNeeded();
  await expect(page.locator('#yoma-002a-s03 .sugya-figure')).toHaveCount(0);

  await sugya.getByRole('button', { name: /enlarge image/i }).click();
  await expect(page.locator('dialog.sugya-lightbox')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.locator('dialog.sugya-lightbox')).toHaveCount(0);
});

test('on a wide screen the English sits beside the Hebrew and never overlaps it', async ({ page }) => {
  for (const [width, size] of [[1100, 1.4], [1366, 1.4], [1366, 2]]) {
    await page.setViewportSize({ width, height: 850 });
    await page.addInitScript(fs => localStorage.setItem('mysugya:tweaks', JSON.stringify({ fontSizeHe: fs })), size);
    await page.goto(DAF('18b'));
    await expect(page.locator('.vilna-row[data-vmode]').first()).toBeVisible();
    const bad = await page.locator('.line').evaluateAll(els => els.filter(el => {
      const en = el.querySelector('.line-en').getBoundingClientRect();
      return [...el.querySelectorAll('.vilna-row-text, .vilna-row-num')].some(r => {
        const b = r.getBoundingClientRect();
        return b.left < en.right || b.right > el.getBoundingClientRect().right + 1;
      });
    }).length);
    expect(bad).toBe(0);
  }
  // On a phone the English stays under the Hebrew.
  await page.setViewportSize({ width: 412, height: 839 });
  const under = await page.locator('.line').first().evaluate(el => el.querySelector('.line-en').getBoundingClientRect().top >= el.querySelector('.line-he').getBoundingClientRect().bottom - 1);
  expect(under).toBe(true);
});

test('the theme follows the device until the reader chooses one', async ({ page }) => {
  const mode = () => page.evaluate(() => document.documentElement.getAttribute('data-mode'));
  await page.emulateMedia({ colorScheme: 'dark' });
  await page.goto(DAF('2a'));
  await expect(page.locator('.sugya').first()).toBeVisible();
  expect(await mode()).toBe('dark');
  await page.emulateMedia({ colorScheme: 'light' });
  await expect.poll(mode).toBe('light');
  await page.evaluate(() => localStorage.setItem('mysugya:tweaks', JSON.stringify({ theme: 'dark' })));
  await page.reload();
  await expect(page.locator('.sugya').first()).toBeVisible();
  expect(await mode()).toBe('dark');
});
