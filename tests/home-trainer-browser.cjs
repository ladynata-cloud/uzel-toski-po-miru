'use strict';

// Run with node tests/home-trainer-browser.cjs. The downloaded file needs no site build.
const assert = require('node:assert/strict');
const {readFile} = require('node:fs/promises');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

const file = pathToFileURL(path.resolve(__dirname, '../essay_workshop/domashniy-trenazher.html')).href;
const key = 'uzel.home-essay.v1';
const thought = 'Добрый человек замечает чужую нужду.';
const episode = 'Доктор в рассказе Куприна оставил деньги под рецептом.';
const explanation = 'С одним рецептом Мерцаловы не смогли бы купить лекарство.';

async function download(page,selector) {
  const [file] = await Promise.all([page.waitForEvent('download'),page.click(selector)]);
  return readFile(await file.path(),'utf8');
}

async function fit(page) {
  const overflow = await page.evaluate(() => {
    const selectors = 'button, textarea, select, input, summary';
    return [...document.querySelectorAll(selectors)].filter(e => {
      const r = e.getBoundingClientRect();
      return r.width && (r.left < -1 || r.right > innerWidth+1);
    }).map(e => e.id || e.textContent.trim());
  });
  assert.deepEqual(overflow,[]);
}

async function exercise(page) {
  const value = selector => page.locator(selector).inputValue();
  await page.goto(file);
  assert(await page.locator('#downloadApp').isHidden());
  assert(await page.locator('#thought').evaluate(e => e.getBoundingClientRect().bottom <= innerHeight));
  await fit(page);
  await page.click('#next');
  assert.equal(await page.evaluate(() => document.activeElement.id),'thought');
  await page.click('#bookFirst');
  await page.fill('#episode',episode);
  await page.click('#next');
  await page.click('#addThought');
  await page.fill('#thought',thought);
  await page.selectOption('#homeTopicChoices','family');
  assert.equal(await value('#thought'),'');
  await page.fill('#thought','Заботу нельзя отложить на потом.');
  await page.selectOption('#homeTopicChoices','kindness');
  assert.equal(await value('#thought'),thought);
  await page.click('#next');
  assert.equal(await value('#episode'),episode);
  await page.check('[name="book"][value="own"]');
  assert.equal(await value('#episode'),'');
  await page.fill('#ownBook','Л. Н. Толстой, «После бала»');
  await page.fill('#episode','Свой пример');
  await page.check('[name="book"][value="doctor"]');
  assert.equal(await value('#episode'),episode);
  await fit(page);
  await page.click('#next');
  for (const [text,pattern] of [[thought.toUpperCase(),/первую мысль/],[episode,/пересказ/],
    ['Он добрый.',/качество/],['Это доказывает мою мысль.',/стало понятнее/]]) {
    await page.fill('#linkText',text);
    await page.click('#next');
    assert.match(await page.innerText('#linkObservation'),pattern);
    assert.match(await page.innerText('#readingHint'),/деньги/);
    assert.equal(await value('#linkText'),text);
    assert.match(await page.innerText('#next'),/как есть/);
    await page.click('#reviseLink');
    assert.equal(await page.evaluate(() => document.activeElement.id),'linkText');
  }
  await page.selectOption('#homeReadingLens','orthodox');
  assert.match(await page.innerText('#readingHint'),/милосердии/);
  await page.fill('#linkText',explanation);
  assert(await page.isHidden('#linkAdvice'));
  await page.click('#checkLink');
  await fit(page);
  await page.click('#next');
  const assembled = thought+'\n\n'+episode+' '+explanation;
  assert.equal(await value('#essay'),assembled);
  const revision = assembled+'\n\nМой вывод.';
  await page.fill('#essay',revision);
  await page.click('#prev');
  await page.fill('#linkText',explanation+' Новая запись.');
  await page.click('#next');
  assert.equal(await value('#essay'),revision);
  assert.match(await page.innerText('#newNotes'),/Новая запись/);
  await page.fill('#essay',revision+' Ещё одна правка.');
  await page.reload();
  assert(await page.locator('#newNotes').evaluate(e => e.open));
  await page.click('#useNotes');
  assert.equal(await value('#essay'),assembled+' Новая запись.');
  await page.click('#previous summary');
  await page.click('#swap');
  assert.equal(await value('#essay'),revision+' Ещё одна правка.');
  assert(await page.locator('#newNotes').evaluate(e => e.open));
  await page.click('#reviewLocal');
  assert.equal(await page.innerText('#passage'),'Ещё одна правка.');
  await page.click('#returnToText');
  assert.equal(await page.locator('#essay').evaluate(e => e.value.slice(e.selectionStart,e.selectionEnd)),'Ещё одна правка.');
  const single = await download(page,'#download');
  assert.ok(single.includes(revision));
  assert.ok(!single.includes('Новая запись'));
  await page.click('#modePaste');
  await page.fill('#customTopic','В чём видна доброта?');
  const paste = 'Одна и та же фраза.\n\nОдна и та же фраза. <текст> & «кавычки»';
  await page.fill('#essay',paste);
  await page.click('#bookmark');
  await page.locator('#essay').evaluate(e => {
    const i = e.value.lastIndexOf('Одна');
    e.focus();
    e.setSelectionRange(i,i+4);
  });
  await page.click('#reviewLocal');
  await page.click('#returnToText');
  assert.equal(await page.locator('#essay').evaluate(e => e.selectionStart),paste.lastIndexOf('Одна'));
  await page.check('[data-consent-send]');
  await page.check('[data-consent-privacy]');
  await page.click('[data-ai-transfer] summary');
  await page.focus('[data-ai-prompt]');
  assert.ok((await value('[data-ai-prompt]')).endsWith(paste));
  await page.fill('#essay','Новый вывод.');
  assert.equal(await value('[data-ai-prompt]'),'');
  assert(await page.isDisabled('[data-ai-check]'));
  await page.reload();
  await page.click('#previous summary');
  await page.click('#swap');
  assert.equal(await value('#essay'),paste);
  await fit(page);
  await page.click('#homeGuide summary');
  await page.fill('#homeSituation','Трудность с пояснением');
  await page.check('#homeNavConsent');
  await page.check('#homeNavPrivacy');
  await page.click('#save');
  const all = await download(page,'#downloadAll');
  for (const part of [thought,'Свой пример',revision,'Новая запись',paste,'Трудность с пояснением']) {
    assert.ok(all.includes(part),part);
  }
  page.once('dialog',d => d.dismiss());
  await page.click('#eraseAll');
  assert.equal(await value('#essay'),paste);
  page.once('dialog',d => d.accept());
  await page.click('#eraseAll');
  assert.equal(await page.evaluate(k => localStorage.getItem(k),key),null);
  assert.equal(await value('#homeNavMessage'),'');
  assert.equal(await value('#homeSituation'),'');
  assert.equal(await value('#thought'),'');
  await page.reload();
  assert.equal(await value('#thought'),'');
  await page.click('#modePaste');
  assert.equal(await value('#essay'),'');
}

