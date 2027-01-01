'use strict';

// Integration coverage shared by the pull-request browser job and development builds.
// Run with a static server pointed at dist/ and READER_BASE_URL set to its local URL.
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs/promises');

async function readingPaths(browser, root, output) {
  const base = new URL(root);
  if (!base.pathname.endsWith('/')) base.pathname += '/';
  assert.ok(['localhost','127.0.0.1','[::1]'].includes(base.hostname));
  if (output) await fs.mkdir(output, {recursive:true});
  for (const width of [320, 360, 390, 768, 1280]) {
    const errors = [];
    const context = await browser.newContext({viewport: {width, height: 860}, reducedMotion:'reduce'});
    try {
      // Reject any unexpected traffic, including a submit or an external search.
      await context.route('**/*', route => {
        const request = route.request();
        if (new URL(request.url()).origin !== base.origin || request.method() !== 'GET') {
          errors.push(request.url());
          return route.abort();
        }
        return route.continue();
      });
      const page = await context.newPage();
      page.on('pageerror', error => errors.push(error.message));
      page.setDefaultTimeout(6000);
      const by = s => page.locator(s);
      async function visit(s) {
        const resp = await page.goto(new URL(s,base).href);
        assert.equal(resp.status(),200);
      }
      async function checkFit(which) {
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
        if (output && (width === 390 || width === 1280)) {
          await page.screenshot({path:path.join(output,'entry-'+which+'-'+width+'.png')});
        }
        assert.ok(overflow <= 1, which + ' exceeds ' + width + ' by ' + overflow);
        assert.deepEqual(errors, []);
      }
      await visit('');
      await checkFit('home');
      assert.match(await by('.home-sample > blockquote').innerText(),/Погода вначале была хорошая, тихая/);
      assert.ok(await by('.sample-pair > summary').evaluate(s => s.getBoundingClientRect().top < innerHeight));
      const practiceLink = by('.home-opening a[href$="/praktika-chteniya/"]');
      assert.ok(await practiceLink.isVisible());
      const practiceUrl = await practiceLink.getAttribute('href');
      await by('.sample-pair > summary').focus();
      await page.keyboard.press('Enter');
      assert.ok(await by('.sample-variants').isVisible());
      assert.ok(await by('.sample-comment p').first().isHidden());
      await by('.sample-pair .sample-comment summary').click();
      assert.ok(await by('.sample-comment p').first().isVisible());
      const nextPassage = by('.sample-continuation');
      assert.ok(await nextPassage.locator('blockquote').first().isHidden());
      await nextPassage.locator('summary').first().click();
      assert.match(await nextPassage.innerText(), /Кричали дрозды/u);
      assert.match(await nextPassage.innerText(), /всё смолкло/u);
      assert.ok(await nextPassage.locator('.sample-comment p').isHidden());
      await nextPassage.locator('.sample-comment summary').click();
      assert.ok(await nextPassage.locator('.sample-comment p').isVisible());
      await checkFit('student-continuation');
      await by('.home-sample .sample-next').click();
      await by('#reading-source-text').getByText('Погода вначале была хорошая, тихая.').waitFor();
      assert.equal(await by('[data-mode="before"]').getAttribute('aria-pressed'), 'true');
      assert.ok(await by('#memory-form').isHidden());
      await checkFit('student');
      await by('#reading-exit').click();
      assert.ok(await by('#memory-form').isVisible());
      assert.equal(new URL(page.url()).searchParams.has('first'), false);
      await page.reload();
      assert.ok(await by('#memory-form').isVisible());
      // An example is a local search, even if the reader has opted into server replies.
      const consent = by('#memory-server-consent');
      if (await consent.isVisible()) await consent.check();
      await by('#memory-example-query').click();
      assert.equal(await by('.memory-card:visible').count(), 1);
      assert.ok(await by('#work-chudesnyy-doktor h2:focus').isVisible());
      await checkFit('example');
      await by('#work-chudesnyy-doktor .memory-practice').click();
      assert.ok(await by('#reading-content').isHidden());
      await by('#reading-modes [data-mode="after"]').click();
      await by('#reading-fragment-title:focus').waitFor();
      assert.match(await by('#reading-note-mode').innerText(), /Обсудить/);
      await checkFit('doctor');
      await visit(practiceUrl);
      const lessons = await by('.practice-card').evaluateAll(cards => cards.map(card => ({
        work: card.querySelector('a').hash.slice(1),
        mode: card.querySelector('.practice-mode').textContent.match(/«(.+)»/u)[1],
      })));
      assert.equal(lessons.length,4);
      await checkFit('practice');
      if (width === 390) for (const lesson of lessons) {
        await visit(practiceUrl);
        await by('.practice-card a[href$="#' + lesson.work + '"]').click();
        await by('#' + lesson.work + ' .memory-practice').click();
        assert.equal(await by('#reading-recommendations [data-work]:visible').count(),1);
        assert.equal(await by('#reading-recommendations [data-work]:visible').getAttribute('data-work'), lesson.work);
        assert.equal(await by('#reading-recommendations strong:visible').innerText(), '«' + lesson.mode + '»');
        await by('#reading-modes').getByRole('button',{name:lesson.mode,exact:true}).click();
        await by('#reading-fragment-title:focus').waitFor();
        assert.ok((await by('#reading-note-mode').innerText()).includes(lesson.mode));
      }
      // A different document ensures the legacy link is tested on a fresh load.
      await visit('katalog/?kind=first');
      const starts = await by('.bi-work:visible .bi-links a[data-kind="first"]:visible')
        .evaluateAll(nodes => nodes.map(a => a.href));
      assert.equal(new Set(starts).size, 4);
      if (width === 390) {
        for (const href of starts) {
          await visit(href);
          await by('#reading-source-text').waitFor({state:'visible'});
          assert.ok((await by('#reading-source-text').innerText()).trim());
          assert.equal(await by('[data-mode="before"]').getAttribute('aria-pressed'), 'true');
        }
      }
      await visit('poisk-po-pamyati/#work-student');
      assert.ok(await by('#reader-workshop').isHidden());
      await visit('katalog/?grade=5');
      assert.equal(await by('#bi-grade').inputValue(),'5');
      await by('#bi-query').fill('Чехов Лошадиная фамилия');
      assert.ok(await by('.bi-work:visible a[data-kind="school"]:visible').count() >= 1);
      await by('#bi-query').fill('Заячьи лапы');
      assert.ok(await by('.bi-work:visible a[data-kind="school"]:visible').count() >= 1);
      await checkFit('search');
      await by('#bi-query').fill('Кавказский пленник');
      await by('.bi-work:visible .bi-links a[href$="/shkola/5/unit-09/"]').click();
      const question = by('#writing .reading-lens-question:visible');
      const originalQuestion = await question.innerText();
      assert.match(originalQuestion, /доверия/);
      assert.ok(await by('#analysis details p').first().isHidden());
      const draft = 'Дина видит, что Жилин делает для неё куклу.';
      await by('#draft').fill(draft);
      await by('[data-save-draft]').click();
      await page.reload();
      assert.equal(await by('#draft').inputValue(), draft);
      await by('[data-reading-lens-picker]').selectOption('orthodox');
      assert.notEqual(await question.innerText(), originalQuestion);
      assert.ok(await by('[data-school-switch]').isVisible());
      assert.equal(await by('[data-draft-question]').innerText(),originalQuestion);
      await by('[data-reading-lens-picker]').selectOption('secular');
      assert.ok(await by('[data-school-switch]').isHidden());
      await by('#analysis details > summary').first().click();
      assert.ok(await by('#analysis details p').first().isVisible());
      assert.equal(await by('#draft').inputValue(), draft);
      await checkFit('school');
      // Neither the task nor a draft is embedded in a mail client URL.
      assert.equal(await by('a[href^="mailto:"]').count(), 0);
      const guide = by('[data-review-guide]');
      assert.equal(await guide.evaluate(a=>a.href), new URL('proverka/',base).href);
      assert.equal(await guide.getAttribute('target'),'_blank');
      await by('.teacher-copy summary').click();
      const temp = by('.teacher-copy textarea');
      await temp.waitFor({state:'visible'});
      assert.equal(await temp.inputValue(),draft);
      await temp.fill('Заметка reader@example.org');
      assert.match(await by('.teacher-copy [role="status"]').innerText(),/номер или ссылка/);
      const selected='Я вижу эту деталь иначе.';
      await temp.fill(selected);
      await page.evaluate(()=>window.dispatchEvent(new Event('beforeprint')));
      assert.equal(await by('.practice .print-draft').textContent(),selected);
      await page.evaluate(()=>window.dispatchEvent(new Event('afterprint')));
      assert.equal(await by('.practice .print-draft').textContent(),draft);
      const [file] = await Promise.all([page.waitForEvent('download'),by('.teacher-copy button').click()]);
      assert.equal(file.suggestedFilename(),'otvet.txt');
      assert.equal((await fs.readFile(await file.path(),'utf8')).replace(/^\uFEFF/u,''),selected);
      assert.equal(await by('#draft').inputValue(),draft);
      await by('.teacher-copy summary').click();
      await page.waitForFunction(()=>document.querySelector('.teacher-copy textarea').value === '');
      // A saved school answer stays available while a longer response is in progress.
      await visit('shkola/6/unit-12/');
      const first = 'Доктор выслушал Мерцалова.';
      const paragraph = 'После разговора в саду доктор идёт к больной девочке.';
      await by('#draft').fill(first);
      await by('[data-save-draft]').click();
      assert.match(await by('#workshop-note').innerText(), /отдельный черновик/);
      await by('#revision a[aria-describedby="workshop-note"]').click();
      assert.ok(page.url().endsWith('/masterskaya/chudesnyy-doktor-pomoshch/'));
      await by('a[href="#writing"]').click();
      assert.equal(await by('#draft').inputValue(), '');
      await by('#draft').fill(paragraph);
      await checkFit('workshop-writing');
      const [original] = await Promise.all([
        context.waitForEvent('page'),
        by('#writing .school-draft-links a').click(),
      ]);
      await original.waitForURL('**/shkola/6/unit-12/#draft');
      await original.waitForLoadState();
      assert.equal(await original.locator('#draft').inputValue(), first);
      await original.close();
      assert.equal(await by('#draft').inputValue(), paragraph);
      await by('[data-save-draft]').click();
      await page.reload();
      assert.equal(await by('#draft').inputValue(), paragraph);
      await visit('shkola/6/unit-12/');
      assert.equal(await by('#draft').inputValue(), first);
      await visit('proverka/');
      assert.ok(await by('#privacy').isVisible());
      await checkFit('review');
      assert.equal(await by('a[href^="mailto:"]').count(),1);
      assert.equal(await by('a[href^="mailto:"]').getAttribute('href'),'mailto:ladynata3000@gmail.com');
      await visit('konfidencialnost/#device');
      await page.evaluate(()=>{
        localStorage.setItem('uzel.compose.v1.test','private-sample');
        localStorage.setItem('uzel-other','control');
      });
      await by('#device-scan').click();
      assert.doesNotMatch(await by('#device-rows').innerText(),/private-sample|control|Врач выслушал/);
      const erase=by('#device-rows button[aria-label*="по шагам"]');
      await checkFit('privacy');
      page.once('dialog',dialog=>dialog.dismiss());
      await erase.click();
      assert.equal(await page.evaluate(()=>localStorage.getItem('uzel.compose.v1.test')),'private-sample');
      page.once('dialog',dialog=>dialog.accept());
      await erase.click();
      assert.equal(await page.evaluate(()=>localStorage.getItem('uzel.compose.v1.test')),null);
      assert.equal(await page.evaluate(()=>localStorage.getItem('uzel-other')),'control');
      await visit('shkola/6/unit-12/');
      assert.equal(await by('#draft').inputValue(),first);

      await visit('chtenie/razbory/middle-014/');
      assert.match(await page.title(), /Мальчик и танк/);
      await checkFit('article');
    } finally {await context.close();}
  }
}
module.exports = readingPaths;
if (require.main === module) (async () => {
  const browser = await require('playwright').chromium.launch({
    headless:true, executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined,
  });
  try {
    await readingPaths(browser, process.env.READER_BASE_URL || 'http://127.0.0.1:8074/', process.env.READER_ARTIFACT_DIR);
    console.log('Reader journey passed at 320, 360, 390, 768 and 1280 px.');
  } finally {await browser.close();}
})().catch(e=>{console.error(e); process.exitCode=1;});
