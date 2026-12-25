// The initial paint and midnight timer use the same server calendar and illustration.
function holidayOn(year, month, day) {
  const weekday = new Date(Date.UTC(year, month - 1, day)).getUTCDay();
  const week = Math.ceil(day / 7);
  const fixed = {
    101: 'newyear', 214: 'valentine', 317: 'patrick', 619: 'juneteenth', 704: 'fourth',
    1031: 'halloween', 1111: 'veterans', 1224: 'eve', 1225: 'christmas', 1231: 'countdown'
  };
  if (weekday === 1) {
    if (month === 1 && week === 3) return 'king';
    if (month === 2 && week === 3) return 'presidents';
    if (month === 5 && day >= 25) return 'memorial';
    if (month === 9 && week === 1) return 'labor';
    if (month === 10 && week === 2) return 'october';
  }
  if (month === 11 && weekday === 4 && week === 4) return 'thanksgiving';
  if (weekday === 0) {
    if (month === 5 && week === 2) return 'mothers';
    if (month === 6 && week === 3) return day === 19 ? 'joint' : 'fathers';
    // Gregorian Easter (Meeus/Jones/Butcher). All arithmetic is calendar-only.
    if (month === 3 || month === 4) {
      const floor = Math.floor;
      const a = year % 19, b = floor(year / 100), c = year % 100;
      const g = floor((b - floor((b + 8) / 25) + 1) / 3);
      const h = (19*a + b - floor(b/4) - g + 15) % 30;
      const l = (32 + 2*(b % 4) + 2*floor(c/4) - h - c % 4) % 7;
      const date = h + l - 7*floor((a + 11*h + 22*l)/451) + 114;
      if (month === floor(date / 31) && day === date % 31 + 1) return 'easter';
    }
  }
  return fixed[month * 100 + day] || null;
}

function calendarFormat(zone) {
  return new Intl.DateTimeFormat('en-US', {
    timeZone: zone, year: 'numeric', month: 'numeric', day: 'numeric'
  });
}

function holidayAt(formatter, now) {
  const parts = Object.fromEntries(formatter.formatToParts(now).map(p => [p.type, Number(p.value)]));
  return holidayOn(parts.year, parts.month, parts.day);
}

function installHoliday(key, theme) {
  const existing = document.getElementById('crimson-core-season');
  if (existing?.dataset.key === key) return existing;
  existing?.remove();
  // Use the very same composition as a still image for reduced motion.
  const image = svg => 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")';
  const title = '' /*WORDMARK*/;
  const style = document.createElement('style');
  style.id = 'crimson-core-season';
  style.dataset.key = key;
  style.scene = theme.svg;
  // The panel can be parsed before its deferred preview handler runs.
  const match = '[data-crimson-core="' + key + '"]';
  const selector = ':is(html' + match + ',html' + match + ' :is(#crimson-core-settings,#crimson-core-sample),' +
    ':is(#crimson-core-settings,#crimson-core-sample)' + match + ')';
  style.textContent = selector + '{--crimson-core-art:none;--crimson-core-panorama:' +
    image(theme.svg) + ';}' + selector + '[data-crimson-core-wordmark]{--crimson-core-title:' +
    image(title.replace('#ff343e', theme.colors.accent)) + ';}';
  document.head.append(style);
  return style;
}

// Resolve the server date before exposing either the palette or the artwork.
// Settings and midnight changes use this same controller after the page loads.
function setupAppearance(start) {
  const root = document.documentElement;
  const saved = start?.dataset.config ? JSON.parse(start.dataset.config) : null;
  const offset = start?.dataset.clock ? Number(start.dataset.clock) - Date.now() : 0;
  const apply = setupDesign();
  let formatter, timer, enabled, current, theme, season;
  function schedule(on) {
    enabled = on;
    clearTimeout(timer);
    if (!on) return null;
    try {
      formatter ??= calendarFormat(start?.dataset.zone);
    } catch (error) {
      if (error instanceof RangeError) return null;
      throw error;
    }
    const now = Date.now() + offset;
    const today = formatter.format(now);
    // Find the next local midnight, including 23- and 25-hour days.
    let low = now, high = now + 27 * 3600000;
    while (high - low > 1) {
      const mid = Math.floor((low + high) / 2);
      if (formatter.format(mid) === today) low = mid;
      else high = mid;
    }
    timer = setTimeout(refresh, high - now + 10);
    return holidayAt(formatter, now);
  }
  function refresh() {
    if (enabled) update(true);
  }
  function update(checkDate = false) {
    const panel = document.getElementById('crimson-core-settings');
    const sample = document.getElementById('crimson-core-sample');
    const controls = panel?.elements;
    const on = controls ? controls.holidays.checked && controls.enabled.checked : saved?.crimsonCoreHolidays === 'on';
    const id = checkDate || on !== enabled ? schedule(on) : current;
    const changed = id !== current;
    const key = id && 'holiday-' + id;
    if (changed) {
      season?.remove();
      current = id;
      theme = id ? holidayArt(id) : null;
      season = id ? installHoliday(key, theme) : null;
    }
    if (saved && !controls?.enabled.disabled && !root.hasAttribute('data-crimson-core')) {
      const initial = {...saved};
      if (key) initial.crimsonCore = initial.crimsonCoreArt = key;
      Object.assign(root.dataset, initial);
    }
    if (!panel && !saved) return;
    const palette = key || controls?.palette.value || saved.crimsonCore;
    const art = key || controls?.art.value || saved.crimsonCoreArt;
    const targets = panel ? [panel, sample] : [];
    if (root.hasAttribute('data-crimson-core')) targets.push(root);
    for (const target of targets) {
      if (target.dataset.crimsonCore !== palette) target.dataset.crimsonCore = palette;
      if (target !== panel && target.dataset.crimsonCoreArt !== art) target.dataset.crimsonCoreArt = art;
    }
    if (panel) {
      const note = document.getElementById('crimson-core-holiday-status');
      const menu = document.getElementById('demo-palette');
      const setDisabled = (el, value) => { if (el && el.disabled !== value) el.disabled = value; };
      setDisabled(panel.querySelector('.crimson-core-choice'), !!id);
      setDisabled(controls.art, !!id);
      setDisabled(controls.loginArt, !!id);
      setDisabled(menu, !!id);
      if (note.hidden !== !id || changed) {
        note.hidden = !id;
        note.textContent = id ? theme.name + ' is active today. Turn off Holidays to edit your usual palette and artwork.' : '';
      }
      for (const name of ['wordmark','animated','motion','scan','opacity','saturation','brightness','vignette','halo']) {
        setDisabled(controls[name], art === 'none');
      }
      for (const name of ['intensity','speed','particles']) {
        setDisabled(controls[name], art === 'none' || !controls.animated.checked);
      }
    }
    apply((sample || root).dataset, theme, panel);
    if (changed && (id || checkDate || panel)) document.dispatchEvent(new Event('crimson-core:calendar'));
  }
  document.addEventListener('crimson-core:appearance', () => update());
  document.addEventListener('visibilitychange', () => {
    const state = document.hidden ? 'paused' : 'running';
    if (root.style.getPropertyValue('--crimson-core-play') !== state) {
      root.style.setProperty('--crimson-core-play', state);
    }
    if (!document.hidden) refresh();
  });
  if (document.hidden) root.style.setProperty('--crimson-core-play', 'paused');
  window.addEventListener('pageshow', event => { if (event.persisted) refresh(); });
  update();
}
