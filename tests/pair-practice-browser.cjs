'use strict';
// Build and serve dist, then run with the same READER_BASE_URL as reader-browser-smoke.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {chromium} = require('playwright');

(async () => {
  const base = (process.env.READER_BASE_URL || 'http://127.0.0.1:8074').replace(/\/$/, '');
  const route = base + '/trenazhery/sopostavlenie/';
  const index = base + '/chtenie/sopostavleniya/';
  const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try {
    const viewport = {width: 320, height: 568};
    const context = await browser.newContext({viewport, reducedMotion: 'reduce'});
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', err => errors.push(err.message));
    page.on('request', req => {
      if (!req.url().startsWith('blob:') && (req.method() !== 'GET' || !req.url().startsWith(base + '/'))) {
        errors.push(req.url());
      }
    });
    const by = id => page.locator('#pp-' + id);
    const fit = async () => assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    page.setDefaultTimeout(5000);
    await page.goto(index);
    const entries = page.locator('.worked-case a[href*="/trenazhery/sopostavlenie/?para="]');
    const links = await entries.evaluateAll(nodes => nodes.map(el => el.href));
    assert.equal(new Set(links).size, 14);
    await entries.first().click();
    assert.equal(page.url(), route + '?para=metel-i-zhuk');
    assert((await by('left').boundingBox()).y < 568);
    assert(await by('download').isDisabled());
    await fit();

    const prompts = new Set();
    for (const link of links) {
      const id = new URL(link).searchParams.get('para');
      await by('select').selectOption(id);
      assert.equal(page.url(), link);
      assert.equal(await by('back').evaluate(el => el.href), index + '#' + id);
      for (const side of ['left', 'right']) {
        assert((await by(side + '-title').evaluate(el => el.href)).startsWith(base + '/'));
      }
      prompts.add(await by('challenge').textContent());
      await fit();
    }
    assert.equal(prompts.size, 14);
    await by('select').selectOption('chekhov');
    assert.match(await by('question').textContent(), /без слов/);
    await by('check').click();
    assert(await by('left-message').isVisible());
    assert(await by('left').evaluate(node => node === document.activeElement));
    await by('left').fill('Иона замолкает.');
    await by('right').fill('Иона замолкает.');
    await by('check').click();
    assert.match(await by('right-message').textContent(), /совпадают/);
    await by('right').fill('Василиса плачет.');
    const first = 'Оба собеседника молчат. <img src="/missing">';
    await by('text').fill(first);
    await by('check').focus();
    await page.keyboard.press('Enter');
    assert(await by('revise').evaluate(node => node === document.activeElement));
    assert.equal(await by('edit').inputValue(), first);
    assert.equal(await by('left-note').textContent(), 'Иона замолкает.');
    assert.equal(await by('right-note').textContent(), 'Василиса плачет.');
    await by('compare').click();
    assert.match(await by('edit-message').textContent(), /совпадают/);
    await by('edit').fill(first.replace('молчат', 'слушают'));
    await by('compare').click();
    assert.equal(await by('after').locator('mark').textContent(), 'слушают.');
    const revision = 'Иона выбирает, сколько молчать. ' + 'Слово'.repeat(80);
    await by('edit').fill(revision);
    await by('next').click();
    assert.equal(await by('text').inputValue(), '');
    await by('left').fill('Вера спрашивает про пятно.');
    await by('select').selectOption('chekhov');
    await page.reload();
    assert.equal(await by('text').inputValue(), first);
    assert.equal(await by('edit').inputValue(), revision);
    await by('compare').click();
    assert.equal(await by('before').textContent(), first);
    assert.equal(await by('before').locator('img').count(), 0);
    assert.equal(await by('after').textContent(), revision);
    assert.equal(await by('result').locator('a').evaluate(el => el.href),
      base + '/k-sochineniyu/itogovoe/pomoshchnik/?start=paragraph');
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({width, height: 760});
      await fit();
    }

    const [download] = await Promise.all([page.waitForEvent('download'), by('download').click()]);
    const content = await fs.readFile(await download.path(), 'utf8');
    for (const text of [first, revision, 'Василиса плачет.', 'Иона замолкает.']) assert(content.includes(text));
    assert(!content.includes('пятно'));
    page.once('dialog', dialog => dialog.dismiss());
    await by('clear').click();
    assert.equal(await by('text').inputValue(), first);
    page.once('dialog', dialog => dialog.accept());
    await by('clear').click();
    await page.reload();
    assert.equal(await by('text').inputValue(), '');
    assert(await by('review').isHidden());
    await by('next').click();
    assert.equal(await by('left').inputValue(), 'Вера спрашивает про пятно.');

    // An edit in a second tab must not replace the version on disk.
    const other = await context.newPage();
    other.setDefaultTimeout(5000);
    await other.goto(page.url());
    await other.locator('#pp-left').fill('Новая деталь в другой вкладке.');
    await by('left').fill('Моя версия.');
    assert.match(await by('status').textContent(), /другой вкладке/);
    await by('select').selectOption('chekhov');
    await by('select').selectOption('vopros');
    assert.equal(await by('left').inputValue(), 'Моя версия.');
    assert(await by('conflict').isVisible());
    page.once('dialog', d => d.accept());
    await by('clear').click();
    assert.equal(await by('left').inputValue(), 'Моя версия.');
    const [local] = await Promise.all([page.waitForEvent('download'), by('download').click()]);
    assert.match(await fs.readFile(await local.path(), 'utf8'), /Моя версия/);
    await page.reload();
    assert.equal(await by('left').inputValue(), 'Новая деталь в другой вкладке.');
    other.once('dialog', d => d.accept());
    await other.locator('#pp-clear').click();
    await by('right').fill('После удаления');
    assert.match(await by('status').textContent(), /другой вкладке/);
    await page.reload();
    assert.equal(await by('left').inputValue(), '');
    assert.equal(await by('right').inputValue(), '');
    await other.close();

    await page.addInitScript(() => {
      Object.defineProperty(window, 'localStorage', {get() {throw new Error('Storage unavailable');}});
    });
    await page.goto(route + '?para=__proto__');
    assert.equal(await by('select').inputValue(), 'metel-i-zhuk');
    await by('left').fill('Церковь заперта.');
    assert.match(await by('status').textContent(), /только на этой странице/);
    await by('next').click();
    await by('select').selectOption('metel-i-zhuk');
    assert.equal(await by('left').inputValue(), 'Церковь заперта.');
    assert(await by('download').isEnabled());
    assert.deepEqual(errors, []);
    const fallback = await browser.newPage({javaScriptEnabled: false, viewport});
    await fallback.goto(route);
    assert(await fallback.getByRole('link', {name: '14 заданий с подсказками'}).isVisible());
    console.log('Verified 14 pairs, self-review, drafts, download and no-JS fallback.');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
