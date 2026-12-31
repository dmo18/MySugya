/* global TRACTATE_META, DAF_CONTENT */
import { test, expect } from '@playwright/test';
import { spawnSync } from 'node:child_process';

// Every sugya that is not on the build-time checked list
// (TRACTATE_META.checkedSugyot, computed by scripts/build.mjs: CERTIFIED in
// the registry AND on a page with a MEASURED assurance record, owner decision
// 2026-12-11) must carry a visible "Not yet checked"
// label, and no checked sugya may carry it. The expected set is read from
// the loaded data, so the test follows the registry as pages are certified.

const DAF = (process.env.CHECK_STATUS_DAF || '2a,2b,10b,11a,24b,54b,61a,88a').split(',');

async function open(page, daf) {
  await page.goto(`/index.html?module=yoma&daf=${daf}`);
  await expect(page.locator('article.sugya').first()).toBeVisible();
}

test.describe('Checked status label', () => {
  test('the build provides the checked list', async ({ page }) => {
    await open(page, '2a');
    const list = await page.evaluate(() => TRACTATE_META.checkedSugyot);
    expect(Array.isArray(list)).toBe(true);
    // The shipped list is exactly the measured-and-certified set, computed
    // independently of the build.
    const r = spawnSync('python3', ['scripts/measured_cert.py', 'list-checked', '--module', 'yoma'], { encoding: 'utf8' });
    expect(r.status).toBe(0);
    expect([...list].sort()).toEqual(JSON.parse(r.stdout.trim().split('\n').pop()).sort());
  });

  for (const daf of DAF) {
    test(`${daf}: unchecked sugyot are labelled, checked ones are not`, async ({ page }) => {
      await open(page, daf);
      const expected = await page.evaluate(d => {
        const checked = new Set(TRACTATE_META.checkedSugyot || []);
        return DAF_CONTENT[d].sugyot.map(s => ({ id: s.id, checked: checked.has(s.id) }));
      }, daf);
      expect(expected.length).toBeGreaterThan(0);
      for (const { id, checked } of expected) {
        const card = page.locator(`article.sugya[id="${id}"]`);
        await expect(card).toHaveAttribute('data-checked', checked ? 'true' : 'false');
        const label = card.locator('[data-field="checkStatus"]');
        if (checked) {
          await expect(label).toHaveCount(0);
        } else {
          await expect(label).toBeVisible();
          await expect(label).toContainText('Not yet checked');
        }
      }
    });
  }

  test('a build without the list labels everything', async ({ page }) => {
    // Serve the index with the build-time list removed.
    await page.route('**/modules/yoma/index.json*', async route => {
      const response = await route.fetch();
      const index = await response.json();
      delete index.meta.checkedSugyot;
      await route.fulfill({ response, json: index });
    });
    await open(page, '2a');
    expect(await page.evaluate(() => 'checkedSugyot' in TRACTATE_META)).toBe(false);
    const cards = await page.locator('article.sugya').count();
    expect(cards).toBeGreaterThan(0);
    await expect(page.locator('[data-field="checkStatus"]')).toHaveCount(cards);
  });
});

test('a line with an open serious doubt about its English is labelled, and nothing is hidden', async ({ page }) => {
  const r = spawnSync('python3', ['scripts/english_doubts.py', 'list', '--module', 'yoma'], { encoding: 'utf8' });
  const doubts = JSON.parse(r.stdout);
  // The line is taken from the live list: a fixed line would fail this test as soon as its English is settled.
  expect(doubts.length).toBeGreaterThan(0);
  await page.goto('/index.html?module=yoma&daf=2a&data=full');
  await page.locator('article.sugya').first().waitFor();
  const id = await page.evaluate(ids => Object.values(DAF_CONTENT)
    .flatMap(d => d.sugyot).flatMap(s => s.lines).filter(l => ids.includes(l.id))
    .sort((x, y) => y.en.length - x.en.length)[0].id, doubts);
  const daf = String(parseInt(id.split('-')[1], 10)) + id.split('-')[1].slice(-1);
  await page.goto(`/index.html?module=yoma&daf=${daf}`);
  const line = page.locator(`[data-gemara-line-id="${id}"]`);
  await expect(line.locator('[data-english-doubt]')).toHaveText(/Translation in doubt/);
  expect((await line.locator('.line-en').innerText()).length).toBeGreaterThan(60);
  await expect(page.locator('.line [data-english-doubt]')).toHaveCount(doubts.filter(d => d.startsWith(id.slice(0, id.lastIndexOf('-') + 1))).length);
});
