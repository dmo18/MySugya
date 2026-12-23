import { test, expect } from '@playwright/test';

// The text size settings move the notes too: titles, labels, "Watch out",
// tabs, quiz, recap and glossary grow with the text, not only the Gemara.
// The Vilna page, page titles and the picture keep their own sizing.
const OWN_SIZE = '.vpage, .daf-title-row, .line-he, .line-en, .rashi-passage, .rashi-inline-he, .rashi-inline-en, .sugya-figure, .view-switch, svg';

async function openDaf(page, sizes) {
  await page.goto('/index.html');
  await page.evaluate((s) => localStorage.setItem('mysugya:tweaks', JSON.stringify(s)), sizes);
  await page.goto('/index.html?module=yoma&daf=2a');
  await expect(page.locator('.recap')).toBeVisible();
}

// Computed size of every note that holds text, in page order, through every tab.
async function noteSizes(page) {
  return page.evaluate(async (own) => {
    const out = {};
    const read = () => {
      const seen = {};
      for (const el of document.querySelectorAll('main *')) {
        if (el.closest(own) || ![...el.childNodes].some(n => n.nodeType === 3 && n.data.trim())) continue;
        const key = `${el.tagName}.${el.className} < ${el.parentElement.className}`;
        const n = seen[key] = (seen[key] || 0) + 1;
        out[`${key} #${n}`] ??= parseFloat(getComputedStyle(el).fontSize);
      }
    };
    document.querySelectorAll('main details').forEach(d => { d.open = true; });
    read();
    const tabs = Math.max(...[...document.querySelectorAll('.sugya')].map(s => s.querySelectorAll('.sg-tab').length));
    for (let i = 0; i < tabs; i++) {
      document.querySelectorAll('.sugya').forEach(s => s.querySelectorAll('.sg-tab')[i]?.click());
      await new Promise(r => setTimeout(r, 100));
      document.querySelectorAll('.quiz-reveal').forEach(b => b.getAttribute('aria-expanded') !== 'true' && b.click());
      await new Promise(r => setTimeout(r, 100));
      read();
    }
    return out;
  }, OWN_SIZE);
}

for (const [name, sizes, factor] of [
  ['Hebrew', { fontSizeHe: 2 }, 2 / 1.4],
  ['English', { fontSizeEn: 1.3 }, 1.3],
]) {
  test(`notes grow with the ${name} size`, async ({ page }) => {
    await openDaf(page, {});
    const before = await noteSizes(page);
    expect(Object.keys(before).length).toBeGreaterThan(50);
    await openDaf(page, sizes);
    const after = await noteSizes(page);
    const stuck = Object.keys(before).filter(k => !(after[k] >= before[k] * factor - 0.1));
    expect(stuck.map(k => `${k}: ${before[k]} -> ${after[k]}`)).toEqual([]);
  });
}

test('smaller text does not shrink the notes below their normal size', async ({ page }) => {
  await openDaf(page, { fontSizeHe: 1, fontSizeEn: 0.85 });
  const scale = await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--note-scale').trim());
  expect(Number(scale)).toBe(1);
});

test('the largest text still fits a phone', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 780 });
  await openDaf(page, { fontSizeHe: 2, fontSizeEn: 1.3 });
  await noteSizes(page);
  const over = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(over).toBeLessThanOrEqual(0);
});
