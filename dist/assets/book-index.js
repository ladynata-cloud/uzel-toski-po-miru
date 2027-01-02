(() => {
  'use strict';
  const root = document.querySelector('.book-index');
  if (!root) return;
  const find = selector => root.querySelector(selector);
  const query = find('#bi-query');
  const grade = find('#bi-grade');
  const kind = find('#bi-kind');
  const status = find('.bi-count');
  const empty = find('.bi-empty');
  const alphabet = find('.bi-letters');
  const reset = find('#bi-reset');
  const normalize = text => text.toLowerCase().replace(/ё/g, 'е')
    .replace(/[^а-яa-z0-9]+/g, ' ').trim();

  // Cache the readable index once. A query can match a title, its author and
  // its lesson, but never combine words from two different lessons.
  const groups = Array.from(root.querySelectorAll('.bi-group'), section => ({
    section,
    jump: alphabet.querySelector('a[href="#' + section.id + '"]'),
    books: Array.from(section.querySelectorAll('.bi-work'), row => {
      const title = row.querySelector('.bi-name a');
      const titleWords = normalize(title.textContent).split(' ');
      const name = Array.from(row.querySelector('.bi-name').children, el => el.textContent).join(' ');
      const nameIndex = normalize(name + ' ' + (row.dataset.authorName || ''));
      const names = new Set((nameIndex + ' ' + normalize(row.dataset.characters || ''))
        .split(' ').map(word => readerNameStem(word) || word));
      const links = Array.from(row.querySelectorAll('a[data-kind]'), link => ({
        link, names, kind: link.dataset.kind, grades: link.dataset.grade.split(' '),
        index: nameIndex + ' ' + normalize(link.textContent)
      }));
      return {row, links, title, titleWords};
    })
  }));

  function render() {
    // Relax just the final letter of a long Russian word in titles. Name forms
    // are matched as whole tokens, within the same book.
    const words = normalize(query.value).split(' ').filter(Boolean).map(word => ({
      word, nameStem: readerNameStem(word) || word, stem: /^([а-я]{5,})[ьаяеиоуыю]$/.exec(word)?.[1]
    }));
    let count = 0;
    let letters = 0;
    for (const {section, jump, books} of groups) {
      const start = count;
      for (const {row, links, title, titleWords} of books) {
        let matched = false;
        for (const record of links) {
          const show = (!grade.value || record.grades.includes(grade.value))
            && (!kind.value || kind.value === record.kind)
            && words.every(({word, stem, nameStem}) => record.index.includes(word) || record.names.has(nameStem)
              || (stem && titleWords.some(part => part.startsWith(stem))));
          if (show && !matched) {
            matched = true;
            const path = record.link.getAttribute('href');
            if (title.getAttribute('href') !== path) title.setAttribute('href', path);
          }
          if (record.link.hidden === show) record.link.hidden = !show;
        }
        if (row.hidden === matched) row.hidden = !matched;
        if (matched) ++count;
      }
      section.hidden = jump.hidden = count === start;
      if (!section.hidden) ++letters;
    }
    alphabet.hidden = letters < 2;
    empty.hidden = count > 0;
    reset.disabled = !(query.value || grade.value || kind.value);
    status.textContent = count === 0 ? 'Совпадений нет' :
      (reset.disabled ? 'Позиций в каталоге — ' : 'Найдено позиций — ') + count;
  }

  const controls = {q: query, grade, kind};
  function restore() {
    const params = new URLSearchParams(location.search);
    // A fragment stays in the browser. Continue reading older shared ?q= links.
    const fragment = new URLSearchParams(location.hash.slice(1));
    query.value = (fragment.get('q') || params.get('q') || '').slice(0, query.maxLength);
    if (params.has('q')) {
      const clean = new URL(location.href);
      clean.searchParams.delete('q');
      clean.hash = query.value ? new URLSearchParams({q: query.value}).toString() : '';
      try { history.replaceState(history.state, '', clean.href); } catch {}
    }
    for (const id of ['grade', 'kind']) {
      const value = params.get(id);
      controls[id].value = Array.from(controls[id].options).some(o => o.value === value) ? value : '';
    }
    render();
  }

  function change() {
    render();
    const url = new URL(location.href);
    url.searchParams.delete('q');
    url.hash = query.value.trim() ? new URLSearchParams({q: query.value.trim()}).toString() : '';
    for (const id of ['grade', 'kind']) {
      const control = controls[id];
      if (control.value.trim()) url.searchParams.set(id, control.value.trim());
      else url.searchParams.delete(id);
    }
    try {
      history.replaceState(history.state, '', url.href);
    } catch {
      // The search still works if local file navigation or history is restricted.
    }
  }
  function clearFilters() {
    query.value = grade.value = kind.value = '';
    change();
    query.focus();
  }
  reset.addEventListener('click', clearFilters);
  find('#bi-all').addEventListener('click', clearFilters);
  query.addEventListener('input', change);
  query.addEventListener('keydown', event => {
    if (event.key === 'Enter' && !event.isComposing) {
      event.preventDefault();
      // Move to the first result or the recovery button on narrow screens.
      const first = find('.bi-work:not([hidden]) .bi-name a') || find('#bi-all');
      first.focus();
    }
  });
  grade.addEventListener('change', change);
  kind.addEventListener('change', change);
  window.addEventListener('popstate', restore);
  window.addEventListener('pageshow', restore);
  restore();
  find('.bi-filters').hidden = false;
})();