async function main() {
  const browser = await chromium.launch();
  const problems = [];
  async function newPage(context) {
    const page = await context.newPage();
    page.setDefaultTimeout(5000);
    page.on('pageerror',e => problems.push(e.message));
    page.on('request',r => { if (/^https?:/.test(r.url())) problems.push(r.url()); });
    return page;
  }
  try {
    for (const [width,height] of [[320,568],[390,800],[1280,800]]) {
      const context = await browser.newContext({offline:true,viewport:{width,height},hasTouch:width<500});
      await exercise(await newPage(context));
      await context.close();
    }
    const ctx = await browser.newContext({offline:true,viewport:{width:320,height:568}});
    const blocked = await newPage(ctx);
    await blocked.addInitScript(() => Object.defineProperty(window,'localStorage',{get(){throw Error('blocked');}}));
    await blocked.goto(file);
    await blocked.fill('#thought',thought);
    assert.match(await blocked.innerText('#storageReason'),/не сохранил/);
    assert.ok((await download(blocked,'#rescue')).includes(thought));
    await fit(blocked);
    const a = await newPage(ctx), b = await newPage(ctx);
    await a.goto(file);
    await b.goto(file);
    await a.fill('#thought',thought);
    await b.fill('#thought','Локальный вариант во второй вкладке');
    assert.match(await b.innerText('#storageReason'),/другой вкладке/);
    assert.ok((await download(b,'#rescue')).includes('Локальный вариант'));
    await a.reload();
    assert.equal(await a.inputValue('#thought'),thought);
    await a.evaluate(k => localStorage.setItem(k,'{'),key);
    await a.reload();
    await a.fill('#thought',thought);
    assert.match(await a.innerText('#storageReason'),/не удалось прочитать/);
    assert.equal(await a.evaluate(k => localStorage.getItem(k),key),'{');
    assert.deepEqual(problems,[]);
    console.log('Домашний тренажёр · автономный файл, 3 экрана, самопроверка, версии, согласие, скачивание и хранение — OK');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
