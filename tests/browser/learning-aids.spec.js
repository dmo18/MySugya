/* global DAF_CONTENT, TRACTATE_META */
import { test, expect } from '@playwright/test';

const url = (module, daf) => `/index.html?module=${module}&daf=${daf}`;

test('each argument label stands above the first line its step names, in order', async ({ page }) => {
  for (const [module, daf] of [['yoma', '2a'], ['yoma', '18b'], ['kiddushin', '43a']]) {
    await page.goto(url(module, daf));
    await expect(page.locator('.recap')).toBeVisible();
    const { want, shown } = await page.evaluate((id) => {
      const want = [];
      for (const s of DAF_CONTENT[id].sugyot) {
        const own = s.lines.map(l => l.id);
        s.argumentFlow.forEach((a, i) => {
          const ref = a.sourceRefs.find(r => r.sourceType !== 'rashi' && own.includes(r.lineId));
          if (ref) want.push([s.id, ref.lineId, String(i + 1), a.type.replace(/[_-]+/g, ' ')].join('|'));
        });
      }
      const shown = [...document.querySelectorAll('.step-label')].map(b => [
        b.closest('.sugya').id,
        b.closest('.step-labels').nextElementSibling.getAttribute('data-gemara-line-id'),
        b.getAttribute('data-step-n'),
        b.firstChild.textContent.toLowerCase(),
      ].join('|'));
      return { want, shown };
    }, daf);
    expect(shown.length).toBeGreaterThan(5);
    expect(shown).toEqual(want);
  }
});

test('a label opens the step in place, and the setting turns labels off', async ({ page }) => {
  await page.goto(url('yoma', '18b'));
  const first = page.locator('.step-label').first();
  await first.click();
  const step = await page.evaluate(() => DAF_CONTENT['18b'].sugyot[0].argumentFlow[0]);
  await expect(page.locator('.step-note')).toContainText(step.text);
  await first.click();
  await expect(page.locator('.step-note')).toHaveCount(0);
  await page.evaluate(() => localStorage.setItem('mysugya:tweaks', '{"stepLabels":false}'));
  await page.reload();
  await expect(page.locator('.sugya').first()).toBeVisible();
  await expect(page.locator('.step-label')).toHaveCount(0);
});

test('Hebrew is shown only for a move it really names', async ({ page }) => {
  await page.goto(url('yoma', '18b'));
  await expect(page.locator('.step-label', { hasText: /^Challenge/ }).first()).toContainText('קֻשְׁיָא');
  await expect(page.locator('.step-label', { hasText: /^List/ }).first()).toHaveText('List');
});

test('the recap gives every takeaway and a question from each sugya, then finishes the daf', async ({ page }) => {
  await page.goto(url('yoma', '2a'));
  const recap = page.locator('.recap');
  await expect(recap).toBeVisible();
  const sugyot = await page.evaluate(() => DAF_CONTENT['2a'].sugyot.map(s => ({ take: s.learning.takeaway.text, q: s.quizSeeds[0].question, a: s.quizSeeds[0].answer })));
  await expect(recap.locator('.recap-points p')).toHaveText(sugyot.map(s => s.take));
  for (const [i, s] of sugyot.entries()) {
    await expect(recap.locator('.quiz-item')).toContainText(s.q);
    await expect(recap.locator('.story-a')).toHaveCount(0); // each question starts closed
    await recap.getByRole('button', { name: 'Show answer' }).click();
    await expect(recap.locator('.story-a')).toContainText(s.a);
    if (i + 1 < sugyot.length) await recap.getByRole('button', { name: 'Next question' }).click();
  }
  await recap.getByRole('button', { name: 'Mark 2a finished and go on to 2b' }).click();
  await expect(page).toHaveURL(/daf=2b/);
  expect(await page.evaluate(() => JSON.parse(localStorage.getItem('yoma:completed')))).toEqual(['2a']);
});

test('the recap keeps the unchecked notice, and the last daf offers no next one', async ({ page }) => {
  await page.route('**/modules/yoma/index.json*', async route => {
    const response = await route.fetch();
    const index = await response.json();
    index.meta.checkedSugyot = index.meta.checkedSugyot.filter(id => id !== 'yoma-002a-s02');
    await route.fulfill({ response, json: index });
  });
  await page.goto(url('yoma', '2a'));
  await expect(page.locator('.recap')).toBeVisible();
  const checked = await page.evaluate(() => DAF_CONTENT['2a'].sugyot.filter(s => TRACTATE_META.checkedSugyot.includes(s.id)).length);
  await expect(page.locator('.recap-unchecked')).toHaveCount(checked ? 6 - checked : 1);
  await page.goto(url('yoma', '88a'));
  await page.getByRole('button', { name: 'Mark 88a finished' }).click();
  await expect(page.getByRole('button', { name: 'Finished' })).toBeDisabled();
});
