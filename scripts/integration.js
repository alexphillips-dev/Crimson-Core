// FolderView 1–3 color inputs and the native FolderView Plus host contract.
(() => {
  'use strict';
  const root = document.documentElement;
  const label = 'data-fvplus-theme-name';
  const name = 'Crimson Core';
  const notify = () => window.dispatchEvent(new Event('folderviewplus:theme-change'));

  const theme = 'data-crimson-core';
  const themed = () => root.hasAttribute(theme);
  const linked = () => root.getAttribute('data-crimson-core-linkfv') !== 'false';
  // Declarative tokens are the source of truth. This signal lets a companion
  // repaint a canvas without polling, storing settings or scanning the DOM.
  const announce = () => window.dispatchEvent(new Event('crimson-core:theme-change'));
  const edition = 'data-cc-folderview';
  let folderView, observer, waiting = false, repaint = false;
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
    // The initial companion repaint will see the latest calendar, device
    // and profile state. Do not repaint during insertions or folder sorting.
    if (!waiting) announce();
  }
  document.addEventListener('crimson-core:calendar', sync);
  document.addEventListener('crimson-core:appearance', sync);

  function declare() {
    // Legacy editions read their graph colors from :root. Never advertise a
    // Plus host or emit Plus events on their behalf.
    if (folderView !== 'plus') {
      const active = folderView === 'pro' ? root.getAttribute('data-crimson-core-linkfvpro') === 'true' : linked();
      if (!active || !themed()) root.removeAttribute(edition);
      else if (root.getAttribute(edition) !== folderView) root.setAttribute(edition, folderView);
      return;
    }
    if (!linked() || !themed() || root.hasAttribute(label) ||
        document.body?.hasAttribute(label)) return;

    // A host can clear its declaration and request a fresh appearance before
    // the next observer delivery. Drop stale records before reclaiming it.
    observer?.disconnect();
    root.setAttribute(label, name);
    observer ??= new MutationObserver(records => {
      if (root.getAttribute(label) !== name) return observer.disconnect();
      // Native comparison also releases our identity. The editor dispatches
      // an appearance event when it restores the theme.
      if (!themed() || !linked()) {
        observer.disconnect();
        root.removeAttribute(label);
        repaint = false;
      } else {
        // Applying an appearance can write the same token again, or reset
        // and restore it within one task. Only the first old value for each
        // attribute matters when comparing the batch with the final state.
        const seen = new Set();
        const changed = records.some(({attributeName: key, oldValue}) => {
          if (seen.has(key)) return false;
          seen.add(key);
          return root.getAttribute(key) !== oldValue;
        });
        if (!changed) return;
        if (waiting) {
          repaint = true;
          return;
        }
      }
      notify();
    });
    observer.observe(root, { attributes: true, attributeOldValue: true, attributeFilter: [
      label, theme, ...['light','linkfv','custom','palette-accent','palette-border','palette-soft',
        'colors','contrast','ambient','surface','corners','font'].map(key => theme + '-' + key)
    ] });
    notify();
  }

  function detectFolderView() {
    try {
      if (window.FolderViewPlusThemeResolver || window.FolderViewPlusDockerHostCompatibilityDecision ||
          document.getElementById('fv-settings-root')) return 'plus';
    } catch {
      // Fall back to same-origin resource detection.
    }
    let legacy;
    for (const asset of document.querySelectorAll('script[src*="folder"], link[rel~="stylesheet"][href*="folder"]')) {
      try {
        const url = new URL(asset.src || asset.href, document.baseURI);
        if (url.origin !== location.origin) continue;
        if (url.pathname.startsWith('/plugins/folderview.plus/')) return 'plus';
        if (url.pathname.startsWith('/plugins/folderview.pro/')) legacy = 'pro';
        const match = /^\/plugins\/folder\.view([23]?)\/(?:scripts|styles)\//.exec(url.pathname);
        if (match && (!legacy || match[1] > legacy)) legacy = match[1] || '1';
      } catch {
        // Ignore malformed links belonging to unrelated plugins.
      }
    }
    return legacy;
  }

  function ready() {
    if (!themed()) return;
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
    if (start?.ccListPending) {
      // FolderView reads the host identity while creating its rows. Keep it
      // synchronous, but let optional canvas consumers repaint after the list.
      waiting = true;
      window.addEventListener('crimson-core:list-ready', () => {
        waiting = false;
        if (repaint && root.getAttribute(label) === name && linked() && themed()) notify();
        repaint = false;
        if (themed()) announce();
      }, {once: true});
      attach();
    } else sync();
    if (start?.ccTimings) start.ccTimings.integrationUs = Math.round((performance.now() - began) * 1000);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ready, { once: true });
  } else {
    ready();
  }
})();
