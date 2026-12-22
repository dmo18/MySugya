/* global DAF_CONTENT */
import { test, expect } from '@playwright/test';

// Every string and number stored anywhere under a value.
function leaves(value, out = []) {
  if (Array.isArray(value)) value.forEach(v => leaves(v, out));
  else if (value && typeof value === 'object') Object.values(value).forEach(v => leaves(v, out));
  else if (value !== '' && value !== null && value !== undefined) out.push(String(value));
  return out;
}

const squash = s => s.replace(/<\/?(?:b|strong|i|em)>/gi, '').replace(/\s+/g, ' ').trim();

test.describe('Raw data view', () => {
  let errors;
  test.beforeEach(({ page }) => {
    errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  });
  test.afterEach(() => { expect(errors).toEqual([]); });

  test('opens from the version number in the landing footer, which looks like plain text', async ({ page }) => {
    await page.goto('/index.html');
    const version = page.locator('.landing-footer .lf-version');
    await expect(version).toHaveText(/^v\d/);
    expect(await version.evaluate(el => getComputedStyle(el).cursor)).toBe('default');
    await expect(page.locator('a[href*="view=data"]')).toHaveCount(0);
    await version.click();
    await expect(page.locator('.rd-head h1')).toHaveText('Yoma 2a', { timeout: 10000 });
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', /noindex/);
  });

  for (const [module, daf] of [['yoma', '2a'], ['yoma', '53b'], ['kiddushin', '43a']]) {
    test(`shows every stored value of ${module} ${daf}`, async ({ page }) => {
      await page.goto(`/index.html?view=data&module=${module}&daf=${daf}`);
      await expect(page.locator('.rd-section').first()).toBeVisible({ timeout: 10000 });
      const stored = leaves(await page.evaluate(id => DAF_CONTENT[id], daf)).map(squash);
      const shown = squash(await page.locator('.rd-main').evaluate(el => el.textContent));
      expect(stored.length).toBeGreaterThan(100);
      expect(stored.filter(v => !shown.includes(v))).toEqual([]);
      await page.getByLabel('Exact JSON').check();
      const exact = await page.locator('.rd-json').textContent();
      expect(JSON.parse(exact)).toEqual(await page.evaluate(id => JSON.parse(JSON.stringify(DAF_CONTENT[id])), daf));
    });
  }

  test('search ignores nikud and opens the page at the value', async ({ page }) => {
    await page.goto('/index.html?view=data&module=yoma');
    await page.getByLabel('Search all the data').fill('שבעת ימים קודם יום הכפורים');
    const first = page.locator('.rd-results li').first();
    await expect(first.locator('mark')).toBeVisible({ timeout: 10000 });
    await first.locator('.rd-place').click();
    await expect(page.locator('.rd-found')).toBeInViewport();
    await page.goBack();
    await expect(page.locator('.rd-results li').first()).toBeVisible();
  });

  test('the field list counts filled places and lists the values', async ({ page }) => {
    await page.goto('/index.html?view=data&module=yoma&tab=fields&field=sugyot[].difficulty');
    const total = await page.waitForFunction(() => typeof DAF_CONTENT !== 'undefined' &&
      Object.values(DAF_CONTENT).reduce((n, d) => n + d.sugyot.filter(s => s.difficulty).length, 0));
    await expect(page.locator('.rd-summary')).toContainText(`Filled in ${await total.jsonValue()} of`);
    await expect(page.locator('.rd-head')).toContainText('Intended learner level');
    await expect(page.locator('.rd-distinct li')).toHaveCount(3);
    await page.locator('.rd-results .rd-place').first().click();
    await expect(page.locator('.rd-head h1')).toHaveText('Yoma 2a');
  });

  test('fits a phone screen', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 800 });
    for (const query of ['daf=2a', 'tab=fields', 'tab=fields&field=rashiLines[].he', 'tab=tractate', 'q=korban']) {
      await page.goto('/index.html?view=data&module=yoma&' + query);
      await expect(page.locator('.rd-main')).toBeAttached({ timeout: 10000 });
      const wide = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(wide, query).toBeLessThanOrEqual(0);
    }
  });
});
