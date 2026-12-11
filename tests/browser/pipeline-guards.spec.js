/* global DAF_CONTENT */
import { test, expect } from '@playwright/test';

// Renderer guards added by the 2026-12-11 pipeline review.

test('a line break in Sefaria English keeps the two sentences apart', async ({ page }) => {
  await page.goto('/index.html?module=yoma&daf=5b');
  await expect(page.locator('article.sugya').first()).toBeVisible();
  const text = await page.locator('body').textContent();
  expect(text).toContain('the inauguration. Rav Mesharshiyya said');
  expect(text).not.toContain('inauguration.Rav');
});

test('kept formatting tags carry no attributes, whatever the data holds', async ({ page }) => {
  // Serve 2a with an event-handler attribute planted on a bold tag.
  await page.route('**/modules/yoma/learning_data.js*', async route => {
    const response = await route.fetch();
    const body = (await response.text()).replace('en: "<strong>MISHNA:</strong> <b>Seven days p', 'en: "<strong>MISHNA:</strong> <b>Seven days p</b> <b onmouseover=\\"window.__pwned=1\\" style=\\"color:red\\">planted</b> ');
    await route.fulfill({ response, body });
  });
  await page.goto('/index.html?module=yoma&daf=2a');
  await expect(page.locator('article.sugya').first()).toBeVisible();
  const planted = page.locator('b', { hasText: 'planted' }).first();
  await expect(planted).toBeAttached();
  expect(await planted.evaluate(el => el.attributes.length)).toBe(0);
  await planted.hover();
  expect(await page.evaluate(() => window.__pwned)).toBeUndefined();
});
