import { test, expect } from '@playwright/test';

// The license of the Gemara text and translation (CC BY-NC 4.0) requires these
// credits wherever the text is shown.
test('the reader credits the text and links to the full credits', async ({ page }) => {
  await page.setViewportSize({ width: 412, height: 860 });
  await page.goto('/index.html?module=yoma&daf=2a');
  const credit = page.locator('.footer-credit');
  await expect(credit).toContainText('Koren Publishers');
  await expect(credit).toContainText('Steinsaltz');
  await expect(credit.getByRole('link')).toHaveAttribute('href', 'https://creativecommons.org/licenses/by-nc/4.0/');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(412);
  await page.getByRole('link', { name: 'Credits', exact: true }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Credits');
  for (const name of ['Koren Publishers Jerusalem', 'Steinsaltz', 'Dicta', 'CC BY-NC 4.0', 'talmud.dev', 'HebrewBooks.org', 'Copyright (c) Facebook']) {
    await expect(page.locator('main')).toContainText(name);
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(412);
});

test('the home page and the raw data view link to the credits, and every local link opens', async ({ page, request }) => {
  await page.goto('/index.html');
  await expect(page.locator('.landing-footer').getByRole('link', { name: 'Credits', exact: true })).toHaveAttribute('href', 'about.html');
  await page.goto('/index.html?view=data');
  await expect(page.getByRole('link', { name: 'Credits', exact: true })).toHaveAttribute('href', 'about.html');
  await page.goto('/about.html');
  const hrefs = await page.locator('a').evaluateAll(as => as.map(a => a.getAttribute('href')).filter(h => !/^https?:/.test(h)));
  for (const h of hrefs) expect((await request.get('/' + h)).ok(), h).toBe(true);
});
