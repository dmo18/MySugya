/* global TRACTATE_META, DAF_CONTENT */
import { test, expect } from '@playwright/test';

// Kiddushin is a partial tractate: 42a to 44b only. This spec checks what is
// particular to it. Its fields and Rashi associations are checked on every page
// by `npm run test:browser:kiddushin`.
const PAGES = { '42a': 3, '42b': 3, '43a': 3, '43b': 2, '44a': 3, '44b': 3 };
const url = (daf) => `/index.html?module=kiddushin&daf=${daf}`;

function collectPageErrors(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error') errors.push(message.text());
  });
  return errors;
}

test('all six pages show their topics, Rashi and the right checked status', async ({ page }) => {
  const errors = collectPageErrors(page);
  for (const [daf, topics] of Object.entries(PAGES)) {
    await page.goto(url(daf));
    await expect(page.locator('.sugya')).toHaveCount(topics);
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

test('the Vilna page places every printed line of all six pages without overlap', async ({ page }) => {
  const errors = collectPageErrors(page);
  await page.goto(url('42a'));
  await expect(page.locator('.line').first()).toBeVisible();
  await page.getByRole('button', { name: 'Vilna page' }).click();
  for (const daf of Object.keys(PAGES)) {
    if (daf !== '42a') await page.goto(url(daf));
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

test('the pages before 42a and after 44b are not offered', async ({ page }) => {
  await page.goto(url('41b'));
  await expect(page.locator('.sugya')).toHaveCount(PAGES['42a']);
  await expect(page.getByRole('button', { name: /previous daf/i })).toBeDisabled();
  await page.goto(url('44b'));
  await expect(page.getByRole('button', { name: /next daf/i })).toBeDisabled();
});

test('the home page says that Kiddushin is here in part', async ({ page }) => {
  await page.goto('/index.html');
  const button = page.locator('.landing-cta-row a[href="?module=kiddushin"]');
  await expect(button).toContainText('Kiddushin 42a-44b');
  await expect(button).toBeInViewport();
  const cell = page.locator('.shas-cell-live[href="?module=kiddushin"]');
  await expect(cell).toContainText('42a-44b');
  await expect(page.locator('.tractate-card[href="?module=kiddushin"]')).toContainText('In part');
});

test('the Kiddushin button at the top of the home page opens 42a, on a phone too', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/index.html');
  const button = page.locator('.landing-cta-row a[href="?module=kiddushin"]');
  await expect(button).toBeInViewport();
  await button.click();
  await expect(page.locator('.sugya')).toHaveCount(PAGES['42a']);
});
