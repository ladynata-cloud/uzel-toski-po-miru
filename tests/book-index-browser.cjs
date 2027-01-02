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
    await matches('лошадь', '/shkola/5/unit-11/');
    assert.equal(await links.count(), 1);
    await matches('фамилию лошади', '/shkola/5/unit-11/');
    await page.locator('#bi-grade').selectOption('7');
    assert.equal(await links.count(), 0);
    await page.locator('#bi-grade').selectOption('5');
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
    await matches('Мерцалов', '/masterskaya/chudesnyy-doktor-pomoshch/');
    await matches('Мерцаловым', '/masterskaya/chudesnyy-doktor-pomoshch/');
    await matches('Иваном Великопольским', '/masterskaya/svyaz-vremen/');
    await matches('Антоном Павловичем Чеховым', '/stati/chekhov-toska-temp-finala/');
    await matches('лошадёнкой', '/stati/chekhov-toska-temp-finala/');
    await q.fill('мальчик на Марсе и астероид');
    assert.equal(await links.count(), 0);
    await matches('Пирогов', '/masterskaya/chudesnyy-doktor-pomoshch/');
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

    // A miss among first-reading cards must lead to the larger catalogue.
    await page.goto(url + '?q=' + encodeURIComponent('Мерцалов') + '&grade=6');
    assert.equal(await q.inputValue(),'Мерцалов');
    assert.equal(new URL(page.url()).searchParams.has('q'),false);
    await q.fill('Слово & знакомство # герой?');
    const request = await page.reload();
    assert.equal(new URL(request.url()).searchParams.has('q'),false);
    assert.equal(await q.inputValue(),'Слово & знакомство # герой?');
    const memory = page.locator('#memory-query');
    const transfer = page.locator('#memory-catalogue');
    const header = page.locator('#memory-catalogue-header');
    for (const term of ['лошадь', 'фамилию лошади']) {
      await page.goto(base + '/poisk-po-pamyati/');
      assert(await transfer.isHidden());
      await memory.fill(term);
      const handoff = new URL(await transfer.getAttribute('href'));
      assert.equal(handoff.searchParams.has('q'), false);
      assert.equal(new URLSearchParams(handoff.hash.slice(1)).get('q'),term);
      await memory.press('Enter');
      const found = term === 'лошадь';
      assert.equal(await memory.inputValue(), found ? '' : term);
      assert.equal(await page.locator('.memory-card:visible').count(), found ? 1 : 0);
      assert.equal(await header.getAttribute('href'), await transfer.getAttribute('href'));
      await transfer.click();
      await q.waitFor({state: 'visible'});
      assert.equal(await q.inputValue(), term);
      assert((await paths()).includes(base + '/shkola/5/unit-11/'));
      if (term === 'лошадь') {
        assert((await paths()).includes(base + '/chtenie/razbory/slepaya-loshad/'));
      } else {
        assert.equal(await links.count(), 1);
        await page.reload();
        assert.equal(await q.inputValue(), term);
        await page.locator('.bi-work:visible .bi-name a').click();
        await page.waitForURL(base + '/shkola/5/unit-11/');
      }
    }
    await page.goto(base + '/poisk-po-pamyati/');
    const longQuery = 'Заметка '.repeat(17) + '&grade=7#хвост';
    await memory.fill(longQuery);
    await header.click();
    await q.waitFor({state: 'visible'});
    assert.equal(await q.inputValue(), longQuery);
    assert.equal(await page.locator('#bi-grade').inputValue(), '');
    await page.goto(base + '/poisk-po-pamyati/');
    await memory.fill('лошадь');
    await page.locator('#memory-form button[type="reset"]').click();
    assert(await transfer.isHidden());
    assert.equal(await header.evaluate(a => a.href), url);
    await page.locator('#work-student .memory-discuss').click();
    await memory.fill('Моя реплика об этом рассказе');
    assert(await transfer.isHidden());
    assert.equal(await header.evaluate(a => a.href), url);
    await page.goto(base + '/poisk-po-pamyati/');
    await memory.fill('рассказ Чехова');
    await memory.press('Enter');
    assert.equal(await page.locator('.memory-card:visible').count(), 2);
    await memory.fill('лошадь');
    await memory.press('Enter');
    assert.deepEqual(await page.locator('.memory-card:visible').evaluateAll(nodes => nodes.map(n => n.id)), ['work-toska']);
    for (const width of [360, 1280]) {
      await page.setViewportSize({width, height: 780});
      await page.goto(base + '/poisk-po-pamyati/?first=work-student');
      await page.locator('#reading-content').waitFor();
      const heading = await page.locator('#reading-title').boundingBox();
      assert(heading.y >= 0 && heading.y + heading.height < 780, JSON.stringify(heading));
    }
    await page.goto(base + '/masterskaya/svyaz-vremen/');
    const draft = page.locator('#draft');
    const analysis = page.locator('[data-after-draft]');
    await draft.fill('   ');
    assert(await analysis.isHidden());
    await draft.fill('Иван внимательно смотрит на женщин.');
    assert(await analysis.isVisible());
    assert(await analysis.evaluate(el => el.open));
    assert.match(await analysis.textContent(), /Василиса плачет, а Лукерья краснеет и молчит/);
    await page.locator('[data-save-draft]').click();
    await page.reload();
    assert(await analysis.isVisible());
    await page.goto(base + '/');
    await page.locator('.sample-pair > summary').click();
    await page.locator('.sample-continuation > summary').click();
    assert.match(await page.locator('.sample-continuation').innerText(), /всё смолкло/u);
    await page.goto(base + '/chtenie/razbory/senior-059/');
    assert.doesNotMatch(await page.locator('article').first().innerText(), /пёс|собак|рука с пергаментом/iu);
    const listening=page.locator('details.optional-listening');
    assert.equal(await listening.count(),1);
    assert.equal(await listening.locator('a[href*="/muzyka/"]').isVisible(),false);
    await listening.locator('summary').click();
    assert.equal(await listening.locator('a[href*="/muzyka/"]').isVisible(),true);
    assert.doesNotMatch(await page.locator('article').first().innerText(), /пёс|собак|рука с пергаментом/iu);
    await page.locator('.reading-pause > summary').click();
    assert.match(await page.locator('.reading-pause').innerText(), /пёс/u);
    await page.goto(base + '/masterskaya/yushka-nevidimoe-dobro/');
    assert(await page.locator('aside[aria-labelledby="read-together"] a[href$="/filosofiya/pochemu-dobro-pobedit-zlo/"]').isVisible());
    await page.goto(base + '/o-proekte/');
    const pdf = page.locator('.page-title a[href$=".pdf"]');
    assert(await pdf.isVisible());
    const letter = await page.request.get(await pdf.evaluate(a => a.href));
    assert.equal(letter.status(), 200);
    assert.equal((await letter.body()).subarray(0,5).toString(), '%PDF-');
    await page.locator('.page-title a[href="#razreshenie"]').click();
    const scan = page.locator('section[aria-labelledby="razreshenie"] img');
    await scan.scrollIntoViewIfNeeded();
    await scan.evaluate(img => img.decode());
    assert(await scan.evaluate(img => img.naturalWidth > 0 && img.closest('a').href === document.querySelector('.page-title a[href$=".pdf"]').href));
    for (const width of [360, 1280]) {
      await page.setViewportSize({width, height: 780});
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'about page at ' + width);
      if (process.env.READER_ARTIFACT_DIR) {
        await page.emulateMedia({reducedMotion: 'reduce'});
        await page.locator('section[aria-labelledby="razreshenie"]').screenshot({path: process.env.READER_ARTIFACT_DIR + '/permission-' + width + '.png'});
        await page.locator('.page-title').screenshot({path: process.env.READER_ARTIFACT_DIR + '/about-' + width + '.png'});
      }
    }
    assert.deepEqual(errors, []);
    const plain = await browser.newPage({javaScriptEnabled: false});
    await plain.goto(url);
    assert(await plain.locator('.bi-filters').isHidden());
    assert(await plain.locator('a[href$="/shkola/5/unit-11/"]').first().isVisible());
    assert(await plain.locator('.bi-links a[href$="/chtenie/razbory/middle-014/"]').isVisible());
    await plain.goto(base + '/poisk-po-pamyati/');
    assert.equal(await plain.locator('#memory-catalogue-header').evaluate(a => a.href), url);
    console.log('Catalogue: memory search, word forms, courses, authors, themes, ё/е, grade filters, navigation, 6 widths, no JS passed.');
  } finally {
    await browser.close();
  }
})().catch(e => {console.error(e); process.exitCode = 1;});
