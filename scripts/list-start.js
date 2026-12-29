// The native jQuery-ready callback starts the first list request. Do not
// join its blocking script queue or wrap loadlist, AJAX or switch handlers.
function afterList(start) {
  const {listTarget, scenes} = start?.dataset || {};
  if (!listTarget) return;
  document.addEventListener('DOMContentLoaded', () => {
    let observer, timer, folderTimer, events, done = false;
    const list = document.getElementById(listTarget);
    const docker = listTarget === 'docker_list';
    const created = (docker ? 'docker' : 'vm') + '-post-folders-creation';
    function loadWhenVisible() {
      window.dispatchEvent(new Event('crimson-core:list-ready'));
      if (!scenes || !document.getElementById('header')) return;
      const motion = matchMedia('(min-width: 851px) and (prefers-reduced-motion: no-preference)');
      function load() {
        if (!motion.matches || document.hidden) return;
        motion.removeEventListener('change', load);
        document.removeEventListener('visibilitychange', load);
        if (!document.documentElement.hasAttribute('data-crimson-core')) return;
        const script = document.createElement('script');
        script.fetchPriority = 'low';
        script.src = scenes;
        document.head.append(script);
      }
      if (motion.matches && !document.hidden) load();
      else {
        motion.addEventListener('change', load);
        document.addEventListener('visibilitychange', load);
      }
    }
    function ready() {
      if (done) return;
      done = true;
      observer?.disconnect();
      clearTimeout(timer);
      clearTimeout(folderTimer);
      events?.removeEventListener(created, ready);
      // Leave the first frame for the table and native widgets. The static
      // illustration remains usable even if the animation script fails.
      requestAnimationFrame(() => requestAnimationFrame(loadWhenVisible));
    }
    // Both native tables start with an empty colspan row. FolderView can
    // insert its own loading row or clear the table before the reply arrives.
    if (!list) return ready();
    const row = ':scope > tr.folder > td.folder-name, :scope > tr:not(.folder,.fv-runtime-loading-row) > td.' +
      (docker ? 'ct-name' : 'vm-name');
    // FolderView 1, 2 and Plus use a lexical EventTarget, 3 exposes it on
    // window. Both resolve via the same global name. Listen before native
    // rows appear because all of them may move into collapsed folders in
    // the same task. Its post event precedes some synchronous hierarchy work.
    try { if (typeof folderEvents !== 'undefined' && folderEvents instanceof EventTarget) events = folderEvents; }
    catch {
      // Optional plugin still loading.
    }
    function rowsReady() {
      observer?.disconnect();
      if (!events) return ready();
      // Installed but inactive, or no creation event.
      folderTimer = setTimeout(ready, 1200);
    }
    events?.addEventListener(created, ready, {once: true});
    // Empty, stopped or unavailable list.
    timer = setTimeout(ready, 3000);
    if (list.querySelector(row)) return rowsReady();
    observer = new MutationObserver(() => { if (list.querySelector(row)) rowsReady(); });
    observer.observe(list, {childList: true});
  }, {once: true});
}
