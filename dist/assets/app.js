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
  function firstDraftLine(text) {
    return String(text ?? '').trimStart().split(/[\r\n]/u, 1)[0].trimEnd();
  }

  function countWords(text = '', draftHeading = '') {
    let input = String(text ?? '').trimStart();
    // An explicitly marked topic heading is separate from the essay. The same
    // words in a paragraph and words in quotations still count.
    if (draftHeading && firstDraftLine(input) === draftHeading) input = input.slice(draftHeading.length);
    input = input.normalize('NFC').replace(/\u00ad/gu, '');
    // Combine initials and a surname before tokenizing. Either order is common.
    const initials = String.raw`(?:\p{Lu}\.(?:[-‐‑]\p{Lu}\.)?\s*){1,3}`;
    const surname = String.raw`\p{Lu}(?:[-‐‑’']?[\p{L}\p{M}])+`;
    input = input.replace(new RegExp(`(?<!\\p{L})${initials}(${surname})(?!\\p{L})`, 'gu'), '$1');
    input = input.replace(new RegExp(`(?<!\\p{L})(${surname})\\s+${initials}(?!\\p{L})`, 'gu'), '$1 ');
    return (input.match(/\p{L}[\p{L}\p{M}]*(?:[-‐‑’']\p{L}[\p{L}\p{M}]*)*/gu) || []).length;
  }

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
  const guide = practice.querySelector('[data-review-guide]');
  const save = practice.querySelector('[data-save-draft]');
  const forget = practice.querySelector('[data-delete-draft]');
  const taskSource = practice.querySelector('[data-draft-source]');
  const sourceText = () => taskSource?.value.trim() || '';
  const sourceLine = () => sourceText() ? 'Источник задания: ' + sourceText() + '\n' : '';
  const storageKey = 'uzel-workshop-draft-v1:' + practice.dataset.lesson;
  let lastStored;
  function changedElsewhere() {
    if (lastStored === undefined || localStorage.getItem(storageKey) === lastStored) return false;
    changed = true;
    status.textContent = 'Копию изменили в другой вкладке. Чтобы сохранить обе версии, скачайте этот текст файлом и обновите страницу.';
    return true;
  }
  let changed = false;
  // null means storage could not be inspected; keep deletion available to retry.
  let hasSavedCopy = null;
  // The native disclosure remains usable on paper or without JavaScript.
  const analysis = document.querySelector('[data-after-draft]');
  const invitation = document.querySelector('[data-before-draft]');
  if (analysis) {
    analysis.hidden = true;
    invitation.hidden = false;
  }
  const refresh = () => {
    if (analysis?.hidden && area.value.trim()) {
      invitation.hidden = true;
      analysis.hidden = false;
      analysis.open = true;
    }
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
      if (changedElsewhere()) return;
      const record = JSON.stringify({text: area.value, mode: select?.selectedIndex, source: sourceText(), lens: draftLens || undefined});
      localStorage.setItem(storageKey, record);
      lastStored = record;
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
      if (changedElsewhere()) return;
      localStorage.removeItem(storageKey);
      lastStored = null;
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
  // A separate, temporary copy. Never include the lesson URL, reading preference,
  // external task link, original file name or saved notes in this export.
  if (guide) {
    const box = document.createElement('details');
    box.className = 'teacher-copy';
    box.innerHTML = '<summary>Копия для учителя</summary>' +
      '<p class="fine">Для обсуждения можно взять только часть ответа. Изменения здесь не затронут ваш черновик. При закрытии блока эта копия исчезнет.</p>' +
      '<label>Текст, который вы решили показать<textarea rows="5" spellcheck="false" autocomplete="off"></textarea></label>' +
      '<p class="fine" role="status"></p><button type="button" class="button secondary">Скачать только эту копию</button>';
    const text = box.querySelector('textarea');
    const info = box.querySelector('[role="status"]');
    const exportCopy = box.querySelector('button');
    const check = () => {
      const contact = /@|https?:\/\/|(?:\+?\d[\s().-]*){7,}/iu.test(text.value);
      exportCopy.disabled = !text.value.trim();
      info.textContent = exportCopy.disabled ? 'Сначала запишите ответ в основном поле или вставьте сюда нужную часть.' :
        (contact ? 'Проверьте, не попал ли сюда адрес, номер или ссылка. ' : '') +
        'Проверьте имена, школу и другие личные сведения вручную. Отправки с сайта нет.';
    };
    // Native toggle fires in a later task. Populate before the first paint so
    // an immediate edit can never be overwritten by that delayed event.
    new MutationObserver(() => {
      text.value = box.open ? area.value : '';
      check();
    }).observe(box, {attributes:true, attributeFilter:['open']});
    text.addEventListener('input', check);
    window.addEventListener('pagehide', () => { text.value = ''; box.open = false; });
    exportCopy.addEventListener('click', () => {
      if (!text.value.trim()) return;
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob(['\ufeff', text.value], {type:'text/plain;charset=utf-8'}));
      link.download = 'otvet.txt';
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 1500);
      info.textContent = 'Подготовлен файл otvet.txt. Перед передачей откройте его и перечитайте. Исходный черновик сохраните отдельно.';
    });
    window.addEventListener('beforeprint', () => {
      if (box.open) practice.querySelector('.print-draft').textContent = text.value;
    });
    window.addEventListener('afterprint', refresh);
    practice.append(box);
  }
  guide?.addEventListener('click', () => {
    status.textContent = taskSource && select.selectedOptions[0].hasAttribute('data-external-practice') && !sourceText()
      ? 'Если покажете работу учителю, укажите предмет, год и номер задания. Личные ссылки из кабинета лучше убрать.'
      : 'Инструкция откроется отдельно. Ответ и источник задания остаются здесь.';
  });
  window.addEventListener('beforeunload', event => {
    if (changed && area.value.trim()) { event.preventDefault(); event.returnValue = ''; }
  });
  try {
    const raw = localStorage.getItem(storageKey);
    lastStored = raw;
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
  window.addEventListener('storage', event => {
    if (event.key !== storageKey && event.key !== null) return;
    try { changedElsewhere(); } catch { status.textContent = 'Скачайте текст. Хранилище браузера недоступно.'; }
  });
  practice.querySelectorAll?.('[data-school-copy]').forEach(panel => {
    panel.hidden = false;
    const output = panel.querySelector('[data-copy-text]');
    const msg = panel.querySelector('[data-copy-status]');
    const use = panel.querySelector('[data-accept-school]');
    const key = 'uzel-workshop-draft-v1:' + panel.dataset.schoolCopy;
    const reset = () => {
      output.textContent = '';
      output.hidden = use.hidden = true;
      msg.textContent = '';
    };
    panel.addEventListener('toggle', () => { if (!panel.open) reset(); });
    panel.querySelector('[data-preview-school]').addEventListener('click', () => {
      reset();
      try {
        const record = JSON.parse(localStorage.getItem(key));
        if (typeof record?.text !== 'string' || !record.text.trim() || record.text.length > 50000) {
          msg.textContent = 'Здесь нет сохранённого ответа. Откройте урок в этом браузере и сохраните запись.';
          return;
        }
        output.textContent = record.text;
        output.hidden = false;
        use.hidden = area.value.length > 0;
        msg.textContent = use.hidden ? 'В мастерской уже есть текст. При желании скопируйте нужную фразу вручную.' : 'Сверьте запись перед переносом.';
      } catch { msg.textContent = 'Не удалось открыть запись. Можно скопировать её вручную из урока.'; }
    });
    use.addEventListener('click', () => {
      if (area.value.length || !output.textContent) {
        msg.textContent = 'Черновик не изменён. Можно скопировать нужную фразу вручную.';
        return;
      }
      try {
        if (JSON.parse(localStorage.getItem(key))?.text !== output.textContent) {
          reset(); msg.textContent = 'Запись в уроке изменилась. Посмотрите её ещё раз.'; return;
        }
      } catch { reset(); msg.textContent = 'Не удалось проверить запись.'; return; }
      area.value = output.textContent;
      area.dispatchEvent(new Event('input', {bubbles:true}));
      reset();
      panel.open = false;
      area.focus();
      status.textContent = 'Ответ перенесён. Сверьте его с выбранным заданием и сохраните новую версию.';
    });
  });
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
      if (lifecycle.signal.aborted || window.confirm?.('Передать помощнику браузера название занятия, вопрос и весь исходный ответ? В тексте могут быть личные сведения. Передача зависит от условий вашего помощника. Если вы не просили об этом, нажмите «Отмена».') !== true)
        return {shared:false};
      return {lesson:document.querySelector('h1').textContent.trim(),prompt:assignment(),draft:area.value,words:countWords(area.value)};
    }
  });
  register({
    name:'replace_lesson_draft',title:'Обновить черновик',
    description:'Replace the text in the visible learner draft editor. Use only when the learner requests drafting or editing; this does not submit or publish the text.',
    inputSchema:{type:'object',properties:{text:{type:'string',maxLength:50000}},required:['text'],additionalProperties:false},
    annotations:{readOnlyHint:false,untrustedContentHint:true},
    execute(input){
      if(!input || typeof input!=='object' || Array.isArray(input) || Object.keys(input).some(k=>k!=='text') || typeof input.text!=='string' || input.text.length>50000) throw new Error('Expected text up to 50000 characters');
      if (lifecycle.signal.aborted || window.confirm?.('Разрешить помощнику браузера заменить весь текст в основном поле? Несохранённые правки будут потеряны. Если вы не просили об этом, нажмите «Отмена».') !== true)
        return {updated:false};
      area.value=input.text;area.dispatchEvent(new Event('input',{bubbles:true}));
      return {updated:true,words:countWords(area.value)};
    }
  });
  window.addEventListener('pagehide',()=>lifecycle.abort(),{once:true});
})();
