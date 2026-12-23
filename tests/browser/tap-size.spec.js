import { test, expect } from '@playwright/test';

// Every control a phone reader taps answers to a finger-sized area (40px tall)
// around its middle, and the settings panel follows the dark theme.
test.use({ viewport: { width: 360, height: 780 }, hasTouch: true, isMobile: true });

async function expectTappable(page, selector) {
  const all = page.locator(selector);
  await expect(all.first(), selector).toBeVisible();
  // One of each is enough: the size comes from the shared style.
  const missed = await all.first().evaluate((el) => {
    el.scrollIntoView({ block: 'center', behavior: 'instant' });
    const box = el.getBoundingClientRect();
    const x = box.left + box.width / 2;
    const y = box.top + box.height / 2;
    return [-19, 0, 19].filter((dy) => {
      const hit = document.elementFromPoint(x, y + dy);
      return !(hit && el.contains(hit));
    });
  });
  expect(missed, `${selector} misses taps this many px from its middle`).toEqual([]);
}

test('reader controls are finger sized', async ({ page }) => {
  await page.goto('/index.html?module=yoma&daf=2a');
  await expect(page.locator('.recap')).toBeVisible();
  for (const selector of [
    '.chrome .brand', '.chrome-nav-arrow:not(:disabled)', '.chrome-daf', '.chrome-actions .icon-btn', '.sb-btn',
    '.daf-summary-toggle', '.daf-meta-pill', '.view-switch-btn', '.all-rashi-btn', '.share-btn',
    '.step-label', '.sg-tab', '.recap .quiz-reveal', '.recap-go',
  ]) await expectTappable(page, selector);
  await page.locator('.recap .quiz-reveal').click();
  await expectTappable(page, '.recap .src-ref-link');
  await page.getByRole('button', { name: 'Vilna page' }).click();
  await expectTappable(page, '.vp-wording button');
  await expectTappable(page, '.vp-tos-toggle');
});

test('home page controls are finger sized', async ({ page }) => {
  await page.goto('/index.html');
  await expectTappable(page, '.landing-nav-link');
  await expectTappable(page, '.cmd-trigger');
  await expectTappable(page, '.chrome-jump');
});

test('settings are finger sized and follow the dark theme', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'dark' });
  await page.goto('/index.html?module=yoma&daf=2a');
  await page.locator('.chrome-actions .icon-btn').last().click();
  await expectTappable(page, '.twk-x');
  await expectTappable(page, '.twk-seg button');
  await expectTappable(page, '.twk-toggle');
  const luminance = (prop) => page.locator('.twk-panel').evaluate((el, p) => {
    const [r, g, b] = getComputedStyle(el)[p].match(/[\d.]+/g).map(Number);
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
  }, prop);
  expect(await luminance('backgroundColor')).toBeLessThan(0.25);
  expect(await luminance('color')).toBeGreaterThan(0.75);
  await page.locator('.twk-x').click();
  await expect(page.locator('.twk-panel')).toHaveCount(0);
});

test('the daf ends with the recap, after the glossary', async ({ page }) => {
  await page.goto('/index.html?module=yoma&daf=2a');
  await expect(page.locator('.recap')).toBeVisible();
  expect(await page.locator('.glossary, .recap').evaluateAll((els) => els.map((el) => el.classList.contains('recap')))).toEqual([false, true]);
});
