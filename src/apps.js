/* Loaded only on Community Applications pages. */
(() => {
  'use strict';
  const root = document.documentElement;
  let stopBadges;
  function sync() {
    if (root.hasAttribute('data-crimson-core') && root.dataset.crimsonCoreLinkca !== 'false') {
      try { stopBadges ??= classifyBadges(); }
      catch { root.dataset.ccStoreError = 'unavailable'; }
    } else if (stopBadges) {
      stopBadges();
      stopBadges = null;
    }
  }
  document.addEventListener('crimson-core:appearance', sync);
  sync();

  // CA uses identical markup for Running/Installed and Beta/Update.
  // Only the ambiguous badges signal insertion, including virtualized results.
  // Never replace the store's text, title, ordering or event handlers.
  function classifyBadges() {
    const t = window.crimsonCoreText || (s => s);
    const spotlight = t('Spotlight');
    if (spotlight !== 'Spotlight') root.style.setProperty('--cc-spotlight-label', JSON.stringify(spotlight));
    const states = new Map();
    for (const [key, kind] of [['RUNNING', 'running'], ['INSTALLED', 'installed'],
      ['BETA', 'beta'], ['UPDATE AVAILABLE', 'update'], ['UPDATED', 'update']]) {
      states.set(key, kind);
      // Keep CA's original label even when it and Unraid's JS dictionary differ.
      states.set(t(key).trim().toUpperCase(), kind);
      if (typeof window._ === 'function') {
        try {
          const local = window._(key);
          if (typeof local === 'string' && local.trim()) states.set(local.trim().toUpperCase(), kind);
        } catch { /* A missing translation must leave the original label usable. */ }
      }
    }
    const ambiguous = '.installedCardBackground, .betaCardBackground';
    // Weak ownership lets a discarded catalog and all its labels be collected.
    // CA frequently changes the text without changing the actual label element.
    const watched = new WeakMap();
    function mark(item) {
      if (!item.isConnected) {
        watched.set(item, null);
        return;
      }
      let label = watched.get(item);
      if (!label || label.parentElement !== item || !label.classList.contains('installedCardText')) {
        label = item.querySelector(':scope > .installedCardText');
        watched.set(item, label);
      }
      if (!label) {
        if (item.hasAttribute('data-cc-status')) delete item.dataset.ccStatus;
        return;
      }
      const status = states.get(label.textContent.trim().toUpperCase()) || 'unknown';
      if (item.dataset.ccStatus !== status) item.dataset.ccStatus = status;
    }
    // CA can reuse a badge, replacing either the text node or the label.
    // Observe these small wrappers only. No catalog scans or attribute feedback.
    const labels = new MutationObserver(records => {
      const changed = new Set();
      for (const {target} of records) {
        let item = target;
        if (watched.has(item)) watched.set(item, null);
        while (item && !watched.has(item)) item = item.parentElement;
        if (item) changed.add(item);
      }
      changed.forEach(mark);
    });
    function watch(item) {
      // The initial scan and the insertion animation can cover the same badge.
      if (watched.get(item)) return;
      // Detached or temporarily empty wrappers stay observed for reuse.
      if (!watched.has(item)) labels.observe(item, {childList: true, characterData: true, subtree: true});
      mark(item);
    }
    const inserted = event => {
      if (event.animationName === 'cc-ca-label' && event.target.matches(ambiguous)) watch(event.target);
    };
    document.addEventListener('animationstart', inserted);
    // A cached catalog can render before this deferred script starts.
    document.querySelectorAll(ambiguous).forEach(watch);
    return () => {
      labels.disconnect();
      document.removeEventListener('animationstart', inserted);
      if (spotlight !== 'Spotlight') root.style.removeProperty('--cc-spotlight-label');
    };
  }
})();
