// One foreground navigation at a time. The session only supplies progress,
// never a destination. The observer in timing.js uses the host's own request.
(() => {
  'use strict';
  const t = window.crimsonCoreText || ((s, values) => s.replace(/\{(\w+)\}/g, (_, key) => values[key]));
  const key = 'cc-compare-run';
  const context = document.currentScript.dataset.context;
  const settings = '/Settings/CrimsonCore';
  const query = new URLSearchParams(location.search);
  const order = ['native', 'theme', 'theme', 'native', 'native', 'theme'];
  const page = location.pathname.slice(1);
  const step = Number(query.get('cc-step'));
  const mode = order[step];
  let run;
  try {
    const raw = sessionStorage.getItem(key);
    if (raw && raw.length < 80000) run = JSON.parse(raw);
  } catch { /* No navigation without an active comparison. */ }
  const status = document.createElement('div');
  status.id = 'cc-comparison';
  status.setAttribute('role', 'status');
  status.style.cssText = 'position:fixed;bottom:3em;right:1em;z-index:9999;padding:10px 14px;' +
    'max-width:calc(100% - 4em);border:1px solid currentColor;border-radius:6px;' +
    'background:var(--crimson-core-panel,#202124);color:var(--crimson-core-text,#fff);font:14px/1.5 system-ui';
  document.body.append(status);
  function stopped(reason) {
    status.textContent = t(reason) + ' ';
    const back = document.createElement('a');
    back.textContent = t('Return to Crimson Core');
    back.href = settings;
    back.style.color = 'inherit';
    status.append(back);
  }
  // An installation or channel change between visits ends this comparison.
  // Keep the last complete result separately for its own build.
  if (run && (run.context !== context ||
      (Array.isArray(run.samples) && run.samples.some(sample => JSON.stringify(sample?.context) !== context)))) {
    try { sessionStorage.removeItem(key); } catch { /* No continuation. */ }
    stopped('Comparison interrupted.');
    return;
  }
  if (!['Docker','VMs'].includes(page) || !run || run.page !== page ||
      !Number.isSafeInteger(run.started) || Date.now() - run.started > 300000 || run.started > Date.now() ||
      !Array.isArray(run.samples) || run.samples.length !== step || !mode ||
      query.get('cc-step') !== String(step) || query.get('crimson-core-compare') !== mode ||
      document.documentElement.hasAttribute('data-crimson-core') !== (mode === 'theme')) {
    stopped('Comparison inactive.');
    return;
  }
  let active = true;
  function stop(reason) {
    if (!active) return;
    active = false;
    clearTimeout(timeout);
    window.dispatchEvent(new Event('crimson-core:cancel-measurement'));
    try { sessionStorage.removeItem(key); } catch { /* No continuation. */ }
    stopped(reason);
  }
  status.textContent = t(page) + ' · ' + (mode === 'theme' ? 'Crimson Core' : t('Native')) +
    ' · ' + t('Visit {visit} of {total}', {visit:step + 1, total:order.length}) + ' ';
  const cancel = document.createElement('button');
  cancel.type = 'button';
  cancel.textContent = t('Cancel comparison');
  cancel.addEventListener('click', () => stop('Comparison cancelled.'));
  status.append(cancel);
  const timeout = setTimeout(() => stop('Comparison timed out.'), 35000);
  window.addEventListener('pagehide', () => stop('Comparison interrupted.'), {once:true});
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stop('Comparison stopped in the background.');
  });
  if (document.hidden) return stop('Keep this tab visible to compare.');
  // The deferred timing script may arrive after a cancellation or tab switch.
  status.ccCanMeasure = (list, variant, identity) =>
    active && !document.hidden && list === page && variant === mode && identity === context;
  window.addEventListener('crimson-core:measurement', event => {
    if (!active) return;
    if (!Number.isSafeInteger(event.detail?.renderMs) || JSON.stringify(event.detail.context) !== context ||
        document.hidden) return stop('Comparison interrupted.');
    try {
      run.samples.push(event.detail);
      const next = run.samples.length;
      if (next === order.length) {
        const results = {native: [], theme: []};
        run.samples.forEach((sample, i) => results[order[i]].push(sample));
        sessionStorage.setItem('cc-compare-' + page, JSON.stringify(results));
        sessionStorage.removeItem(key);
      } else {
        sessionStorage.setItem(key, JSON.stringify(run));
      }
      active = false;
      clearTimeout(timeout);
      location.replace(next === order.length ? settings + '#cc-timings-' + page :
        '/' + page + '?crimson-core-compare=' + order[next] + '&cc-step=' + next);
    } catch { stop('Could not continue the comparison. Check tab storage.'); }
  }, {once:true});
})();
