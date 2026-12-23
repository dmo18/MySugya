/* global DAF_CONTENT */
import { test, expect } from '@playwright/test';

// Moving around a daf on a phone: history, the header, the sugya buttons and
// the Rashi controls.
const DAF = (id) => `/index.html?module=yoma&daf=${id}`;

test.use({ viewport: { width: 360, height: 780 }, hasTouch: true });

test('Back returns to the daf the reader came from, one step at a time', async ({ page }) => {
  await page.goto('/index.html');
  await page.goto(DAF('18b'));
  await page.getByRole('button', { name: 'Next daf' }).click();
  await expect(page).toHaveURL(/daf=19a$/);
  await page.getByRole('button', { name: 'Next daf' }).click();
  await expect(page).toHaveURL(/daf=19b$/);
  await page.goBack();
  await expect(page).toHaveURL(/daf=19a$/);
  await expect(page.locator('.daf-title-en')).toHaveText('Yoma 19a');
  await page.goBack();
  await expect(page.locator('.daf-title-en')).toHaveText('Yoma 18b');
  await page.goForward();
  await expect(page.locator('.daf-title-en')).toHaveText('Yoma 19a');
  await page.goBack();
  await page.goBack();
  await expect(page.locator('.landing')).toBeVisible();
});

test('the header names the tractate and nothing spills sideways', async ({ page }) => {
  for (const [mod, daf, label] of [['yoma', '18b', 'Yoma 18b'], ['kiddushin', '42a', 'Kiddushin 42a']]) {
    await page.goto(`/index.html?module=${mod}&daf=${daf}`);
    await expect(page.locator('.chrome-daf-id')).toContainText(label);
    const wide = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(wide).toBe(0);
    const box = await page.locator('.chrome-actions').boundingBox();
    expect(box.x + box.width).toBeLessThanOrEqual(360);
  }
});

test('the sugya buttons stay on screen, follow the reader and jump', async ({ page }) => {
  await page.goto(DAF('2a'));
  await expect(page.locator('.sugya').first()).toBeVisible();
  const count = await page.evaluate(() => DAF_CONTENT['2a'].sugyot.length);
  const buttons = page.locator('.sugya-bar .sb-btn');
  await expect(buttons).toHaveCount(count);
  await buttons.nth(2).click();
  await expect(buttons.nth(2)).toHaveAttribute('aria-current', 'true');
  await expect(buttons.nth(2)).toBeInViewport();
  // The heading is not hidden behind the two sticky bars.
  const bar = await page.locator('.sugya-bar').boundingBox();
  const title = await page.locator('.sugya').nth(2).locator('.sugya-title').boundingBox();
  expect(title.y).toBeGreaterThanOrEqual(bar.y + bar.height);
});

test('Rashi: a readable button of tap size, one switch for all, and still there without English', async ({ page }) => {
  await page.goto(DAF('2a'));
  await expect(page.locator('.sugya').first()).toBeVisible();
  const badges = page.locator('.rashi-badge');
  const n = await badges.count();
  expect(n).toBeGreaterThan(1);
  await expect(badges.first()).toHaveText('רש״י Rashi');
  expect((await badges.first().boundingBox()).height).toBeGreaterThanOrEqual(36);

  await expect(page.locator('.rashi-inline')).toHaveCount(0);
  await page.getByRole('button', { name: 'Show all Rashi' }).click();
  await expect(page.locator('.rashi-inline')).toHaveCount(n);
  await badges.first().click();
  await expect(page.locator('.rashi-inline')).toHaveCount(n - 1);
  await page.reload();
  await expect(page.locator('.rashi-inline')).toHaveCount(n);
  await page.getByRole('button', { name: 'Hide all Rashi' }).click();
  await expect(page.locator('.rashi-inline')).toHaveCount(0);

  await page.evaluate(() => localStorage.setItem('mysugya:tweaks', JSON.stringify({ showEnglish: false })));
  await page.reload();
  await expect(badges).toHaveCount(n);
  await badges.first().click();
  await expect(page.locator('.rashi-inline')).toHaveCount(1);
});

test('the footer names the title page and the list of chapters for what they are', async ({ page }) => {
  await page.goto(DAF('2a'));
  const [before, after] = [page.locator('.footnav-btn').first(), page.locator('.footnav-btn.next')];
  await expect(after).toContainText('Yoma 2b');
  await expect(before).toContainText('List of chapters');
  await before.click();
  await expect(page.locator('.vilna-chapters')).toBeVisible();
  await expect(before).toContainText('Title page');
  await expect(after).toContainText('Yoma 2a');
});
