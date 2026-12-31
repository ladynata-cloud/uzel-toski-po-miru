(() => {
  'use strict';
  function saved(key) {
    try { return JSON.parse(localStorage.getItem(key)); }
    catch { return null; }
  }
  function showLastWork() {
    // The page can be restored from the back/forward cache after an edit or deletion.
    const essay = saved('uzel.essay-workshop.v1');
    document.querySelector('[data-essay-resume]').parentElement.hidden =
      !essay || essay.version !== 1 || !essay.lastWriting?.page;
    for (const area of document.querySelectorAll('.training-resume')) {
      const links = area.querySelectorAll('[data-record]');
      if (!links.length) continue;
      let newest = null, time = -1;
      for (const link of links) {
        link.hidden = true;
        const work = saved(link.dataset.record);
        if (!work || !Number.isFinite(work.updated) || work.updated <= time) continue;
        const fields = [work.left, work.right, work.text, work.edit, work.draft, work.first];
        if (Array.isArray(work.plan)) fields.push(...work.plan);
        if (!fields.some(value => typeof value === 'string' && value.trim())) continue;
        newest = link;
        time = work.updated;
      }
      area.hidden = !newest;
      if (newest) newest.hidden = false;
    }
  }
  window.addEventListener('pageshow', showLastWork);
  window.addEventListener('storage', showLastWork);
})();
