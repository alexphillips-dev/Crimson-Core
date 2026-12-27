// Resolve the server date before exposing either the palette or the artwork.
// Settings and midnight changes use this same controller after the page loads.
function setupAppearance(start, createCalendar) {
  const root = document.documentElement;
  const saved = start?.dataset.config ? JSON.parse(start.dataset.config) : null;
  const offset = start?.dataset.clock ? Number(start.dataset.clock) - Date.now() : 0;
  setupProfiles(start, saved, offset);
  const apply = setupDesign();
  const calendar = createCalendar?.(start, offset, refresh);
  function refresh() {
    if (calendar?.enabled) update(true);
  }
  function update(checkDate = false) {
    const panel = calendar && document.getElementById('crimson-core-settings');
    const sample = panel && document.getElementById('crimson-core-sample');
    const controls = panel?.elements;
    const resolved = window.CrimsonProfile?.resolve?.(saved, panel);
    const {id, key, theme, changed} = calendar?.resolve(saved, resolved, controls, checkDate) || {};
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
  if (calendar) window.addEventListener('pageshow', event => { if (event.persisted) refresh(); });
  update();
}
