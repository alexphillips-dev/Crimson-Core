/* FolderView Plus 1.2 host contract. */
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
  let folderViewPresent = false;
  function sync() {
    if (folderViewPresent) declare();
    announce();
  }
  document.addEventListener('crimson-core:calendar', sync);
  document.addEventListener('crimson-core:appearance', sync);

  function declare() {
    if (!enabled('fv') || !root.hasAttribute('data-crimson-core') || root.hasAttribute(label) ||
        document.body?.hasAttribute(label)) return;

    root.setAttribute(label, name);
    // Saving settings normally reloads the document. Also handle in-place
    // removal of the theme marker, without deleting another theme's identity.
    const observer = new MutationObserver(() => {
      if (root.hasAttribute('data-crimson-core')) {
        if (enabled('fv')) {
          // FolderView watches standard theme attributes, but cannot see
          // Crimson Core's palette attributes or in-place CSSOM updates.
          // Notify once per batch, only while we own its host declaration.
          if (root.getAttribute(label) === name) notify();
          return;
        }
      } else if (document.querySelector('#crimson-core-settings[data-cc-comparing]')) {
        // The panel reinstates the marker without reloading on release.
        return;
      }
      observer.disconnect();
      if (root.getAttribute(label) === name) {
        root.removeAttribute(label);
        notify();
      }
    });
    observer.observe(root, { attributes: true, attributeFilter: [
      'data-crimson-core', 'data-crimson-core-linkfv', 'data-crimson-core-custom',
      'data-crimson-core-colors', 'data-crimson-core-contrast', 'data-crimson-core-ambient',
      'data-crimson-core-surface', 'data-crimson-core-corners', 'data-crimson-core-font'
    ] });
    notify();
  }

  function hasAsset() {
    for (const asset of document.querySelectorAll('script[src*="folderview.plus/"], link[rel~="stylesheet"][href*="folderview.plus/"]')) {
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
    const start = document.getElementById('crimson-core-start');
    const began = start?.ccTimings && performance.now();
    folderViewPresent = !!(window.FolderViewPlusThemeResolver || window.FolderViewPlusDockerHostCompatibilityDecision ||
        document.getElementById('fv-settings-root') || hasAsset());
    if (!folderViewPresent) {
      window.addEventListener('folderviewplus:docker-host-compatibility', () => {
        folderViewPresent = true;
        declare();
      }, { once: true });
    }
    if (start?.dataset?.listTarget) {
      // FolderView reads the host identity while creating its rows. Keep it
      // synchronous, but let optional canvas consumers repaint after the list.
      if (folderViewPresent) declare();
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
