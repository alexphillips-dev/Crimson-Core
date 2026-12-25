/* FolderView Plus 1.2 host contract and Community Applications badge styling. */
(() => {
  'use strict';
  const root = document.documentElement;
  const label = 'data-fvplus-theme-name';
  const name = 'Crimson Core';
  const notify = () => window.dispatchEvent(new Event('folderviewplus:theme-change'));

  // CA uses identical markup for Running/Installed and Beta/Update.
  // Only the ambiguous badges signal insertion, including virtualized results.
  // Never replace the store's text, title, ordering or event handlers.
  if (document.querySelector('link[href*="/crimson-core/apps.css"]')) {
    const states = new Map();
    for (const [key, kind] of [['RUNNING', 'running'], ['INSTALLED', 'installed'],
      ['BETA', 'beta'], ['UPDATE AVAILABLE', 'update'], ['UPDATED', 'update']]) {
      states.set(key, kind);
      if (typeof window._ === 'function') {
        try {
          const local = window._(key);
          if (typeof local === 'string' && local.trim()) states.set(local.trim().toUpperCase(), kind);
        } catch { /* A missing translation must leave the original label usable. */ }
      }
    }
    const ambiguous = '.installedCardBackground, .betaCardBackground';
    function mark(item) {
      const label = item.querySelector(':scope > .installedCardText');
      if (!label) return;
      const status = states.get(label.textContent.trim().toUpperCase()) || 'unknown';
      if (item.dataset.ccStatus !== status) item.dataset.ccStatus = status;
    }
    // CA can reuse a badge, replacing either the text node or the label.
    // Observe these small wrappers only. No catalog scans or attribute feedback.
    const labels = new MutationObserver(records => {
      const changed = new Set();
      for (const {target} of records) {
        const el = target.nodeType === Node.TEXT_NODE ? target.parentElement : target;
        const item = el?.closest(ambiguous);
        if (item?.isConnected) changed.add(item);
      }
      changed.forEach(mark);
    });
    function watch(item) {
      mark(item);
      labels.observe(item, {childList: true, characterData: true, subtree: true});
    }
    document.addEventListener('animationstart', event => {
      if (event.animationName === 'cc-ca-label' && event.target.matches(ambiguous)) watch(event.target);
    });
    // A cached catalog can render before this deferred script starts.
    document.querySelectorAll(ambiguous).forEach(watch);
  }

  function declare() {
    if (!root.hasAttribute('data-crimson-core') || root.hasAttribute(label) ||
        document.body?.hasAttribute(label)) return;

    root.setAttribute(label, name);
    // Saving settings normally reloads the document. Also handle in-place
    // removal of the theme marker, without deleting another theme's identity.
    const observer = new MutationObserver(() => {
      if (root.hasAttribute('data-crimson-core')) return;
      observer.disconnect();
      if (root.getAttribute(label) === name) {
        root.removeAttribute(label);
        notify();
      }
    });
    observer.observe(root, { attributes: true, attributeFilter: ['data-crimson-core'] });
    notify();
  }

  function hasAsset() {
    for (const asset of document.querySelectorAll('script[src], link[rel~="stylesheet"][href]')) {
      try {
        const url = new URL(asset.src || asset.href, document.baseURI);
        if (url.origin === location.origin && url.pathname.startsWith('/plugins/folderview.plus/')) {
          return true;
        }
      } catch { /* Ignore malformed links belonging to unrelated plugins. */ }
    }
    return false;
  }

  function ready() {
    if (!root.hasAttribute('data-crimson-core')) return;
    if (window.FolderViewPlusThemeResolver || window.FolderViewPlusDockerHostCompatibilityDecision ||
        document.getElementById('fv-settings-root') || hasAsset()) {
      declare();
    } else {
      window.addEventListener('folderviewplus:docker-host-compatibility', declare, { once: true });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ready, { once: true });
  } else {
    ready();
  }
})();
