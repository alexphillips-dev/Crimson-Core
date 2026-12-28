/* Unraid's VM names already toggle a detail row on click and Enter. Mirror
   its actual state, including delayed slide-up completion and saved vmshow. */
(() => {
  'use strict';
  const list = document.getElementById('kvm_list');
  if (!list || !document.documentElement.hasAttribute('data-crimson-core')) return;
  const links = new WeakMap();
  function sync(row) {
    const link = links.get(row);
    if (link && link.isConnected) {
      link.setAttribute('aria-expanded', String(!row.hidden && row.style.display !== 'none'));
    }
  }
  function pair(row) {
    if (!row.matches('tr[child-id]') || row.hasAttribute('data-fv-vm-folder-detail')) return;
    const id = row.getAttribute('child-id');
    const parent = row.previousElementSibling;
    if (!/^\d+$/.test(id) || row.id !== 'name-' + id || parent?.getAttribute('parent-id') !== id ||
        parent.classList.contains('folder')) return;
    const link = parent.querySelector('.vm-name .inner > a[onclick*="toggle_id"]');
    if (!link || link.hasAttribute('aria-expanded') || link.hasAttribute('aria-controls') ||
        /\btoggle_id\(\s*["'](name-\d+)["']\s*\)/.exec(link.getAttribute('onclick'))?.[1] !== row.id) return;
    link.setAttribute('aria-controls', row.id);
    links.set(row, link);
    observer.observe(row, {attributeFilter:['style','hidden']});
    sync(row);
  }
  // The server replaces tbody contents on refresh. Watch only direct inserts
  // and the two state attributes on matched details, never cell activity.
  const observer = new MutationObserver(records => {
    for (const record of records) {
      if (record.type === 'attributes') sync(record.target);
      else for (const node of record.addedNodes) if (node.nodeType === 1) pair(node);
    }
  });
  observer.observe(list, {childList:true});
  for (const row of list.children) pair(row);
})();
