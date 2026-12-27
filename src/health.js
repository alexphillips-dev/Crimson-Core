(() => {
  'use strict';
  const panel = document.getElementById('crimson-core-health');
  if (!panel) return;
  const message = panel.querySelector('#crimson-core-health-message');
  const form = panel.closest('form');
  const timings = panel.querySelector('#cc-timings');
  const pages = ['Docker', 'VMs'];
  const fields = {pageWaitMs: 'Page wait', listStartMs: 'List requested at', listWaitMs: 'List wait', downloadMs: 'Download',
    processingMs: 'Processing', frameMs: 'Frame wait'};
  // Storage is shared with other scripts on this origin. Never export arbitrary
  // keys or strings from it, even if the user has edited session storage.
  function readTimings() {
    const samples = {};
    for (const page of pages) {
      try {
        const raw = sessionStorage.getItem('cc-timing-' + page);
        if (!raw || raw.length > 512) continue;
        const entry = JSON.parse(raw);
        const names = Object.keys(fields);
        if (names.every(k => Number.isSafeInteger(entry?.[k]) && entry[k] >= 0 && entry[k] <= 300000)) {
          samples[page] = Object.fromEntries(names.map(k => [k, entry[k]]));
        }
      } catch { /* Storage can be blocked or malformed. */ }
    }
    return samples;
  }
  function showTimings() {
    if (!timings) return;
    const samples = Object.entries(readTimings());
    timings.hidden = !samples.length;
    timings.firstElementChild.replaceChildren(...samples.map(([page, entry]) => {
      const line = document.createElement('p');
      line.textContent = page + ' · ' + Object.entries(fields).map(([k, label]) => label + ' ' + entry[k] + ' ms').join(' · ');
      return line;
    }));
  }
  showTimings();
  window.addEventListener('pageshow', showTimings);
  panel.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button || button.disabled) return;
    if (button.dataset.snapshot) {
      const editor = form?.crimsonCoreEditor;
      if (!editor) {
        message.textContent = 'Reload settings to restore the appearance editor.';
        return;
      }
      editor.apply(JSON.parse(button.dataset.snapshot));
      message.textContent = 'Preview loaded. Save changes to apply or Discard to cancel.';
      return;
    }
    if (button.dataset.reportAction === 'clear') {
      try {
        for (const page of pages) sessionStorage.removeItem('cc-timing-' + page);
        showTimings();
        message.textContent = 'Timings cleared.';
      } catch { message.textContent = 'Browser storage is unavailable.'; }
      return;
    }
    const report = JSON.parse(panel.dataset.report);
    const samples = readTimings();
    if (Object.keys(samples).length) report.timings = samples;
    const ua = navigator.userAgent;
    const match = ua.match(/(?:Edg|Firefox|FxiOS|CriOS)\/\d+/) ||
      ua.match(/Chrome\/\d+/) || ua.match(/Version\/\d+(?=.*Safari)/);
    report.browser = match ? match[0].replace('Version', 'Safari') : 'unknown';
    report.viewport = [window.innerWidth, window.innerHeight];
    report.reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const text = JSON.stringify(report, null, 2);
    if (button.dataset.reportAction === 'copy') {
      try {
        await navigator.clipboard.writeText(text);
        message.textContent = 'Diagnostics copied.';
      } catch {
        message.textContent = 'Clipboard access is unavailable. Download the report instead.';
      }
    } else if (button.dataset.reportAction === 'download') {
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([text], {type: 'application/json'}));
      link.download = 'crimson-core-diagnostics.json';
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 1000);
      message.textContent = 'Diagnostic report prepared.';
    }
  });
})();
