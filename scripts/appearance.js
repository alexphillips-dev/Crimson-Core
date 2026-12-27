// Resolve the server date before exposing either the palette or the artwork.
// Settings and midnight changes use this same controller after the page loads.
function setupAppearance(start, calendar) {
  const root = document.documentElement;
  const saved = start?.dataset.config ? JSON.parse(start.dataset.config) : null;
  const offset = start?.dataset.clock ? Number(start.dataset.clock) - Date.now() : 0;
  setupProfiles(start, saved, offset);
  const apply = setupDesign();
  let formatter, timer, enabled, current, theme, season;
  let calendarKey, nextMidnight = 0, previousTime = 0;
  function schedule(on, region, skip) {
    enabled = on;
    clearTimeout(timer);
    if (!on || !calendar) return null;
    try {
      formatter ??= calendar.calendarFormat(start?.dataset.zone);
    } catch (error) {
      if (error instanceof RangeError) return null;
      throw error;
    }
    const now = Date.now() + offset;
    // Visibility and profile changes within the same day can reuse the
    // boundary. Recalculate on clock rollback or after a suspended tab wakes.
    if (now < previousTime || now >= nextMidnight) {
      const today = formatter.format(now);
      // Find the next local midnight, including 23- and 25-hour days.
      let low = now, high = now + 27 * 3600000;
      while (high - low > 1) {
        const mid = Math.floor((low + high) / 2);
        if (formatter.format(mid) === today) low = mid;
        else high = mid;
      }
      nextMidnight = high;
    }
    previousTime = now;
    timer = setTimeout(refresh, nextMidnight - now + 10);
    return calendar.holidayAt(formatter, now, region, skip);
  }
  function refresh() {
    if (enabled) update(true);
  }
  function update(checkDate = false) {
    const panel = document.getElementById('crimson-core-settings');
    const sample = document.getElementById('crimson-core-sample');
    const controls = panel?.elements;
    const resolved = window.CrimsonProfile?.resolve?.(saved, panel);
    const region = resolved?.crimsonCoreRegion ?? controls?.region?.value ?? saved?.crimsonCoreRegion ?? 'us';
    const skip = resolved?.crimsonCoreHolidaySkip ?? controls?.holidaySkip?.value ?? saved?.crimsonCoreHolidaySkip ?? '';
    const allow = resolved?.crimsonCoreHolidays ?? (controls ? controls.holidays.checked && controls.enabled.checked : saved?.crimsonCoreHolidays);
    const on = allow === 'on' || allow === true;
    const settingsKey = region + '/' + skip;
    const id = checkDate || on !== enabled || calendarKey !== settingsKey ? schedule(on, region, skip) : current;
    calendarKey = settingsKey;
    const changed = id !== current;
    const key = id && 'holiday-' + id;
    if (changed) {
      season?.remove();
      current = id;
      theme = id ? calendar.holidayArt(id) : null;
      season = id ? calendar.installHoliday(key, theme) : null;
    }
    if (saved && !panel?.hasAttribute('data-cc-comparing') && !controls?.enabled.disabled && !root.hasAttribute('data-crimson-core')) {
      const initial = {...saved, ...resolved};
      if (key) initial.crimsonCore = initial.crimsonCoreArt = key;
      Object.assign(root.dataset, initial);
    }
    if (!panel && !saved) return;
    const palette = key || resolved?.crimsonCore || controls?.palette.value || saved.crimsonCore;
    const art = key || resolved?.crimsonCoreArt || controls?.art.value || saved.crimsonCoreArt;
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
      setDisabled(controls.loginArt, !!id || controls.login?.checked === false);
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
    const dataset = (sample || root).dataset;
    apply(dataset, theme, panel);
    const opacity = Number(dataset.crimsonCoreAmbientOpacity ?? 100) / 100;
    const scale = Number(dataset.crimsonCoreAmbientScale ?? 100) / 100;
    if (root.style.getPropertyValue('--cc-ambient-opacity') !== String(opacity))
      root.style.setProperty('--cc-ambient-opacity', opacity);
    if (root.style.getPropertyValue('--cc-ambient-scale') !== String(scale))
      root.style.setProperty('--cc-ambient-scale', scale);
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
