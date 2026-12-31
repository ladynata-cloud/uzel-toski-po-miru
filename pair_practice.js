(() => {
  'use strict';
  const el = id => document.getElementById('pp-' + id);
  const pairs = JSON.parse(el('pairs').textContent);
  const select = el('select');
  const fields = ['left', 'right', 'text', 'edit'];
  const key = id => 'uzel-pair-v1:' + id;
  // Keep an in-page fallback when the browser blocks storage or runs out of space.
  const pending = new Map();
  const own = id => Object.prototype.hasOwnProperty.call(pairs, id);
  const selected = new URL(location.href).searchParams.get('para');
  const note = 'Автосохранение в этом браузере.';
  const unavailable = 'Записи только на этой странице. Скачайте их перед уходом.';

  function hasText() {
    return fields.some(id => el(id).value.trim());
  }

  function refresh() {
    el('download').disabled = el('clear').disabled = !hasText();
    el('result').hidden = true;
    for (const side of ['left', 'right']) {
      el(side + '-note').textContent = el(side).value;
    }
    el('before').textContent = el('after').textContent = '';
    for (const field of fields) el(field + '-message').textContent = '';
  }

  function status(text) {
    // Do not trigger a live-region announcement on every keystroke.
    const warning = practiceDrafts.warning(key(select.value), hasText());
    el('conflict').hidden = !warning;
    el('conflict').textContent = warning;
    const message = warning || text;
    if (el('status').textContent !== message) el('status').textContent = message;
  }

  function snapshot() {
    const draft = {review: !el('review').hidden, updated: Date.now()};
    for (const field of fields) draft[field] = el(field).value;
    return draft;
  }

  function save() {
    const id = select.value;
    const draft = snapshot();
    try {
      if (!practiceDrafts.write(key(id), hasText() ? draft : null)) {
        pending.set(id, draft);
        status(unavailable);
        return;
      }
      pending.delete(id);
      status(hasText() ? 'Сохранено в этом браузере. На общем устройстве это видно другим.' : note);
    } catch {
      pending.set(id, draft);
      status(unavailable);
    }
  }

  function showReview(visible) {
    el('review').hidden = !visible;
    el('check').hidden = visible;
    el('text').readOnly = visible;
    el('label').textContent = visible ? 'Моя первая версия' : 'Как связаны эти детали?';
  }

  function open(id) {
    select.value = id;
    const pair = pairs[id];
    for (const side of ['left', 'right']) {
      const title = el(side + '-title');
      title.href = pair[side].url;
      title.textContent = el(side + '-name').textContent = pair[side].name;
      title.setAttribute('aria-label', title.textContent + '. Открыть разбор в новой вкладке');
      el(side + '-question').textContent = pair[side].prompt;
    }
    for (const part of ['question', 'task', 'hint', 'challenge']) el(part).textContent = pair[part];
    el('back').hash = id;
    el('help').open = false;
    let draft = pending.get(id);
    let message = unavailable;
    if (!draft) {
      try {
        draft = practiceDrafts.read(key(id));
        message = draft ? 'Открыта запись из этого браузера.' : note;
      } catch { /* Keep working in memory. */ }
    }
    for (const field of fields) {
      el(field).value = typeof draft?.[field] === 'string' ? draft[field] : '';
    }
    status(message);
    showReview(draft?.review === true && !!el('text').value.trim());
    refresh();
  }

  function switchPair() {
    open(select.value);
    const url = new URL(location.href);
    url.searchParams.set('para', select.value);
    try { history.replaceState(history.state, '', url); } catch { /* Local files can restrict history updates. */ }
  }

  select.addEventListener('change', switchPair);
  el('next').addEventListener('click', () => {
    select.selectedIndex = (select.selectedIndex + 1) % select.options.length;
    switchPair();
    select.focus();
  });
  for (const field of fields) el(field).addEventListener('input', () => {
    refresh();
    save();
  });

  el('check').addEventListener('click', () => {
    const value = field => el(field).value.trim();
    function ask(field, text) {
      el(field + '-message').textContent = text;
      el(field).focus();
    }
    for (const side of ['left', 'right']) {
      if (!value(side)) return ask(side, pairs[select.value][side].name + '. Назовите одно действие или слово из этой сцены.');
    }
    if (value('left') === value('right')) {
      return ask('right', 'Записи совпадают. Уточните, чьи это слова или действия в каждой книге.');
    }
    if (!value('text') || ['left', 'right'].some(side => value(side) === value('text'))) {
      return ask('text', 'Теперь соедините наблюдения. Как вторая деталь помогает понять первую?');
    }
    showReview(true);
    el('edit').value = el('text').value;
    save();
    el('revise').focus();
  });

  // Mark a single changed passage. Leave a complete rewrite uncoloured.
  function compare(before, after) {
    const versions = [before, after].map(text => text.split(/(\s+)/));
    const [a, b] = versions;
    const limit = Math.min(a.length, b.length);
    let start = 0, end = 0;
    while (start < limit && a[start] === b[start]) start++;
    while (end < limit - start && a[a.length - 1 - end] === b[b.length - 1 - end]) end++;
    ['before', 'after'].forEach((id, index) => {
      const words = versions[index];
      const last = words.length - end;
      if ((!start && !end) || start === last) {
        el(id).textContent = words.join('');
        return;
      }
      const mark = document.createElement('mark');
      mark.textContent = words.slice(start, last).join('');
      el(id).replaceChildren(words.slice(0, start).join(''), mark, words.slice(last).join(''));
    });
  }

  el('compare').addEventListener('click', () => {
    const before = el('text').value.trim(), after = el('edit').value.trim();
    if (!after || before === after) {
      el('edit-message').textContent = after ?
        'Версии пока совпадают. Уточните одну фразу для сравнения или скачайте первую запись.' :
        'Запишите новый вариант абзаца, чтобы сравнить его с первым.';
      el('edit').focus();
      return;
    }
    compare(before, after);
    el('result').hidden = false;
    el('result-title').focus();
  });
  el('again').addEventListener('click', () => el('edit').focus());

  el('download').addEventListener('click', () => {
    const pair = pairs[select.value];
    const lines = [pair.question];
    for (const side of ['left', 'right']) lines.push(pair[side].name, el(side).value);
    if (el('text').value.trim()) lines.push('Мой абзац', el('text').value);
    if (el('edit').value.trim() && el('text').value.trim() !== el('edit').value.trim()) {
      lines.push('После правки', el('edit').value);
    }
    const url = URL.createObjectURL(new Blob([lines.join('\n\n')], {type: 'text/plain;charset=utf-8'}));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'sopostavlenie-' + select.value + '.txt';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  el('clear').addEventListener('click', () => {
    if (!confirm('Удалить заметки и обе версии абзаца для этой пары с экрана и из браузера?')) return;
    const id = select.value;
    try {
      if (!practiceDrafts.write(key(id), null)) {
        pending.set(id, snapshot());
        status(unavailable);
        return;
      }
      pending.delete(id);
    } catch {
      pending.set(id, {});
    }
    open(id);
    el('left').focus();
    if (pending.has(id)) {
      el('clear').disabled = false;
      status('Экран очищен. Не удалось проверить удаление записи в браузере.');
    } else {
      status('Запись этой пары удалена.');
    }
  });
  open(own(selected) ? selected : select.options[0].value);
  el('desk').hidden = false;
})();
