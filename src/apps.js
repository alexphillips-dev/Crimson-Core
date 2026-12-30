/* Loaded only on Community Applications pages. */
(() => {
  'use strict';
  const root = document.documentElement;
  const logo = '#mobileMenu .caMenu > .caMenuLogo > .caLogoIcon';
  let stopBadges, stopDialogs, eye;
  function sync() {
    if (root.hasAttribute('data-crimson-core') && root.dataset.crimsonCoreLinkca !== 'false') {
      try { stopBadges ??= classifyBadges(); }
      catch { root.dataset.ccStoreError = 'unavailable'; }
      stopDialogs ??= storeDialogs();
      if (eye?.svg.isConnected) eye.refresh();
      else mountEye(document.querySelector(logo));
    } else {
      eye?.remove();
      stopBadges?.();
      stopBadges = null;
      stopDialogs?.();
      stopDialogs = null;
    }
  }
  document.addEventListener('crimson-core:appearance', sync);
  sync();

  // The stable overlay and Next drawer have different close paths. Keep
  // CA's native Escape, back-stack and settings Save/Cancel handling intact.
  // Only observe the open state of the fixed shell, never catalog mutations.
  function storeDialogs() {
    const alternate = document.querySelector('#alternateView:has(> .alternateViewClose + .alternateViewContent)');
    const drawer = document.querySelector('.sidebar[role="dialog"] > .sidenav:has(> #sidenavContent)');
    if (!alternate && !drawer) return;
    const clean = [];
    const button = item => {
      if (!item || item.matches('button,a[href],[role],[tabindex]')) return;
      const activate = event => {
        if (event.target !== item || event.defaultPrevented || event.repeat ||
            !['Enter',' '].includes(event.key)) return;
        event.preventDefault();
        item.click();
      };
      item.setAttribute('role','button');
      item.tabIndex = 0;
      item.addEventListener('keydown', activate);
      clean.push(() => {
        item.removeEventListener('keydown', activate);
        item.removeAttribute('role');
        item.removeAttribute('tabindex');
      });
    };
    function restore(opener, overlay) {
      if (opener?.isConnected && (overlay.contains(document.activeElement) || document.activeElement === document.body)
          && !document.querySelector('.showSweetAlert,.mfp-wrap,.asga-modal-ov')) {
        opener.focus({preventScroll:true});
      }
    }
    if (alternate) {
      const close = alternate.querySelector('.alternateViewClose');
      button(close);
      let opener;
      for (const item of document.querySelectorAll('.caMenu li:is(.showStatistics,.showCredits,.caChangeLog)')) {
        button(item);
        const remember = () => { opener = item; };
        item.addEventListener('click', remember);
        clean.push(() => item.removeEventListener('click', remember));
      }
      const outside = event => { if (event.target === alternate) close.click(); };
      alternate.addEventListener('click', outside);
      const visibility = new MutationObserver(() => {
        if (alternate.style.display === 'none') {
          restore(opener, alternate);
          opener = null;
        } else if (opener) close.focus({preventScroll:true});
      });
      visibility.observe(alternate, {attributeFilter:['style']});
      clean.push(() => {
        visibility.disconnect();
        alternate.removeEventListener('click', outside);
      });
    }
    if (drawer) {
      const overlay = drawer.closest('.sidebar');
      button(overlay.querySelector('.popupCloseArea .popUpClose'));
      let opener;
      const remember = event => {
        if (event.target === drawer && event.relatedTarget && !overlay.contains(event.relatedTarget)) {
          opener = event.relatedTarget;
        }
      };
      drawer.addEventListener('focus', remember);
      const visibility = new MutationObserver(() => {
        if (drawer.classList.contains('sidenavHide')) {
          restore(opener, overlay);
          opener = null;
        }
      });
      visibility.observe(drawer, {attributeFilter:['class']});
      clean.push(() => {
        visibility.disconnect();
        drawer.removeEventListener('focus', remember);
      });
    }
    return () => clean.forEach(remove => remove());
  }

  // Adapt the eye and sight marks from assets/icon.svg. Keep CA's host,
  // accessible name, reload handlers and the separate issue link intact.
  function mountEye(host) {
    if (!host || (host === eye?.host && eye.svg.isConnected) || !host.matches(logo)) return;
    eye?.remove();
    const template = document.createElement('template');
    template.innerHTML = `<svg class="cc-ca-eye" viewBox="0 0 128 80" display="none" aria-hidden="true" focusable="false">
      <g stroke="currentColor" fill="none" stroke-width="3">
        <path d="M9 28V14h17m76 0h17v14M9 52v14h17m76 0h17V52"/>
        <g class="cc-orbit">
          <circle cx="64" cy="40" r="36" stroke-dasharray="2 5" opacity=".65"/>
          <path d="M90 18a34 34 0 0 0-52 0m0 44a34 34 0 0 0 52 0"/>
          <path d="M64 9 94 56H34Zm0 62L34 24h60Z" opacity=".8"/>
        </g>
      </g>
      <g class="cc-lids">
        <path d="M19 40Q64 -3 109 40Q64 83 19 40Z" fill="#090609" stroke="var(--crimson-core-soft)" stroke-width="4"/>
        <g class="cc-gaze">
          <circle cx="64" cy="40" r="15" fill="currentColor"/>
          <path d="M64 26Q53 40 64 54Q75 40 64 26" fill="#050304"/>
          <circle cx="58" cy="34" r="3" fill="white"/>
        </g>
      </g>
      <g class="cc-demon" opacity="0">
        <path d="M12 23Q64 40 116 23Q64 102 12 23Z" fill="#020102" stroke="#ff1525" stroke-width="4"/>
        <path d="M28 33Q64 43 100 33Q64 78 28 33Z" fill="#ed0016"/>
        <path d="M64 31Q48 40 64 60Q80 40 64 31" fill="#060104"/>
        <path d="M64 35 66 43 64 53 62 43Z" fill="#ff3340"/>
        <path d="M12 23 31 28 22 7 46 34M116 23 97 28 106 7 82 34" fill="#060104" stroke="#ff2734" stroke-width="3"/>
      </g>
    </svg>`;
    const svg = template.content.firstElementChild;
    host.append(svg);
    if (!window.IntersectionObserver || !svg.animate || !svg.getAnimations) {
      eye = {host, svg, refresh() {}, remove() { svg.remove(); eye = null; }};
      return;
    }
    const still = matchMedia('(prefers-reduced-motion: reduce), (forced-colors: active)');
    let visible = false, timer, turn = 0, demonAt = 3 + Math.floor(Math.random() * 3);
    const observer = new IntersectionObserver(([entry]) => {
      if (eye?.svg !== svg) return;
      visible = entry.isIntersecting;
      refresh();
    });
    function stop() {
      clearTimeout(timer);
      timer = null;
      svg.getAnimations({subtree:true}).forEach(animation => animation.cancel());
    }
    function remove() {
      stop();
      observer.disconnect();
      still.removeEventListener('change', refresh);
      document.removeEventListener('visibilitychange', refresh);
      document.removeEventListener('crimson-core:motion', refresh);
      svg.remove();
      eye = null;
    }
    function active() {
      const d = root.dataset;
      return visible && !document.hidden && !still.matches && d.crimsonCoreEffects === 'true' &&
        d.crimsonCoreReduce !== 'true' && d.crimsonCorePerformance !== 'light' &&
        root.style.getPropertyValue('--crimson-core-play') !== 'paused';
    }
    function refresh() {
      if (!svg.isConnected) return remove();
      if (!active()) return stop();
      if (!timer) timer = setTimeout(move, 900 + Math.random() * 1600);
    }
    function move() {
      timer = null;
      if (!svg.isConnected || !active()) return refresh();
      // Short, finite animations. No frame loop, animation or compositing
      // hint stays active between gestures.
      const rate = root.dataset.crimsonCoreMotionRate;
      const play = (target, frames, duration) => {
        const steps = Math.max(2, Math.round(duration * (rate === '30' ? 30 : 15) / 1000));
        svg.querySelector(target).animate(frames, {duration, easing:rate === 'full' ? 'linear' : 'steps(' + steps + ')'});
      };
      const roll = Math.random();
      const open = 'scaleY(1)', shut = 'scaleY(.04)';
      turn++;
      if (turn === demonAt) {
        demonAt += 4 + Math.floor(Math.random() * 4);
        play('.cc-lids', {transform:[open,shut,shut,open],offset:[0,.12,.88,1]}, 1800);
        play('.cc-demon', {opacity:[0,1,1,0],transform:[shut,open,open,shut],offset:[.08,.2,.8,.92]}, 1800);
        play('.cc-orbit', {transform:['rotate(0deg)','rotate(180deg)'],stroke:['#ff1525','#ff3947']}, 1800);
      } else if (turn === 1 || roll < .6) {
        const x = (Math.random() < .5 ? -1 : 1) * (8 + Math.random() * 6);
        const glance = 'translate(' + x + 'px,' + (Math.random() * 6 - 3) + 'px)';
        play('.cc-gaze', {transform:['none',glance,glance,'none'],offset:[0,.16,.8,1]}, 1150);
      } else if (roll < .85) {
        play('.cc-lids', {transform:[open,shut,open,open,shut,open]}, 650);
      } else {
        play('.cc-orbit', {transform:['rotate(0deg)','rotate(180deg)']}, 1100);
        play('.cc-gaze', {transform:['scale(1)','scale(.67)','scale(1)']}, 1100);
      }
      timer = setTimeout(move, 4200 + Math.random() * 5300);
    }
    eye = {host, svg, refresh, remove};
    still.addEventListener('change', refresh);
    document.addEventListener('visibilitychange', refresh);
    document.addEventListener('crimson-core:motion', refresh);
    observer.observe(svg);
  }

  // CA uses identical markup for Running/Installed and Beta/Update.
  // Only the ambiguous badges signal insertion, including virtualized results.
  // Never replace the store's text, title, ordering or event handlers.
  function classifyBadges() {
    const t = window.crimsonCoreText || (s => s);
    const captions = new Map([['spotlight-label', 'Spotlight'], ['plugin', 'Plugin'], ['driver', 'Driver'],
      ['language', 'Language'], ['repository', 'Repository']]);
    for (const [property, label] of captions) {
      const localized = t(label);
      if (localized !== label) root.style.setProperty('--cc-' + property, JSON.stringify(localized));
    }
    const states = new Map();
    for (const [key, kind] of [['RUNNING', 'running'], ['INSTALLED', 'installed'],
      ['BETA', 'beta'], ['UPDATE AVAILABLE', 'update'], ['UPDATED', 'update']]) {
      states.set(key, kind);
      // Keep CA's original label even when it and Unraid's JS dictionary differ.
      states.set(t(key).trim().toUpperCase(), kind);
      if (typeof window._ === 'function') {
        try {
          const local = window._(key);
          if (typeof local === 'string' && local.trim()) states.set(local.trim().toUpperCase(), kind);
        } catch { /* A missing translation must leave the original label usable. */ }
      }
    }
    const ambiguous = '.installedCardBackground, .betaCardBackground';
    // Weak ownership lets a discarded catalog and all its labels be collected.
    // CA frequently changes the text without changing the actual label element.
    const watched = new WeakMap();
    function mark(item) {
      if (!item.isConnected) {
        watched.set(item, null);
        return;
      }
      let label = watched.get(item);
      if (!label || label.parentElement !== item || !label.classList.contains('installedCardText')) {
        label = item.querySelector(':scope > .installedCardText');
        watched.set(item, label);
      }
      if (!label) {
        if (item.hasAttribute('data-cc-status')) delete item.dataset.ccStatus;
        return;
      }
      const status = states.get(label.textContent.trim().toUpperCase()) || 'unknown';
      if (item.dataset.ccStatus !== status) item.dataset.ccStatus = status;
    }
    // CA can reuse a badge, replacing either the text node or the label.
    // Observe these small wrappers only. No catalog scans or attribute feedback.
    const labels = new MutationObserver(records => {
      const changed = new Set();
      for (const {target} of records) {
        let item = target;
        if (watched.has(item)) watched.set(item, null);
        while (item && !watched.has(item)) item = item.parentElement;
        if (item) changed.add(item);
      }
      changed.forEach(mark);
    });
    function watch(item) {
      // The initial scan and the insertion animation can cover the same badge.
      if (watched.get(item)) return;
      // Detached or temporarily empty wrappers stay observed for reuse.
      if (!watched.has(item)) labels.observe(item, {childList: true, characterData: true, subtree: true});
      mark(item);
    }
    const inserted = event => {
      if (event.animationName === 'cc-ca-eye-ready') mountEye(event.target);
      if (event.animationName === 'cc-ca-label' && event.target.matches(ambiguous)) watch(event.target);
    };
    document.addEventListener('animationstart', inserted);
    // A cached catalog can render before this deferred script starts.
    document.querySelectorAll(ambiguous).forEach(watch);
    return () => {
      labels.disconnect();
      document.removeEventListener('animationstart', inserted);
      for (const key of captions.keys()) root.style.removeProperty('--cc-' + key);
    };
  }
})();
