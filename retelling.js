(() => {
  'use strict';

  const root = document.getElementById('retelling');
  const byId = name => root.querySelector('#rt-' + name);
  const picker = byId('picker');
  const draft = byId('draft');
  const articles = Array.from(root.querySelectorAll('[data-story]'));
  const cache = new Map();
  const unsaved = new Set();
  const steps = {read: '1 / 3 · Текст и план', tell: '2 / 3 · Пересказ', check: '3 / 3 · Самопроверка'};
  const plurals = new Intl.PluralRules('ru');
  const count = n => n + ' ' + ({one:'слово', few:'слова', many:'слов'})[plurals.select(n)];
  const tokenPattern = /[\p{L}\p{N}]+(?:[-’'][\p{L}\p{N}]+)*/gu;
  const words = text => text.match(tokenPattern) || [];
  const key = slug => 'uzel-retelling-v1:' + slug;
  const blank = () => ({plan:['','',''], draft:'', first:'', stage:'read', oral:false});
  const hasWork = s => [...s.plan, s.draft, s.first].some(value => value.trim());
  let state, slug, notes, original, excerpts;

  function status(message) {
    if (byId('storage').textContent !== message) byId('storage').textContent = message;
  }

  function restore(id) {
    if (unsaved.has(id)) return cache.get(id);
    let saved;
    try {
      saved = practiceDrafts.read(key(id));
    } catch {
      byId('storage').textContent = 'Не удалось прочитать записи. Скачайте работу перед уходом.';
    }
    return saved && Array.isArray(saved.plan) && saved.plan.length === 3 &&
      [...saved.plan, saved.first, saved.draft].every(s => typeof s === 'string') &&
      Object.hasOwn(steps, saved.stage) && typeof saved.oral === 'boolean' ? saved : blank();
  }

  function storageInfo() {
    const active = hasWork(state);
    byId('download').disabled = !active;
    byId('clear').disabled = !active && !unsaved.has(slug);
    const warning = practiceDrafts.warning(key(slug), active);
    byId('conflict').hidden = !warning;
    byId('conflict').textContent = warning;
    if (warning) {
      status(warning);
    } else if (unsaved.has(slug)) {
      status(active
        ? 'Записи остались на экране. Браузер не сохранил изменения, скачайте файл.'
        : 'Поля очищены. Не удалось удалить копию из браузера. Удалите данные сайта в настройках.');
    } else if (cache.has(slug)) {
      status(active ? 'Записи сохранены в этом браузере.' : 'Записи удалены.');
    }
  }

  function save(next = state) {
    const active = hasWork(next);
    if (active) next.updated = Date.now();
    try {
      if (!practiceDrafts.write(key(slug), active ? next : null)) {
        // A stale delete must leave the on-screen text available for download.
        cache.set(slug, state);
        unsaved.add(slug);
        storageInfo();
        return false;
      }
      unsaved.delete(slug);
    } catch {
      unsaved.add(slug);
    }
    state = next;
    cache.set(slug, state);
    storageInfo();
    return true;
  }

  // One passage to reconsider, never a judgement about originality or meaning.
  const normalize = tokens => tokens.join(' ').toLowerCase().replaceAll('ё','е');
  function updateDraft() {
    const tokens = words(state.draft);
    byId('check').disabled = !tokens.length;
    const first = state.stage === 'check' && state.first ? ' · В первой версии ' + count(words(state.first).length) : '';
    byId('count').textContent = 'В исходнике ' + count(original) + first + ' · Сейчас ' + count(tokens.length);
    if (state.stage !== 'check' || state.oral) return;
    const overlap = byId('overlap');
    overlap.textContent = '';
    for (let i = 0; i <= tokens.length - 7; i++) {
      const excerpt = tokens.slice(i,i + 7);
      const paragraph = excerpts.findIndex(s => s.includes(' ' + normalize(excerpt) + ' '));
      if (paragraph < 0) continue;
      const matches = Array.from(state.draft.matchAll(tokenPattern));
      const phrase = state.draft.slice(matches[i].index, matches[i+6].index + excerpt[6].length);
      overlap.textContent = 'В абзаце ' + (paragraph + 1) + ' есть те же семь слов подряд («' +
        phrase + '»). Можно ли передать эту мысль короче?';
      break;
    }
    byId('advice').textContent = tokens.length >= original
      ? 'Пока пересказ не короче исходника. Найдите перечисление или подробность, без которой понятна причина события.'
      : 'Проверьте переходы. Понятно ли из ваших слов, как начало связано с концом?';
  }

  function show(stage, focus = true) {
    state.stage = stage;
    const oral = state.oral;
    root.dataset.stage = stage;
    root.classList.toggle('rt-speaking', oral);
    root.querySelectorAll('[data-stage]').forEach(el => {
      el.hidden = !el.dataset.stage.split(' ').includes(stage);
    });
    byId('step').textContent = steps[stage] + (stage === 'read' ? '' : ' · ' + picker.selectedOptions[0].textContent);
    byId('heading').textContent = oral ? 'Устный пересказ' : 'Сжатое изложение';
    byId('intro').textContent = oral
      ? 'По одной мысли из каждого абзаца. Перескажите по плану вслух.'
      : 'Составьте план. Запишите по одной мысли из каждого абзаца.';
    byId('choices').prepend(byId(oral ? 'speak' : 'tell'));
    byId('mode').textContent = oral ? 'Перейти к письму' : 'Пересказать вслух';
    const recall=byId('recall');
    recall.hidden=!oral || stage!=='check';
    recall.querySelectorAll('input').forEach(box => { box.checked=false; });
    byId('oral').hidden = !oral || stage !== 'tell';
    byId('editor').hidden = oral;
    byId('check').hidden = oral || stage !== 'tell';
    root.querySelector('[data-oral]').hidden = !oral;
    const list = byId('plan').querySelector('ol');
    list.replaceChildren();
    state.plan.forEach((value, i) => {
      if (!value.trim()) return;
      const item = document.createElement('li');
      item.value = i + 1;
      item.textContent = value;
      list.append(item);
    });
    byId('plan').hidden = !list.children.length || stage === 'read' || (stage === 'check' && !oral);
    byId('first').hidden = stage !== 'check' || !state.first;
    byId('first').querySelector('p').textContent = state.first;
    byId('label').textContent = stage === 'check' ? 'Моя правка' : 'Моё изложение';
    if (oral) byId('advice').textContent = 'Вспомните, где вы запнулись. Попробуйте ещё раз связать две соседние мысли вслух.';
    root.querySelectorAll('details[open]').forEach(el => { el.open = false; });
    updateDraft();
    if (focus) {
      byId('step').focus({preventScroll:true});
      byId('step').scrollIntoView({behavior:'instant', block:'start'});
    }
  }

  function select(id, preferredMode = null) {
    slug = id;
    byId('storage').textContent = 'Записи сохраняются автоматически в этом браузере.';
    const lastMode = state?.oral || false;
    state = restore(id);
    if (preferredMode !== null && preferredMode !== state.oral) {
      state = {...state, oral:preferredMode, stage:'read'};
    } else if (preferredMode === null && !hasWork(state)) {
      state.oral = lastMode;
    }
    picker.value = id;
    articles.forEach(el => { el.hidden = el.dataset.story !== id; });
    const selected = articles.find(el => el.dataset.story === id);
    notes = Array.from(selected.querySelectorAll('[data-plan]'));
    notes.forEach((field,i) => { field.value = state.plan[i]; });
    const paragraphs = [...selected.querySelectorAll('.rt-row .rt-source')].map(p => words(p.textContent));
    original = paragraphs.flat().length;
    excerpts = paragraphs.map(tokens => ' ' + normalize(tokens) + ' ');
    draft.value = state.draft;
    storageInfo();
    show(state.stage, false);
  }

  function syncAddress() {
    const url = new URL(location.href);
    url.searchParams.set('text',slug);
    if (state.oral) url.searchParams.set('mode','oral');
    else url.searchParams.delete('mode');
    try { history.replaceState(history.state, '', url); } catch { /* Local file. */ }
  }

  function advance(stage, oral = state.oral) {
    state.oral = oral;
    if (stage === 'check' && !oral && !state.first) state.first = state.draft;
    if (hasWork(state)) {
      state.stage = stage;
      save();
    }
    syncAddress();
    show(stage);
  }

  root.addEventListener('input', event => {
    if (event.target === draft) {
      state.draft = draft.value;
      updateDraft();
    } else if (notes.includes(event.target)) {
      state.plan[notes.indexOf(event.target)] = event.target.value;
    } else return;
    save();
  });
  picker.addEventListener('change', () => {
    select(picker.value);
    syncAddress();
  });
  byId('tell').onclick = () => advance('tell', false);
  byId('speak').onclick = () => advance('tell', true);
  byId('mode').onclick = () => advance('tell', !state.oral);
  byId('oral').onclick = byId('check').onclick = () => advance('check');
  byId('back').onclick = byId('to-plan').onclick = () => advance('read');
  byId('again').onclick = () => advance('tell');
  byId('clear').onclick = () => {
    if (!confirm('Удалить план и обе версии изложения к тексту «' + picker.selectedOptions[0].textContent + '»?')) return;
    if (!save({...blank(), oral:state.oral})) return;
    select(slug);
    byId('step').focus();
  };
  byId('download').onclick = () => {
    const lines = [byId('heading').textContent + ' · ' + picker.selectedOptions[0].textContent, 'Учебный текст мастерской «Узел тоски по миру»'];
    state.plan.forEach((s,i) => { if (s.trim()) lines.push((i+1) + '. ' + s); });
    if (state.first) lines.push('Первая версия', state.first);
    if (state.draft) lines.push(state.first ? 'Текущая версия' : 'Черновик', state.draft);
    const link = document.createElement('a');
    link.download = 'izlozhenie-' + slug + '.txt';
    link.href = URL.createObjectURL(new Blob([lines.join('\n\n')], {type:'text/plain;charset=utf-8'}));
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };

  const url = new URL(location.href);
  const chosen = url.searchParams.get('text');
  const valid = articles.some(el => el.dataset.story === chosen);
  const mode = url.searchParams.get('mode') === 'oral' ? true : valid ? null : false;
  select(valid ? chosen : articles[0].dataset.story, mode);
  root.classList.add('rt-ready');
})();
