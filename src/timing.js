// One opt-in load. No polling, extra requests or changes to host callbacks.
(() => {
  'use strict';
  const {list: page, listing} = document.currentScript.dataset;
  const docker = page === 'Docker';
  const path = docker ? '/plugins/dynamix.docker.manager/include/DockerContainers.php'
    : '/plugins/dynamix.vm.manager/include/VMMachines.php';
  const list = document.getElementById(docker ? 'docker_list' : 'kvm_list');
  const key = 'cc-timing-' + page;
  try { sessionStorage.removeItem(key); } catch { /* Still show the result here. */ }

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

  const nav = performance.getEntriesByType('navigation')[0];
  if (!list || !window.PerformanceObserver || !nav || !nav.responseStart) {
    notice('List timing is unavailable on this page.');
    return;
  }
  let response, inserted, painted, frame, tasks, sample, folderReady, finished = false;
  const totals = {networkCount: 0, cachedCount: 0, resources: {}};
  const busy = {longTaskCount: 0, longestTaskMs: 0, blockingMs: 0};
  const ms = n => Math.max(0, Math.round(n));
  function countTasks(entries) {
    for (const task of entries) {
      busy.longTaskCount++;
      busy.longestTaskMs = Math.max(busy.longestTaskMs, ms(task.duration));
      busy.blockingMs += ms(task.duration - 50);
    }
  }
  function collect(entries) {
    for (const r of entries) {
      let url;
      try { url = new URL(r.name, location.href); } catch { continue; }
      const local = url.origin === location.origin;
      const group = !local ? 'other' : url.pathname.startsWith('/plugins/crimson-core/') ? 'theme'
        : url.pathname.startsWith('/plugins/folderview.plus/') ? 'folderView'
        : /^\/(?:plugins\/dynamix[./]|webGui\/)/.test(url.pathname) ? 'unraid' : 'other';
      const stats = totals.resources[group] ??= {count: 0, bytes: 0, slowestMs: 0};
      stats.count++;
      stats.bytes += r.transferSize || 0;
      stats.slowestMs = Math.max(stats.slowestMs, ms(r.duration));
      // Zero transfer alone can also mean the browser withheld size details.
      if (r.transferSize > 0) totals.networkCount++;
      else if (r.deliveryType === 'cache' || (local && r.decodedBodySize > 0)) totals.cachedCount++;
      if (!response && local && url.pathname === path &&
          (r.initiatorType === 'xmlhttprequest' || r.initiatorType === 'fetch')) response = r;
    }
  }
  const resources = new PerformanceObserver(batch => {
    collect(batch.getEntries());
    complete();
  });
  const rows = new MutationObserver(changes => {
    if (!changes.some(change => Array.prototype.some.call(change.addedNodes,
      node => node.nodeName === 'TR' && !node.matches('.folder, .fv-runtime-loading-row')))) return;
    const at = performance.now();
    collect(resources.takeRecords());
    // A placeholder may precede the response. Later folder insertions must
    // never restart an already measured native update.
    if (response && (at < response.responseEnd || inserted >= response.responseEnd)) return;
    if (frame) cancelAnimationFrame(frame);
    inserted = at;
    painted = undefined;
    frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => {
        painted = performance.now();
        collect(resources.takeRecords());
        complete();
      });
    });
  });

  // FolderView Plus defines a global lexical EventTarget. Never inspect its
  // event detail. The milestone is folder creation, not all subsequent work.
  let events;
  try { if (typeof folderEvents !== 'undefined' && folderEvents instanceof EventTarget) events = folderEvents; }
  catch { /* Plugin scripts may not have initialized yet. */ }
  const signal = (docker ? 'docker' : 'vm') + '-post-folders-creation';
  function onFolders() {
    folderReady = performance.now();
    if (sample) save();
  }
  function complete() {
    if (finished || sample || !response) return;
    if (response.responseStatus >= 400 || !response.responseStart || response.responseEnd < response.responseStart) {
      finish('Could not measure the list response.');
      return;
    }
    if (!painted || inserted < response.responseEnd) return;
    resources.disconnect();
    rows.disconnect();
    if (tasks) {
      countTasks(tasks.takeRecords());
      tasks.disconnect();
    }
    sample = {
      dnsMs: ms(nav.domainLookupEnd - nav.domainLookupStart),
      connectMs: ms(nav.connectEnd - nav.connectStart),
      pageFirstByteMs: ms(nav.responseStart),
      htmlDownloadMs: ms(nav.responseEnd - nav.responseStart),
      listStartMs: ms(response.startTime),
      listFirstByteMs: ms(response.responseStart),
      downloadMs: ms(response.responseEnd - response.responseStart),
      processingMs: ms(inserted - response.responseEnd),
      frameMs: ms(painted - inserted),
      renderMs: ms(painted),
      rowCount: list.querySelectorAll(':scope > tr:not(.folder) > td.' + (docker ? 'ct-name' : 'vm-name')).length,
      ...totals, ...(tasks ? busy : {})
    };
    if (nav.requestStart > 0 && nav.requestStart <= nav.responseStart) {
      sample.pageRequestMs = ms(nav.requestStart);
      sample.pageWaitMs = ms(nav.responseStart - nav.requestStart);
    }
    if (nav.secureConnectionStart > 0 && nav.secureConnectionStart <= nav.connectEnd) {
      sample.tlsMs = ms(nav.connectEnd - nav.secureConnectionStart);
    }
    if (response.requestStart > 0 && response.requestStart >= response.startTime && response.requestStart <= response.responseStart) {
      sample.listQueueMs = ms(response.requestStart - response.startTime);
      sample.listWaitMs = ms(response.responseStart - response.requestStart);
    }
    if (nav.domInteractive) sample.domInteractiveMs = ms(nav.domInteractive);
    if (nav.domContentLoadedEventEnd) sample.domContentLoadedMs = ms(nav.domContentLoadedEventEnd);
    if (listing === 'fixed' || listing === 'automatic') sample.listingFixed = Number(listing === 'fixed');
    // Allow a late creation signal without extending the measured interval.
    clearTimeout(timeout);
    if (events && folderReady === undefined) timeout = setTimeout(save, 1500);
    else save();
  }
  function save() {
    sample.folderCount = list.querySelectorAll(':scope > tr.folder').length;
    if (folderReady >= response.responseEnd) sample.folderReadyMs = ms(folderReady);
    let saved = false;
    try {
      sessionStorage.setItem(key, JSON.stringify(sample));
      saved = true;
    } catch { /* Private browsing can deny storage. */ }
    const wait = n => n === undefined ? 'unavailable' : n + ' ms';
    finish(page + ' · List frame at ' + sample.renderMs + ' ms · Page wait ' + wait(sample.pageWaitMs) +
      ' · List requested at ' + sample.listStartMs + ' ms · List wait ' + wait(sample.listWaitMs) +
      ' · Download ' + sample.downloadMs + ' ms · Processing ' + sample.processingMs +
      ' ms · Frame wait ' + sample.frameMs + ' ms.' + (saved ? '' : ' Storage unavailable.'));
  }
  function finish(text) {
    if (finished) return;
    finished = true;
    clearTimeout(timeout);
    resources.disconnect();
    tasks?.disconnect();
    rows.disconnect();
    events?.removeEventListener(signal, onFolders);
    cancelAnimationFrame(frame);
    window.removeEventListener('pagehide', stop);
    document.removeEventListener('visibilitychange', onVisibility);
    if (text) notice(text);
  }
  const stop = () => finish();
  const onVisibility = () => {
    if (document.hidden) finish('Measurement stopped in the background. Reload in the foreground to retry.');
  };
  let timeout = setTimeout(() => finish('No matching list update within 30 seconds.'), 30000);
  window.addEventListener('pagehide', stop);
  document.addEventListener('visibilitychange', onVisibility);
  events?.addEventListener(signal, onFolders, {once: true});
  rows.observe(list, {childList: true});
  if (PerformanceObserver.supportedEntryTypes?.includes('longtask')) {
    tasks = new PerformanceObserver(batch => countTasks(batch.getEntries()));
    tasks.observe({type: 'longtask', buffered: true});
  }
  resources.observe({type: 'resource', buffered: true});
  onVisibility();
})();
