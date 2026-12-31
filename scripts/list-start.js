// The native jQuery-ready callback starts the first list request. Do not
// join its blocking script queue or wrap loadlist, AJAX or switch handlers.
function afterList(start) {
  const {listTarget, scenes} = start?.dataset || {};
  if (!listTarget) return;
  // Only coordinate the two deferred theme modules. Never mark the table or
  // its members, which would invalidate styles while Unraid measures them.
  start.ccListPending = true;
  function begin() {
    let observer, timer, folderTimer, events, notice, mounted = false;
    const waits = [];
    const list = document.getElementById(listTarget);
    const docker = listTarget === 'docker_list';
    const kind = docker ? 'docker' : 'vm';
    const creating = kind + '-pre-folders-creation';
    const created = kind + '-post-folders-creation';
    function mount() {
      start.ccListPending = false;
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
    // Keep the artwork's deadline independent of a slow list response.
    function release() {
      if (mounted) return;
      mounted = true;
      clearTimeout(timer);
      // Leave the first frame for the table and native widgets. The static
      // illustration remains usable even if the animation script fails.
      requestAnimationFrame(() => requestAnimationFrame(mount));
    }
    function clearWait() {
      observer?.disconnect();
      events?.removeEventListener(creating, rowsReady);
      waits.forEach(id => clearTimeout(id));
      notice?.remove();
    }
    function ready() {
      clearWait();
      clearTimeout(folderTimer);
      events?.removeEventListener(created, ready);
      window.removeEventListener('pagehide', ready);
      release();
    }
    // Both native tables start with an empty colspan row. FolderView can
    // insert its own loading row or clear the table before the reply arrives.
    if (!list) return release();
    // A fast FolderView response can already have moved every member
    // into storage before this deferred module starts. Ignore bare stubs.
    const folder = r => r.nodeName === 'TR' && r.classList.contains('folder') &&
      r.querySelector('.folder-storage');
    const seen = nodes => [].some.call(nodes, r => listResult(r, docker) || folder(r));
    // FolderView 1, 2 and Plus use a lexical EventTarget, 3 exposes it on
    // window. Both resolve via the same global name. Listen before native
    // rows appear because all of them may move into collapsed folders in
    // the same task. Its post event precedes some synchronous hierarchy work.
    try { if (typeof folderEvents !== 'undefined' && folderEvents instanceof EventTarget) events = folderEvents; }
    catch {
      // Optional plugin still loading.
    }
    function rowsReady() {
      if (!events) return ready();
      clearWait();
      // Installed but inactive, or no creation event.
      folderTimer = setTimeout(ready, 1200);
    }
    // Unraid owns the spinner and table contents. A separate, static live
    // region never changes list geometry or consumes pointer events.
    function report(text) {
      if (!list.isConnected || !document.documentElement.hasAttribute('data-crimson-core')) return ready();
      if (!notice) {
        notice = document.createElement('div');
        notice.id = 'cc-list-wait';
        notice.setAttribute('role', 'status');
        // A hidden Docker tab must not cover Compose or another subpage.
        (list.closest('[role="tabpanel"], .content') || document.body).append(notice);
      }
      notice.textContent = text;
    }
    // A pre event means the provider has already received the native list.
    // Disconnect before it moves rows, even when both happen in one task.
    events?.addEventListener(creating, rowsReady, {once: true});
    events?.addEventListener(created, ready, {once: true});
    window.addEventListener('pagehide', ready, {once: true});
    for (const row of list.children) {
      if (folder(row)) return ready();
      if (listResult(row, docker)) return rowsReady();
    }
    // End feedback even if a failed native request never produces any rows.
    // No polling or additional observers on refresh.
    timer = setTimeout(release, 3000);
    waits.push(setTimeout(ready, 30000));
    observer = new MutationObserver(batch => {
      if (batch.some(r => seen(r.addedNodes))) rowsReady();
    });
    observer.observe(list, {childList: true});
    if (start.dataset.waits) {
      const labels = JSON.parse(start.dataset.waits);
      [500, 3000, 10000].forEach((ms, index) => waits.push(setTimeout(report, ms, labels[index])));
    }
  }
  if (document.readyState === 'complete') begin();
  else document.addEventListener('DOMContentLoaded', begin, {once: true});
}
