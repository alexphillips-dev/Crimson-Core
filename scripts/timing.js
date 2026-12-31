// One opt-in load. No polling, extra requests or changes to host callbacks.
(() => {
  'use strict';
  const t = window.crimsonCoreText || (s => s);
  /*TIMING_CONTEXT*/
  const identity = timingIdentity(document.currentScript);
  const context = identity.read();
  const {list: page, listing, comparison, hookUs} = document.currentScript.dataset;
  const comparing = comparison === 'native' || comparison === 'theme';
  if (comparing && !document.getElementById('cc-comparison')?.ccCanMeasure?.(page, comparison, context)) return;
  const docker = page === 'Docker';
  const path = docker ? '/plugins/dynamix.docker.manager/include/DockerContainers.php'
    : '/plugins/dynamix.vm.manager/include/VMMachines.php';
  const list = document.getElementById(docker ? 'docker_list' : 'kvm_list');
  const key = 'cc-timing-' + page;
  if (!comparing) {
    try { sessionStorage.removeItem(key); } catch { /* Still show the result here. */ }
  }
  function comparisonResult(detail) {
    if (comparing) window.dispatchEvent(new CustomEvent('crimson-core:measurement', {detail}));
  }

  /*LIST_RESULT*/

  // FolderView moves real rows into div.folder-storage and may keep hidden
  // children at the top level. Never count preview copies or VM detail rows.
  // Check structural state only, without forcing style/layout per member.
  function countRows(list, docker) {
    const counts = {rowCount: 0, visibleRowCount: 0, collapsedRowCount: 0, folderCount: 0, nestedFolderCount: 0};
    if (docker) {
      counts.orphanCount = 0;
      for (const row of list.querySelectorAll(':scope > tr.advanced')) {
        if (listResult(row, docker) === 2) counts.orphanCount++;
      }
    }
    const cell = docker ? 'td.ct-name' : 'td.vm-name';
    for (const item of list.querySelectorAll('tr.folder, tr:not(.folder,.fv-runtime-loading-row) > ' + cell)) {
      const folder = item.nodeName === 'TR';
      const row = folder ? item : item.parentElement;
      // 1–3 strip .sortable before moving a member. Plus can nest folder
      // storage. Require the actual storage parent to exclude detail tables.
      const stored = row.parentElement !== list;
      if (stored && (!row.parentElement.classList.contains('folder-storage') || row.closest('.folder-preview'))) continue;
      if (folder) {
        counts.folderCount++;
        if (stored || row.matches('.fv-folder-is-child') || Number(row.dataset.folderDepth) > 0) {
          counts.nestedFolderCount++;
        }
      } else {
        counts.rowCount++;
        if (stored || row.matches('.fv-nested-hidden,[data-fv-unassigned-collapsed]')) counts.collapsedRowCount++;
        else if (!row.hidden && row.style.display !== 'none' && !row.matches('.fv-folder-focus-hidden')) counts.visibleRowCount++;
      }
    }
    return counts;
  }

  function notice(text) {
    const result = document.createElement('p');
    result.id = 'cc-list-result';
    result.setAttribute('role', 'status');
    result.textContent = text + ' ';
    const back = document.createElement('a');
    back.href = '/Settings/CrimsonCore';
    back.textContent = t('Return to Crimson Core');
    result.append(back);
    (document.getElementById('displaybox') || document.body).prepend(result);
  }

  const nav = performance.getEntriesByType('navigation')[0];
  if (!list || !window.PerformanceObserver || !nav || !nav.responseStart) {
    notice(t('List timing is unavailable on this page.'));
    comparisonResult(null);
    return;
  }
  let response, inserted, painted, frame, tasks, sample, finished = false;
  let folderStart, folderReady, folderFrame, folderPainted, artReady, waitingForArt = false;
  const artSignal = 'crimson-core:art-ready';
  const totals = {networkCount: 0, cachedCount: 0, resources: {}};
  const busy = {longTaskCount: 0, longestTaskMs: 0, blockingMs: 0, longTasks: []};
  const ms = n => Math.max(0, Math.round(n));
  function startup() {
    const php = hookUs?.split(',').map(Number);
    if ([4,5].includes(php?.length) && php.every(n => Number.isSafeInteger(n) && n >= 0)) {
      [sample.phpConfigUs, sample.phpConflictsUs, sample.phpAssetsUs, sample.phpHookUs] = php;
      if (php.length === 5) sample.phpAppearanceUs = php[4];
    }
    const timing = document.getElementById('crimson-core-start')?.ccTimings;
    for (const key of ['appearanceUs','calendarUs','integrationUs']) {
      if (Number.isSafeInteger(timing?.[key]) && timing[key] >= 0) sample[key] = timing[key];
    }
  }
  function groupOf(url) {
    if (url?.origin !== location.origin) return 'other';
    if (url.pathname.startsWith('/plugins/crimson-core/')) return 'theme';
    if (url.pathname.startsWith('/plugins/folderview.plus/')) return 'folderView';
    if (url.pathname.startsWith('/plugins/folderview.pro/')) return 'folderViewPro';
    if (url.pathname.startsWith('/plugins/unraid-docker-folders-modern/')) return 'dockerFolders';
    const legacy = /^\/plugins\/folder\.view([23]?)\//.exec(url.pathname);
    if (legacy) return 'folderView' + (legacy[1] || '1');
    return /^\/(?:plugins\/dynamix[./]|webGui\/)/.test(url.pathname) ? 'unraid' : 'other';
  }
  const phase = start => start < response.responseEnd ? 0 : start < inserted ? 1 : 2;
  // The Long Tasks API does not identify individual scripts. Where available,
  // aggregate separate long animation frame samples by origin group and phase.
  // Never retain source URLs, function names, stack traces or frame details.
  function longFrames() {
    if (!PerformanceObserver.supportedEntryTypes?.includes('long-animation-frame')) return;
    const frames = performance.getEntriesByType('long-animation-frame');
    const groups = new Map();
    for (const frame of frames) {
      for (const script of frame.scripts || []) {
        let url;
        try { if (script.sourceURL) url = new URL(script.sourceURL); } catch { /* opaque source */ }
        const group = groupOf(url), stage = phase(script.startTime);
        const key = group + stage;
        const bucket = groups.get(key) || {group, phase:stage, count:0, durationMs:0, forcedLayoutMs:0};
        bucket.count++;
        bucket.durationMs += script.duration;
        bucket.forcedLayoutMs += script.forcedStyleAndLayoutDuration || 0;
        groups.set(key, bucket);
      }
    }
    sample.longFrameCount = frames.length;
    sample.longFrameScripts = [...groups.values()];
    // The browser reports the cost per script, even if that script spans
    // multiple stages. Use its start phase, and round only after summing.
    const costs = [0, 0, 0];
    for (const item of sample.longFrameScripts) costs[item.phase] += item.forcedLayoutMs;
    sample.forcedLayoutMs = ms(costs[0] + costs[1] + costs[2]);
    [sample.beforeResponseLayoutMs, sample.processingLayoutMs, sample.afterInsertionLayoutMs] = costs.map(ms);
    for (const item of sample.longFrameScripts) {
      item.durationMs = ms(item.durationMs);
      item.forcedLayoutMs = ms(item.forcedLayoutMs);
    }
  }
  function countTasks(entries) {
    for (const task of entries) {
      busy.longTaskCount++;
      busy.longestTaskMs = Math.max(busy.longestTaskMs, ms(task.duration));
      busy.blockingMs += ms(task.duration - 50);
      if (busy.longTasks.length < 32) busy.longTasks.push({startMs: task.startTime, durationMs: ms(task.duration)});
    }
  }
  function resourceType(r, pathname) {
    const mime = r.contentType || '';
    if (r.initiatorType === 'script' || mime.includes('javascript') || /\.m?js$/i.test(pathname)) return 'script';
    if (mime === 'text/css' || /\.css$/i.test(pathname)) return 'style';
    if (mime.startsWith('font/') || /\.(?:woff2?|ttf|otf|eot)$/i.test(pathname)) return 'font';
    if (r.initiatorType === 'img' || mime.startsWith('image/') || /\.(?:png|jpe?g|gif|ico|webp|avif|svg)$/i.test(pathname)) return 'image';
    return 'other';
  }
  function addResource(stats, r) {
    stats.count++;
    stats.bytes += r.transferSize || 0;
    stats.slowestMs = Math.max(stats.slowestMs, ms(r.duration));
  }
  function collect(entries) {
    for (const r of entries) {
      let url;
      try { url = new URL(r.name, location.href); } catch { continue; }
      const local = url.origin === location.origin;
      const group = groupOf(url);
      const stats = totals.resources[group] ??= {count: 0, bytes: 0, slowestMs: 0, types: {}};
      const type = resourceType(r, url.pathname);
      addResource(stats, r);
      addResource(stats.types[type] ??= {count: 0, bytes: 0, slowestMs: 0}, r);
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
  // Inspect the added nodes themselves. A folder can move every native row
  // into storage in the same task, before this observer runs.
  const rows = new MutationObserver(changes => {
    if (!changes.some(change => Array.prototype.some.call(change.addedNodes, row => listResult(row, docker)))) return;
    const at = performance.now();
    collect(resources.takeRecords());
    // A placeholder may precede the response. Later folder insertions must
    // never restart an already measured native update.
    if (response && (at < response.responseEnd || inserted >= response.responseEnd)) return;
    if (frame) cancelAnimationFrame(frame);
    inserted = at;
    if (response) rows.disconnect();
    painted = undefined;
    frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => {
        painted = performance.now();
        collect(resources.takeRecords());
        complete();
      });
    });
  });

  // 1, 2 and Plus expose a lexical binding and 3 uses window.folderEvents.
  // All four dispatch the same milestones. Never read their event detail.
  let events;
  try { if (typeof folderEvents !== 'undefined' && folderEvents instanceof EventTarget) events = folderEvents; }
  catch { /* Plugin scripts may not have initialized yet. */ }
  const preSignal = (docker ? 'docker' : 'vm') + '-pre-folders-creation';
  const signal = (docker ? 'docker' : 'vm') + '-post-folders-creation';
  function onFolderStart() {
    if (folderReady === undefined) folderStart = performance.now();
  }
  function onFolders() {
    folderReady = performance.now();
    // The post event precedes some hierarchy and layout work.
    folderFrame = requestAnimationFrame(() => {
      folderFrame = requestAnimationFrame(() => {
        folderPainted = performance.now();
        if (sample) awaitArt();
      });
    });
  }
  function onArt() {
    artReady = performance.getEntriesByName(artSignal, 'mark')[0]?.startTime ?? performance.now();
    if (waitingForArt && !comparing) save();
  }
  function awaitArt() {
    if (finished || waitingForArt) return;
    const root = document.documentElement.dataset;
    // Equal observation windows keep post-frame task totals comparable.
    // The navigation-to-frame timestamps are already frozen.
    if (comparing || (artReady === undefined &&
        document.getElementById('crimson-core-start')?.dataset.scenes &&
        root.crimsonCoreAnimated && root.crimsonCoreReduce !== 'true' &&
        root.crimsonCoreOpacity !== '0' && !['none','upload'].includes(root.crimsonCoreArt) &&
        matchMedia('(min-width: 851px) and (prefers-reduced-motion: no-preference)').matches)) {
      waitingForArt = true;
      artTimeout = setTimeout(save, 500);
    } else save();
  }
  function complete() {
    if (finished || sample || !response) return;
    if (response.responseStatus >= 400 || !response.responseStart || response.responseEnd < response.responseStart) {
      finish(t('Could not measure the list response.'));
      return;
    }
    // Once insertion is known, folder rearrangements cannot change the
    // sample. Stop scanning their mutations while waiting for the frame.
    if (inserted >= response.responseEnd) rows.disconnect();
    if (!painted || inserted < response.responseEnd) return;
    sample = {
      context: JSON.parse(context),
      capturedAt: Date.now(),
      dnsMs: ms(nav.domainLookupEnd - nav.domainLookupStart),
      connectMs: ms(nav.connectEnd - nav.connectStart),
      pageFirstByteMs: ms(nav.responseStart),
      htmlDownloadMs: ms(nav.responseEnd - nav.responseStart),
      listStartMs: ms(response.startTime),
      listFirstByteMs: ms(response.responseStart),
      downloadMs: ms(response.responseEnd - response.responseStart),
      processingMs: ms(inserted - response.responseEnd),
      frameMs: ms(painted - inserted),
      responseToFrameMs: ms(painted - response.responseEnd),
      renderMs: ms(painted)
    };
    for (const [from, to] of [['transferSize','htmlTransferBytes'], ['encodedBodySize','htmlEncodedBytes'],
        ['decodedBodySize','htmlDecodedBytes']]) {
      if (Number.isFinite(nav[from])) sample[to] = nav[from];
    }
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
    if (nav.domInteractive) {
      sample.domInteractiveMs = ms(nav.domInteractive);
      sample.htmlToInteractiveMs = ms(nav.domInteractive - nav.responseEnd);
    }
    if (nav.domContentLoadedEventEnd) sample.domContentLoadedMs = ms(nav.domContentLoadedEventEnd);
    if (listing === 'fixed' || listing === 'automatic') sample.listingFixed = Number(listing === 'fixed');
    // Allow a late creation signal without extending the measured interval.
    if (events && folderPainted === undefined) folderTimeout = setTimeout(awaitArt, 1500);
    else awaitArt();
  }
  function save() {
    if (finished) return;
    if (identity.read() !== context) return interrupted();
    sample.observationEndMs = ms(performance.now());
    startup();
    longFrames();
    collect(resources.takeRecords());
    Object.assign(sample, totals, countRows(list, docker));
    if (tasks) {
      countTasks(tasks.takeRecords());
      for (const task of busy.longTasks) {
        task.phase = phase(task.startMs);
        task.startMs = ms(task.startMs);
      }
      Object.assign(sample, busy);
    }
    for (const paint of performance.getEntriesByType('paint')) {
      if (paint.name === 'first-paint') sample.firstPaintMs = ms(paint.startTime);
      if (paint.name === 'first-contentful-paint') sample.firstContentfulPaintMs = ms(paint.startTime);
    }
    if (artReady !== undefined) sample.artReadyMs = ms(artReady);
    if (folderStart >= response.responseEnd) sample.folderStartMs = ms(folderStart);
    if (folderReady >= response.responseEnd) {
      sample.folderReadyMs = ms(folderReady);
      if (folderStart >= response.responseEnd) sample.folderBuildMs = ms(folderReady - folderStart);
      if (folderPainted !== undefined) sample.folderFrameMs = ms(folderPainted - folderReady);
    }
    if (comparing) return finish(null, sample);
    let saved = false;
    try {
      sessionStorage.setItem(key, JSON.stringify(sample));
      saved = true;
    } catch { /* Private browsing can deny storage. */ }
    const reading = (label, n) => t(label) + ' ' + (n === undefined ? t('unavailable') : n + ' ms');
    finish([t(page), reading('List frame at', sample.renderMs), reading('Download end to frame', sample.responseToFrameMs),
      reading('Page wait', sample.pageWaitMs),
      reading('List requested at', sample.listStartMs), reading('List wait', sample.listWaitMs),
      reading('Download', sample.downloadMs), reading('Processing', sample.processingMs),
      reading('Frame wait', sample.frameMs)].join(' · ') + (saved ? '' : ' · ' + t('Storage unavailable.')));
  }
  function finish(text, detail = null) {
    if (finished) return;
    finished = true;
    unwatch();
    clearTimeout(timeout);
    clearTimeout(folderTimeout);
    clearTimeout(artTimeout);
    resources.disconnect();
    tasks?.disconnect();
    rows.disconnect();
    events?.removeEventListener(preSignal, onFolderStart);
    events?.removeEventListener(signal, onFolders);
    cancelAnimationFrame(frame);
    cancelAnimationFrame(folderFrame);
    window.removeEventListener(artSignal, onArt);
    window.removeEventListener('pagehide', stop);
    window.removeEventListener('crimson-core:cancel-measurement', stop);
    document.removeEventListener('visibilitychange', onVisibility);
    if (text) notice(text);
    comparisonResult(detail);
  }
  const stop = () => finish();
  const onVisibility = () => {
    if (document.hidden) finish(t('Measurement stopped in the background. Reload in the foreground to retry.'));
  };
  let folderTimeout, artTimeout;
  const interrupted = () => finish(comparing ? null : t('Measurement stopped because the appearance changed. Reload to retry.'));
  const unwatch = identity.watch(() => { if (identity.read() !== context) interrupted(); });
  const timeout = setTimeout(() => {
    if (sample) save();
    else finish(t('No matching list update within 30 seconds.'));
  }, 30000);
  window.addEventListener('pagehide', stop);
  if (comparing) window.addEventListener('crimson-core:cancel-measurement', stop, {once:true});
  document.addEventListener('visibilitychange', onVisibility);
  artReady = performance.getEntriesByName(artSignal, 'mark')[0]?.startTime;
  window.addEventListener(artSignal, onArt, {once: true});
  events?.addEventListener(preSignal, onFolderStart, {once: true});
  events?.addEventListener(signal, onFolders, {once: true});
  rows.observe(list, {childList: true});
  if (PerformanceObserver.supportedEntryTypes?.includes('longtask')) {
    tasks = new PerformanceObserver(batch => countTasks(batch.getEntries()));
    tasks.observe({type: 'longtask', buffered: true});
  }
  resources.observe({type: 'resource', buffered: true});
  onVisibility();
})();
