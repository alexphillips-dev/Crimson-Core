// One navigation tree. Preserve Unraid's links, handlers, plugin icons and utility tile.
(() => {
  'use strict';
  const root = document.documentElement;
  const menu = document.getElementById('menu');
  const tasks = menu?.querySelector(':scope > .nav-tile:not(.right), :scope > #nav-block > .nav-tile:not(.right)');
  const choice = document.getElementById('cc-navigation');
  const offline = choice?.form?.getAttribute('action') === '#settings';
  const status = document.getElementById('cc-nav-status');
  const labels = JSON.parse((choice || document.currentScript).dataset.navLabels);
  if (choice?.dataset.bound || !tasks || tasks.id || !tasks.querySelector('.nav-item > a[href]')) return;
  // An aborted same-origin stylesheet can still expose a sheet object.
  // Keep the original menu intact unless the sidebar rules are available.
  if (!offline) {
    try {
      if (!document.getElementById('cc-nav-style')?.sheet?.cssRules.length) return;
    } catch { return; }
  }
  const landmark = !menu.matches('nav,[role=navigation]') && !tasks.hasAttribute('role') && !tasks.hasAttribute('aria-label');
  const small = matchMedia('(max-width: 900px)');
  const button = document.createElement('button');
  button.id = 'cc-nav-toggle';
  button.type = 'button';
  button.setAttribute('aria-controls','cc-nav-drawer');
  const tooltip = document.createElement('span');
  tooltip.id = 'cc-nav-hint';
  tooltip.setAttribute('aria-hidden', 'true');
  const links = () => [...tasks.querySelectorAll(':scope > .nav-item > a[href]')];
  const current = new Set();
  let mode = 'native', opened = false, mounted = false;
  function read() {
    try { return document.cookie.match(/(?:^|;\s*)cc_nav=(sidebar|compact)(?:;|$)/)?.[1] || 'native'; }
    catch { return 'native'; }
  }
  function select(next, save = true) {
    mode = next;
    if (choice) {
      choice.value = mode;
      // A settings form reset must never undo a browser-only action.
      for (const option of choice.options) option.defaultSelected = option.value === mode;
    }
    if (save && !offline) {
      const age = mode === 'native' ? 0 : 31536000;
      try {
        document.cookie = 'cc_nav=' + mode + '; Path=/; SameSite=Lax; Max-Age=' + age +
          (location.protocol === 'https:' ? '; Secure' : '');
      } catch { /* Retain the choice on this page if storage is unavailable. */ }
      if (status) status.textContent = read() === mode ? '' : labels.temporary;
    }
    render();
  }
  function syncLinks(records) {
    const items = mounted ? links() : [];
    for (const link of current) {
      if (items.includes(link) && link.parentElement.classList.contains('active')) continue;
      link.removeAttribute('aria-current');
      current.delete(link);
    }
    if (!mounted) return;
    // A plugin can insert an icon or translate a title after registering its
    // task. Recheck only the affected links and batch style reads together.
    const changed = records ? items.filter(a => records.some(r =>
      r.type === 'attributes' ? a === r.target || a.parentElement === r.target :
        a.contains(r.target) || Array.from(r.addedNodes).some(node => node.contains(a)))) : items;
    for (const a of changed) delete a.dataset.ccInitial;
    const plain = changed.filter(a => !a.querySelector('svg,img,i,b') &&
      ['none','normal'].includes(getComputedStyle(a,'::before').content));
    for (const link of plain) link.dataset.ccInitial = Array.from(link.textContent.trim())[0] || '•';
    for (const link of items) {
      if (link.parentElement.classList.contains('active') && !link.hasAttribute('aria-current')) {
        link.setAttribute('aria-current','page');
        current.add(link);
      }
    }
  }
  const changes = new MutationObserver(syncLinks);
  // Forced colors suppress SVG masks. Re-evaluate plugin glyphs and use a
  // text initial wherever an icon would otherwise disappear in compact mode.
  matchMedia('(forced-colors: active)').addEventListener('change', () => {
    if (!mounted) return;
    syncLinks();
  });
  function reveal() {
    const active = tasks.querySelector('.active > a');
    if (!active || !mounted || (small.matches && !opened)) return;
    const box = tasks.getBoundingClientRect(), item = active.getBoundingClientRect();
    if (item.top < box.top || item.bottom > box.bottom - 40) tasks.scrollTop += item.top - box.top - box.height / 2;
  }
  function render(show = false) {
    tooltip.remove();
    opened = show && small.matches;
    if (mode === 'native' || !root.hasAttribute('data-crimson-core')) {
      if (!mounted) return;
      mounted = false;
      changes.disconnect();
      syncLinks();
      delete root.dataset.ccNav;
      delete root.dataset.ccNavOpen;
      button.remove();
      tasks.removeAttribute('id');
      if (landmark) {
        tasks.removeAttribute('role');
        tasks.removeAttribute('aria-label');
      }
      tasks.style.removeProperty('--cc-drawer-top');
      for (const a of links()) delete a.dataset.ccInitial;
      tasks.scrollTop = 0;
      return;
    }
    root.dataset.ccNav = mode;
    root.toggleAttribute('data-cc-nav-open', opened);
    const expanded = small.matches ? opened : mode === 'sidebar';
    const label = small.matches ? (opened ? labels.close : labels.open) : (expanded ? labels.collapse : labels.expand);
    button.setAttribute('aria-label',label);
    button.setAttribute('aria-expanded',String(expanded));
    button.title = label;
    button.textContent = !small.matches && expanded ? labels.title : '';
    if (!mounted) {
      mounted = true;
      tasks.id = 'cc-nav-drawer';
      if (landmark) {
        tasks.setAttribute('role','navigation');
        tasks.setAttribute('aria-label',labels.title);
      }
      tasks.before(button);
      syncLinks();
      changes.observe(tasks,{childList:true,characterData:true,subtree:true,attributes:true,attributeFilter:['class','href']});
    }
    if (opened) {
      tasks.style.setProperty('--cc-drawer-top', menu.getBoundingClientRect().bottom + 'px');
      tasks.scrollTop = 0;
    }
    reveal();
  }
  function close(focus) {
    if (!opened) return;
    render();
    if (focus) button.focus({preventScroll:true});
  }
  button.addEventListener('click', () => {
    if (!small.matches) return select(mode === 'sidebar' ? 'compact' : 'sidebar');
    if (opened) return close(true);
    render(true);
    (tasks.querySelector('.active > a') || links()[0])?.focus({preventScroll:true});
  });
  function hint(event) {
    const a = event.target.closest('.nav-item > a');
    if (!mounted || small.matches || mode !== 'compact' || !a) return;
    const box = a.getBoundingClientRect();
    tooltip.textContent = a.textContent.trim() || a.title;
    tooltip.style.top = Math.max(8,Math.min(innerHeight - 78,box.top)) + 'px';
    document.body.append(tooltip);
  }
  for (const type of ['pointerover','focusin']) tasks.addEventListener(type,hint);
  for (const type of ['pointerout','focusout','scroll']) tasks.addEventListener(type,()=>tooltip.remove());
  tasks.addEventListener('click',event => { if (event.target.closest('a')) close(true); });
  tasks.addEventListener('keydown',event => {
    if (!mounted || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (!['ArrowUp','ArrowDown','Home','End'].includes(event.key)) return;
    const items = links().filter(link => link.getClientRects().length);
    const i = items.indexOf(event.target);
    if (i < 0) return;
    const target = {ArrowDown:(i+1)%items.length,ArrowUp:(i+items.length-1)%items.length,Home:0,End:items.length-1}[event.key];
    if (typeof target === 'number') {
      event.preventDefault();
      items[target].focus();
    }
  });
  document.addEventListener('keydown',event => {
    if (!mounted || event.key !== 'Escape' || event.defaultPrevented) return;
    tooltip.remove();
    if (opened) close(true);
    else if (!small.matches && mode === 'sidebar' && (tasks.contains(event.target) || event.target === button)) {
      select('compact');
      button.focus({preventScroll:true});
    }
  });
  function outside(event) {
    if (opened && !tasks.contains(event.target) && !button.contains(event.target)) close(false);
  }
  document.addEventListener('pointerdown',outside,true);
  document.addEventListener('focusin',outside);
  small.addEventListener('change', () => {
    const refocus = tasks.contains(document.activeElement);
    render();
    if (mounted && refocus && small.matches) button.focus({preventScroll:true});
  });
  if (choice) {
    const pending = choice.dataset.pending;
    choice.dataset.bound = '1';
    delete choice.dataset.pending;
    choice.addEventListener('change',()=>select(choice.value));
    new MutationObserver(() => {
      if (mounted !== (mode !== 'native' && root.hasAttribute('data-crimson-core'))) render();
    }).observe(root,{attributes:true,attributeFilter:['data-crimson-core']});
    select(choice.value, !!pending);
  } else select(read(), false);
  window.addEventListener('pageshow', event => {
    if (event.persisted && !offline) select(read(), false);
  });
})();
