// Only the native device pages receive a policy. The editor and standalone
// preview share the same renderer without asking the server for sensor data.
(() => {
  'use strict';
  const script = document.currentScript;
  const root = document.documentElement;
  const box = document.getElementById('cc-temps');
  const form = box?.closest('form');
  const demo = form?.getAttribute('action') === '#settings';
  const data = script?.dataset.thermal;
  if (!data && !box) return;
  const policy = JSON.parse(data || box.dataset.limits);
  const forced = matchMedia('(forced-colors: active)');
  const cache = new Map();
  // The visual scale is relative to the effective warning and critical limits.
  // Colors are paired for dark and light surfaces. Actual status uses native
  // comparisons, never the hue of the interpolated sample.
  const thermalScale = [
    [0,0x67e8f9,0x006574], [25,0x38bdf8,0x005e98], [30,0x4ade80,0x007039],
    [35,0xa3e635,0x466607], [40,0xfacc15,0x815600], [45,0xfb923c,0x9e4500],
    [50,0xff7771,0xb02e22], [55,0xff526e,0xb30032]
  ];
  let cfg, active, last;
  function tone(x, light, blend=cfg.tempBlend, stops=thermalScale) {
    const index = light ? 2 : 1;
    const next = stops.findIndex(stop => x < stop[0]);
    const a = stops[next < 0 ? stops.length - 1 : next - 1];
    const b = stops[next];
    if (!b || !blend) return '#' + a[index].toString(16).padStart(6,'0');
    const t = (x-a[0])/(b[0]-a[0]);
    return 'rgb(' + [16,8,0].map(shift => {
      const start = (a[index] >> shift) & 255;
      return Math.round(start + t * (((b[index] >> shift) & 255) - start));
    }).join(',') + ')';
  }

  function limits(kind, name) {
    if (cfg.tempLimits === 'auto') {
      if (Array.isArray(policy.drives?.[name])) return policy.drives[name];
      if (policy[kind]) return policy[kind];
    }
    return [cfg[kind+'Warn'],cfg[kind+'Crit']];
  }
  // DashStats and drive rows convert whole Celsius readings to rounded
  // Fahrenheit. Recover their original precision before comparing limits.
  function celsius(text, unit, whole) {
    const n = Number(text.replace(',','.'));
    if (!/F/i.test(unit)) return n;
    const c = (n-32)*5/9;
    return whole && Number.isInteger(n) ? Math.round(c) : c;
  }
  function paint(wrap, c, kind, name, native, asleep) {
    const drive = kind === 'hdd' || kind === 'ssd';
    const [warn,crit] = limits(kind,name);
    const automatic = cfg.tempLimits === 'auto';
    const known = automatic && native === 'normal';
    const valid = Number.isFinite(c) && (!drive || c <= (policy.top ?? 120));
    const level = native === 'critical' || native === 'warning' ? native :
      asleep || !valid ? 'idle' :
      !known && ((crit > 0 && c > crit) || (drive && c < 0)) ? 'critical' :
      !known && warn > 0 && c > warn ? 'warning' : 'normal';
    wrap.dataset.ccTemperature = level;
    const alert = level === 'critical' || level === 'warning';
    wrap.classList.toggle('cc-temp-bold', cfg.tempBold && level === 'critical');
    wrap.classList.toggle('cc-temp-glow', cfg.tempGlow && alert);
    wrap.classList.toggle('cc-temp-mute', cfg.tempMute);
    const key = [c,warn,crit,level].join('/');
    let colors = cache.get(key);
    if (!colors) {
      const token = level === 'idle' ? 'muted' : level === 'critical' ? 'danger' :
        level === 'warning' ? 'warning' : cfg.tempStyle === 'accent' ? 'soft' : 'success';
      const semantic = 'var(--crimson-core-' + token + ')';
      if (cfg.tempStyle === 'spectrum' && level !== 'idle') {
        const start = warn || crit * .8;
        const fraction = crit > start ? (c-start)/(crit-start) : 0;
        const point = level === 'critical' ? 55 : level === 'warning' ? 45 + 9*Math.max(0,Math.min(fraction,1)) :
          start ? Math.max(0,Math.min(44,45*c/start)) : 30;
        colors = [tone(point,false),tone(point,true)];
      } else colors = [semantic,semantic];
      if (cache.size >= 256) cache.clear();
      cache.set(key,colors);
    }
    wrap.style.setProperty('--cc-td',colors[0]);
    wrap.style.setProperty('--cc-tl',colors[1]);
  }

  const main = 'tbody:is(#array_devices,[id^="pool_device"],#boot_device,#open_devices)';
  const dashboard = 'tbody:is(#array_list,[id^="pool_list"],#devs_list)';
  const ud = '#usb_devices_list #disk-table-body,table.samba_mounts #remotes-table-body';
  const drives = main + ',' + dashboard + ',' + ud;
  const sensors = '[id^="cpu-temp"],#mb-temp,span[class*="gpu-temp"],#copyright #temp';
  const anchors = drives + ',' + sensors + ',#usb_devices_list,#copyright';
  const wrapper = '[data-cc-temperature]';
  const allowed = key => cfg.integration && (form ? cfg['link'+key] : root.getAttribute('data-crimson-core-link'+key) !== 'false');
  function colorText(el, kind, {name='', asleep=false, whole=false}={}) {
    if (!el) return;
    const native = el.matches('.red-text,.critical') ? 'critical' : el.matches('.orange-text,.warning') ? 'warning' :
      el.matches('.green-text') ? 'normal' : '';
    // Touch only text. Keep icons, power, titles, click handlers and SMART links.
    for (const node of [...el.childNodes]) {
      if (node.nodeType !== 3) continue;
      const m = /(?<![\d.,])([+\-]?\d{1,3}(?:[.,]\d+)?)((?:\s*°\s*|\s*)[CF])(?=\s*(?:$|\/))|(\*|N\/A|[–—-])(?=\s*(?:$|\/))/i.exec(node.data);
      if (!m || (!m[3] && !m[2].includes('°') && kind !== 'gpu')) continue;
      const value = document.createElement('span');
      value.textContent = m[1] || m[3];
      if (m[2]) {
        const unit = document.createElement('span');
        unit.textContent = m[2];
        value.append(unit);
      }
      paint(value,celsius(m[1] || '*',m[2] || '',whole),kind,name,native,asleep);
      const before = node.data.slice(0,m.index);
      const after = node.data.slice(m.index+m[0].length);
      node.replaceWith(...(before ? [before] : []),value,...(after ? [after] : []));
      return;
    }
  }
  function cell(row) {
    const list = row.parentElement;
    if (!list || !list.matches(drives) || row.matches('.tr_last,.pool_header,.header,.warn,.alert,.warning')) return;
    let el;
    if (list.matches(dashboard)) {
      if (!row.matches('.updated')) return;
      el = row.querySelector('td > .w26 + .w18 + .w18');
    } else if (list.matches(ud)) {
      if (!allowed('ud') || !row.matches('.toggle-disk')) return;
      el = row.querySelector('td.mount + td');
    } else el = row.cells[2];
    if (!el || el.colSpan > 1) return;
    return el;
  }
  // Both renderers use the same logical slot for native per-drive limits.
  function driveName(row) {
    const link = row.querySelector('a[href*="?name="],a[href*="&name="]');
    return (link && new URLSearchParams(link.search).get('name')) ||
      (row.matches('.pool_header') && row.id.replace(/^pool_(?:boot_)?/,'')) ||
      row.querySelector('[id^="dev-"]')?.id.slice(4);
  }
  function renderRow(row) {
    const el = cell(row);
    if (!el) return;
    const name = driveName(row);
    const solid = policy.solid?.includes(name) || row.querySelector('.icon-nvme,.icon-ssd');
    const target = el.querySelector(':scope > :is(.green-text,.orange-text,.red-text)') || el;
    // update_2 nests a second light for pool member health inside the
    // status column. Only the drive's own light indicates standby.
    const light = row.parentElement.matches(dashboard) ?
      el.previousElementSibling.querySelector(':scope > .orb') : row.querySelector('.orb');
    colorText(target,solid ? 'ssd' : 'hdd',{name,asleep:light?.classList.contains('grey-orb'),whole:true});
  }
  function renderSensor(el) {
    if (el.matches('tr')) return renderRow(el);
    if (el.id === 'temp' && allowed('temps')) {
      let i = 0;
      for (const item of el.children) {
        if (item.querySelector('.fa-thermometer-0')) colorText(item,i++ ? 'board' : 'cpu');
      }
    } else if (/^cpu-temp\d+$/.test(el.id)) colorText(el,'cpu',{whole:true});
    else if (allowed('temps') && ['cpu-temp','mb-temp'].includes(el.id)) colorText(el,el.id === 'mb-temp' ? 'board' : 'cpu');
    else if (allowed('gpu') && [...el.classList].some(k=>/^gpu-temp\d*$/.test(k))) colorText(el,'gpu');
  }
  function restore(parent) {
    for (const span of parent.querySelectorAll(wrapper)) span.replaceWith(span.textContent);
    parent.normalize();
  }

  // Native updates replace rows or text. Batch affected rows only, never scan the
  // entire document on each update. Ignore our own synchronous text wrapping.
  /*CAPACITY*/
  const devices = null /*DEVICES*/;
  const storage = storageDisplay();
  const pending = new Set();
  function queueRow(row) {
    devices?.queue(row);
    if (active) pending.add(row);
    if (storage.enabled) storage.pending.add(row);
  }
  const readings = new MutationObserver(records => {
    for (const record of records) {
      const target = record.target.nodeType === 3 ? record.target.parentElement : record.target;
      if (!target?.isConnected) continue;
      const owner = target.closest(sensors + ',tr');
      if (owner?.matches(sensors)) {
        if (active) pending.add(owner);
      } else if (owner?.parentElement?.matches(drives)) {
        if (owner === target) queueRow(owner);
        else {
          // Counter updates are independent of temperature and capacity.
          if (record.type !== 'attributes') devices?.queue(owner,target);
          if (active && (cell(owner)?.contains(target) || target.matches('.orb,.w26 + .w18'))) pending.add(owner);
          if (storage.enabled && (target.closest('.usage-disk') ||
            target.matches('td:nth-last-child(-n+3),.w18:last-child,.w18:last-child > .load'))) storage.pending.add(owner);
        }
      } else {
        devices?.changed(target);
        for (const node of record.addedNodes) if (node.nodeType === 1) discover(node);
      }
    }
    flush();
  });
  const observe = {childList:true,subtree:true,characterData:true};
  function discover(node) {
    if (devices && node.matches('form,table,div,tr,td')) devices.init(readings,observe,node);
    const found = node.querySelectorAll(anchors + ',tr');
    if (node.matches(anchors)) attach(node);
    else if (node.matches('tr') && node.parentElement?.matches(drives)) queueRow(node);
    for (const el of found) {
      if (el.matches('tr')) {
        if (el.parentElement?.matches(drives)) queueRow(el);
      } else attach(el);
    }
  }
  function attach(el) {
    if (!active && (el.matches(sensors) || el.id === 'copyright')) return;
    if (el.matches(ud) && !allowed('ud')) return;
    const options = el.matches(drives) ?
      {...observe,attributeFilter:storage.enabled ? ['style','class'] : ['class']} : observe;
    readings.observe(el,el.id === 'copyright' ? {childList:true} : options);
    if (el.matches(sensors)) pending.add(el);
  }
  function flush() {
    for (const item of pending) if (item.isConnected) {
      const host = item.matches('tr') ? cell(item) : item;
      if (host?.querySelector(wrapper)) restore(host);
      renderSensor(item);
    }
    pending.clear();
    devices?.flush();
    storage.flush();
    readings.takeRecords();
  }
  const mount = new MutationObserver(records=>{
    for (const r of records) for (const node of r.addedNodes) if (node.nodeType === 1) discover(node);
    flush();
  });
  function start() {
    devices?.init(readings,observe);
    for (const el of document.querySelectorAll(anchors)) {
      attach(el);
      if (el.matches(drives)) for (const row of el.rows) queueRow(row);
    }
    flush();
    // Some pages insert complete tables after the hook runs.
    for (const el of document.querySelectorAll('#displaybox > .content,.TableContainer,table.disk_status,table.dashboard')) {
      mount.observe(el,{childList:true});
    }
  }
  function preview() {
    const strip = box.querySelector('#cc-temp-preview');
    const values = [23,28,31,37,42,48,57];
    strip.replaceChildren();
    const kind = box.querySelector('#cc-temp-sensor').value;
    const [warn,crit] = limits(kind);
    if (warn && crit && (warn !== 45 || crit !== 55)) {
      values.splice(0,7,...[.52,.62,.69,.82,.93].map(f=>Math.round(f*warn)),Math.round((warn+crit)/2),crit+1);
    }
    for (const n of values) {
      const sample = document.createElement('span');
      sample.textContent = (policy.unit === 'F' ? Math.round(9*n/5)+32 : n) + ' °' + policy.unit;
      if (active) colorText(sample,kind,{whole:true});
      strip.append(sample);
    }
  }
  function sync() {
    cfg = form ? form.crimsonCoreEditor.read() : policy;
    const next = [forced.matches,root.hasAttribute('data-crimson-core'),allowed('ud'),allowed('temps'),allowed('gpu'),
      cfg.tempEnabled,cfg.tempStyle,cfg.tempLimits,cfg.tempBlend,cfg.tempGlow,cfg.tempBold,cfg.tempMute,
      cfg.hddWarn,cfg.hddCrit,cfg.ssdWarn,cfg.ssdCrit,cfg.cpuWarn,cfg.cpuCrit,cfg.boardWarn,cfg.boardCrit,cfg.gpuWarn,cfg.gpuCrit,
      ...Object.keys(cfg).filter(key=>key.startsWith('cap')).map(key=>cfg[key])].join('/');
    if (next === last) return;
    last = next;
    cache.clear();
    active = !forced.matches && cfg.tempEnabled && cfg.tempStyle !== 'native';
    storage.refresh();
    if (box) preview();
    if (box && !demo) return devices?.previewDrives();
    readings.disconnect();
    mount.disconnect();
    for (const el of document.querySelectorAll(wrapper)) if (!box?.contains(el)) {
      const host = el.parentElement;
      el.replaceWith(el.textContent);
      host.normalize();
    }
    devices?.reset();
    storage.reset();
    if (box) devices?.previewDrives();
    if ((active || storage.enabled) && root.hasAttribute('data-crimson-core')) start();
  }
  if (box) {
    box.querySelector('#cc-temp-sensor').addEventListener('change',preview);
    // Keep all edits valid across keyboard input, undo and switching sections.
    for (const input of box.querySelectorAll('input[type=number]')) {
      input.addEventListener('focus', () => {
        box.querySelector('#cc-temp-sensor').value = input.name.replace(/Warn|Crit/,'');
        preview();
      });
      input.addEventListener('change', () => {
        const group = input.name.replace(/Warn|Crit/,'');
        const low = form.elements[group+'Warn'];
        const high = form.elements[group+'Crit'];
        const warning = input === low;
        const value = input.valueAsNumber;
        if (!Number.isInteger(value) || value < 1 || value > 150) input.value = input.defaultValue;
        if (+low.value >= +high.value) input.value = warning ? +high.value-1 : +low.value+1;
      });
    }
    document.addEventListener('crimson-core:appearance',sync);
  }
  forced.addEventListener('change',sync);
  if (!box || demo) new MutationObserver(sync).observe(root,{attributeFilter:[
    'data-crimson-core','data-crimson-core-linkud','data-crimson-core-linktemps','data-crimson-core-linkgpu'
  ]});
  sync();
})();
