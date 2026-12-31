// Included inside the device controller by scenes.py. Reuse its scoped row
// updates, appearance events and forced-color recovery. No polling or layout reads.
function storageDisplay() {
  const limits = policy.capacity;
  const labels = limits?.labels;
  const panel = document.getElementById('cc-capacity');
  const sample = document.getElementById('cc-cap-preview');
  const marker = '[data-cc-cap]';
  const pending = new Set();
  const colors = new Map();
  const scale = [
    [0,0x64def7,0x006578], [25,0x32dcbc,0x006454], [50,0x58dd87,0x156531],
    [70,0xb1de5a,0x4a670a], [80,0xffce55,0x805600], [90,0xff8656,0x9d4000],
    [98,0xff626c,0xac2134], [100,0xff536e,0xad0030]
  ];
  let enabled;

  // Native widths retain precision lost by the formatted space labels.
  function width(meter) {
    const value = meter?.firstElementChild?.style.width;
    const pct = value?.endsWith('%') ? Number(value.slice(0,-1)) : NaN;
    return pct >= 0 && pct <= 100 ? pct : null;
  }
  function freeGB(text) {
    if (limits.byteGroup != null) {
      // Disabled scaling renders integer bytes, optionally grouped using
      // the server's thousands separator. Reject decimals and unknown units.
      const raw = /^(?:\d+|\d{1,3}([., ])\d{3}(?:\1\d{3})*)$/.exec(text);
      if (raw && (!raw[1] || raw[1] === limits.byteGroup)) {
        const bytes = Number(text.replace(/[., ]/g,''));
        return Number.isFinite(bytes) ? bytes / 1e9 : null;
      }
    }
    const m = /^([\d\s.,'’]+?)\s*([KMGTPE]?)(i?)B$/i.exec(text);
    if (!m) return null;
    const digits = m[1].replace(/[\s'’]/g,'');
    const n = Number(limits.decimal === ',' ? digits.replaceAll('.','').replace(',','.') : digits.replaceAll(',',''));
    const power = m[2] ? 'KMGTPE'.indexOf(m[2].toUpperCase())+1 : 0;
    return Number.isFinite(n) ? n * (m[3] ? 1024 : 1000) ** power / 1e9 : null;
  }
  const fmt = n => String(Math.round(n*10)/10).replace('.',limits.decimal) + '%';
  function state(pct, name, bars, free) {
    const auto = cfg.capLimits === 'auto';
    const thresholds = Array.isArray(limits.drives[name]) ? limits.drives[name] : [limits.warning,limits.critical];
    const [warn,crit] = auto ? thresholds : [cfg.capWarn,cfg.capCrit];
    const native = auto && bars.find(el=>el?.matches('.redbar,.orangebar,.greenbar'));
    const gb = cfg.capAbsolute && free ? freeGB(free) : null;
    const low = gb !== null && gb <= cfg.capGB;
    const danger = native ? native.matches('.redbar') : crit > 0 && pct >= crit;
    const caution = native ? native.matches('.orangebar') : warn > 0 && pct >= warn;
    const level = danger ? 'critical' : caution || low ? 'warning' : 'normal';
    const key = [level,Math.round(pct*10),warn,crit].join('/');
    let ink = colors.get(key);
    if (!ink) {
      const token = danger ? 'danger' : level === 'warning' ? 'warning' :
        cfg.capStyle === 'minimal' ? 'muted' : cfg.capColor === 'accent' ? 'soft' : 'success';
      const semantic = 'var(--crimson-core-' + token + ')';
      if (cfg.capColor === 'spectrum' && (level !== 'normal' || cfg.capStyle !== 'minimal')) {
        // Scale each band separately so orange and red follow server policy.
        const start = warn || (crit ? crit*.88 : 100);
        const point = danger ? 90+10*Math.max(0,pct-crit)/Math.max(1,100-crit) :
          level === 'warning' ? 80+9*Math.max(0,Math.min(1,(pct-start)/Math.max(1,(crit || 100)-start))) :
          Math.min(77,pct*80/start);
        ink = [tone(point,false,cfg.capBlend,scale),tone(point,true,cfg.capBlend,scale)];
      } else ink = [semantic,semantic];
      if (colors.size>=256) colors.clear();
      colors.set(key,ink);
    }
    return {level,ink,warn,crit,low};
  }
  function hint(pct, info, amounts) {
    if (!cfg.capTips) return '';
    const lines = [labels[info.level === 'normal' ? 'healthy' : info.level]];
    if (amounts) for (const [i,k] of ['capacity','used','free'].entries()) {
      if (amounts[i]) lines.push(labels[k] + '  ' + amounts[i]);
    }
    lines.push(labels.utilization+'  '+fmt(pct));
    for (const k of ['warning','critical']) {
      const n = info[k === 'warning' ? 'warn' : 'crit'];
      lines.push(labels[k] + '  ' + (n ? fmt(n) : labels.disabled));
    }
    if (info.low) lines.push(labels.free+' ≤ '+cfg.capGB+' GB');
    return lines.join('\n');
  }
  function clear(meter) {
    if (!meter.hasAttribute('data-cc-cap')) return;
    const unit = meter.querySelector('.cc-cap-unit');
    if (unit) {
      const parent = unit.parentNode;
      unit.replaceWith(unit.textContent);
      parent.normalize();
    }
    if (meter.hasAttribute('data-cc-tip')) meter.removeAttribute('title');
    if (meter.dataset.ccRole === 'dashboard') {
      const label = meter.previousElementSibling;
      if (label?.hasAttribute('data-cc-load')) {
        if (label.hasAttribute('data-cc-tip')) label.removeAttribute('title');
        label.removeAttribute('data-cc-tip');
        label.removeAttribute('data-cc-load');
        label.style.removeProperty('--cc-cd');
        label.style.removeProperty('--cc-cl');
      }
    }
    for (const a of ['cap','level','pct','tip','role','mark']) meter.removeAttribute('data-cc-'+a);
    for (const p of ['--cc-cd','--cc-cl']) meter.style.removeProperty(p);
  }
  function draw(meter,role,pct,info,tip) {
    const dash = role === 'dashboard';
    const free = role === 'free';
    const minimal = cfg.capStyle === 'minimal';
    const tint = free && cfg.capTint && (!minimal || info.level !== 'normal');
    const marks = [
      (free ? cfg.capFree : cfg.capUsed) && cfg.capStyle !== 'numbers' && !minimal && 'bar',
      tint && 'tint', free && info.level==='critical' && cfg.capBold && 'bold',
      free && info.level==='critical' && cfg.capGlow && 'glow'
    ].filter(Boolean);
    meter.dataset.ccCap = cfg.capStyle;
    meter.dataset.ccLevel = info.level;
    meter.dataset.ccRole = role;
    meter.dataset.ccMark = marks.join(' ');
    meter.style.setProperty('--cc-cd',info.ink[0]);
    meter.style.setProperty('--cc-cl',info.ink[1]);
    if (tip && !meter.hasAttribute('title')) {
      meter.title = tip;
      meter.dataset.ccTip = '';
    }
    if (dash) {
      // The load label remains accessible even in Numbers only and Minimal.
      const label = meter.previousElementSibling;
      if (label?.matches('.load')) {
        label.dataset.ccLoad = !minimal || info.level!=='normal' ? 'color' : 'quiet';
        label.style.setProperty('--cc-cd',info.ink[0]);
        label.style.setProperty('--cc-cl',info.ink[1]);
        if (tip && !label.hasAttribute('title')) {
          label.title=tip;
          label.dataset.ccTip='';
        }
      }
      return;
    }
    if (cfg.capPercent) meter.dataset.ccPct = fmt(pct);
    const text = meter.lastElementChild;
    if (!cfg.capMute || text.childElementCount) return;
    const match = /(\s+[^\s\d]+)\s*$/.exec(text.textContent);
    if (match) {
      const unit = document.createElement('span');
      unit.className = 'cc-cap-unit';
      unit.textContent = match[0];
      text.textContent = text.textContent.slice(0,match.index);
      text.append(unit);
    }
  }
  function render(row) {
    const list = row.parentElement;
    if (!list) return;
    const dash = list.matches(dashboard);
    const extra = list.matches(ud);
    if (extra && !allowed('ud')) return;
    const name = extra || row.matches('.tr_last') ? '' : driveName(row);
    if (dash) {
      if (!row.matches('.updated')) return;
      const meter = row.querySelector('td > .w18:last-child > .usage-disk.sys');
      if (!meter) return;
      clear(meter);
      const pct = width(meter);
      if (pct === null || meter.matches('.none')) return;
      const info = state(pct,name,[meter.firstElementChild]);
      draw(meter,'dashboard',pct,info,hint(pct,info));
      return;
    }
    const n = row.cells.length;
    if (n < 3 || !extra && !list.matches(main) || list.id === 'open_devices') return;
    const cells = [row.cells[n-3],row.cells[n-2],row.cells[n-1]];
    const [used,free] = cells.slice(1).map(td=>td.querySelector(':scope > .usage-disk:not(.sys,.mm,.none)'));
    if (!used && !free) return;
    if (used) clear(used);
    if (free) clear(free);
    if (cells.some(td=>td.colSpan!==1) || row.matches('.warn,.warning,.alert,.header')) return;
    const u = width(used), f = width(free);
    if (u === null && f === null) return;
    const pct = u ?? 100-f;
    const amounts = cells.map(td=>td.textContent.trim());
    const info = state(pct,name,[used?.firstElementChild,free?.firstElementChild],amounts[2]);
    const tip = hint(pct,info,amounts);
    if (used?.childElementCount===2 && u !== null) draw(used,'used',u,info,tip);
    if (free?.childElementCount===2 && f !== null) draw(free,'free',f,info,tip);
  }
  function previewStorage() {
    const table = document.createElement('div');
    const row = (...values) => {
      for (const value of values) {
        const cell = document.createElement('div');
        cell.append(value);
        table.append(cell);
      }
    };
    row(labels.disk,labels.used,labels.free);
    for (const [i,pct] of [42,85,99.2].entries()) {
      const amounts = i===0 ? ['100 GB','42 GB','58 GB'] :
        ['10 TB',String(Number((pct/10).toFixed(2))).replace('.',limits.decimal)+' TB',
        pct>90 ? '80 GB' : String((100-pct)/10).replace('.',limits.decimal)+' TB'];
      const info = state(pct,'',[],amounts[2]);
      const tip = hint(pct,info,amounts);
      const meter = (role,n,value) => {
        const el = document.createElement('div');
        el.className = 'usage-disk';
        const fill = document.createElement('span');
        fill.style.width = n+'%';
        const label = document.createElement('span');
        label.textContent = value;
        el.append(fill,label);
        if (enabled) draw(el,role,n,info,tip);
        return el;
      };
      row(String(i+1),meter('used',pct,amounts[1]),meter('free',100-pct,amounts[2]));
    }
    sample.replaceChildren(table);
  }
  if (panel) for (const input of panel.querySelectorAll('input[type=number]')) {
    input.addEventListener('change',()=>{
      if (!input.validity.valid || !Number.isInteger(input.valueAsNumber)) input.value=input.defaultValue;
      const {capWarn:low,capCrit:high} = form.elements;
      if (+low.value >= +high.value) input.value = input===low ? +high.value-1 : +low.value+1;
    });
  }
  return {
    get enabled(){return enabled;},
    pending,
    refresh() {
      colors.clear();
      enabled = limits && cfg.capEnabled && cfg.capStyle!=='native' && !forced.matches;
      if (sample && limits) previewStorage();
    },
    flush() {
      for (const row of pending) if (row.isConnected) render(row);
      pending.clear();
    },
    reset() {
      for (const meter of document.querySelectorAll(marker)) if (!sample?.contains(meter)) clear(meter);
    }
  };
}
