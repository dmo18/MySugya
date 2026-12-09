/* global DAF_CONTENT */
import { test, expect } from '@playwright/test';

// Feature checks for the daf reader: each test covers one feature the app
// advertises, and reads expected values from the loaded module data rather
// than hard-coding learning content.
const DAF = (id) => `/index.html?module=yoma&daf=${id}`;

function collectPageErrors(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error') errors.push(message.text());
  });
  return errors;
}

test.describe('Daf header', () => {
  test('shows the daf summary and lets the reader bookmark and mark complete', async ({ page }) => {
    const errors = collectPageErrors(page);
    await page.goto(DAF('3b'));
    await expect(page.locator('.sugya').first()).toBeVisible();

    const summary = await page.evaluate(() => DAF_CONTENT['3b'].summary);
    expect(summary && summary.length).toBeTruthy();
    await expect(page.locator('.daf-head .daf-summary')).toHaveText(summary);
    // A long overview starts clamped and expands on request.
    const toggle = page.locator('.daf-summary-toggle');
    if (summary.length > 280) {
      await expect(page.locator('.daf-summary.is-clamped')).toHaveCount(1);
      await toggle.click();
      await expect(toggle).toHaveAttribute('aria-expanded', 'true');
      await expect(page.locator('.daf-summary.is-clamped')).toHaveCount(0);
    }
    await expect(page.locator('.daf-head .daf-title-en')).toHaveText('Yoma 3b');

    const complete = page.locator('.daf-head').getByRole('button', { name: /mark complete/i });
    await complete.click();
    await expect(page.locator('.daf-head').getByRole('button', { name: /completed/i })).toHaveAttribute('aria-pressed', 'true');
    expect(await page.evaluate(() => JSON.parse(localStorage.getItem('yoma:completed')))).toEqual(['3b']);

    await page.locator('.daf-head').getByRole('button', { name: /^.?bookmark$/i }).click();
    expect(await page.evaluate(() => JSON.parse(localStorage.getItem('yoma:bookmarks')))).toEqual(['3b']);
    await expect(page.getByRole('button', { name: 'Remove bookmark' })).toBeVisible();

    // The jump picker reflects both states.
    await page.keyboard.press('Control+k');
    const row = page.locator('.modal-row', { hasText: 'Yoma 3b' });
    await expect(row.locator('.badge.done')).toBeVisible();
    await expect(row.locator('.badge.bm')).toBeVisible();
    expect(errors).toEqual([]);
  });
});
