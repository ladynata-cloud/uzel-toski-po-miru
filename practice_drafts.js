// Compare the complete stored record just before saving or deleting. A timestamp
// alone cannot distinguish two edits in one millisecond, or an external deletion.
const practiceDrafts = (() => {
  'use strict';
  const baseline = new Map();
  const conflicts = new Set();

  function read(key) {
    const raw = localStorage.getItem(key);
    baseline.set(key, raw);
    conflicts.delete(key);
    return JSON.parse(raw);
  }

  function write(key, draft) {
    const current = localStorage.getItem(key);
    if (conflicts.has(key) || current !== baseline.get(key)) {
      conflicts.add(key);
      return false;
    }
    const raw = draft === null ? null : JSON.stringify(draft);
    if (raw === null) localStorage.removeItem(key);
    else localStorage.setItem(key, raw);
    baseline.set(key, raw);
    return true;
  }

  function warning(key, hasText) {
    if (!conflicts.has(key)) return '';
    return 'Запись изменили или удалили в другой вкладке. Автосохранение остановлено. ' +
      (hasText ? 'Скачайте свою версию и обновите страницу.' : 'Обновите страницу.');
  }

  return {read, write, warning};
})();
