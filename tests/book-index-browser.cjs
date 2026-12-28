'use strict';
// After building and serving dist, run with the same READER_BASE_URL as reader-browser-smoke.
const {strict: assert} = require('node:assert');
const {chromium} = require('playwright');

(async () => {
  const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  const base = (process.env.READER_BASE_URL || 'http://127.0.0.1:8074').replace(/\/$/, '');
  const url = base + '/katalog/';
  try {
    const page = await browser.newPage({viewport: {width: 360, height: 780}});
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.setDefaultTimeout(5000);
    await page.goto(url + '?grade=5&kind=school');
    const q = page.locator('#bi-query');
    const links = page.locator('.bi-links a:visible');
    const paths = async () => links.evaluateAll(nodes => nodes.map(el => el.href));
    const matches = async (query, route) => {
      await q.fill(query);
      assert((await paths()).includes(base + route), query);
    };
    assert.equal(await page.locator('#bi-grade').inputValue(), '5');
    assert.equal(new Set(await paths()).size, 21);
    assert((await paths()).every(p => p.startsWith(base + '/shkola/5/')));
    await matches('Чехов, Лошадиная фамилия', '/shkola/5/unit-11/');
    assert.equal(await links.count(), 1);
    await matches('К. Паустовский «Заячьи лапы»', '/shkola/5/unit-12/');
    await matches('Антон Павлович Чехов Лошадиная фамилия', '/shkola/5/unit-11/');
    assert.equal(await links.count(), 1);
    await matches('Константин Паустовский Заячьи лапы', '/shkola/5/unit-12/');
    assert.equal(await links.count(), 1);
    await matches('Лев Николаевич Толстой Кавказский пленник', '/shkola/5/unit-09/');
    await q.fill('Алексей Николаевич Толстой Кавказский пленник');
    assert.equal(await links.count(), 0);
    await matches('комического', '/shkola/5/unit-11/');
    await q.fill('книгиподтакимназваниемздесьнет');
    assert.equal(await links.count(), 0);
    await page.locator('#bi-all').click();
    assert.equal(new URL(page.url()).search, '');
    assert.equal(new Set((await paths()).filter(p => p.includes('/shkola/'))).size, 187);
    assert.equal(new Set((await paths()).filter(p => p.includes('/chtenie/razbory/'))).size, 273);
    await matches('Дик мальчик и танк', '/chtenie/razbory/middle-014/');
    await matches('матренин двор', '/shkola/8/unit-15/');
    await matches('МАТРЁНИН ДВОР', '/masterskaya/matrenin-dvor-neuznannaya/');
    await matches('Чехов Студент', '/masterskaya/svyaz-vremen/');
    assert((await paths()).includes(base + '/shkola/10/unit-12/'));
    await page.locator('#bi-kind').selectOption('first');
    assert.deepEqual(await paths(), [base + '/poisk-po-pamyati/?first=work-student']);
    assert.equal(await page.locator('.bi-work:visible .bi-name a').getAttribute('href'),
      await links.first().getAttribute('href'));
    await page.locator('#bi-kind').selectOption('workshop');
    assert.equal(await links.count(), 1);
    await page.reload();
    assert.equal(await q.inputValue(), 'Чехов Студент');
    assert.equal(await links.count(), 1);
    await q.press('Enter');
    assert(await page.locator('.bi-work:visible .bi-name a').evaluate(node => node === document.activeElement));
    await page.keyboard.press('Enter');
    await page.waitForURL(base + '/masterskaya/svyaz-vremen/');
    assert.equal(page.url(), base + '/masterskaya/svyaz-vremen/');
    await page.goBack();
    assert.equal(await q.inputValue(), 'Чехов Студент');
    await page.locator('#bi-reset').click();
    for (const width of [320, 390, 430, 680, 900, 1280]) {
      await page.setViewportSize({width, height: 800});
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), width);
    }
    await page.locator('.bi-letters').getByText('Ч', {exact: true}).click();
    assert.equal(await page.locator(':target h2').textContent(), 'Ч');
    assert.deepEqual(errors, []);
    const plain = await browser.newPage({javaScriptEnabled: false});
    await plain.goto(url);
    assert(await plain.locator('.bi-filters').isHidden());
    assert(await plain.locator('a[href$="/shkola/5/unit-11/"]').first().isVisible());
    assert(await plain.locator('.bi-links a[href$="/chtenie/razbory/middle-014/"]').isVisible());
    console.log('Catalogue: course and reading links, author, theme, ё/е, grade filters, navigation, 6 widths, no JS passed.');
  } finally {
    await browser.close();
  }
})().catch(e => {console.error(e); process.exitCode = 1;});
