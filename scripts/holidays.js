// Bundled inside scenes.js. No URL, storage key or manual date selector.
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

function setupHolidays(scenes, root, sample) {
  const panel = document.getElementById('crimson-core-settings');
  const controls = panel?.elements;
  const saved = root.dataset.crimsonCoreHolidays === 'on';
  if (!panel && !saved) return;

  // The portable preview has no server and uses the local browser calendar.
  const {clock, zone} = document.currentScript.dataset;
  const offset = clock ? Number(clock) - Date.now() : 0;
  let formatter;
  try {
    formatter = new Intl.DateTimeFormat('en-US', {
      timeZone: zone, year: 'numeric', month: 'numeric', day: 'numeric'
    });
  } catch { return; }
  const base = {palette: root.dataset.crimsonCore, art: root.dataset.crimsonCoreArt};
  const note = document.getElementById('crimson-core-holiday-status');
  const menu = document.getElementById('demo-palette');
  let current = null, style, timer;

  function paint(id) {
    if (id === current) return;
    if (current) {
      style.remove();
      delete scenes['holiday-' + current];
    }
    current = id;
    if (panel) {
      panel.querySelector('.crimson-core-choice').disabled = controls.art.disabled = !!id;
      if (menu) menu.disabled = !!id;
      note.hidden = !id;
      note.textContent = '';
    }
    if (!id) return;
    const theme = holidayArt(id);
    const key = 'holiday-' + id;
    scenes[key] = theme.svg;
    // Use the very same composition as a still image for reduced motion.
    const image = svg => 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")';
    const title = '' /*WORDMARK*/;
    style = document.createElement('style');
    const tokens = Object.entries(theme.colors).map(([name, value]) =>
      '--crimson-core-' + name + ':' + value + ';').join('');
    const selector = ':is(html,#crimson-core-settings,#crimson-core-sample)[data-crimson-core="' + key + '"]';
    style.textContent = selector + '{' + tokens + '--crimson-core-art:none;--crimson-core-panorama:' +
      image(theme.svg) + ';}' + selector + '[data-crimson-core-wordmark]{--crimson-core-title:' +
      image(title.replace('#ff343e', theme.colors.accent)) + ';}';
    document.head.append(style);
    if (note) note.textContent = theme.name + ' is active today. Turn off Holidays to edit your usual palette and artwork.';
  }

  function sync() {
    const enabled = controls ? controls.holidays.checked && controls.enabled.checked : saved;
    let id = null;
    clearTimeout(timer);
    if (enabled) {
      const now = Date.now() + offset;
      const parts = Object.fromEntries(formatter.formatToParts(now).map(p => [p.type, Number(p.value)]));
      id = holidayOn(parts.year, parts.month, parts.day);
      // Find the next change of local date, including 23- and 25-hour days.
      const today = formatter.format(now);
      let low = now, high = now + 27 * 3600000;
      while (high - low > 1) {
        const mid = Math.floor((low + high) / 2);
        if (formatter.format(mid) === today) low = mid;
        else high = mid;
      }
      timer = setTimeout(sync, high - now + 10);
    }
    if (!id && !current) return;
    paint(id);
    const palette = id ? 'holiday-' + id : controls?.palette.value || base.palette;
    const art = id ? palette : controls?.art.value || base.art;
    if (root.hasAttribute('data-crimson-core')) {
      root.dataset.crimsonCore = palette;
      root.dataset.crimsonCoreArt = art;
    }
    if (panel) {
      panel.dataset.crimsonCore = sample.dataset.crimsonCore = palette;
      sample.dataset.crimsonCoreArt = art;
      controls.wordmark.disabled = controls.animated.disabled = controls.motion.disabled = art === 'none';
      for (const name of ['intensity', 'speed', 'particles']) {
        controls[name].disabled = art === 'none' || !controls.animated.checked;
      }
    }
    document.dispatchEvent(new Event('crimson-core:calendar'));
  }
  if (panel) document.addEventListener('crimson-core:appearance', sync);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) sync(); });
  window.addEventListener('pageshow', sync);
  sync();
}
