/* FolderView 1–3 color inputs and the native FolderView Plus host contract. */
(() => {
  'use strict';
  const root = document.documentElement;
  const label = 'data-fvplus-theme-name';
  const name = 'Crimson Core';
  const notify = () => window.dispatchEvent(new Event('folderviewplus:theme-change'));

  const enabled = key => root.getAttribute('data-crimson-core-link' + key) !== 'false';
  // Declarative tokens are the source of truth. This signal lets a companion
  // repaint a canvas without polling, storing settings or scanning the DOM.
  const announce = () => window.dispatchEvent(new Event('crimson-core:theme-change'));
  const edition = 'data-cc-folderview';
  let folderView, observer;
  // Third-party globals can be unavailable or throw during upgrades. Keep the
  // generic theme signal independent of the FolderView adapter.
  function attach() {
    if (!folderView) return;
    try { declare(); }
    catch {
      if (root.getAttribute(label) === name) root.removeAttribute(label);
      folderView = undefined;
      root.setAttribute('data-cc-adapter-error', 'folderview');
    }
  }
  function sync() {
    attach();
    announce();
  }
  document.addEventListener('crimson-core:calendar', sync);
  document.addEventListener('crimson-core:appearance', sync);

  function declare() {
    // Legacy editions read their graph colors from :root. Never advertise a
    // Plus host or emit Plus events on their behalf.
    if (folderView !== 'plus') {
      const active = folderView === 'pro' ? root.getAttribute('data-crimson-core-linkfvpro') === 'true' : enabled('fv');
      if (!active || !root.hasAttribute('data-crimson-core')) root.removeAttribute(edition);
      else if (root.getAttribute(edition) !== folderView) root.setAttribute(edition, folderView);
      return;
    }
    if (!enabled('fv') || !root.hasAttribute('data-crimson-core') || root.hasAttribute(label) ||
        document.body?.hasAttribute(label)) return;

    // A host can clear its declaration and request a fresh appearance before
    // the next observer delivery. Drop stale records before reclaiming it.
    observer?.disconnect();
    root.setAttribute(label, name);
    observer ??= new MutationObserver(() => {
      if (root.getAttribute(label) !== name) return observer.disconnect();
      // Native comparison also releases our identity. The editor dispatches
      // an appearance event when it restores the theme.
      if (!root.hasAttribute('data-crimson-core') || !enabled('fv')) {
        observer.disconnect();
        root.removeAttribute(label);
      }
      notify();
    });
    observer.observe(root, { attributes: true, attributeFilter: [
      label, 'data-crimson-core', 'data-crimson-core-light', 'data-crimson-core-linkfv', 'data-crimson-core-custom',
      'data-crimson-core-palette-accent', 'data-crimson-core-palette-border', 'data-crimson-core-palette-soft',
      'data-crimson-core-colors', 'data-crimson-core-contrast', 'data-crimson-core-ambient',
      'data-crimson-core-surface', 'data-crimson-core-corners', 'data-crimson-core-font'
    ] });
    notify();
  }

  function detectFolderView() {
    try {
      if (window.FolderViewPlusThemeResolver || window.FolderViewPlusDockerHostCompatibilityDecision ||
          document.getElementById('fv-settings-root')) return 'plus';
    } catch { /* Fall back to same-origin resource detection. */ }
    let legacy;
    for (const asset of document.querySelectorAll('script[src*="folder"], link[rel~="stylesheet"][href*="folder"]')) {
      try {
        const url = new URL(asset.src || asset.href, document.baseURI);
        if (url.origin !== location.origin) continue;
        if (url.pathname.startsWith('/plugins/folderview.plus/')) return 'plus';
        if (url.pathname.startsWith('/plugins/folderview.pro/')) legacy = 'pro';
        const match = /^\/plugins\/folder\.view([23]?)\/(?:scripts|styles)\//.exec(url.pathname);
        if (match && (!legacy || match[1] > legacy)) legacy = match[1] || '1';
      } catch { /* Ignore malformed links belonging to unrelated plugins. */ }
    }
    return legacy;
  }

  function ready() {
    if (!root.hasAttribute('data-crimson-core')) return;
    const start = document.getElementById('crimson-core-start');
    const began = start?.ccTimings && performance.now();
    folderView = detectFolderView();
    if (folderView !== 'plus') {
      window.addEventListener('folderviewplus:docker-host-compatibility', () => {
        if (folderView) root.removeAttribute(edition);
        folderView = 'plus';
        attach();
      }, { once: true });
    }
    if (start?.dataset?.listTarget) {
      // FolderView reads the host identity while creating its rows. Keep it
      // synchronous, but let optional canvas consumers repaint after the list.
      attach();
      window.addEventListener('crimson-core:list-ready', () => {
        if (root.hasAttribute('data-crimson-core')) announce();
      }, {once: true});
    } else sync();
    if (start?.ccTimings) start.ccTimings.integrationUs = Math.round((performance.now() - began) * 1000);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ready, { once: true });
  } else {
    ready();
  }
})();
