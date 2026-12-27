/* Filter the native index in place. Keep Unraid's own links, favorites,
   description tooltips and form actions, including translated headings. */
(() => {
  'use strict';
  const root = document.documentElement;
  const page = document.currentScript?.dataset.ccPage;
  const scope = document.getElementById('displaybox');
  if (!scope || !root.hasAttribute('data-crimson-core') || scope.querySelector('.cc-panel-search')) return;
  const users = page === 'Users' || page === 'UserList';
  if (!users && page !== 'Tools') return;
  let nextId = 0;

  function portrait(link, name) {
    // Reuse the host's escaped description for keyboard and screen-reader
    // access. Unraid positions this same span on hover.
    const detail = link.querySelector(':scope > span');
    if (detail?.textContent.trim() && !link.hasAttribute('aria-describedby')) {
      if (!detail.id) {
        while (document.getElementById('cc-user-desc-' + nextId)) nextId++;
        detail.id = 'cc-user-desc-' + nextId++;
      }
      link.setAttribute('aria-describedby', detail.id);
    }
    const image = link.querySelector('img.picture');
    if (!image || !name) return;
    if (!image.hasAttribute('alt')) image.alt = '';
    const fallback = () => {
      if (image.hasAttribute('data-cc-portrait')) return;
      const initials = document.createElement('i');
      initials.className = 'cc-initials';
      initials.setAttribute('aria-hidden', 'true');
      initials.textContent = name.split(/[\s._-]+/u).filter(Boolean).slice(0, 2)
        .map(part => Array.from(part)[0]).join('').toUpperCase() || '?';
      image.before(initials);
      image.setAttribute('data-cc-portrait', '');
    };
    if (/^\/webGui\/images\/user\.png(?:[?#]|$)/.test(image.getAttribute('src')) ||
        (image.complete && !image.naturalWidth)) fallback();
    else if (!image.complete) image.addEventListener('error', fallback, {once:true});
  }

  const normalize = text => text.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
  const groups = [];
  let total = 0;
  for (const grid of scope.querySelectorAll('.content > .Panels')) {
    const title = grid.previousElementSibling?.matches('.title') ? grid.previousElementSibling : null;
    const items = [];
    for (const card of grid.children) {
      if (!card.matches(users ? '.user-list' : '.Panel') || card.hidden) continue;
      const link = card.querySelector(':scope > a[href]');
      if (!link) continue;
      const name = users
        ? Array.from(link.childNodes).filter(node => node.nodeType === Node.TEXT_NODE)
          .map(node => node.textContent.trim()).join(' ').trim()
        : link.querySelector('.PanelText')?.textContent.trim();
      if (!name) continue;
      if (users) portrait(link, name);
      // Include the untranslated route in addition to the visible caption.
      // Never index user descriptions or the query strings of native links.
      const path = users ? '' : link.pathname.split('/').pop();
      const words = path.replace(/([a-z])([A-Z])/g, '$1 $2');
      items.push({card, text:normalize([name, path, words, title?.textContent].join(' '))});
    }
    if (items.length) {
      groups.push({grid, title, items});
      total += items.length;
    }
  }
  if (!total || root.dataset.crimsonCorePanelSearch === 'false') return;
  const first = groups[0];
  const area = first.grid.parentElement;
  if (area.querySelector('input[type="search"],[role="searchbox"]')) return;
  const bar = document.createElement('div');
  const input = document.createElement('input');
  const count = document.createElement('div');
  const clear = document.createElement('button');
  const t = window.crimsonCoreText || ((s, fields) => s.replace(/\{(\w+)\}/g, (_, key) => fields[key]));
  const label = users ? t('Search users') : t('Search tools');
  bar.className = 'cc-panel-search';
  bar.setAttribute('role', 'search');
  bar.setAttribute('aria-label', label);
  input.type = 'search';
  input.autocomplete = 'off';
  input.placeholder = label;
  input.setAttribute('aria-label', label);
  input.setAttribute('aria-keyshortcuts', '/');
  count.setAttribute('role', 'status');
  count.setAttribute('aria-atomic', 'true');
  clear.type = 'button';
  clear.textContent = t('Clear');
  clear.disabled = true;
  bar.append(input, clear, count);
  (first.title || first.grid).before(bar);

  function filter() {
    const terms = normalize(input.value).split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const {grid, title, items} of groups) {
      let visible = 0;
      for (const item of items) {
        const match = terms.every(word => item.text.includes(word));
        item.card.classList.toggle('cc-filtered', !match);
        if (match) visible++;
      }
      // Leave any unknown plugin-provided children and actions accessible.
      const empty = !visible && grid.childElementCount === items.length;
      grid.classList.toggle('cc-filtered', empty);
      title?.classList.toggle('cc-filtered', empty && !title.querySelector('a,button,input,select'));
      shown += visible;
    }
    clear.disabled = !input.value;
    count.textContent = terms.length ? (shown ? t('{shown} of {total}', {shown, total}) : t('No matches')) : '';
  }
  function reset() {
    input.value = '';
    filter();
    input.focus();
  }
  input.addEventListener('input', filter);
  clear.addEventListener('click', reset);
  input.addEventListener('keydown', event => {
    if (event.isComposing || event.defaultPrevented) return;
    if (event.key === 'Escape' && input.value) {
      event.preventDefault();
      reset();
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key !== '/' || event.defaultPrevented || event.isComposing ||
        event.altKey || event.metaKey || event.ctrlKey || event.shiftKey) return;
    const source = event.composedPath()[0];
    if (source.isContentEditable || source.closest?.('input,textarea,select,[role="textbox"],[role="dialog"]') ||
        document.querySelector('dialog[open]') || !input.getClientRects().length) return;
    for (const modal of document.querySelectorAll('[aria-modal="true"]')) {
      if (modal.getClientRects().length) return;
    }
    input.focus();
    if (document.activeElement === input) event.preventDefault();
  });
})();
