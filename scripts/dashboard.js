/* Unraid owns Smoothie's sampling, scales and rendering loop. Change only
   the paint options used on the next native draw. */
(() => {
  'use strict';
  const root = document.documentElement;
  const forced = matchMedia('(forced-colors: active)');
  const undo = [];
  let bays, fans, last;
  const disk = document.getElementById('tblDiskLocation');

  function paint(object, key, value) {
    const original = object[key];
    if (original === value) return;
    object[key] = value;
    undo.push(() => {
      if (object[key] !== value) return;
      if (original === undefined) delete object[key];
      else object[key] = original;
    });
  }

  function chart(id, tokens) {
    const canvas = document.querySelector('table.dashboard canvas#' + id);
    const plot = window[id];
    const series = plot?.seriesSet;
    const network = id === 'netchart';
    const tile = canvas?.closest('tbody');
    if (!tile || !plot?.options?.grid || !plot.options.labels ||
        !Array.isArray(series) || series.length !== (network ? 2 : 1) ||
        series.some(entry => !entry?.options)) return;
    const {grid, labels} = plot.options;
    const mode = root.dataset.crimsonCoreGraph || 'classic';
    const mono = mode === 'mono', classic = mode === 'classic';
    const light = root.hasAttribute('data-crimson-core-light');
    const primary = network && !classic && !mono ? (light ? '#006781' : '#53dcff') : tokens('accent');
    // Choose a distinct second stroke even for custom blue or amber accents.
    const secondary = mono ? tokens('muted') : !classic ? (light ? '#007046' : '#65eca1') :
      parseInt(primary.slice(1, 3), 16) > parseInt(primary.slice(5), 16)
      ? tokens('info') : tokens('warning');
    paint(grid, 'strokeStyle', mode === 'minimal' ? 'transparent' : tokens(classic ? 'border' : 'line'));
    if (mode === 'gradient' && root.dataset.crimsonCoreContrast !== 'true') {
      // Smoothie uses CSS-pixel coordinates. Reuse its context, without
      // sampling or resizing the graph, or starting a second render loop.
      const context = canvas.getContext('2d');
      const height = parseFloat(canvas.style.height) || canvas.height;
      if (context && height > 0) series.forEach(({options}, i) => {
        const fill = context.createLinearGradient(0,0,0,height);
        const color = i ? secondary : primary;
        fill.addColorStop(0, color + (network ? '32' : '52'));
        fill.addColorStop(1, color + '00');
        paint(options, 'fillStyle', fill);
      });
    }
    paint(labels, 'fillStyle', tokens('muted'));
    paint(labels, 'fontFamily', tokens('numbers') || tokens('font'));
    paint(series[0].options, 'strokeStyle', primary);
    if (network) {
      paint(series[1].options, 'strokeStyle', secondary);
      for (const [key, color] of [['rx', primary], ['tx', secondary]]) {
        const name = '--cc-dashboard-' + key;
        tile.style.setProperty(name, color);
        undo.push(() => tile.style.removeProperty(name));
      }
    }
    canvas.classList.add('cc-chart');
    undo.push(() => canvas.classList.remove('cc-chart'));
  }

  function colorBay(bay) {
    // The plugin supplies an opaque inline hex color for each occupied bay.
    // Read its CSSOM value directly, avoiding per-bay layout/style queries.
    const color = bay.style.backgroundColor;
    const rgb = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(
      /^[a-z]+$/i.test(color) ? getComputedStyle(bay).backgroundColor : color);
    if (!rgb) return delete bay.dataset.ccBay;
    const [r, g, b] = rgb.slice(1).map(channel => {
      const n = Number(channel) / 255;
      return n <= .04045 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4;
    });
    bay.dataset.ccBay = .2126 * r + .7152 * g + .0722 * b > .179 ? 'light' : 'dark';
  }

  function driveMap(active) {
    if (!disk) return;
    if (!active || getComputedStyle(disk).getPropertyValue('--cc-disk-map').trim() !== '1') {
      if (bays) {
        bays.disconnect();
        bays = null;
        disk.querySelectorAll('[data-cc-bay]').forEach(bay => delete bay.dataset.ccBay);
      }
      return;
    }
    if (bays) return;
    const selector = '[id^="bg4-"]';
    disk.querySelectorAll(selector).forEach(colorBay);
    bays = new MutationObserver(records => {
      for (const record of records) {
        if (record.type === 'attributes' && record.target.matches(selector)) colorBay(record.target);
        for (const node of record.addedNodes) {
          if (node.nodeType !== 1) continue;
          if (node.matches(selector)) colorBay(node);
          else node.querySelectorAll(selector).forEach(colorBay);
        }
      }
    });
    bays.observe(disk, {childList: true, subtree: true, attributeFilter: ['style']});
  }

  function restore(to = 0) {
    while (undo.length > to) {
      try { undo.pop()(); } catch { /* A host may freeze its options after setup. */ }
    }
  }

  // DashStats writes the fan spans from nchan/update_1 as "<rpm> RPM".
  // Leave the measurement and any unfamiliar state untouched. No timer or
  // style reads, and only write on transitions into or out of zero/missing.
  function fanState(node) {
    const reading = node.textContent.trim();
    const state = !reading || reading === '--' ? 'missing' : reading === '0 RPM' ? 'zero' : '';
    if ((node.dataset.ccFan || '') === state) return;
    if (state) node.dataset.ccFan = state;
    else delete node.dataset.ccFan;
  }
  function fanReadings(active) {
    if (active === !!fans) return;
    const readings = document.querySelectorAll('table.dashboard td > span[id^="fan"]');
    if (!active) {
      fans.disconnect();
      fans = null;
      readings.forEach(node => delete node.dataset.ccFan);
    } else {
      fans = new MutationObserver(records => records.forEach(record => fanState(record.target)));
      for (const node of readings) {
        if (!/^fan\d+$/.test(node.id)) continue;
        fanState(node);
        fans.observe(node, {childList: true});
      }
    }
  }

  // DashStats updates these percentage labels with jQuery.text(). Watch only
  // the load labels, never the continuously animated width attributes.
  let meters;
  function usage(active) {
    if (meters) {
      meters.disconnect();
      meters = null;
    }
    const selector = 'table.dashboard .load:is(.cpu,.cpu_,.sys0,.sys0_,.resize)';
    const d = root.dataset;
    const classify = el => {
      const ram = el.matches('.sys0,.sys0_');
      const pct = /^(\d+(?:\.\d+)?)%$/.exec(el.textContent.trim());
      let tone = '';
      if (active && pct && +pct[1] <= 100) {
        const warn = ram ? d.crimsonCoreRamWarm || 75 : d.crimsonCoreCpuWarm || 70;
        const hot = ram ? d.crimsonCoreRamHot || 90 : d.crimsonCoreCpuHot || 90;
        tone = +pct[1] >= +hot ? 'hot' : +pct[1] >= +warn ? 'warm' : ram ? 'ram' : 'cpu';
      }
      if (tone === (el.dataset.ccMeter || '')) return;
      if (tone) el.dataset.ccMeter = tone;
      else delete el.dataset.ccMeter;
    };
    if (active) meters = new MutationObserver(records => {
      for (const record of records) classify(record.target);
    });
    for (const el of document.querySelectorAll(selector)) {
      if (![...el.classList].some(c => /^(?:cpu\d*|sys0)_?$/.test(c))) continue;
      classify(el);
      meters?.observe(el, {childList:true});
    }
  }

  function sync() {
    const active = !forced.matches && root.hasAttribute('data-crimson-core');
    // One incompatible widget must not disable its neighbors. Report only
    // a fixed feature identifier, never host content or exception messages.
    try { driveMap(active); } catch { root.dataset.ccDiskError = 'unavailable'; }
    try { fanReadings(active); } catch { root.dataset.ccFanError = 'unavailable'; }
    const style = active && getComputedStyle(root);
    const token = name => style.getPropertyValue('--crimson-core-' + name).trim();
    const d = root.dataset;
    const key = active && ['accent','info','warning','border','line','muted','numbers','font'].map(token)
      .concat(d.crimsonCoreGraph,d.crimsonCoreLight,d.crimsonCoreContrast,d.crimsonCoreWidgetAlerts,
        d.crimsonCoreRamWarm,d.crimsonCoreRamHot,d.crimsonCoreCpuWarm,d.crimsonCoreCpuHot).join('|');
    if (key === last) return;
    last = key;
    usage(active && d.crimsonCoreWidgetAlerts !== 'false');
    restore();
    if (active && token('accent')) {
      for (const id of ['cpuchart', 'netchart']) {
        const checkpoint = undo.length;
        try { chart(id, token); } catch {
          restore(checkpoint);
          root.dataset.ccChartError = id;
        }
      }
    }
  }

  forced.addEventListener('change', sync);
  document.addEventListener('crimson-core:calendar', sync);
  document.addEventListener('crimson-core:appearance', sync);
  new MutationObserver(sync).observe(root, {attributeFilter: [
    'data-crimson-core', 'data-crimson-core-light', 'data-crimson-core-contrast', 'data-crimson-core-linkdisklocation',
    'data-crimson-core-widget-alerts','data-crimson-core-graph','data-crimson-core-cpu-warm','data-crimson-core-cpu-hot',
    'data-crimson-core-ram-warm','data-crimson-core-ram-hot',
    'data-crimson-core-custom', 'data-crimson-core-colors', 'data-crimson-core-numbers', 'data-crimson-core-font'
  ]});
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', sync, {once: true});
  else sync();
})();
