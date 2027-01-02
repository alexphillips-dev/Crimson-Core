(() => {
  'use strict';
  const panel = document.getElementById('crimson-core-health');
  if (!panel) return;
  const t = window.crimsonCoreText || ((text, values) => text.replace(/{(\w+)}/g, (_, key) => values[key]));
  const message = panel.querySelector('#crimson-core-health-message');
  const form = panel.closest('form');
  const timings = panel.querySelector('#cc-timings');
  const preview = panel.querySelector('#cc-issue pre');
  const pages = ['Docker', 'VMs'];
  /*TIMING_CONTEXT*/
  const identity = timingIdentity(panel);
  let context;
  const historical = document.createElement('p');
  historical.textContent = t('Historical timings from another build, server version or performance setup are excluded. Measure again for current results.');
  historical.hidden = true;
  timings.before(historical);
  // Preserve sub-millisecond hook timings when calculating medians and exporting.
  const startup = {phpHookUs:'PHP theme hook', phpConfigUs:'PHP configuration', phpConflictsUs:'PHP conflict scan',
    phpAssetsUs:'PHP asset checks', phpAppearanceUs:'PHP appearance', appearanceUs:'Initial appearance', calendarUs:'Calendar within appearance',
    integrationUs:'Companion setup'};
  const duration = (key,value) => key in startup ? value / 1000 : value;
  const validTime = (key,value) => valid(value, key in startup ? 300000000 : 300000);
  const fields = {pageWaitMs: 'Page wait', listStartMs: 'List requested at', listWaitMs: 'List wait', downloadMs: 'Download',
    processingMs: 'Processing', frameMs: 'Frame wait'};
  const rendering = {responseToFrameMs:'Download end to frame', beforeResponseLayoutMs:'Layout before list response',
    processingLayoutMs:'Layout during list processing', afterInsertionLayoutMs:'Layout after row insertion'};
  const phases = {...rendering, pageRequestMs: 'Page requested at', dnsMs: 'DNS', connectMs: 'Connect', tlsMs: 'TLS within connect',
    pageFirstByteMs: 'Page first byte at', listFirstByteMs: 'List first byte at', htmlDownloadMs: 'HTML download',
    htmlToInteractiveMs: 'HTML complete to interactive', domInteractiveMs: 'Interactive at',
    domContentLoadedMs: 'DOMContentLoaded at', listQueueMs: 'List request setup',
    firstPaintMs: 'First paint at', firstContentfulPaintMs: 'First contentful paint at',
    folderStartMs: 'Folder creation started at', folderReadyMs: 'Folders created at',
    folderBuildMs: 'Folder creation', folderFrameMs: 'Frame wait after folders', artReadyMs: 'Live header mounted at',
    longestTaskMs: 'Longest task', blockingMs: 'Time beyond 50 ms per long task',
    forcedLayoutMs: 'Forced style and layout in long frames', observationEndMs: 'Observation ended at'};
  const counts = {rowCount: 'Rows', orphanCount: 'Orphan images', visibleRowCount: 'Visible', collapsedRowCount: 'Collapsed',
    folderCount: 'Folders', nestedFolderCount: 'Nested folders', longTaskCount: 'Long tasks',
    longFrameCount: 'Long animation frames', networkCount: 'Network transfers', cachedCount: 'Likely cached'};
  const sizes = {htmlTransferBytes:'Transferred', htmlEncodedBytes:'Encoded', htmlDecodedBytes:'Decoded'};
  const groups = {theme: 'Crimson Core', folderView: 'FolderView Plus', folderView1:'FolderView',
    folderView2:'FolderView 2', folderView3:'FolderView 3', folderViewPro:'FolderView Pro',
    dockerFolders:'Docker Folders', unraid: 'Unraid', other: 'Other'};
  const types = {script:'Scripts', style:'Stylesheets', image:'Images', font:'Fonts', other:'Other'};
  const stages = ['Before list response', 'List processing', 'After row insertion'];
  const valid = (value, max = 300000) => Number.isSafeInteger(value) && value >= 0 && value <= max;
  const metrics = value => valid(value?.count) && valid(value.bytes, Number.MAX_SAFE_INTEGER) && valid(value.slowestMs)
    ? {count:value.count, bytes:value.bytes, slowestMs:value.slowestMs} : null;

  // Tab storage shares the origin with other plugins. Rebuild each report from
  // allowlisted numbers, including every nested sample in comparison results.
  function clean(entry) {
    const names = valid(entry?.renderMs) ? ['listStartMs','downloadMs','processingMs','frameMs'] : Object.keys(fields);
    if (!names.every(k => valid(entry?.[k]))) return null;
    if (JSON.stringify(entry.context) !== context || !valid(entry.capturedAt, 8640000000000000)) {
      historical.hidden = false;
      return null;
    }
    // Copy the validated server context. Tab storage can contain unrelated data.
    const sample = {context: JSON.parse(context), capturedAt:entry.capturedAt};
    for (const k of ['renderMs', ...Object.keys(fields), ...Object.keys(phases), ...Object.keys(counts), ...Object.keys(startup)]) {
      if (validTime(k, entry[k])) sample[k] = entry[k];
    }
    // Older samples contain separately rounded processing and frame times.
    // Prefer the direct span when it agrees to within rounding precision.
    const span = sample.processingMs + sample.frameMs;
    if (valid(span) && span <= sample.renderMs + 1) {
      if (!(Math.abs(span - sample.responseToFrameMs) <= 1)) sample.responseToFrameMs = span;
    } else delete sample.responseToFrameMs;
    for (const k of Object.keys(sizes)) {
      if (valid(entry[k], Number.MAX_SAFE_INTEGER)) sample[k] = entry[k];
    }
    if (valid(entry.listingFixed, 1)) sample.listingFixed = entry.listingFixed;
    if (Array.isArray(entry.longTasks)) {
      sample.longTasks = entry.longTasks.slice(0,32)
        .filter(t => valid(t?.startMs) && valid(t.durationMs) && valid(t.phase,2))
        .map(({startMs,durationMs,phase}) => ({startMs,durationMs,phase}));
    }
    if (Array.isArray(entry.longFrameScripts)) {
      sample.longFrameScripts = entry.longFrameScripts.slice(0,Object.keys(groups).length * stages.length)
        .filter(t => typeof t?.group === 'string' && Object.hasOwn(groups,t.group) && valid(t.phase,2) &&
            valid(t.count) && valid(t.durationMs) && valid(t.forcedLayoutMs))
        .map(({group,phase,count,durationMs,forcedLayoutMs}) => ({group,phase,count,durationMs,forcedLayoutMs}));
    }
    for (const group of Object.keys(groups)) {
      const item = entry.resources?.[group];
      const source = metrics(item);
      if (!source) continue;
      sample.resources ??= {};
      sample.resources[group] = source;
      for (const kind of Object.keys(types)) {
        const stat = metrics(item.types?.[kind]);
        if (!stat) continue;
        source.types ??= {};
        source.types[kind] = stat;
      }
    }
    return sample;
  }
  function read(key, limit) {
    try {
      const raw = sessionStorage.getItem(key);
      if (raw && raw.length <= limit) return JSON.parse(raw);
    } catch { /* Storage can be blocked or malformed. */ }
    return null;
  }
  const metricsToCompare = {renderMs:'List frame at', pageWaitMs:'Page wait', htmlDownloadMs:'HTML download',
    htmlToInteractiveMs:'HTML to interactive', firstContentfulPaintMs:'Contentful paint at',
    listStartMs:'List requested at', listQueueMs:'Request setup', listWaitMs:'List wait', downloadMs:'List download',
    processingMs:'Processing', frameMs:'Frame wait', folderBuildMs:'Folder creation',
    folderFrameMs:'Frame after folders', artReadyMs:'Live header at', blockingMs:'Blocking time',
    forcedLayoutMs:'Forced layout in long frames', ...rendering, ...startup};
  function readResults() {
    context = identity.read();
    historical.hidden = true;
    const timings = {}, comparisons = {}, comparisonAnalysis = {};
    for (const page of pages) {
      const single = clean(read('cc-timing-' + page, 12288));
      if (single) timings[page] = single;
      const record = read('cc-compare-' + page, 80000);
      const modes = {};
      for (const mode of ['native','theme']) {
        if (!Array.isArray(record?.[mode]) || record[mode].length !== 3) continue;
        const samples = record[mode].map(clean);
        if (!samples.every(s => valid(s?.renderMs))) continue;
        const median = {};
        for (const key of Object.keys(metricsToCompare)) {
          const series = samples.map(s => s[key]);
          if (series.every(v => validTime(key,v))) median[key] = series.sort((a,b) => a-b)[1];
        }
        modes[mode] = {median, samples};
      }
      if (modes.native && modes.theme) {
        comparisons[page] = modes;
        comparisonAnalysis[page] = analyze(modes);
      }
    }
    return {timings, comparisons, comparisonAnalysis};
  }
  function add(parent, tag, text) {
    const child = document.createElement(tag);
    child.textContent = text;
    parent.append(child);
    return child;
  }
  function note(parent, text) {
    // Keep a separator even in copies that strip markup.
    add(parent,'p',text).className = 'cc-reading';
    parent.append('\n');
  }
  const signed = value => (value > 0 ? '+' : '') + value;
  const percent = (diff, base) => base ? signed(Number((100 * diff / base).toFixed(1))) + '%' : '—';
  const band = (delta, base) => 100 * delta <= 5 * base ? 'Good' :
    100 * delta <= 10 * base ? 'Review' : 'High overhead';
  function analyze(result) {
    const samples = [...result.native.samples,...result.theme.samples];
    const dimensions = ['rowCount','orphanCount','visibleRowCount','collapsedRowCount','folderCount','nestedFolderCount','listingFixed'];
    if (dimensions.some(key => new Set(samples.map(s=>s[key])).size > 1)) return {ungraded:'workload'};
    if (!('rowCount' in samples[0]) || !('folderCount' in samples[0])) return {ungraded:'counts'};
    if (!result.native.median.renderMs) return {ungraded:'baseline'};
    // compare.js alternates AB, BA, AB. Each mode retains chronological
    // order, so the same index always describes two adjacent visits.
    const analysis = {};
    const range = values => [Math.min(...values), Math.max(...values)];
    for (const key of ['responseToFrameMs','renderMs','pageWaitMs']) {
      const base = result.native.median[key], themed = result.theme.median[key];
      if (base === undefined || themed === undefined) continue;
      const a = result.native.samples.map(s => s[key]);
      const b = result.theme.samples.map(s => s[key]);
      const paired = b.map((value,i) => value - a[i]);
      const deltaMs = themed - base;
      const summary = analysis[key] = {deltaMs, nativeRangeMs:range(a), themeRangeMs:range(b),
        pairedDeltasMs:paired, medianPairedDeltaMs:[...paired].sort((x,y) => x-y)[1]};
      if (!base || key === 'pageWaitMs') continue;
      summary.grade = band(deltaMs, base);
      // Three pairs can indicate repeatability, never statistical certainty.
      // A change in direction or grade reduces confidence in this median.
      summary.confidence = paired.every((value,i) => a[i] && Math.sign(value) === Math.sign(deltaMs) &&
        band(value,a[i]) === summary.grade) ? 'consistent' : 'limited';
    }
    return analysis;
  }
  function gradeBox(detail, result, key, summary) {
    const box = add(detail,'div','');
    box.className = key === 'renderMs' ? 'cc-grade' : 'cc-render-grade';
    box.dataset.grade = summary.grade;
    const name = key === 'renderMs' ? 'List frame' : rendering[key];
    const base = result.native.median[key];
    add(box,'strong',t(summary.grade) + ' · ' + t(name) + ' ' + signed(summary.deltaMs) + ' ms (' +
      percent(summary.deltaMs,base) + ')');
    note(box,t('Paired changes') + ' · ' + summary.pairedDeltasMs.map(signed).join(' / ') + ' ms');
    note(box,t('Native') + ' ' + summary.nativeRangeMs.join('–') + ' ms · Crimson Core ' +
      summary.themeRangeMs.join('–') + ' ms');
    note(box,summary.confidence === 'consistent' ? t('Consistent direction and grade across all three pairs.') :
      t('Limited confidence. The pairs disagree on direction or grade. Repeat the test.'));
    return box;
  }
  function grade(detail, result, analysis) {
    if (analysis.responseToFrameMs?.grade) {
      gradeBox(detail,result,'responseToFrameMs',analysis.responseToFrameMs);
    }
    const box = gradeBox(detail,result,'renderMs',analysis.renderMs);
    const wait = analysis.pageWaitMs;
    if (wait) note(box,t('Page wait') + ' ' + signed(wait.deltaMs) + ' ms · ' + t('Paired changes') + ' ' +
      wait.pairedDeltasMs.map(signed).join(' / ') + ' ms');
    // Compare exclusive intervals. Folder creation, forced layout and long tasks
    // can straddle several intervals. List wait may be hidden by the browser.
    const intervals = {
      'Before list request': s => s.listStartMs,
      'List request and download': s => Math.max(0,s.renderMs - s.listStartMs - s.processingMs - s.frameMs),
      'List processing': s => s.processingMs,
      'Frame wait': s => s.frameMs
    };
    let largest = 0, phase;
    for (const [name, read] of Object.entries(intervals)) {
      const median = mode => mode.samples.map(read).sort((a,b) => a-b)[1];
      const delta = median(result.theme) - median(result.native);
      if (delta > largest) { largest = delta; phase = name; }
    }
    note(box,phase ? t('Largest increase') + ' · ' + t(phase) + ' (+' + largest + ' ms)' : t('No phase increased.'));
    note(detail,t('Download end to frame isolates list rendering. List frame includes page and network waits.'));
    note(detail,t('Good up to 5% · Review above 5% through 10% · High overhead above 10%'));
  }
  function comparison(page, result, analysis) {
    const detail = document.createElement('details');
    add(detail, 'summary', t(page) + ' · ' + t('Three-run medians'));
    detail.open = true;
    const workload = result.native.samples[0];
    if (analysis.ungraded === 'workload') {
      note(detail,t('Ungraded. The workload or listing height varied between visits. Compare again with the same list.'));
    } else if (analysis.ungraded === 'counts') {
      note(detail,t('Ungraded. Repeat the comparison to capture row and folder counts.'));
    } else {
      const info = [];
      const quantity = (count, singular, plural) => t(count === 1 ? singular : plural, {count});
      info.push(page === 'Docker' ? quantity(workload.rowCount, '{count} container', '{count} containers')
        : quantity(workload.rowCount, '{count} VM', '{count} VMs'));
      info.push(quantity(workload.folderCount, '{count} folder', '{count} folders'));
      if (workload.orphanCount) info.push(t('Orphan images') + ' ' + workload.orphanCount);
      if ('listingFixed' in workload) info.push(workload.listingFixed ? t('Fixed height') : t('Automatic height'));
      if (workload.collapsedRowCount) info.push(t('{count} collapsed', {count:workload.collapsedRowCount}));
      note(detail,info.join(' · '));
      if (analysis.ungraded) note(detail,t('Ungraded. The native list frame time is zero.'));
      else grade(detail,result,analysis);
    }
    const table = add(detail,'table','');
    table.className = 'cc-medians';
    const header = add(table.createTHead(),'tr','');
    for (const name of ['Time (ms)','Native','Crimson Core','Change']) add(header,'th',t(name)).scope = 'col';
    const body = table.createTBody();
    for (const [key,label] of Object.entries(metricsToCompare)) {
      const a = result.native.median[key], b = result.theme.median[key];
      if (a === undefined && b === undefined) continue;
      const row = body.insertRow();
      add(row,'th',t(label)).scope = 'row';
      const diff = b - a;
      for (const v of [a,b]) add(row,'td',v === undefined ? '—' : duration(key,v));
      const cell = add(row,'td',Number.isFinite(diff) ? signed(duration(key,diff)) : '—');
      if (Number.isFinite(diff)) add(cell,'small',' ' + percent(diff,a));
    }
    if ('processingLayoutMs' in result.native.median || 'processingLayoutMs' in result.theme.median) {
      note(detail,t('Forced layout is grouped by script start time. A script can span several stages.'));
    }
    note(detail,t('Negative changes mean less time with Crimson Core. A dash indicates missing data or a percentage with a zero native baseline.'));
    const download = add(detail,'button',t('Download {page} results', {page:t(page)}));
    download.type = 'button';
    download.dataset.downloadList = page;
    return detail;
  }
  function showTimings() {
    // A preview is a copy. Retire it with the measurements it described.
    if (preview && !preview.hidden) {
      preview.hidden = true;
      preview.textContent = '';
    }
    if (!timings) return;
    const result = readResults();
    const pairs = Object.entries(result.comparisons);
    if (location.hash === '#cc-timings-VMs') pairs.reverse();
    const nodes = pairs.map(([page,data]) => comparison(page,data,result.comparisonAnalysis[page]));
    for (const [page, entry] of Object.entries(result.timings)) {
      const detail = document.createElement('details');
      nodes.push(detail);
      add(detail,'summary',t(page) + (entry.renderMs === undefined ? '' : ' · ' + t('List frame at') + ' ' + entry.renderMs + ' ms'));
      for (const labels of [fields, startup, phases, counts, sizes]) {
        const values = Object.entries(labels).filter(([k]) => k in entry)
          .map(([k, label]) => t(label) + ' ' + duration(k,entry[k]) + (labels === counts || labels === sizes ? '' : ' ms'));
        if (values.length) add(detail,'p',(labels === sizes ? t('HTML bytes') + ' · ' : '') + values.join(' · '));
      }
      if ('listingFixed' in entry) add(detail,'p',t('Listing height') + ' · ' + (entry.listingFixed ? t('Fixed') : t('Automatic')));
      for (const [i,label] of stages.entries()) {
        const tasks = entry.longTasks?.filter(t => t.phase === i);
        if (tasks?.length) add(detail,'p',t(label) + ' · ' + tasks.map(task =>
          t('{duration} ms at {start} ms', {duration:task.durationMs, start:task.startMs})).join(' · '));
        for (const item of entry.longFrameScripts || []) {
          if (item.phase === i) note(detail,t(label) + ' · ' +
            t('{group} scripts in long frames · {duration} ms including {layout} ms forced style and layout',
              {group:t(groups[item.group]), duration:item.durationMs, layout:item.forcedLayoutMs}));
        }
      }
      for (const [group, item] of Object.entries(entry.resources || {})) {
        add(detail,'p',t(groups[group]) + ' · ' +
          t(item.count === 1 ? '{count} resource' : '{count} resources', item) + ' · ' +
          t('{bytes} bytes transferred · Slowest {slowestMs} ms', item));
        const ordered = Object.entries(item.types || {}).sort((a,b) => b[1].slowestMs - a[1].slowestMs);
        for (const [key, type] of ordered) {
          note(detail,t(types[key]) + ' · ' +
            t(type.count === 1 ? '{count} request' : '{count} requests', type) + ' · ' +
            t('{bytes} bytes · Slowest {slowestMs} ms', type));
        }
      }
    }
    timings.hidden = !nodes.length && historical.hidden;
    timings.firstElementChild.replaceChildren(...nodes);
  }
  showTimings();
  identity.watch(showTimings);
  if (location.hash.startsWith('#cc-timings-') && !timings.hidden) {
    timings.querySelector('summary')?.focus({preventScroll:true});
    const editor = panel.closest('.cc-editor');
    if (editor && editor.scrollHeight > editor.clientHeight) {
      editor.scrollTop += timings.getBoundingClientRect().top - editor.getBoundingClientRect().top;
    } else timings.scrollIntoView({block:'start'});
  }
  panel.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button || button.disabled) return;
/* CC_COMBINED_ONLY */
    if (button.hasAttribute('data-repair-login')) {
      const editor = form?.crimsonCoreEditor;
      if (!editor?.canNavigate()) {
        message.textContent = t('Save or discard pending changes before repairing login styling.');
        return;
      }
      message.textContent = '';
      await editor.repairLogin();
      return;
    }
/* CC_END_COMBINED */
    const page = button.dataset.compareList;
    if (pages.includes(page)) {
      const status = panel.querySelector('#cc-compare-status');
      if (!form?.crimsonCoreEditor?.canNavigate()) {
        status.textContent = t('Save or discard pending changes before comparing.');
        return;
      }
      try {
        sessionStorage.setItem('crimson-core:section','advanced');
        sessionStorage.setItem('cc-compare-run', JSON.stringify({page,context:identity.read(),started:Date.now(),samples:[]}));
      } catch {
        status.textContent = t('Allow tab storage to run a comparison.');
        return;
      }
      location.assign('/' + page + '?crimson-core-compare=native&cc-step=0');
      return;
    }
    if (button.dataset.snapshot) {
      const editor = form?.crimsonCoreEditor;
      if (!editor) {
        message.textContent = t('Reload settings to restore the appearance editor.');
        return;
      }
      const patch = JSON.parse(button.dataset.snapshot);
      const missing = editor.missingMedia(patch);
      if (missing) {
        message.textContent = missing;
        return;
      }
      editor.apply(patch);
      message.textContent = t('Preview loaded. Save changes to apply or Discard to cancel.');
      return;
    }
    if (button.dataset.reportAction === 'clear') {
      try {
        for (const name of pages) {
          sessionStorage.removeItem('cc-timing-' + name);
          sessionStorage.removeItem('cc-compare-' + name);
        }
        sessionStorage.removeItem('cc-compare-run');
        showTimings();
        message.textContent = t('Timings cleared.');
      } catch { message.textContent = t('Browser storage is unavailable.'); }
      return;
    }
    const report = JSON.parse(panel.dataset.report);
    const effective = identity.settings(report.settings);
    if (Object.keys(effective).some(key => effective[key] !== report.settings[key])) {
      report.serverSettings = report.settings;
      report.settings = effective;
    }
    const samples = readResults();
    if (Object.keys(samples.timings).length) report.timings = samples.timings;
    if (Object.keys(samples.comparisons).length) {
      report.comparisons = samples.comparisons;
      report.comparisonAnalysis = samples.comparisonAnalysis;
    }
    const ua = navigator.userAgent;
    const match = ua.match(/(?:Edg|Firefox|FxiOS|CriOS)\/\d+/) ||
      ua.match(/Chrome\/\d+/) || ua.match(/Version\/\d+(?=.*Safari)/);
    report.browser = match ? match[0].replace('Version', 'Safari') : 'unknown';
    report.viewport = [window.innerWidth, window.innerHeight];
    report.reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const list = button.dataset.downloadList;
    const comparisonOnly = pages.includes(list) && samples.comparisons[list];
    const text = JSON.stringify(comparisonOnly ? {version:report.version, channel:report.channel,
      unraid:report.unraid, browser:report.browser, comparisons:{[list]:comparisonOnly},
      comparisonAnalysis:{[list]:samples.comparisonAnalysis[list]}} : report, null, 2);
    if (button.dataset.reportAction === 'preview') {
      preview.textContent = text;
      preview.hidden = false;
      preview.focus();
    } else if (button.dataset.reportAction === 'copy') {
      try {
        await navigator.clipboard.writeText(text);
        message.textContent = t('Diagnostics copied.');
      } catch {
        message.textContent = t('Clipboard access is unavailable. Download the report instead.');
      }
    } else if (comparisonOnly || button.dataset.reportAction === 'download') {
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([text], {type: 'application/json'}));
      link.download = comparisonOnly ? 'crimson-core-' + list.toLowerCase() + '-comparison.json' : 'crimson-core-diagnostics.json';
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 1000);
      message.textContent = t('Diagnostic report prepared.');
    }
  });
})();
