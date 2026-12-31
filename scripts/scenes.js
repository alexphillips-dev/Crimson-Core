(() => {
  'use strict';
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const desktop = matchMedia('(min-width: 851px)');
  const large = matchMedia('(min-width:2560px),(min-height:1440px),(min-resolution:2dppx)');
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

  const styles = () => css + (globalThis.ccSeasonMotion || '');
  if (globalThis.ccHoliday) {
    Object.assign(globalThis.ccHoliday, {styles, pace});
    document.dispatchEvent(new Event('cc:holiday-styles'));
  }
  let measured = false;
  const sheets = new Map();
  function styleScene(shadow) {
    const season = shadow.host.dataset.scene.startsWith('holiday-');
    // The live header and preview have separate SVG IDs but identical CSS.
    // Parse it once per document, only when the first scene is actually used.
    if ('adoptedStyleSheets' in shadow && CSSStyleSheet.prototype.replaceSync) {
      let sheet = sheets.get(season);
      if (!sheet) {
        sheet = new CSSStyleSheet();
        sheet.replaceSync(season ? styles() : css);
        sheets.set(season, sheet);
      }
      shadow.adoptedStyleSheets = [sheet];
    } else {
      const style = document.createElement('style');
      style.textContent = season ? styles() : css;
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
    // These are instance templates only. Blink and slew on the copies, never
    // on the invisible definitions as well. Reactor's original remains visible.
    if (art === 'relay') shadow.querySelectorAll('defs > :is(#dish,#receiver,#wave)').forEach(n => n.remove());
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

  // Quantize whole iterations. Keyframe easing and the mechanical relationships
  // between layers stay intact. Align phases so overlapping effects change on
  // the same ticks, without running a JavaScript frame loop.
  const delays = new WeakMap();
  function pace(layer, rate) {
    const items = layer.shadowRoot.getAnimations?.() || [];
    const clock = layer.dataset.scene === 'holiday-countdown' && globalThis.ccClockSeconds?.();
    const timings = items.map(a => a.effect.getTiming());
    items.forEach((a, i) => {
      const effect = a.effect;
      if (typeof clock === 'number' && a.animationName === 'clockwise') {
        // Seek all three axes together after mounting, waking or changing speed.
        a.currentTime = clock*1000 + .01;
        return;
      }
      if (!effect.updateTiming) return;
      const {duration, delay} = timings[i];
      if (!delays.has(a)) delays.set(a, delay);
      const original = delays.get(a);
      if (rate === 'full') {
        a.playbackRate = 1;
        effect.updateTiming({delay:original, easing:'linear'});
        return;
      }
      const fps = effect.target.closest('.particles') ? 15 : Number(rate);
      const frames = Math.max(1, Math.round(duration * fps / 1000));
      a.playbackRate = duration * fps / (frames * 1000);
      effect.updateTiming({easing:'steps(' + frames + ')',
        delay:Math.round(original * fps / 1000) * duration / frames});
    });
  }

  function watch(source, container) {
    let layer, waiting, resume = false;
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
      const request = source.dataset.crimsonCoreMotionRate || 'auto';
      const rate = request === 'auto' ? (large.matches ? '15' : '30') : request;
      const particles = source.hasAttribute('data-crimson-core-particles');
      const speed = source.dataset.crimsonCoreSpeed;
      if (!resume && layer.dataset.rate === rate && layer.dataset.intensity === intensity &&
          layer.dataset.speed === speed && layer.hasAttribute('data-particles') === particles) return;
      resume = false;
      const previous = layer.dataset.rate;
      layer.dataset.rate = rate;
      if (layer.dataset.intensity !== intensity) layer.dataset.intensity = intensity;
      if (layer.dataset.speed !== speed) layer.dataset.speed = speed;
      layer.toggleAttribute('data-particles', particles);
      if (rate !== 'full' || previous && previous !== rate || layer.dataset.scene === 'holiday-countdown') pace(layer, rate);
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
        // A display:none ancestor cancels CSS animations. Browsers create
        // fresh animation objects when the Settings preview becomes visible.
        resume = true;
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
      'data-crimson-core-motion-rate',
      'data-crimson-core', 'data-crimson-core-art', 'data-crimson-core-animated', 'data-crimson-core-opacity',
      'data-crimson-core-reduce', 'data-crimson-core-holiday-motion', 'data-crimson-core-intensity', 'data-crimson-core-speed', 'data-crimson-core-particles'
    ]});
    document.addEventListener('crimson-core:motion', () => {
      if (layer?.dataset.scene === 'holiday-countdown' && canMount() &&
          root.style.getPropertyValue('--crimson-core-play') !== 'paused') {
        resume = true;
        update();
      }
    });
    reduced.addEventListener('change', update);
    large.addEventListener('change', update);
    document.addEventListener('visibilitychange', update);
    if (source === root) desktop.addEventListener('change', update);
    if (visible) update();
  }

  const header = document.getElementById('header');
  const sample = document.getElementById('crimson-core-sample');
  // A gallery preview lives only while its frame is connected. Reuse the
  // same verified source, animation pacing and isolated styles as the header.
  const editor = sample?.closest('form');
  if (editor) editor.ccGalleryScene = async (frame, art, intensity) => {
    if (!Object.hasOwn(scenes, art)) return;
    const svg = await load(art);
    if (!frame.isConnected) return;
    const layer = mount(frame, art, svg);
    const fields = editor.elements;
    layer.dataset.intensity = intensity;
    layer.dataset.speed = fields.speed.value;
    layer.toggleAttribute('data-particles', fields.particles.checked);
    const rate = fields.motionRate.value;
    layer.dataset.rate = rate === 'auto' ? (large.matches ? '15' : '30') : rate;
    if (layer.dataset.rate !== 'full') pace(layer,layer.dataset.rate);
  };
  if (header) watch(root, header);
  if (sample) watch(sample, sample.querySelector('.crimson-core-brand'));
})();
