'use strict';
const assert = require('node:assert/strict');
const {chromium} = require('playwright');

(async () => {
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try {
    const page = await browser.newPage();
    const base = process.env.READER_BASE_URL || 'http://127.0.0.1:8074';
    const routes = ['sobesedovanie','oge-russkiy','oge-literatura','itogovoe','ege-russkiy','ege-literatura'];
    for (const slug of routes) {
      const url = new URL('/k-sochineniyu/'+slug+'/',base);
      await page.goto(url.href);
      const picker = page.locator('[data-reading-lens-picker]');
      const choice = page.locator('#writing-mode');
      const question = page.locator('#practice [data-exam-lens-task]:visible [data-reading-lens-only]:visible');
      await picker.selectOption('secular');
      assert.equal(await page.locator('#lens h2:visible').textContent(),'Как обосновать своё прочтение');
      const draft = 'Свой пример для '+slug;
      await page.locator('#draft').fill(draft);
      if (slug === 'sobesedovanie') await page.locator('[data-timer-toggle]').click();
      for (let index=0; index<8; index++) {
        await choice.selectOption(String(index));
        const literal = await question.textContent();
        await picker.selectOption('orthodox');
        assert.notEqual(await question.textContent(),literal);
        assert.equal(await question.getAttribute('data-reading-lens-only'),'orthodox');
        if (index < 7) {
          const task = index === 6 ? '#final-training' : '#lesson-'+(index+1)+' .prompt-box';
          assert.equal(await question.textContent(),await page.locator(task+' [data-reading-lens-only="orthodox"]').textContent());
        }
        assert.equal(await page.locator('#draft').inputValue(),draft);
        await picker.selectOption('secular');
      }
      if (slug === 'sobesedovanie') assert.equal(await page.locator('[data-timer-toggle]').textContent(),'Пауза');
      await page.locator('[data-save-draft]').click();
      await page.reload();
      assert.equal(await choice.inputValue(),'7');
      assert.equal(await page.locator('#draft').inputValue(),draft);
      assert.equal(await question.getAttribute('data-reading-lens-only'),'secular');
      await page.locator('#lesson-1 [data-exam-open]').click();
      assert.equal(await choice.inputValue(),'0');
      assert.equal(await question.textContent(),await page.locator('#lesson-1 .prompt-box [data-reading-lens-only="secular"]').textContent());
    }
    for (const [route,total] of Object.entries({'oge-russkiy':3,'ege-russkiy':1,'itogovoe':1,'oge-literatura':2,'ege-literatura':3})) {
      const p=await browser.newPage({viewport:{width:360,height:760}});
      const errors=[];
      p.on('pageerror',error=>errors.push(error.message));
      await p.goto(new URL('/k-sochineniyu/'+route+'/#compose',base).href);
      const cp = name=>p.locator('#compose [data-'+name+']');
      assert.equal(await cp('mode').locator('option').count(),total);
      for(let i=0;i<total;i++){
        await cp('mode').selectOption(String(i));
        assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),true,route);
        await cp('steps').locator('textarea').first().fill('А. С. Пушкин всё-таки увидел 12 домов.');
        await cp('join').click();
        assert.match(await cp('count').textContent(),/Слов в редакции — 4(?: |$)/u);
        await cp('checks').locator('input').first().check();
        const edit='Моя правка '+route+' '+i;
        await cp('result').fill(edit);
        p.once('dialog',d=>d.dismiss());
        await cp('join').click();
        await p.reload();
        assert.equal(await cp('mode').inputValue(),String(i));
        assert.equal(await cp('result').inputValue(),'');
        await cp('resume').click();
        assert.equal(await cp('result').inputValue(),edit);
        await cp('result').fill('А. С. Пушкин всё-таки увидел 12 домов.');
        await cp('keep').click();
        assert.match(await cp('message').textContent(),/сохранена/u);
      }
      await p.reload();
      await cp('restore').click();
      assert.match(await cp('result').inputValue(),/Пушкин/u);
      await cp('result').fill('Моя редакция');
      p.once('dialog',d=>d.dismiss());
      await cp('join').click();
      assert.equal(await cp('result').inputValue(),'Моя редакция');
      await p.evaluate(()=>{window.print=()=>{window.sheet=document.querySelector('.cp-sheet').textContent;};});
      await cp('paper').click();
      assert.match(await p.evaluate(()=>window.sheet),/Моя редакция\n\nСлов — 2/u);
      assert.equal(await p.locator('.cp-sheet').count(),0);
      assert.deepEqual(errors,[]);
      await p.close();
    }
    const p=await browser.newPage({viewport:{width:390,height:780}});
    await p.goto(new URL('/masterskaya/chudesnyy-doktor-pomoshch/',base).href);
    const panel=p.locator('[data-school-copy="school-6-unit-12"]');
    await p.evaluate(()=>localStorage.setItem('uzel-workshop-draft-v1:school-6-unit-12',JSON.stringify({text:'Врач оставляет деньги.'})));
    await panel.locator('summary').click();
    await panel.locator('[data-preview-school]').click();
    assert.equal(await panel.locator('[data-copy-text]').innerText(),'Врач оставляет деньги.');
    await panel.locator('[data-accept-school]').click();
    assert.equal(await p.locator('.practice textarea').first().inputValue(),'Врач оставляет деньги.');
    await panel.locator('summary').click();
    await panel.locator('[data-preview-school]').click();
    assert.equal(await panel.locator('[data-accept-school]').isVisible(),false);
    const link=await p.locator('a[href*="itogovoe/?book=lesson-"]').getAttribute('href');
    const bookPage=await browser.newPage();
    await bookPage.goto(new URL(link,base).href);
    assert.match(await bookPage.locator('#compose [data-book] option:checked').innerText(),/Чудесный доктор/u);
    assert.match(await bookPage.locator('#compose [data-facts] p').textContent(),/три рубля/u);
    console.log('Book handoff, protected school copy, ten composition tasks, word count, restore and print passed.');
    console.log('All six exam routes passed both lenses on eight tasks, draft restore, lesson navigation and the oral timer.');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
