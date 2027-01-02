(() => {
  'use strict';
  const panel = document.getElementById('device-panel');
  const list = document.getElementById('device-rows');
  const status = document.getElementById('device-status');
  const scan = document.getElementById('device-scan');
  // Allow only namespaces owned by this workshop. Never use storage.clear().
  const groups = [
    ['Ответы в школе, мастерской и экзаменационных занятиях', /^uzel-workshop-draft-v1:/],
    ['Письменные задания по шагам', /^uzel\.compose\.v1\./],
    ['Сопоставление', /^uzel-pair-v1:/],
    ['Изложение и пересказ', /^uzel-retelling-v1:/],
    ['Пошаговое чтение', /^uzel-reading-v1:/],
    ['Тренажёр итогового сочинения', /^uzel\.essay-workshop\.v1$/],
    ['Заметки о книгах', /^uzel\.essay-shelf\.v1\./],
    ['Репетиции сочинения', /^uzel\.essay-rehearsal\.v1\./],
    ['Упражнения по письму', /^uzel-writing-practice-v1:/],
    ['Черновик и отчёт полной проверки', /^uzel\.essay-review\.(?:draft|report)\.v1$/],
    ['Домашний тренажёр на этом сайте', /^uzel\.home-essay\.v1$/],
    ['Временные черновики по шагам в этой вкладке', /^uzel\.compose\.tab\.v1\./, true],
    ['Сохранённый ракурс', /^uzel-reading-lens-v1$/]
  ];
  function inventory() {
    const result = groups.map(() => []);
    for (let i=0; i<localStorage.length; ++i) {
      const key=localStorage.key(i);
      const group=groups.findIndex(([,pattern])=>key && pattern.test(key));
      if (group>=0) result[group].push(key);
    }
    const tab=groups.findIndex(group=>group[2]);
    try { for(let i=0;i<sessionStorage.length;++i){
      const key=sessionStorage.key(i);
      if(key && groups[tab][1].test(key)) result[tab].push(key);
    }} catch { result.noTab=true; }
    return result;
  }
  function show(message='') {
    list.replaceChildren();
    try {
      const rows=inventory();
      const total=rows.reduce((sum,keys)=>sum+keys.length,0);
      rows.forEach((keys,index)=>{
        if(!keys.length) return;
        const title=groups[index][0];
        const row=document.createElement('div');
        const label=document.createElement('span');
        label.textContent=title+' · '+keys.length;
        const button=document.createElement('button');
        button.type='button';
        button.textContent=index===groups.length-1?'Сбросить ракурс':'Удалить записи раздела';
        button.className='button secondary';
        button.setAttribute('aria-label',button.textContent+' · '+title);
        button.onclick=()=>{
          if(!window.confirm('«'+title+'» — удалить все записи этого раздела в данном браузере ('+keys.length+')? Восстановить их с сайта нельзя.'))return;
          try {
            const now=inventory()[index];
            if (now.length!==keys.length || now.some(k=>!keys.includes(k))) {
              show('Список изменился. Проверьте записи заново. ');return;
            }
            const storage=groups[index][2]?sessionStorage:localStorage;
            for(const key of keys) storage.removeItem(key);
            if(groups[index][2]){
              for(const key of Object.keys(storage))if(key.startsWith('uzel.compose.last.v1.'))storage.removeItem(key);
            }
            show('Раздел «'+title+'» очищен. ');
          } catch {show('Очистка могла завершиться не полностью. Проверьте настройки браузера. ');}
          scan.focus();
        };
        row.append(label,button); list.append(row);
      });
      status.textContent=message+(rows.noTab?'Временные копии этой вкладки не удалось проверить. ':'')+(total?'Записей в этом браузере — '+total+'.':'В перечисленных разделах записей на этом сайте нет.');
    } catch {status.textContent=message+'Браузер закрыл доступ к записям. Проверьте разрешения и настройки данных сайта.';}
  }
  window.addEventListener('storage',event=>{
    if (list.childElementCount && (!event.key || groups.some(([,test])=>test.test(event.key)))) {
      list.replaceChildren();status.textContent='Хранилище изменилось в другой вкладке. Проверьте записи заново.';
    }
  });
  scan.addEventListener('click',()=>show());
  panel.hidden=false;
})();
