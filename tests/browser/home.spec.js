import { test, expect } from '@playwright/test';

test.use({ viewport: { width: 412, height: 860 } });

test('a new visitor gets the introduction, and Begin opens the first page of text', async ({ page }) => {
  await page.goto('/index.html');
  await expect(page.locator('.landing-hero')).toBeVisible();
  await expect(page.locator('.continue-card')).toHaveCount(0);
  await page.getByRole('link', { name: 'Begin with Yoma' }).click();
  await expect(page).toHaveURL(/daf=2a/);
  await expect(page.locator('.sugya').first()).toBeVisible();
});

test('a returning learner starts from the page opened last, whatever is finished elsewhere', async ({ page }) => {
  await page.goto('/index.html?module=yoma&daf=2a');
  await expect(page.locator('.sugya').first()).toBeVisible();
  await page.evaluate(() => localStorage.setItem('yoma:completed', '["2a","2b"]'));
  await page.goto('/index.html?module=kiddushin&daf=43a');
  await expect(page.locator('.sugya').first()).toBeVisible();
  await page.goto('/index.html');
  const card = page.locator('.continue-card');
  await expect(card).toContainText('Kiddushin 43a');
  await expect(card).toContainText('opened today');
  await expect(page.locator('.landing-hero')).toHaveCount(0);
  // Continue, search and the first tractate are on the first screen.
  for (const el of [card, page.locator('.cmd-trigger'), page.locator('.tractate-card').first()]) await expect(el).toBeInViewport({ ratio: 1 });
  await expect(page.locator('.tractate-card').first()).toContainText('2 of 173 amudim done');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(412);
  await card.click();
  await expect(page).toHaveURL(/module=kiddushin&daf=43a/);
});

test('progress kept before this page existed still gives a Continue', async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem('yoma:lastDaf', '"18b"'));
  await page.goto('/index.html');
  await expect(page.locator('.continue-card')).toContainText('Yoma 18b');
});

test('search on the home page finds a topic and opens it; Back returns home', async ({ page }) => {
  await page.goto('/index.html');
  await page.locator('.cmd-trigger').click();
  await page.locator('.modal-search input').fill('lottery');
  const row = page.locator('.modal-row').first();
  const daf = (await row.locator('.n').textContent()).match(/\d+[ab]/)[0];
  await row.click();
  await expect(page).toHaveURL(new RegExp('daf=' + daf));
  await expect(page.locator('.sugya').first()).toBeVisible();
  await page.goBack();
  await expect(page.locator('.landing')).toBeVisible();
  await expect(page.locator('.modal-backdrop')).toHaveCount(0);
});

test.describe('dark', () => {
  test.use({ colorScheme: 'dark' });
  test('the home page follows a dark device, unless the reader chose light', async ({ page }) => {
    await page.goto('/index.html');
    const mode = () => page.evaluate(() => document.documentElement.getAttribute('data-mode'));
    expect(await mode()).toBe('dark');
    await page.evaluate(() => localStorage.setItem('mysugya:tweaks', '{"theme":"light"}'));
    await page.reload();
    expect(await mode()).toBe('light');
  });
});
