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
    // Serve the data file with the build-time list removed.
    await page.route('**/modules/yoma/learning_data.js*', async route => {
      const response = await route.fetch();
      const body = (await response.text()).replace(/\nTRACTATE_META\.checkedSugyot = [^\n]*\n/, '\n');
      await route.fulfill({ response, body });
    });
    await open(page, '2a');
    expect(await page.evaluate(() => 'checkedSugyot' in TRACTATE_META)).toBe(false);
    const cards = await page.locator('article.sugya').count();
    expect(cards).toBeGreaterThan(0);
    await expect(page.locator('[data-field="checkStatus"]')).toHaveCount(cards);
  });
});
