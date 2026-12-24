/* FolderView Plus 1.2 host contract. No changes to folder or renderer state. */
(() => {
  'use strict';
  const root = document.documentElement;
  const label = 'data-fvplus-theme-name';
  const name = 'Crimson Core';
  const notify = () => window.dispatchEvent(new Event('folderviewplus:theme-change'));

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
