(() => {
  'use strict';
  /*COUNTER*/
  const root = document.getElementById('compose');
  const get = key => root.querySelector('[data-' + key + ']');
  const books = JSON.parse(get('books').textContent);
  const track = root.dataset.track;
  const incoming = new URLSearchParams(location.search).get('book');
  const initialBook = Object.hasOwn(books, incoming) ? incoming : '';
  const passage = 'Учебная миниатюра мастерской. Можно заменить вопрос и работать со своим текстом.\n\n(1) Я сказал бабушке, что уезжаю в воскресенье. (2) Она закрыла и снова открыла сахарницу. (3) «Утром или вечером?» (4) Я решил, что она прикидывает, сколько успеет испечь пирожков в дорогу.\n\n(5) В воскресенье на столе стояла одна чашка. (6) «А ты?» (7) Бабушка подвинула мне пакет с пирожками и показала на часы. (8) Я уже взялся за ручку двери, когда ложечка за моей спиной стукнула о край второй чашки.\n\n(9) До автобуса было двадцать минут. (10) Я снял куртку. (11) «Ба, а мне можно ещё чаю?»';
  const poem = 'Учебный текст мастерской\n\nПоследний снег лежит в овраге,\nА на крыльце уже тепло.\nВ тетради, на сырой бумаге,\nСловечко «март» вдруг поплыло.';
  const poems = poem + '\n\nВторой учебный текст\n\nГрохочет лёд. Вода кипит.\nТолкает льдину льдина.\nА у причала крепко спит\nПод снегом лодка сына.';
  const proof = (num, noun='пример из исходного текста') => ['Пример ' + num, 'Выберите ' + noun + '. Приведите его своими словами или коротко процитируйте.', 'Что именно он помогает понять в вашем ответе?'];
  const rus = [['Ваш ответ','Запишите мысль, которую будете доказывать.'],proof(1),proof(2),['Вывод','Как оба примера отвечают на вопрос?']];
  const compare = [['Основание','Что сближает или различает произведения именно в том, о чём спрашивают?'],proof(1,'пример из первого текста'),proof(2,'пример из второго текста'),['Сопоставление','Свяжите обе детали одним суждением. Сохранится ли оно, если убрать одну из них?']];
  const essay = n => [['Тезис','Дайте прямой ответ на вопрос темы.'],...Array.from({length:n},(_,i)=>['Довод '+(i+1),'Какую сторону тезиса вы раскрываете?', 'Приведите деталь или фрагмент и покажите, как он доказывает это суждение.' + (i<n-1?' Какой художественный приём здесь важен и что он меняет?':'')]),['Вывод','К какому выводу приводят все доводы вместе?']];
  const russianChecks = ['Я ответил на поставленный вопрос.','Оба примера взяты из предложенного текста.','К каждому примеру есть своё пояснение.'];
  const comparisonChecks = ['Указано общее основание сравнения.','Есть по примеру из каждого текста с объяснением.','В моей фразе нужны оба текста.'];
  const common = 'Учебная проба. Замените вопрос своим, если работаете с другим материалом.';
  const modes = {
    'oge-russkiy': [
      ['13.2 · Смысл фрагмента','Как вы понимаете смысл финальной просьбы «Ба, а мне можно ещё чаю?»',passage,'Поясните слова героя с помощью двух разных примеров из текста.',rus,russianChecks,70],
      ['13.3 · Ответ на вопрос','В чём проявляется внимание к близкому человеку?',passage,'Сформулируйте ответ и подтвердите его двумя примерами из предложенного текста.',rus,russianChecks,70],
      ['13.1 · Язык','Какую роль в этом тексте играют вопросительные предложения?',passage,'Выберите два вопросительных предложения. Объясните роль каждого в этом тексте.',[rus[0],...['первое','второе'].map((x,i)=>['Пример '+(i+1),'Выпишите '+x+' из выбранных предложений и укажите, кто говорит.','Что было бы потеряно при замене вопроса сообщением?']),rus[3]],russianChecks,70]
    ],
    'ege-russkiy': [['27 · Комментарий и своя позиция','Как человек замечает, что близкий нуждается в его участии?',passage,'Вопрос уже дан. Для комментария нужны два примера из исходного текста. Выбранная книга пригодится только для обоснования вашего отношения, если она подходит к проблеме.',[
      ['Позиция автора или рассказчика','Какой ответ на вопрос даёт автор или рассказчик?'],proof(1),proof(2),
      ['Связь примеров','Назовите связь и объясните, что вместе раскрывают эти примеры.'],
      ['Моё отношение','В чём вы согласны с автором или готовы уточнить его мысль?', 'Обоснуйте отношение своим примером из читательского, историко-культурного или жизненного опыта. Как он подтверждает вашу позицию?']
    ],['Сформулирована позиция автора или рассказчика.',...russianChecks.slice(1),'Я назвал и пояснил связь двух примеров.','Моя позиция подкреплена самостоятельным примером.'],150]],
    'itogovoe': [['Аргумент для итогового сочинения','Всегда ли легко заметить, что человеку нужна помощь?','',common+' Здесь достаточно одного абзаца. Для полной работы рекомендуют от 350 слов.',[
      ['Ответ на вопрос','Сформулируйте свою мысль одним предложением.'],
      ['Эпизод','Назовите автора и книгу. Какой поступок, жест или реплика важны для вашей мысли?'],
      ['Объяснение','Как эта деталь подтверждает или уточняет ваш ответ? Что изменилось бы без неё?']
    ],['Я ответил на вопрос темы.','Я проверил имена и обстоятельства эпизода по книге.','Я объяснил, как эпизод доказывает мысль.'],250]],
    'oge-literatura': [
      ['4 · Два стихотворения','Чем различаются картины наступления весны в двух стихотворениях?',poems,'Оба текста даны. Ориентир — 5–8 предложений.',compare,comparisonChecks],
      ['5 · Сочинение','Как детали портрета и речи помогают понять героя рассказа А. П. Чехова «Хамелеон»?','','Перечитайте рассказ. Сформулируйте два обоснованных суждения. Если своя тема требует нескольких стихотворений, проверьте их число.',essay(2),['Два суждения подтверждены деталями.','Хотя бы одно литературное понятие применено для анализа.','Вывод связан с вопросом.'],150]
    ],
    'ege-literatura': [
      ['5 · Два произведения','Чем различается поведение Гринёва при встрече с вожатым и Мерцалова при встрече с доктором?','Для упражнения откройте главу II «Капитанской дочки» А. С. Пушкина и сцену встречи в саду из «Чудесного доктора» А. И. Куприна.','Сравните названные произведения по вопросу. Ориентир — 5–10 предложений.',compare,comparisonChecks],
      ['10 · Стихотворение другого автора','В каком стихотворении другого автора есть образ весны и чем он близок образу в данном тексте?',poem,'Выберите одно опубликованное стихотворение другого автора. Назовите его и автора. Ориентир — 5–10 предложений.',compare,[...comparisonChecks,'Указаны название и автор выбранного стихотворения.']],
      ['11 · Сочинение','Как меняется смысл образа дороги в «Капитанской дочке» А. С. Пушкина?','','Перечитайте сцены поездок Гринёва и Маши. Если своя тема требует трёх стихотворений, проверьте, все ли три разобраны.',essay(3),['Три суждения подтверждены разбором текста.','Два литературных понятия помогают анализу.','Вывод возвращает к теме.'],200]
    ]
  }[track];
  const mode = get('mode'), select = get('book'), result = get('result'), topic = get('topic');
  const msg = value => { get('message').textContent = value; };
  const el = (tag,value='') => {const node=document.createElement(tag);node.textContent=value;return node;};
  const drafts = new Map(), dirty = new Set(), versions = new Map();
  let current, fields, checks, key, previous, relation;
  const label = (parent,text,control) => {const l=el('label',text);l.append(control);parent.append(l);};
  const read = () => ({topic:topic.value, steps:fields.map(x=>x.value), checked:checks.map(x=>x.checked), result:result.value, relation:relation?.value || ''});
  // Separate the temporary copy from saved work. Never expose it on load.
  const unsynced=new Set();
  const where='uzel.compose.last.v1.'+track;
  const sessionKey=()=>key.replace('uzel.compose.v1.', 'uzel.compose.tab.v1.');
  const valid=d=>d && typeof d.topic==='string' && typeof d.result==='string' &&
    Array.isArray(d.checked) && Array.isArray(d.steps) && d.steps.every(s=>typeof s==='string');
  const backupNote=text=>{ get('backup').textContent=text; };
  function backup(){
    dirty.add(key);
    try {
      sessionStorage.setItem(sessionKey(),JSON.stringify(read()));
      sessionStorage.setItem(where,JSON.stringify([mode.value,select.value]));
      unsynced.delete(key);
      backupNote('Временная копия обновлена в этой вкладке.');
    } catch {
      unsynced.add(key);
      backupNote('Не удалось обновить временную копию. Сохраните или скачайте работу до выхода.');
    }
  }
  function clearBackup(){
    try {
      sessionStorage.removeItem(sessionKey());
      if(sessionStorage.getItem(where)===JSON.stringify([mode.value,select.value]))sessionStorage.removeItem(where);
    }
    catch { backupNote('Не удалось удалить временную копию. Проверьте настройки браузера.');return false; }
    unsynced.delete(key);
    get('recovery').hidden=true;
    backupNote('');
    return true;
  }
  function pending(){
    try {
      const raw=sessionStorage.getItem(sessionKey());
      if(!raw)return null;
      const d=JSON.parse(raw);
      if(valid(d))return d;
      backupNote('Не удаётся прочитать временную копию.');
    } catch {backupNote('Временная копия недоступна. Сохраните работу до выхода.');}
    return null;
  }
  function recoveryChoice(){
    const waiting=!drafts.has(key) && !!pending();
    get('recovery').hidden=!waiting;
    if(waiting)backupNote('В этой вкладке есть незавершённая работа. Выберите, что с ней сделать.');
    for(const item of [topic,...fields,...checks,relation,result,get('join'),get('keep'),get('restore')])
      if(item)item.disabled=waiting;
  }
  get('resume').onclick=()=>{
    const d=pending();
    if(d){ restore(d); drafts.set(key,d); dirty.add(key);backupNote('Восстановлена редакция из этой вкладки.'); }
    recoveryChoice();
    if(d)(result.value?result:fields[0]).focus();
  };
  get('discard').onclick=()=>{
    if(!confirm('Удалить временную копию этого задания в этой вкладке? Сохранённая по кнопке работа останется.'))return;
    if(clearBackup())recoveryChoice();
  };
  function restore(d) {
    get('steps').querySelectorAll('p.fine').forEach(p=>p.hidden=true);
    topic.value=d.topic; result.value=d.result;
    fields.forEach((x,i)=>x.value=d.steps[i] || '');
    checks.forEach((x,i)=>x.checked=d.checked[i] === true);
    if (relation) relation.value=d.relation || '';
    previous=null;get('undo').hidden=true;
    showCount();
  }
  function showCount() {
    const min=current[6], number=countWords(result.value);
    get('count').textContent='Слов в редакции — '+number+(min ? (track==='itogovoe'?' · минимум для сочинения целиком — '+min:(number<min?' · до минимума полной работы осталось '+(min-number):' · минимум полной работы — '+min)):'');
    const notes=[];
    const cliche=result.value.match(/актуальн[а-яё]* во все времена|в (?:данном|предложенном) тексте автор поднимает проблему|исподволь подводит нас к мысли/iu);
    if(cliche) notes.push('«'+cliche[0]+'» — попробуйте вместо общей формулы назвать конкретный поступок или мысль.');
    const lines=result.value.toLowerCase().split(/[.!?]+/u);
    const repeated=lines.map((s,i)=>(s.match(/[а-яё]{6,}/gu)||[]).find(w=>i && (lines[i-1].match(/[а-яё]{6,}/gu)||[]).includes(w))).find(Boolean);
    if(repeated) notes.push('«'+repeated+'» встречается в соседних предложениях. Нужен ли этот повтор?');
    get('mirror').textContent=notes.join(' ');
  }
  function openMode() {
    if(key && get('recovery').hidden) drafts.set(key,read());
    current=modes[mode.selectedIndex];
    key='uzel.compose.v1.'+track+'.'+mode.value+'.'+select.value;
    get('brief').textContent=current[3];
    get('source').hidden=!current[2];get('source').open=!!current[2];
    root.querySelector('.cp-source').textContent=current[2];
    const fact=books[select.value]?.[1];
    get('facts').hidden=!fact;get('facts').open=false;
    get('facts').querySelector('p').textContent=fact||'';
    fields=[];checks=[];relation=null;
    get('steps').replaceChildren();get('checks').replaceChildren();
    const parts=[];
    current[4].forEach(([heading,...questions],index)=>{
      const part=el('details');parts.push(part);part.open=index===0;
      part.append(el('summary',(index+1)+'. '+heading));
      if(track==='ege-russkiy' && index===3){
        relation=el('select');
        ['Выбрать для размышления','Дополнение','Противопоставление','Причина и следствие','Уступка','Другая связь'].forEach((s,i)=>relation.add(new Option(s,i?s:'')));
        label(part,'Какую связь вы видите? В черновик войдёт только ваша формулировка.',relation);
      }
      questions.forEach((q,i)=>{
        const input=el('textarea');input.rows=3;fields.push(input);label(part,q,input);
        if(i===questions.length-1 && index>0 && (questions.length>1 || track==='itogovoe' && index===2)){
          const mirror=el('p');mirror.className='fine';mirror.hidden=true;
          mirror.textContent='Здесь сказано, что произошло, или уже объяснено, как это подтверждает вашу мысль?';
          const update=()=>{mirror.hidden=!/(?:пош[её]л|сказал|сделал|поднял|взял|уш[её]л|затем|потом|открыл|приш[её]л)/iu.test(input.value)||/потому|показыв|поэтому|понима|значит|видно|говорит о|помога|объясн|выраж|свидетельств/iu.test(input.value);};
          input.addEventListener('input',update);part.addEventListener('toggle',update);part.append(mirror);
        }
      });
      if(index<current[4].length-1){
        const next=el('button','Следующий шаг');next.className='button secondary';next.type='button';
        next.onclick=()=>{const target=parts[index+1];target.open=true;target.querySelector('textarea,select').focus();};
        part.append(next);
      }
      get('steps').append(part);
    });
    current[5].forEach(s=>{const x=el('input');x.type='checkbox';checks.push(x);const row=el('label');row.append(x,s);get('checks').append(row);});
    restore(drafts.get(key)||{topic:current[1],steps:[],result:'',checked:[]});
    msg('');get('saved').textContent='';
    backupNote('');recoveryChoice();
    try {
      const stored=localStorage.getItem(key);
      if(!versions.has(key))versions.set(key,stored);
      if(stored) get('saved').textContent='Здесь есть сохранённая работа. Чтобы прочитать её, нажмите «Открыть сохранённое» под самопроверкой.';
    } catch {msg('Хранилище недоступно. Скачайте текст перед выходом.');}
  }
  modes.forEach(([name],i)=>mode.add(new Option(name,String(i))));
  select.add(new Option('Своя книга или другой пример',''));
  for(const [id,[name]] of Object.entries(books))if(id.startsWith('text-')||(id.startsWith('read-')&&books[id][1])||id===initialBook)select.add(new Option(name,id));
  select.value=initialBook;get('library').hidden=!Object.keys(books).length;
  // Only a reload may resume the last task. Explicit links choose their own book.
  try {
    if(performance.getEntriesByType('navigation')[0]?.type==='reload'){
      const [m,b]=JSON.parse(sessionStorage.getItem(where)||'[]');
      if((!incoming || initialBook===b) && [...mode.options].some(o=>o.value===m) &&
         [...select.options].some(o=>o.value===b) && sessionStorage.getItem('uzel.compose.tab.v1.'+track+'.'+m+'.'+b)){
        mode.value=m;select.value=b;
      }
    }
  } catch { /* A worksheet works without browser storage. */ }
  mode.onchange=select.onchange=openMode;
  get('station').hidden=false;openMode();
  root.addEventListener('input',event=>{
    if([mode,select].includes(event.target))return;
    backup();msg('');showCount();
  });
  window.addEventListener('beforeunload',event=>{if(unsynced.size){event.preventDefault();event.returnValue='';}});
  get('join').onclick=()=>{
    const text=Array.from(get('steps').children).map(p=>Array.from(p.querySelectorAll('textarea'),x=>x.value.trim()).filter(Boolean).join(' ')).filter(Boolean).join(track==='itogovoe'?' ':'\n\n');
    if(!text){fields[0].focus();return;}
    if(result.value===text){result.focus();return;}
    if(result.value.trim()&&!confirm('Заменить текущую редакцию текстом из шагов? Предыдущую редакцию можно вернуть до смены задания.')) return;
    previous=result.value;get('undo').hidden=!previous;result.value=text;
    backup();showCount();result.focus();msg('');
  };
  get('undo').onclick=()=>{[result.value,previous]=[previous,result.value];backup();showCount();result.focus();};
  function storage(action){
    try{
      const data=localStorage.getItem(key);
      if(action==='restore'){
        if(!data)return msg('Сохранённой записи здесь пока нет.');
        const d=JSON.parse(data);
        if(!Array.isArray(d.steps)||!Array.isArray(d.checked)||typeof d.result!=='string'||typeof d.topic!=='string')return msg('Запись повреждена. Поля оставлены без изменений.');
        if(dirty.has(key)&&!confirm('Заменить несохранённую работу сохранённой копией?'))return;
        restore(d);versions.set(key,data);dirty.delete(key);unsynced.delete(key);clearBackup();get('saved').textContent='';msg('Открыта сохранённая работа.');return;
      }
      if(data!==versions.get(key))return msg('Запись изменилась в другой вкладке. Скачайте свою работу перед открытием другой версии.');
      if(action==='erase'){
        if(!confirm('Удалить сохранённую запись и очистить поля этого задания для выбранной книги?'))return;
        localStorage.removeItem(key);versions.set(key,null);dirty.delete(key);unsynced.delete(key);clearBackup();
        restore({topic:current[1],steps:[],result:'',checked:[]});drafts.delete(key);recoveryChoice();get('saved').textContent='';msg('Запись удалена.');return;
      }
      if(!result.value.trim() && !fields.some(x=>x.value.trim()))return msg('Сначала запишите хотя бы одну мысль.');
      if(data && JSON.stringify(read())!==data && !confirm('Заменить сохранённую копию этой работой?'))return;
      const raw=JSON.stringify(read());localStorage.setItem(key,raw);versions.set(key,raw);dirty.delete(key);unsynced.delete(key);clearBackup();get('saved').textContent='';msg('Работа сохранена на этом устройстве.');
    }catch{msg('Не удалось прочитать или сохранить запись. Скачайте текст и проверьте файл перед выходом.');}
  }
  ['keep','restore','erase'].forEach(action=>get(action).onclick=()=>storage(action));
  function sheet(){
    if(!result.value.trim()){msg('Сначала соберите черновик или напишите свою редакцию.');result.focus();return '';}
    const completed=current[5].filter((_,i)=>checks[i].checked);
    return [document.querySelector('h1').textContent+' · '+current[0],topic.value.trim(),result.value.trim(),'Слов — '+countWords(result.value)+' (ориентировочно)','Самопроверка\n'+(completed.join('\n')||'Пока нет отметок.')].join('\n\n');
  }
  get('copy').onclick=async()=>{const value=sheet();if(!value)return;try{await navigator.clipboard.writeText(value);msg('Лист скопирован.');}catch{msg('Копирование недоступно. Скачайте лист в TXT.');}};
  get('txt').onclick=()=>{
    const value=sheet()||[topic.value,...fields.map(x=>x.value)].join('\n\n');
    const a=el('a');a.download=track+'-otvet.txt';a.href=URL.createObjectURL(new Blob(['\ufeff',value],{type:'text/plain;charset=utf-8'}));a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),5000);msg(result.value.trim()?'Подготовлен лист с вашей редакцией.':'Сохранены записи из шагов без сборки.');
  };
  get('paper').onclick=()=>{
    const value=sheet();if(!value)return;
    const block=el('div',value);block.className='cp-sheet';document.body.append(block);document.body.classList.add('cp-printing');
    try{window.print();}finally{document.body.classList.remove('cp-printing');block.remove();}
  };
})();
