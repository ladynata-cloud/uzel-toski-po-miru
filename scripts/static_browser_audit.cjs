'use strict';
// Guard the browser before editing, so a regression cannot transmit test input.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const {execFileSync}=require('node:child_process');

(async()=>{
 const base=(process.env.READER_BASE_URL||'http://127.0.0.1:8074').replace(/\/$/,'');
 const origin=new URL(base).origin;
 const reportPath=process.env.PRIVACY_REPORT||'docs/reports/static-browser.json';
 const root=path.resolve('dist');
 const files=execFileSync('python3',['-c', "from pathlib import Path; import json; print(json.dumps([str(f.relative_to('dist')) for f in Path('dist').rglob('*.html')]))"],{encoding:'utf8'});
 const paths=JSON.parse(files).map(p=>'/'+p.replace(/index\.html$/,''));
 const violations=[],errors=[],checked=[];
 const browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE||'/usr/bin/chromium'});
 try{
  const context=await browser.newContext({serviceWorkers:'block',acceptDownloads:true});
  await context.route('**/*',async route=>{
    const req=route.request(),url=new URL(req.url());
    if(!['data:','blob:'].includes(url.protocol)&&(url.origin!==origin||!['GET','HEAD'].includes(req.method()))){
      violations.push({url:req.url(),method:req.method()});return route.abort();
    }
    if(req.url().includes('PRIVATE_TEST_MARKER')){violations.push({url:req.url(),method:req.method()});return route.abort();}
    await route.continue();
  });
  context.on('page',page=>{
    page.on('websocket',socket=>violations.push({websocket:socket.url()}));
    page.on('pageerror',error=>errors.push({url:page.url(),error:error.message}));
    page.setDefaultTimeout(10000);
  });
  let cursor=0;
  await Promise.all(Array.from({length:4},async()=>{
    const page=await context.newPage();
    while(cursor<paths.length){
      const route=paths[cursor++];
      try{
        const response=await page.goto(base+route,{waitUntil:'load',timeout:40000});
        assert.equal(response.status(),200,route);
        const forms=await page.locator('form').evaluateAll(forms=>forms.map(form=>({action:form.getAttribute('action'),method:form.method})));
        assert(forms.every(form=>!form.action||form.action.startsWith('#')),route+' remote/native form action');
        checked.push(route);
      }catch(error){errors.push({url:route,error:error.message});}
      if(checked.length&&checked.length%100===0)console.log(checked.length+' HTML pages checked');
    }
    await page.close();
  }));
  const page=await context.newPage();
  const marker='PRIVATE_TEST_MARKER_2027';
  for(const route of ['/poisk-po-pamyati/','/shkola/7/unit-11/','/k-sochineniyu/itogovoe/pomoshchnik/','/k-sochineniyu/itogovoe/pomoshchnik/proverka-sochineniya.html','/k-sochineniyu/itogovoe/pomoshchnik/domashniy-trenazher.html']){
    await page.goto(base+route,{waitUntil:'load'});
    const field=page.locator('textarea:visible,input[type="search"]:visible').first();
    if(await field.count())await field.fill(marker+' Врач оставил рецепт.');
    await page.waitForTimeout(450);
    if(route==='/poisk-po-pamyati/'){
      const link=page.locator('#memory-catalogue');
      const url=new URL(await link.getAttribute('href'));
      assert.equal(url.searchParams.has('q'),false);
      assert(new URLSearchParams(url.hash.slice(1)).get('q').includes(marker));
      await link.click();await page.locator('#bi-query').waitFor({state:'visible'});
      assert((await page.locator('#bi-query').inputValue()).includes(marker));
    }
    if(route.startsWith('/shkola/')){
      const [download]=await Promise.all([page.waitForEvent('download'),page.locator('[data-download]').click()]);
      const content=await fs.readFile(await download.path(),'utf8');
      assert(content.includes(marker));
    }
  }
  await page.goto(base+'/proverka/');
  const mails=await page.locator('a[href^="mailto:"]').evaluateAll(a=>a.map(a=>a.getAttribute('href')));
  assert(mails.length&&mails.every(url=>!url.includes('?')));
  assert.match(await page.locator('main').innerText(),/\.txt/);
  assert.match(await page.locator('main').innerText(),/почтов/);
  const report={origin:base,checked_at_utc:new Date().toISOString(),html_checked:checked.length,expected_html:paths.length,
    blocked_requests:violations,page_errors:errors,plain_mailto:mails,interactions:['search fragment handoff','download TXT','local writing fields']};
  await fs.mkdir(path.dirname(reportPath),{recursive:true});
  await fs.writeFile(reportPath,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify(report));
  assert.equal(checked.length,paths.length);
  assert.deepEqual(violations,[]);
  assert.deepEqual(errors,[]);
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1});
