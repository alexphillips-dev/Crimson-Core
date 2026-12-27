(() => {
  'use strict';
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const desktop = matchMedia('(min-width: 851px)');
  const scenes = {} /*SCENES*/;
  const css = '' /*CSS*/;

  const embedded = null /*OFFLINE_SCENES*/;
  if (embedded) {
    const form = document.getElementById('crimson-core-settings');
    if (form) form.ccHeaderAssets = embedded;
  }
  // Only bundled keys reach this cache. Share in-flight work and the verified
  // strings across rotations, never detached SVG nodes or their animations.
  const cache = new Map();

  function load(art) {
    if (embedded) return Promise.resolve(embedded[art]);
    if (!cache.has(art)) {
      // Every string mounted as SVG is verified against the compiled source,
      // including on plain HTTP hosts where subtle.digest is unavailable.
      const parts = scenes[art].map(async ([file, hash], index) => {
        const url = '/plugins/crimson-core/assets/' + file + '.svg';
        // Reuse the still image already requested by CSS, even on a server
        // that requires revalidation. Never mount stale or modified SVG.
        const options = {mode:'same-origin', redirect:'error', integrity:'sha256-' + hash, priority:'low'};
        let response;
        try {
          response = await fetch(url, {...options, cache:'force-cache'});
        } catch (error) {
          // A cached, older illustration may no longer match after an update.
          // Retry once with the new digest, never without integrity.
          if (!navigator.onLine) throw error;
          response = await fetch(url, {...options, cache:'reload'});
        }
        if (!response.ok) throw new Error('Unavailable artwork');
        const role = index ? 'subject' : 'wide';
        return (await response.text()).trim().replace('<svg ', '<svg class="' + role + '" ');
      });
      cache.set(art, Promise.all(parts).then(svg => svg.join('')).catch(error => {
        cache.delete(art);
        throw error;
      }));
    }
    return cache.get(art);
  }

  let measured = false, sheet;
  function styleScene(shadow) {
    // The live header and preview have separate SVG IDs but identical CSS.
    // Parse it once per document, only when the first scene is actually used.
    if ('adoptedStyleSheets' in shadow && CSSStyleSheet.prototype.replaceSync) {
      if (!sheet) {
        sheet = new CSSStyleSheet();
        sheet.replaceSync(css);
      }
      shadow.adoptedStyleSheets = [sheet];
    } else {
      const style = document.createElement('style');
      style.textContent = css;
      shadow.prepend(style);
    }
  }

  function mount(container, art, svg) {
    const host = document.createElement('span');
    host.className = 'crimson-core-live';
    host.setAttribute('aria-hidden', 'true');
    host.dataset.scene = art;
    // Only bundled markup enters the private tree. The header and sample can
    // share gradient and mask IDs without interfering with the WebGUI.
    const shadow = host.attachShadow({mode: 'open'});
    shadow.innerHTML = svg + '<div class="glass"></div>';
    styleScene(shadow);
    // Independently articulated copies cannot use the same SVG instance tree.
    for (const use of shadow.querySelectorAll('use[data-instance]')) {
      const copy = shadow.getElementById(use.getAttribute('href').slice(1)).cloneNode(true);
      copy.removeAttribute('id');
      copy.setAttribute('transform', use.getAttribute('transform') || '');
      copy.style.setProperty('--phase', use.dataset.instance + 's');
      use.replaceWith(copy);
    }
    container.prepend(host);
    container.setAttribute('data-crimson-core-live', '');
    if (container === header && !measured) {
      measured = true;
      if (document.querySelector('script[data-list][src*="/crimson-core/timing.js"]')) {
        performance.mark?.('crimson-core:art-ready');
        window.dispatchEvent(new Event('crimson-core:art-ready'));
      }
    }
    return host;
  }

  function watch(source, container) {
    let layer, waiting;
    if (!container) return;
    let visible = !('IntersectionObserver' in window);
    const canMount = () => visible && !document.hidden && !source.hidden && container.isConnected;
    // Pause even when the page stays visible but the illustration is scrolled
    // out of view, switched away from, or hidden in a collapsed settings page.
    if (!visible) {
      new IntersectionObserver(entries => {
        // Leaving and re-entering the viewport can arrive in the same batch.
        const entry = entries[entries.length - 1];
        visible = entry.isIntersecting;
        if (visible) container.style.removeProperty('--crimson-core-play');
        else container.style.setProperty('--crimson-core-play', 'paused');
        update();
      }).observe(container);
    }
    function configure() {
      const holiday = layer.dataset.scene.startsWith('holiday-') && source.dataset.crimsonCoreHolidayMotion;
      const intensity = holiday && holiday !== 'normal' ? holiday : source.dataset.crimsonCoreIntensity;
      if (layer.dataset.intensity !== intensity) layer.dataset.intensity = intensity;
      if (layer.dataset.speed !== source.dataset.crimsonCoreSpeed) layer.dataset.speed = source.dataset.crimsonCoreSpeed;
      layer.toggleAttribute('data-particles', source.hasAttribute('data-crimson-core-particles'));
    }
    function update() {
      const art = source.dataset.crimsonCoreArt;
      const season = document.getElementById('crimson-core-season');
      const holiday = season && season.dataset.key === art;
      const available = holiday ? source.dataset.crimsonCoreHolidayMotion !== 'still' : Object.hasOwn(scenes, art);
      const active = source.hasAttribute('data-crimson-core') &&
        source.hasAttribute('data-crimson-core-animated') && available &&
        source.dataset.crimsonCoreOpacity !== '0' &&
        source.dataset.crimsonCoreReduce !== 'true' && !reduced.matches && (source !== root || desktop.matches);
      if (layer && (!active || layer.dataset.scene !== art)) {
        // Disconnect the animated SVG while its shadow host is still attached.
        // Removing just the host can retain old scene trees across switches.
        layer.shadowRoot.replaceChildren();
        layer.remove();
        container.removeAttribute('data-crimson-core-live');
        layer = null;
      }
      // Retain the current animation phase during brief visibility changes.
      // While hidden skip fetch, SVG parsing and construction. A changed scene
      // still releases its old tree above, even in a background tab.
      if (!active || !canMount()) {
        waiting = null;
        return;
      }
      if (layer) return configure();
      if (holiday) {
        waiting = null;
        layer = mount(container, art, season.scene);
        return configure();
      }
      if (waiting === art) return;
      waiting = art;
      load(art).then(svg => {
        if (waiting !== art || layer) return;
        waiting = null;
        if (!canMount() || source.dataset.crimsonCoreArt !== art) return;
        layer = mount(container, art, svg);
        configure();
      }).catch(() => {
        // Keep the CSS panorama on missing or mismatched content.
        if (waiting === art) waiting = null;
      });
    }
    new MutationObserver(update).observe(source, {attributeFilter: [
      'hidden',
      'data-crimson-core', 'data-crimson-core-art', 'data-crimson-core-animated', 'data-crimson-core-opacity',
      'data-crimson-core-reduce', 'data-crimson-core-holiday-motion', 'data-crimson-core-intensity', 'data-crimson-core-speed', 'data-crimson-core-particles'
    ]});
    reduced.addEventListener('change', update);
    document.addEventListener('visibilitychange', update);
    if (source === root) desktop.addEventListener('change', update);
    if (visible) update();
  }

  const header = document.getElementById('header');
  const sample = document.getElementById('crimson-core-sample');
  if (header) watch(root, header);
  if (sample) watch(sample, sample.querySelector('.crimson-core-brand'));
})();
