// Opt-in, one native list load. Do not wrap jQuery, fetch, or the host's
// loadlist callback. No polling and no extra requests.
(() => {
  'use strict';
  const page = document.currentScript.dataset.list;
  const docker = page === 'Docker';
  const path = docker ? '/plugins/dynamix.docker.manager/include/DockerContainers.php'
    : '/plugins/dynamix.vm.manager/include/VMMachines.php';
  const list = document.getElementById(docker ? 'docker_list' : 'kvm_list');
  const key = 'cc-timing-' + page;
  try { sessionStorage.removeItem(key); } catch { /* Show the result here even if storage is blocked. */ }

  function notice(text) {
    const result = document.createElement('p');
    result.id = 'cc-list-result';
    result.setAttribute('role', 'status');
    result.textContent = text + ' ';
    const back = document.createElement('a');
    back.href = '/Settings/CrimsonCore';
    back.textContent = 'Return to Crimson Core';
    result.append(back);
    (document.getElementById('displaybox') || document.body).prepend(result);
  }

  if (!list || !window.PerformanceObserver) {
    notice('List timing is unavailable on this page.');
    return;
  }
  let response, inserted, frame, finished = false;
  const resources = new PerformanceObserver(batch => {
    for (const r of batch.getEntries()) {
      if (r.initiatorType !== 'xmlhttprequest' && r.initiatorType !== 'fetch') continue;
      const url = new URL(r.name, location.href);
      if (url.origin !== location.origin || url.pathname !== path) continue;
      if (r.responseStatus >= 400 || !r.responseStart || r.responseEnd < r.responseStart) {
        finish('Could not measure the list response.');
        return;
      }
      response = r;
      resources.disconnect();
      complete();
      break;
    }
  });
  const rows = new MutationObserver(changes => {
    if (!changes.some(change => Array.from(change.addedNodes).some(node => node.nodeName === 'TR'))) return;
    // The observer runs after synchronous row insertion and switch setup.
    // Ignore earlier placeholder changes if the native request is still pending.
    const at = performance.now();
    if (frame) cancelAnimationFrame(frame);
    inserted = at;
    painted = undefined;
    frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => complete(performance.now()));
    });
  });
  let painted;
  function complete(time) {
    if (time !== undefined) painted = time;
    if (finished || !response || !painted || inserted < response.responseEnd || painted < inserted) return;
    const nav = performance.getEntriesByType('navigation')[0];
    const sample = {
      pageWaitMs: Math.round(nav.responseStart - nav.requestStart),
      listStartMs: Math.round(response.startTime),
      listWaitMs: Math.round(response.responseStart - response.requestStart),
      downloadMs: Math.round(response.responseEnd - response.responseStart),
      processingMs: Math.round(inserted - response.responseEnd),
      frameMs: Math.round(painted - inserted)
    };
    let saved = false;
    try {
      sessionStorage.setItem(key, JSON.stringify(sample));
      saved = true;
    } catch { /* Private browsing can deny storage. */ }
    finish(page + ' · Page wait ' + sample.pageWaitMs + ' ms · List requested at ' + sample.listStartMs +
      ' ms · List wait ' + sample.listWaitMs +
      ' ms · Download ' + sample.downloadMs + ' ms · Processing ' + sample.processingMs +
      ' ms · Frame wait ' + sample.frameMs + ' ms.' + (saved ? '' : ' Storage unavailable.'));
  }
  function finish(text) {
    if (finished) return;
    finished = true;
    clearTimeout(timeout);
    resources.disconnect();
    rows.disconnect();
    cancelAnimationFrame(frame);
    window.removeEventListener('pagehide', stop);
    document.removeEventListener('visibilitychange', onVisibility);
    if (text) notice(text);
  }
  const stop = () => finish();
  const onVisibility = () => {
    if (document.hidden) finish('Measurement stopped in the background. Reload in the foreground to retry.');
  };
  const timeout = setTimeout(() => finish('No matching list update within 30 seconds.'), 30000);
  window.addEventListener('pagehide', stop);
  document.addEventListener('visibilitychange', onVisibility);
  rows.observe(list, {childList: true});
  resources.observe({type: 'resource', buffered: true});
  onVisibility();
})();
