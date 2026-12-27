// Resolve the server date before exposing either the palette or the artwork.
// Settings and midnight changes use this same controller after the page loads.
function setupAppearance(start, createCalendar) {
  const root = document.documentElement;
  const saved = start?.dataset.config ? JSON.parse(start.dataset.config) : null;
  const timing = saved?.ccTiming ? (start.ccTimings = {}) : null;
  const began = timing && performance.now();
  if (timing) delete saved.ccTiming;
  const offset = start?.dataset.clock ? Number(start.dataset.clock) - Date.now() : 0;
  setupProfiles(start, saved, offset);
  const apply = setupDesign();
  let calendar = createCalendar?.(start, offset, refresh);
  const midnight = Number(start?.dataset.midnight);
  const later = !calendar && start?.dataset.calendarSrc;
  let loadingCalendar = false;
  function refresh() {
    if (calendar?.enabled) update(true);
    else if (later && !loadingCalendar && !document.hidden && Date.now() + offset >= midnight) {
      // An ordinary day rolled over. Reuse this page's profile, event handlers
      // and original server clock when attaching the calendar to a long-lived tab.
      loadingCalendar = true;
      const script = document.createElement('script');
      script.src = later;
      script.ccCalendar = create => {
        calendar = create(start, offset, refresh);
        update(true);
      };
      script.onload = script.onerror = () => {
        script.remove();
        loadingCalendar = false;
        if (!calendar) setTimeout(refresh, 60000);
      };
      document.head.append(script);
    }
  }
  function update(checkDate = false) {
    const panel = calendar && document.getElementById('crimson-core-settings');
    const sample = panel && document.getElementById('crimson-core-sample');
    const controls = panel?.elements;
    const resolved = window.CrimsonProfile?.resolve?.(saved, panel);
    const measureCalendar = timing && calendar && timing.appearanceUs === undefined;
    const calendarStart = measureCalendar && performance.now();
    const {id, key, theme, changed} = calendar?.resolve(saved, resolved, controls, checkDate) || {};
    if (measureCalendar) timing.calendarUs = Math.round((performance.now() - calendarStart) * 1000);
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
    if (panel) calendar?.updateControls(panel, art, id, theme, changed);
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
  if (later) setTimeout(refresh, Math.max(0, midnight - Date.now() - offset) + 10);
  if (calendar || later) window.addEventListener('pageshow', event => { if (event.persisted) refresh(); });
  update();
  if (timing) timing.appearanceUs = Math.round((performance.now() - began) * 1000);
}
