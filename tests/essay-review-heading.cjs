'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {chromium} = require('playwright');

const file = process.argv[2] || path.join(__dirname,
  '../dist/k-sochineniyu/itogovoe/pomoshchnik/proverka-sochineniya.html');
const url = 'https://offline-heading.invalid/essay-check.html';
const theme = 'Почему важно слушать?';
const body = 'Слушать ' + 'слово '.repeat(248).trimEnd() + '.';
const headed = theme + '\n\n' + body;

async function check() {
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE});
  try {
    const requests = [];
    async function offlinePage() {
      const context = await browser.newContext({offline:true, viewport:{width:390,height:844}});
      context.on('request', request => {
        if (request.method() !== 'GET' || request.url() !== url) requests.push(request.url());
      });
      await context.route(url, route => route.fulfill({path:path.resolve(file),contentType:'text/html; charset=utf-8'}));
      return context.newPage();
    }
    const page = await offlinePage();
    await page.goto(url);
    await page.locator('#topic').fill(theme);
    await page.locator('#essay').fill(headed);
    const mark=page.locator('#exclude-heading'), count=page.locator('#count');
    assert.ok(await page.locator('#heading-match').isVisible());
    assert.ok(!(await mark.isChecked()));
    assert.match(await count.innerText(), /252/u);
    await mark.check();
    assert.match(await count.innerText(), /249/u);
    await page.locator('#local-check').click();
    const result=page.locator('#local-result');
    assert.match(await result.innerText(), /249 сл\./u);
    assert.ok(!(await result.innerText()).includes('Первое предложение повторяет тему'));
    assert.ok((await result.locator('blockquote').first().innerText()).startsWith('Слушать слово'));
    const packet={topic:theme,essay:headed,mode:'secular'};
    assert.equal(await page.locator('#online,#consent,#consent-privacy,#send').count(),0);
    assert.equal(await page.locator('#preview').getAttribute('type'),'application/json');
    assert.deepEqual(JSON.parse(await page.locator('#preview').textContent()), packet);
    await page.reload();
    assert.ok(await mark.isChecked());
    assert.equal(await page.locator('#essay').inputValue(),headed);
    await page.locator('#draft-transfer > summary').click();
    const saving=page.waitForEvent('download');
    await page.locator('#transfer-save').click();
    const download=await saving;
    const transferred=await fs.readFile(await download.path(),'utf8');
    assert.deepEqual(JSON.parse(transferred), {format:'uzel-essay-review.1',...packet,draftHeading:theme});

    const other=await offlinePage();
    await other.goto(url);
    await other.locator('#transfer-file').setInputFiles({name:'работа.json',mimeType:'application/json',buffer:Buffer.from(transferred)});
    await other.waitForFunction(() => document.getElementById('exclude-heading').checked);
    assert.equal(await other.locator('#essay').inputValue(),headed);
    assert.match(await other.locator('#count').innerText(), /249/u);
    // Replacing the first line with an introductory paragraph makes every word count.
    await other.locator('#essay').fill(theme+' '+body);
    assert.ok(!(await other.locator('#exclude-heading').isChecked()));
    assert.ok(!(await other.locator('#heading-options').isVisible()));
    assert.match(await other.locator('#count').innerText(), /252/u);
    // Old files carry no mark. An opening question on its own line still belongs to the essay
    // when the author chooses to leave it there.
    const legacy=await offlinePage();
    await legacy.goto(url);
    const old={format:'uzel-essay-review.1',...packet};
    await legacy.locator('#transfer-file').setInputFiles({name:'старая-работа.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(old))});
    await legacy.waitForFunction(value=>document.getElementById('essay').value===value, headed);
    assert.ok(!(await legacy.locator('#exclude-heading').isChecked()));
    assert.match(await legacy.locator('#count').innerText(), /252/u);
    await legacy.locator('#exclude-heading').check();
    await legacy.locator('#essay').fill(headed+' раз');
    assert.match(await legacy.locator('#count').innerText(), /250/u);
    assert.deepEqual(requests, [], 'Heading checks, local rereading and portable files use no network or submission');
    console.log('Heading checked across the 249/250 boundary, opening paragraphs, reload and portable files without network.');
  } finally {
    await browser.close();
  }
}
check().catch(error=>{console.error(error);process.exitCode=1;});
