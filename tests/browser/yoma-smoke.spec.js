import { test, expect } from '@playwright/test';

// This spec's assertions (exact sugya counts, exact titles, exact daf
// structure) are Yoma content-specific by design, not a generic module
// smoke test - MODULE_KEY exists as a single source of truth for the
// query-string parameter so it is not repeated as a literal four times,
// not as a hook for running this file against another module (see the
// Phase 3 Step 4B design note in docs/reports/phase3-inventory.md).
const MODULE_KEY = 'yoma';
const DAF_2A = `/index.html?module=${MODULE_KEY}&daf=2a`;
const DAF_19B = `/index.html?module=${MODULE_KEY}&daf=19b`;
const DAF_23A = `/index.html?module=${MODULE_KEY}&daf=23a`;
const DAF_87B = `/index.html?module=${MODULE_KEY}&daf=87b`;

function collectPageErrors(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error') errors.push(message.text());
  });
  return errors;
}

test.describe('Yoma daf smoke test', () => {

  // A browser's page translator must not rewrite Hebrew: Chrome turned the
  // heading "יח עמוד ב" into "Page 2" and the header "יח:" into "Unit:".
  // Every element that holds Hebrew text is marked translate="no".
  test('keeps Hebrew text out of the browser page translator', async ({ page }) => {
    await page.goto(`/index.html?module=${MODULE_KEY}&daf=18b`);
    await expect(page.locator('.line').first()).toBeVisible();
    const exposed = await page.evaluate(() => {
      const out = [];
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = walker.nextNode(); n; n = walker.nextNode()) {
        if (!/[\u05D0-\u05EA]/.test(n.nodeValue)) continue;
        const el = n.parentElement;
        if (!el || el.closest('[translate="no"]')) continue;
        out.push(el.className + ': ' + n.nodeValue.trim().slice(0, 40));
      }
      return out;
    });
    expect(exposed).toEqual([]);
  });
  test('renders daf 2a content, Rashi, previous navigation, mobile layout, and dark mode', async ({ page }) => {
    const pageErrors = collectPageErrors(page);

    await page.goto(DAF_2A);
    await expect(page.locator('.sugya')).toHaveCount(6);
    await expect(page.locator('.line')).toHaveCount(11);

    const firstRashiBadge = page.locator('.rashi-badge').first();
    await expect(firstRashiBadge).toBeVisible();
    await firstRashiBadge.click();
    await expect(page.locator('.rashi-inline').first()).toBeVisible();

    await page.getByRole('button', { name: /previous daf/i }).click();
    await expect(page.locator('.vilna-page')).toBeVisible();
    expect(pageErrors).toEqual([]);

    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(DAF_2A);
    await expect(page.locator('.sugya').first()).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
    expect(overflow).toBe(false);

    // The theme follows the device or the reader's choice in Display settings;
    // the retired `mode` entry must not override it.
    await page.addInitScript(() => {
      localStorage.setItem('mysugya:tweaks', JSON.stringify({ mode: 'dark' }));
    });
    await page.goto(DAF_2A);
    const dataMode = await page.evaluate(() => document.documentElement.getAttribute('data-mode'));
    expect(dataMode).toBe('light');
    const dataAccent = await page.evaluate(() => document.documentElement.getAttribute('data-accent'));
    expect(dataAccent).toBe('gold');
  });
});

test.describe('Yoma backfilled schema (daf 87b)', () => {
  test('renders canonical sugya titles and learning content with no fallback markup', async ({ page }) => {
    const pageErrors = collectPageErrors(page);

    await page.goto(DAF_87B);
    await expect(page.locator('.sugya')).toHaveCount(3);

    const titles = await page.locator('.sugya-title').allTextContents();
    expect(titles).toHaveLength(3);
    for (const title of titles) {
      expect(title.trim().length).toBeGreaterThan(0);
    }

    // 87b was backfilled with the canonical display/learning schema, so it must
    // no longer fall through to the legacy fallback rendering path.
    await expect(page.locator('.sugya-title-fallback')).toHaveCount(0);
    await expect(page.locator('.learn-panel-fallback')).toHaveCount(0);

    expect(pageErrors).toEqual([]);
  });
});

test.describe('Yoma backfilled schema (daf 19b, daf 23a)', () => {
  test('daf 19b renders canonical sugya titles and learning content with no fallback markup', async ({ page }) => {
    const pageErrors = collectPageErrors(page);

    await page.goto(DAF_19B);
    await expect(page.locator('.sugya')).toHaveCount(3);

    const titles = await page.locator('.sugya-title').allTextContents();
    expect(titles).toHaveLength(3);
    for (const title of titles) {
      expect(title.trim().length).toBeGreaterThan(0);
    }

    // 19b was backfilled with the canonical display/learning schema, so it must
    // no longer fall through to the legacy fallback rendering path.
    await expect(page.locator('.sugya-title-fallback')).toHaveCount(0);
    await expect(page.locator('.learn-panel-fallback')).toHaveCount(0);

    expect(pageErrors).toEqual([]);
  });

  test('daf 23a renders canonical sugya titles and learning content with no fallback markup', async ({ page }) => {
    const pageErrors = collectPageErrors(page);

    await page.goto(DAF_23A);
    await expect(page.locator('.sugya')).toHaveCount(3);

    const titles = await page.locator('.sugya-title').allTextContents();
    expect(titles).toHaveLength(3);
    for (const title of titles) {
      expect(title.trim().length).toBeGreaterThan(0);
    }

    // 23a was backfilled with the canonical display/learning schema, so it must
    // no longer fall through to the legacy fallback rendering path.
    await expect(page.locator('.sugya-title-fallback')).toHaveCount(0);
    await expect(page.locator('.learn-panel-fallback')).toHaveCount(0);

    expect(pageErrors).toEqual([]);
  });
});

test.describe('Share button title resolution', () => {
  test('daf 19b shares the rendered sugya title, not an undefined sugya.title', async ({ page }) => {
    const pageErrors = collectPageErrors(page);

    await page.addInitScript(() => {
      window.__shareCalls = [];
      navigator.share = (data) => {
        window.__shareCalls.push(data);
        return Promise.resolve();
      };
    });

    await page.goto(DAF_19B);
    const firstTitle = await page.locator('.sugya-title').first().textContent();
    await page.locator('.share-btn').first().click();

    const shareCalls = await page.evaluate(() => window.__shareCalls);
    expect(shareCalls).toHaveLength(1);
    expect(shareCalls[0].title).toBe(firstTitle.trim());
    expect(shareCalls[0].title).not.toBe('');
    expect(shareCalls[0].title).not.toBe('undefined');

    expect(pageErrors).toEqual([]);
  });

  test('falls back to clipboard copy when native share is unavailable', async ({ page, context }) => {
    await context.grantPermissions(['clipboard-read', 'clipboard-write']);
    const pageErrors = collectPageErrors(page);

    await page.addInitScript(() => {
      delete navigator.share;
    });

    await page.goto(DAF_19B);
    await page.locator('.share-btn').first().click();
    await expect(page.locator('.share-btn.copied').first()).toBeVisible();

    expect(pageErrors).toEqual([]);
  });
});
