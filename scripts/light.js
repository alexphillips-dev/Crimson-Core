// Optional companion to the synchronous appearance controller. No computed style
// reads, polling for fixed modes, or changes to saved palette/profile values.
window.CrimsonLight = function (start, offset, mix, luminance) {
  'use strict';
  const accents = {
    crimson:'#b21533', obsidian:'#813646', amber:'#984600', emerald:'#006842',
    teal:'#006772', cobalt:'#174fbb', violet:'#672ebe', rose:'#ab185d', frost:'#365a79'
  };
  const white = '#ffffff';
  const black = '#000000';
  const media = matchMedia('(prefers-color-scheme: light)');
  const root = document.documentElement;
  let mode, begin, end, light, loginLight, timer, formatter, swatches;
  // Resolve the cookie before paint. A missing or blocked cookie leaves the server policy alone.
  let quick = start?.dataset.quick || '';
  const readMode = () => document.cookie.match(/(?:^|;\s*)cc_scheme=(saved|light|dark|system)(?:;|$)/)?.[1] || '';
  const demo = document.getElementById('crimson-core-settings')?.getAttribute('action') === '#settings';
  const labels = start?.dataset.schemes || (demo && JSON.stringify([
    'Appearance in this browser','Resume saved appearance','Light','Dark','Follow system'
  ]));
  if (labels) {
    const mount = () => {
      const tile = document.querySelector('#menu .nav-tile.right');
      const enable = document.getElementById('cc-quick');
      if (!tile) { if (enable) enable.disabled = true; return; }
      const [name, ...options] = JSON.parse(labels);
      const wrap = document.createElement('label');
      wrap.id = 'cc-quick-mode';
      const select = document.createElement('select');
      select.setAttribute('aria-label', name);
      const modes = ['saved','light','dark','system'];
      modes.forEach((value,i) => select.add(new Option(options[i], value)));
      wrap.append(select);
      function display() {
        if (enable) enable.checked = enable.defaultChecked = !!quick;
        if (quick && root.hasAttribute('data-crimson-core')) {
          select.value = quick;
          wrap.title = name + ' · ' + options[modes.indexOf(quick)];
          if (!wrap.isConnected) tile.prepend(wrap);
        } else wrap.remove();
      }
      let localOnly = demo;
      function choose(value) {
        quick = value;
        let persisted = demo;
        if (!demo) try {
          document.cookie = 'cc_scheme=' + quick + '; Path=/; SameSite=Lax; Max-Age=' + (quick ? 31536000 : 0);
          persisted = readMode() === quick;
          // Cookie propagation can lag the storage event in other WebKit processes.
          // Send the confirmed choice, retaining the cookie for first paint.
          if (persisted) localStorage.setItem('cc_scheme', quick);
        } catch {}
        localOnly = !persisted || demo;
        const note = document.getElementById('cc-quick-note');
        if (note) note.hidden = persisted;
        display();
        document.dispatchEvent(new Event('crimson-core:appearance'));
      }
      select.addEventListener('change', () => choose(select.value));
      enable?.addEventListener('change', () => choose(enable.checked ? 'saved' : ''));
      if (enable) new MutationObserver(display).observe(root,{attributes:true,attributeFilter:['data-crimson-core']});
      function sync(event) {
        if (localOnly || document.hidden || (event?.type === 'storage' && event.key !== 'cc_scheme')) return;
        let value;
        try {
          value = event?.type === 'storage' && (event.newValue === '' || modes.includes(event.newValue))
            ? event.newValue : readMode();
        } catch { return; }
        if (quick === value) return;
        quick = value;
        display();
        document.dispatchEvent(new Event('crimson-core:appearance'));
      }
      if (!demo) {
        window.addEventListener('storage',sync);
        window.addEventListener('focus',sync);
        window.addEventListener('pageshow',e=>{ if (e.persisted) sync(); });
        document.addEventListener('visibilitychange',sync);
        sync();
      }
      display();
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',mount,{once:true});
    else mount();
  }
  function resolve() {
    clearTimeout(timer);
    if (mode === 'system') return media.matches;
    if (mode !== 'time') return mode === 'light';
    const now = Date.now() + offset;
    if (!document.hidden) timer = setTimeout(refresh, 60010 - now % 60000);
    if (!begin || !end || begin === end) return false;
    let time;
    try {
      formatter ??= new Intl.DateTimeFormat('en-US', {
        timeZone:start?.dataset.zone, hourCycle:'h23', hour:'2-digit', minute:'2-digit'
      });
      const parts = formatter.formatToParts(now);
      time = parts.find(p=>p.type==='hour').value + ':' + parts.find(p=>p.type==='minute').value;
    } catch {
      // Use the PHP clock even on browsers without this server's time zone.
      time = new Date(now + Number(start?.dataset.utcOffset || 0)).toISOString().slice(11,16);
    }
    return begin < end ? time >= begin && time < end : time >= begin || time < end;
  }
  function browserLight(server) {
    if (quick === 'system') return media.matches;
    return !quick || quick === 'saved' ? server : quick === 'light';
  }
  function refresh() {
    if (document.hidden) return clearTimeout(timer);
    const server = resolve();
    if (server !== loginLight || browserLight(server) !== light) document.dispatchEvent(new Event('crimson-core:appearance'));
  }
  media.addEventListener('change', () => { if (mode === 'system' || quick === 'system') refresh(); });
  document.addEventListener('visibilitychange', refresh);
  window.addEventListener('pageshow', e => { if (e.persisted) refresh(); });

  // Determine contrast against the darkest interactive surface, including hover.
  function palette(raw, map, high, finish) {
    const tint = (amount, key) => mix(white, map[key] || raw, amount);
    const c = high ? {bg:white,panel:white,raised:'#f8f8f8',hover:'#ededed'} : {
      bg:tint(.045,'bg'), panel:map.panel ? tint(.045,'panel') : white,
      raised:tint(.08,'raised'), hover:tint(.12)
    };
    if (!high) finish?.(c);
    const floor = Math.min(...Object.values(c).map(luminance));
    function ink(color, ratio = high ? 7.05 : 4.65) {
      const max = (floor + .05) / ratio - .05;
      if (luminance(color) <= max) return color;
      let lo = 0, hi = 256;
      while (hi - lo > 1) {
        const step = (hi + lo) >> 1;
        if (luminance(mix(color, black, step/256)) <= max) hi = step;
        else lo = step;
      }
      return mix(color, black, hi/256);
    }
    c.accent = ink(raw);
    c.text = high ? black : ink(map.text || mix('#151923',raw,.09));
    c.muted = high ? '#262626' : ink(map.muted || mix('#475467',raw,.08));
    c.line = high ? '#646464' : tint(.21);
    c.border = high ? '#414141' : ink(map.border || mix('#89929e',raw,.24),3.05);
    c.soft = ink(map.soft || mix(c.accent,'#192237',.15));
    c.link = ink(map.link || c.soft);
    c.tab = ink(map.tab || c.accent);
    c.selection = ink(map.selection || c.accent);
    c.scroll = ink(map.scroll || c.border, high ? 4.65 : 3.05);
    c.success = ink(map.success || '#006636');
    c.warning = ink(map.warning || '#8a4700');
    c.danger = ink(map.danger || '#b5182e');
    c.info = ink(map.info || '#1054ac');
    return c;
  }
  function mark(target, on) {
    if (!target) return;
    if (on && target.dataset.crimsonCoreLight !== 'on') target.dataset.crimsonCoreLight = 'on';
    if (!on && target.dataset.crimsonCoreLight) delete target.dataset.crimsonCoreLight;
  }
  return function scheme(d, panel) {
    mode = d.crimsonCoreScheme;
    begin = d.crimsonCoreLightStart;
    end = d.crimsonCoreDarkStart;
    loginLight = resolve();
    light = browserLight(loginLight);
    mark(root, light && root.hasAttribute('data-crimson-core'));
    const seed = d.crimsonCoreCustom || '#29b3fa';
    const high = d.crimsonCoreContrast === 'true';
    if (panel) {
      /* CC_COMBINED_ONLY */ panel.ccLoginLight = loginLight; /* CC_END_COMBINED */
      mark(panel, light);
      mark(document.getElementById('crimson-core-sample'), light);
      mark(document.getElementById('cc-background-renderer'), light);
      const id = light ? seed + high + d.crimsonCorePaletteAccent : '';
      if (id !== swatches) {
        for (const label of panel.querySelectorAll('.crimson-core-choice label[data-crimson-core]')) {
          const named = label.dataset.crimsonCore === 'named';
          const colors = light && palette(named ? d.crimsonCorePaletteAccent : accents[label.dataset.crimsonCore] || seed, {}, high);
          for (const name of ['text','muted','panel','raised','hover','accent','soft','border']) {
            // The editor owns these three user-selected bands in either scheme.
            if (named && ['accent','soft','border'].includes(name)) continue;
            const key = '--crimson-core-' + name;
            if (light) label.style.setProperty(key, colors[name]);
            else label.style.removeProperty(key);
          }
        }
        swatches = id;
      }
    }
    if (!light) return null;
    return (vars, map, key = d.crimsonCore, saturate, tint, chroma, base) => {
      const raw = key === 'named' ? d.crimsonCorePaletteAccent : key === 'custom' ? seed : accents[key] || vars.accent;
      Object.assign(vars, palette(chroma === 1 ? raw : saturate(raw,chroma), map, high, c => {
        for (const k of Object.keys(c)) {
          if (base && !map[k]) c[k] = mix(c[k],base,.04);
          if (tint !== 1) c[k] = saturate(c[k],tint);
        }
      }));
    };
  };
};
