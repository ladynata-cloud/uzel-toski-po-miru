'use strict';
// Serve dist/ at READER_BASE_URL, with an optional GitHub Pages prefix.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {chromium} = require('playwright');

(async () => {
  const base = (process.env.READER_BASE_URL || 'http://127.0.0.1:8074').replace(/\/$/, '');
  const index = base + '/trenazhery/';
  const route = index + 'izlozhenie/';
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try {
    const viewport = {width:320, height:568};
    const errors = [];
    const context = await browser.newContext({viewport, reducedMotion:'reduce'});
    const page = await context.newPage();
    page.on('pageerror', error => errors.push(error.message));
    page.on('request', request => {
      if (request.url().startsWith('blob:')) return;
      if (!request.url().startsWith(base + '/') || request.method() !== 'GET') errors.push(request.url());
    });
    page.setDefaultTimeout(5000);
    const by = id => page.locator('#rt-' + id);
    const fit = async () => assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));

    await page.goto(route);
    assert.equal(await page.locator('[data-plan]:visible').count(), 3);
    assert.equal(await page.locator('.rt-checks:visible').count(), 0);
    assert(await by('download').isDisabled());
    await fit();
    const note = 'Нарисовать карту <img src="/missing">';
    await by('karta-1').fill(note);
    await by('karta-2').fill('Деревья видны по-разному.');
    await by('tell').focus();
    await page.keyboard.press('Enter');
    assert(await by('step').evaluate(el => document.activeElement === el));
    assert.equal(await page.locator('.rt-source:visible').count(), 0);
    assert.equal(await by('plan').locator('li').first().textContent(), note);
    assert.equal(await by('plan').locator('img').count(), 0);
    await by('draft').fill('   ');
    assert(await by('check').isDisabled());
    const first = await page.locator('[data-story="karta"] .rt-row .rt-source').first().textContent();
    await by('draft').fill(first);
    await by('check').click();
    assert.match(await by('overlap').textContent(), /семь слов/);
    const questions = page.locator('.rt-checks:visible > li');
    assert.equal(await questions.count(), 3);
    await questions.nth(1).locator('summary').click();
    assert.match(await questions.nth(1).innerText(), /тротуара/);
    const revision = 'Дорога прежняя, но ориентир другой. ' + 'я'.repeat(150);
    await by('draft').fill(revision);
    assert.equal(await by('overlap').textContent(), '');
    await by('first').locator('summary').click();
    assert.equal(await by('first').locator('p').textContent(), first);
    for (const width of [320,390,768,1280]) {
      await page.setViewportSize({width,height:760});
      await fit();
    }
    const [download] = await Promise.all([page.waitForEvent('download'), by('download').click()]);
    const file = await fs.readFile(await download.path(), 'utf8');
    for (const text of [note,first,revision]) assert(file.includes(text));
    await page.goto(index);
    const resume = page.locator('[data-record="uzel-retelling-v1:karta"]');
    assert(await resume.isVisible());
    await resume.click();
    assert.equal(await by('draft').inputValue(), revision);
    assert.equal(await by('first').locator('p').textContent(), first);
    assert.equal(await page.locator('details[open]').count(), 0);
    await page.setViewportSize(viewport);
    await page.goto(route + '?mode=oral');
    assert.equal(await by('heading').textContent(), 'Устный пересказ');
    for (const slug of ['obmen','pauza','sad']) {
      await by('picker').selectOption(slug);
      assert.equal(new URL(page.url()).searchParams.get('text'), slug);
      assert.equal(await by(slug + '-1').inputValue(), '');
      await by(slug + '-1').fill(slug);
      await by('speak').click();
      assert.equal(await page.locator('.rt-source:visible').count(), 0);
      assert(await by('draft').isHidden());
      assert.equal(await by('plan').locator('li').textContent(), slug);
      await by('oral').click();
      assert.equal(await questions.count(), 3);
      assert(await by('draft').isHidden());
      await fit();
    }
    await page.reload();
    assert(await by('draft').isHidden());
    assert.equal(await questions.count(), 3);
    await by('picker').selectOption('karta');
    assert.equal(await by('draft').inputValue(), revision);
    page.once('dialog', d => d.dismiss());
    await by('clear').click();
    assert.equal(await by('draft').inputValue(), revision);
    page.once('dialog', d => d.accept());
    await by('clear').click();
    await page.reload();
    assert.equal(await by('karta-1').inputValue(), '');
    assert(await by('download').isDisabled());
    await by('picker').selectOption('sad');
    assert.equal(await by('plan').locator('li').textContent(), 'sad');

    // A stale tab cannot delete the other tab's work, even after confirmation.
    await page.goto(route);
    await by('karta-1').fill('Мой первый план');
    const other = await context.newPage();
    other.setDefaultTimeout(5000);
    await other.goto(route);
    await other.locator('#rt-karta-1').fill('Чужая правка');
    page.once('dialog', d => d.accept());
    await by('clear').click();
    assert.equal(await by('karta-1').inputValue(), 'Мой первый план');
    assert.match(await by('storage').textContent(), /другой вкладке/);
    await by('karta-1').fill('Мой второй план');
    await by('picker').selectOption('sad');
    await by('picker').selectOption('karta');
    assert(await by('conflict').isVisible());
    assert.equal(await by('karta-1').inputValue(), 'Мой второй план');
    const [local] = await Promise.all([page.waitForEvent('download'), by('download').click()]);
    assert.match(await fs.readFile(await local.path(), 'utf8'), /Мой второй план/);
    await page.reload();
    assert.equal(await by('karta-1').inputValue(), 'Чужая правка');
    other.once('dialog', d => d.accept());
    await other.locator('#rt-clear').click();
    await by('tell').click();
    await by('draft').fill('Только в этой вкладке.');
    assert.match(await by('storage').textContent(), /другой вкладке/);
    await page.reload();
    assert.equal(await by('karta-1').inputValue(), '');
    assert.equal(await by('draft').inputValue(), '');
    await other.close();

    await page.addInitScript(() => Object.defineProperty(window,'localStorage',{get() { throw new Error('blocked'); }}));
    await page.goto(route + '?text=unknown');
    await by('karta-2').fill('План');
    assert.match(await by('storage').textContent(), /не сохранил/);
    await by('picker').selectOption('obmen');
    await by('picker').selectOption('karta');
    assert.equal(await by('karta-2').inputValue(), 'План');
    assert.match(await by('storage').textContent(), /не сохранил/);
    assert(await by('download').isEnabled());
    assert.deepEqual(errors, []);

    const offline = await browser.newPage({viewport,javaScriptEnabled:false});
    await offline.goto(route);
    assert.equal(await offline.locator('.rt-row .rt-source:visible').count(), 12);
    assert.equal(await offline.locator('.rt-checks:visible').count(), 4);
    assert.equal(await offline.locator('.rt textarea:visible').count(), 0);
    console.log('Retelling: 4 stories, written and oral review, resume, download, local fallback and no-JS reading passed.');
  } finally {
    await browser.close();
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
