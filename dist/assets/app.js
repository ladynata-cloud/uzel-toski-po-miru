(() => {
  'use strict';
  const toggle = document.querySelector('.nav-toggle');
  if (toggle) {
    const header = toggle.closest('.site-head');
    const expand = open => toggle.setAttribute('aria-expanded', String(open));
    toggle.hidden = false;
    toggle.addEventListener('click', () => expand(toggle.getAttribute('aria-expanded') !== 'true'));
    header.addEventListener('keydown', event => {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        expand(false);
        toggle.focus();
      }
    });
  }
  const countWords = text => (text.trim().match(/[\p{L}\p{N}]+(?:[-’'][\p{L}\p{N}]+)*/gu) || []).length;
  const practice = document.querySelector('.practice');
  if (!practice) return;
  const area = practice.querySelector('textarea');
  const select = practice.querySelector('select');
  // Keep a pupil's draft attached to its original question when a reading
  // perspective changes (including a change initiated in another tab).
  const school = practice.dataset.school;
  const prompt = practice.querySelector('.writing-prompt');
  const perspective = () => practice.querySelector('.reading-lens-question:not([hidden])').dataset.readingLensOnly;
  const switchPanel = practice.querySelector('[data-school-switch]');
  let draftLens = null;
  const assignment = () => school
    ? practice.querySelector('.reading-lens-question[data-reading-lens-only="' + (draftLens || perspective()) + '"]').textContent
    : prompt.textContent;
  const heading = () => school || select.selectedOptions[0].textContent;
  const status = practice.querySelector('.draft-status');
  const download = practice.querySelector('[data-download]');
  const email = practice.querySelector('[data-email-draft]');
  const save = practice.querySelector('[data-save-draft]');
  const forget = practice.querySelector('[data-delete-draft]');
  const taskSource = practice.querySelector('[data-draft-source]');
  const sourceText = () => taskSource?.value.trim() || '';
  const sourceLine = () => sourceText() ? 'Источник задания: ' + sourceText() + '\n' : '';
  const storageKey = 'uzel-workshop-draft-v1:' + practice.dataset.lesson;
  let changed = false;
  // null means storage could not be inspected; keep deletion available to retry.
  let hasSavedCopy = null;
  const refresh = () => {
    if (school) {
      const current = perspective();
      draftLens = area.value.trim() ? (draftLens || current) : null;
      switchPanel.hidden = !draftLens || draftLens === current;
      if (!switchPanel.hidden) switchPanel.querySelector('[data-draft-question]').textContent = assignment();
    }
    const count = countWords(area.value);
    practice.querySelector('.word-count').textContent = 'Слов в черновике: ' + count;
    practice.querySelector('.print-draft').textContent = sourceLine() + (sourceText() ? '\n' : '') + area.value;
    download.disabled = !area.value.trim();
    if (save) save.disabled = !area.value.trim();
    if (forget) forget.disabled = hasSavedCopy === false;
    if (email) {
      const title = document.querySelector('h1').textContent.trim();
      const intro = title + '\n' + heading() + '\n' + window.location.href + '\n\n';
      const full = intro + (school ? assignment() + '\n\n' : '') + sourceLine() + (sourceText() ? '\n' : '') + area.value;
      const longDraft = encodeURIComponent(full).length > 1600;
      const body = longDraft ? intro + 'Здравствуйте! Мой ответ и источник задания — в приложенном файле.\n\n' : full;
      email.href = 'mailto:ladynata3000@gmail.com?subject=' + encodeURIComponent('Литературная мастерская: ' + title.slice(0, 80)) + '&body=' + encodeURIComponent(body);
      email.dataset.attachFile = String(longDraft);
    }
  };
  const updatePrompt = () => {
    if (select) prompt.textContent = select.selectedOptions[0].dataset.prompt;
    refresh();
  };
  if (school) {
    window.addEventListener('uzel-reading-lens', refresh);
    switchPanel.querySelector('[data-switch-question]').addEventListener('click', () => {
      draftLens = perspective();
      changed = true;
      refresh();
      area.focus();
      status.textContent = 'Ответ относится к новому вопросу. Сохраните изменения.';
    });
  }
  select?.addEventListener('change', () => { changed = true; status.textContent = ''; updatePrompt(); });
  area.addEventListener('input', () => { changed = true; status.textContent = ''; refresh(); });
  taskSource?.addEventListener('input', () => { changed = true; status.textContent = ''; refresh(); });
  save?.addEventListener('click', () => {
    try {
      localStorage.setItem(storageKey, JSON.stringify({text: area.value, mode: select?.selectedIndex, source: sourceText(), lens: draftLens || undefined}));
      changed = false;
      hasSavedCopy = true;
      status.textContent = 'Ответ сохранён в этом браузере. Срок хранения не гарантируется: данные могут исчезнуть. Для надёжной копии скачайте файл.';
    } catch (_) {
      status.textContent = 'Браузер не разрешил сохранение. Скачайте ответ файлом, чтобы не потерять его.';
    }
    refresh();
  });
  forget?.addEventListener('click', () => {
    try {
      localStorage.removeItem(storageKey);
      hasSavedCopy = false;
      changed = true;
      status.textContent = 'Сохранённая копия этого черновика удалена из браузера. Текст на странице не изменён.' +
        (area.value.trim() ? ' Перед уходом скачайте его или сохраните снова, если хотите оставить копию.' : '');
    } catch (_) {
      status.textContent = 'Браузер не разрешил удалить сохранённую копию. Текст на странице не изменён; сохранённая копия могла остаться.';
    }
    refresh();
  });
  download.addEventListener('click', () => {
    if (!area.value.trim()) return;
    const content = document.querySelector('h1').textContent.trim() + '\n\n' + heading() + '\n' + assignment() + '\n\n' + sourceLine() + (sourceText() ? '\n' : '') + area.value + '\n';
    const url = URL.createObjectURL(new Blob([content], { type: 'text/plain;charset=utf-8' }));
    const a = document.createElement('a');
    a.href = url; a.download = 'uzel-' + practice.dataset.lesson + '-chernovik.txt';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    changed = false;
    status.textContent = 'Черновик подготовлен к скачиванию. Проверьте папку загрузок.';
  });
  email?.addEventListener('click', event => {
    if (taskSource && select.selectedOptions[0].hasAttribute('data-external-practice') && !sourceText()) {
      event.preventDefault();
      status.textContent = 'Добавьте ссылку на задание или укажите ФИПИ, предмет, год и номер. Так учитель сможет проверить ответ по нужным условиям.';
      taskSource.focus();
      return;
    }
    if (email.dataset.attachFile === 'true') {
      download.click();
      status.textContent = 'Скачайте файл и приложите его к письму на ladynata3000@gmail.com. Вложение не добавляется автоматически. Отправьте письмо из своей почты.';
    } else {
      status.textContent = 'Откройте письмо в своей почте, проверьте текст и нажмите «Отправить». Сам сайт письмо не отправляет. Если почтовая программа не открылась, напишите на ladynata3000@gmail.com вручную.';
    }
  });
  window.addEventListener('beforeunload', event => {
    if (changed && area.value.trim()) { event.preventDefault(); event.returnValue = ''; }
  });
  try {
    const raw = localStorage.getItem(storageKey);
    hasSavedCopy = raw !== null;
    const saved = JSON.parse(raw);
    if (saved && typeof saved.text === 'string' && saved.text.length <= 50000) {
      area.value = saved.text;
      if (school && (saved.lens === 'secular' || saved.lens === 'orthodox')) draftLens = saved.lens;
      if (taskSource && typeof saved.source === 'string' && saved.source.length <= 1000) taskSource.value = saved.source;
      if (select && Number.isInteger(saved.mode) && saved.mode >= 0 && saved.mode < select.options.length) select.selectedIndex = saved.mode;
      status.textContent = 'Восстановлен ответ, сохранённый в этом браузере. После правок сохраните его снова или скачайте файл.';
    }
  } catch (_) {
    status.textContent = 'Не удалось прочитать сохранённый черновик. Можно продолжать работу; для надёжной копии скачайте файл.';
  }
  refresh(); updatePrompt();
  const context = document.modelContext;
  if (!context?.registerTool) return;
  const lifecycle = new AbortController();
  const register = tool => {
    try { Promise.resolve(context.registerTool(tool, {signal:lifecycle.signal})).catch(() => {}); } catch (_) {}
  };
  register({
    name:'read_lesson_draft', title:'Прочитать задание и черновик',
    description:'Read the current literature workshop title, selected writing prompt, and the learner draft visible in this page.',
    inputSchema:{type:'object',properties:{},additionalProperties:false},
    annotations:{readOnlyHint:true,untrustedContentHint:true},
    execute(input){
      if(!input || typeof input!=='object' || Array.isArray(input) || Object.keys(input).length) throw new Error('Expected an empty object');
      return {lesson:document.querySelector('h1').textContent.trim(),prompt:assignment(),taskSource:sourceText(),draft:area.value,words:countWords(area.value)};
    }
  });
  register({
    name:'replace_lesson_draft',title:'Обновить черновик',
    description:'Replace the text in the visible learner draft editor. Use only when the learner requests drafting or editing; this does not submit or publish the text.',
    inputSchema:{type:'object',properties:{text:{type:'string',maxLength:50000}},required:['text'],additionalProperties:false},
    annotations:{readOnlyHint:false,untrustedContentHint:true},
    execute(input){
      if(!input || typeof input!=='object' || Array.isArray(input) || Object.keys(input).some(k=>k!=='text') || typeof input.text!=='string' || input.text.length>50000) throw new Error('Expected text up to 50000 characters');
      area.value=input.text;area.dispatchEvent(new Event('input',{bubbles:true}));
      return {updated:true,words:countWords(area.value)};
    }
  });
  window.addEventListener('pagehide',()=>lifecycle.abort(),{once:true});
})();
