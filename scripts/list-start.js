// The native jQuery-ready callback starts the first list request. Do not
// join its blocking script queue or wrap loadlist, AJAX or switch handlers.
function afterList(start) {
  const {listTarget, scenes} = start?.dataset || {};
  if (!listTarget || !scenes) return;
  document.addEventListener('DOMContentLoaded', () => {
    let observer, timer, done = false;
    const list = document.getElementById(listTarget);
    function loadWhenVisible() {
      const motion = matchMedia('(min-width: 851px) and (prefers-reduced-motion: no-preference)');
      function load() {
        if (!motion.matches) return;
        motion.removeEventListener('change', load);
        if (!document.documentElement.hasAttribute('data-crimson-core')) return;
        const script = document.createElement('script');
        script.fetchPriority = 'low';
        script.src = scenes;
        document.head.append(script);
      }
      if (motion.matches) load();
      else motion.addEventListener('change', load);
    }
    function ready() {
      if (done) return;
      done = true;
      observer?.disconnect();
      clearTimeout(timer);
      // Leave the first frame for the table and native widgets. The static
      // illustration remains usable even if the animation script fails.
      requestAnimationFrame(() => requestAnimationFrame(loadWhenVisible));
    }
    // Both native tables start with an empty colspan row. FolderView can
    // insert its own loading row or clear the table before the reply arrives.
    const row = ':scope > tr:not(.folder,.fv-runtime-loading-row) > td.' +
      (listTarget === 'docker_list' ? 'ct-name' : 'vm-name');
    if (!list || list.querySelector(row)) return ready();
    observer = new MutationObserver(() => { if (list.querySelector(row)) ready(); });
    observer.observe(list, {childList: true});
    timer = setTimeout(ready, 3000); // Empty, stopped or unavailable list.
  }, {once: true});
}
