// Both the date controller and its artwork use a single absolute deadline.
// Restoring a tab must not restart the delay or create another retry chain.
function retryAt(refresh, due) {
  let timer, delay = 0;
  const stop = () => clearTimeout(timer);
  return {
    stop,
    pending() {
      stop();
      const left = due - Date.now();
      if (left > 0) timer = setTimeout(refresh, left + 10);
      return left > 0;
    },
    fail() {
      delay = Math.min(300000, delay * 2 || 60000);
      due = Date.now() + delay;
    }
  };
}

// Resolve the server date before exposing either the palette or the artwork.
// Settings and midnight changes use this same controller after the page loads.
function setupAppearance(start, createCalendar) {
  const root = document.documentElement;
  const active = () => root.hasAttribute('data-crimson-core');
  const data = start?.dataset || {};
  const saved = data.config ? JSON.parse(data.config) : null;
  const timing = saved?.ccTiming ? (start.ccTimings = {}) : null;
  const began = timing && performance.now();
  if (timing) delete saved.ccTiming;
  const offset = data.clock ? data.clock - Date.now() : 0;
  setupProfiles(start, saved, offset);
  let scheme = window.CrimsonLight?.(start,offset,mixHex,luminance);
  const apply = setupDesign((d,panel) => scheme?.(d,panel));
  // Keep dark pages free of extra requests until another tab enables the switch.
  if (data.modeUrl && !scheme) {
    let pending;
    function loadMode(e) {
      if (scheme || pending || document.hidden || !active() ||
          (e.type === 'storage' && e.key !== 'cc_scheme') ||
          (e.type === 'pageshow' && !e.persisted)) return;
      try {
        if (!/(?:^|;\s*)cc_scheme=(saved|light|dark|system)(?:;|$)/.test(document.cookie)) return;
      } catch { return; }
      pending = true;
      if (!document.querySelector('link[href="' + data.modeStyle + '"]')) {
        document.head.append(Object.assign(document.createElement('link'), {rel:'stylesheet',href:data.modeStyle}));
      }
      const script = document.createElement('script');
      script.src = data.modeUrl;
      script.onload = script.onerror = () => {
        pending = false;
        scheme = window.CrimsonLight?.(start,offset,mixHex,luminance);
        if (scheme) document.dispatchEvent(new Event('crimson-core:appearance'));
        else script.remove();
      };
      document.head.append(script);
    }
    window.addEventListener('storage',loadMode);
    window.addEventListener('pageshow',loadMode);
    document.addEventListener('visibilitychange',loadMode);
  }
  let calendar = createCalendar?.(start, offset, refresh);
  const retry = data.calendarSrc && retryAt(refresh, data.midnight - offset);
  // Keep one deadline, even during continuous pointer movement. Updates to
  // charts, artwork rotations and other DOM changes are not user activity.
  let delay, timer, last, loading, paused = false;
  function play(stop) {
    if (paused === stop) return;
    paused = stop;
    root.style.setProperty('--crimson-core-play', stop ? 'paused' : 'running');
    document.dispatchEvent(new Event('crimson-core:motion'));
  }
  function settle() {
    const left = last + delay - performance.now();
    timer = left > 0 ? setTimeout(settle, Math.ceil(left)) : 0;
    if (!timer) play(true);
  }
  function wake() {
    if (document.hidden) return;
    last = performance.now();
    if (!timer && delay) timer = setTimeout(settle, delay);
    if (paused) play(false);
  }
  function suspend() {
    clearTimeout(timer);
    retry?.stop();
    timer = 0;
    play(true);
  }
  function configure(seconds) {
    const next = Number(seconds) * 1000 || 0;
    if (next === delay) return;
    delay = next;
    clearTimeout(timer);
    timer = 0;
    if (document.hidden) suspend();
    else wake();
  }
  for (const type of ['pointerdown','pointermove','keydown','wheel','touchstart']) {
    document.addEventListener(type, e => { if (delay && e.isTrusted) wake(); }, {capture:true, passive:true});
  }
  function refresh() {
    if (document.hidden) return;
    if (calendar) {
      if (calendar.enabled !== false) update(true);
    } else if (retry && !loading && !retry.pending()) {
      loading = true;
      const script = document.createElement('script');
      script.src = data.calendarSrc;
      script.ccCalendar = create => { calendar = create(start, offset, refresh); };
      script.onload = script.onerror = () => {
        script.remove();
        loading = false;
        if (!calendar) retry.fail();
        refresh();
      };
      document.head.append(script);
    }
  }
  function update(checkDate = false) {
    // A festival script can finish while the browser is still parsing the
    // form. Use the saved state until the footer follows all editor fields.
    const panel = calendar && document.getElementById('crimson-core-feedback') &&
      document.getElementById('crimson-core-settings');
    const sample = panel && document.getElementById('crimson-core-sample');
    const controls = panel?.elements;
    const resolved = window.CrimsonProfile?.resolve?.(saved, panel);
    const measureCalendar = timing && calendar && timing.appearanceUs === undefined;
    const calendarStart = measureCalendar && performance.now();
    const {id, key, theme, changed} = calendar?.resolve(saved, resolved, controls, checkDate) || {};
    if (measureCalendar) timing.calendarUs = Math.round((performance.now() - calendarStart) * 1000);
    if (saved && !panel?.hasAttribute('data-cc-comparing') && !controls?.enabled.disabled && !active()) {
      const initial = {...saved, ...resolved};
      if (key) initial.crimsonCore = initial.crimsonCoreArt = key;
      Object.assign(root.dataset, initial);
    }
    if (!panel && !saved) return;
    const palette = key || resolved?.crimsonCore || controls?.palette.value || saved.crimsonCore;
    const art = key || resolved?.crimsonCoreArt || controls?.art.value || saved.crimsonCoreArt;
    const targets = panel ? [panel, sample] : [];
    if (active()) targets.push(root);
    for (const target of targets) {
      if (target.dataset.crimsonCore !== palette) target.dataset.crimsonCore = palette;
      if (target !== panel && target.dataset.crimsonCoreArt !== art) target.dataset.crimsonCoreArt = art;
    }
    if (panel) calendar?.updateControls(panel, art, id, theme, changed);
    const dataset = (sample || root).dataset;
    configure(dataset.crimsonCoreIdleMotion);
    apply(dataset, theme, panel);
    ambient('--cc-ambient-opacity', dataset.crimsonCoreAmbientOpacity);
    ambient('--cc-ambient-scale', dataset.crimsonCoreAmbientScale);
    if (changed && (id || checkDate || panel)) document.dispatchEvent(new Event('crimson-core:calendar'));
  }
  function ambient(key, value) {
    const percent = String((value ?? 100) / 100);
    if (root.style.getPropertyValue(key) !== percent) root.style.setProperty(key, percent);
  }
  document.addEventListener('crimson-core:appearance', event => update(event.detail?.calendarLoaded === true));
  function visibility() {
    if (document.hidden) { clearNotice(); return suspend(); }
    wake();
    refresh();
  }
  document.addEventListener('visibilitychange', visibility);
  // Observe the browser's accepted navigation, not every click. Links opened
  // in another tab never navigate this window. Older engines stay native.
  let notice, wait;
  function clearNotice() {
    clearTimeout(wait);
    notice?.remove();
    notice = null;
  }
  window.navigation?.addEventListener('navigate', event => {
    clearNotice();
    const link = event.sourceElement;
    if (!event.canIntercept || event.destination.sameDocument || event.downloadRequest != null ||
        !link?.matches('#menu .nav-tile:not(.right) > .nav-item:not(.util) > a[href]')) return;
    event.signal.addEventListener('abort', clearNotice, {once: true});
    wait = setTimeout(() => {
      if (event.defaultPrevented || event.signal.aborted || document.hidden ||
          !active()) return;
      notice = document.createElement('div');
      notice.id = 'cc-opening';
      notice.setAttribute('role', 'status');
      document.body.append(notice);
      notice.textContent = (data.opening || 'Opening') + ' ' + link.textContent.trim() + '…';
      // Some WebKit releases omit the abort event on browser Stop.
      wait = setTimeout(clearNotice, 4000);
    }, 250);
  });
  window.addEventListener('keydown', e => { if (e.key === 'Escape') clearNotice(); });
  window.addEventListener('pagehide', () => { clearNotice(); suspend(); });
  window.addEventListener('pageshow', event => {
    if (event.persisted) { clearNotice(); return visibility(); }
    // Reveal a clipped task once, never moving the document or overriding an existing scroll.
    const tab = document.querySelector('.Theme--nav-top[data-crimson-core] #menu>.nav-tile:not(.right)>.active');
    const row = tab?.parentNode;
    if (row && !row.scrollLeft && tab.offsetLeft + tab.offsetWidth > row.clientWidth)
      row.scrollLeft = tab.offsetLeft - (row.clientWidth - tab.offsetWidth) / 2;
  });
  if (retry) refresh();
  update();
  if (timing) timing.appearanceUs = Math.round((performance.now() - began) * 1000);
}
