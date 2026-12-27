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
  const phases = {pageRequestMs: 'Page requested at', dnsMs: 'DNS', connectMs: 'Connect', tlsMs: 'TLS within connect',
    pageFirstByteMs: 'Page first byte at', listFirstByteMs: 'List first byte at', htmlDownloadMs: 'HTML download',
    domInteractiveMs: 'Interactive at', domContentLoadedMs: 'DOMContentLoaded at', listQueueMs: 'List request setup',
    folderReadyMs: 'Folders created at', longestTaskMs: 'Longest task', blockingMs: 'Time beyond 50 ms per long task'};
  const counts = {rowCount: 'Rows', folderCount: 'Folders', longTaskCount: 'Long tasks',
    networkCount: 'Network transfers', cachedCount: 'Likely cached'};
  const groups = {theme: 'Crimson Core', folderView: 'FolderView Plus', unraid: 'Unraid', other: 'Other'};
  const valid = (value, max = 300000) => Number.isSafeInteger(value) && value >= 0 && value <= max;
  // Storage is shared with other scripts on this origin. Never export arbitrary
  // keys or strings from it, even if the user has edited session storage.
  function readTimings() {
    const samples = {};
    for (const page of pages) {
      try {
        const raw = sessionStorage.getItem('cc-timing-' + page);
        if (!raw || raw.length > 4096) continue;
        const entry = JSON.parse(raw);
        const names = valid(entry?.renderMs) ? ['listStartMs','downloadMs','processingMs','frameMs'] : Object.keys(fields);
        if (!names.every(k => valid(entry?.[k]))) continue;
        const sample = samples[page] = {};
        for (const k of ['renderMs', ...Object.keys(fields), ...Object.keys(phases), ...Object.keys(counts)]) {
          if (valid(entry[k])) sample[k] = entry[k];
        }
        if (valid(entry.listingFixed, 1)) sample.listingFixed = entry.listingFixed;
        for (const group of Object.keys(groups)) {
          const item = entry.resources?.[group];
          if (!valid(item?.count) || !valid(item.bytes, Number.MAX_SAFE_INTEGER) || !valid(item.slowestMs)) continue;
          sample.resources ??= {};
          sample.resources[group] = {count: item.count, bytes: item.bytes, slowestMs: item.slowestMs};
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
      const details = document.createElement('details');
      const add = (tag, text) => {
        const line = document.createElement(tag);
        line.textContent = text;
        details.append(line);
      };
      add('summary', page + (entry.renderMs === undefined ? '' : ' · List frame at ' + entry.renderMs + ' ms'));
      for (const labels of [fields, phases, counts]) {
        const values = Object.entries(labels).filter(([k]) => k in entry)
          .map(([k, label]) => label + ' ' + entry[k] + (labels === counts ? '' : ' ms'));
        if (values.length) add('p', values.join(' · '));
      }
      if ('listingFixed' in entry) add('p', 'Listing height · ' + (entry.listingFixed ? 'Fixed' : 'Automatic'));
      for (const [group, item] of Object.entries(entry.resources || {})) {
        add('p', groups[group] + ' · ' + item.count + ' resources · ' + item.bytes + ' bytes transferred · Slowest ' + item.slowestMs + ' ms');
      }
      return details;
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
