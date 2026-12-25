(() => {
  'use strict';
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const desktop = matchMedia('(min-width: 851px)');
  const scenes = {} /*SCENES*/;
  const css = '' /*CSS*/;

  function mount(container, art, svg) {
    const host = document.createElement('span');
    host.className = 'crimson-core-live';
    host.setAttribute('aria-hidden', 'true');
    host.dataset.scene = art;
    // Only bundled markup enters the private tree. The header and sample can
    // share gradient and mask IDs without interfering with the WebGUI.
    const shadow = host.attachShadow({mode: 'open'});
    shadow.innerHTML = '<style>' + css + '</style>' + svg + '<div class="glass"></div>';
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
    return host;
  }

  function watch(source, container) {
    let layer;
    function update() {
      const art = source.dataset.crimsonCoreArt;
      const season = document.getElementById('crimson-core-season');
      const svg = season && season.dataset.key === art ? season.scene : scenes[art];
      const active = source.hasAttribute('data-crimson-core') &&
        source.hasAttribute('data-crimson-core-animated') && typeof svg === 'string' &&
        source.dataset.crimsonCoreOpacity !== '0' &&
        source.dataset.crimsonCoreReduce !== 'true' && !reduced.matches && (source !== root || desktop.matches);
      if (layer && (!active || layer.dataset.scene !== art)) {
        layer.remove();
        container.removeAttribute('data-crimson-core-live');
        layer = null;
      }
      if (!active) return;
      if (!layer) layer = mount(container, art, svg);
      if (layer.dataset.intensity !== source.dataset.crimsonCoreIntensity) layer.dataset.intensity = source.dataset.crimsonCoreIntensity;
      if (layer.dataset.speed !== source.dataset.crimsonCoreSpeed) layer.dataset.speed = source.dataset.crimsonCoreSpeed;
      layer.toggleAttribute('data-particles', source.hasAttribute('data-crimson-core-particles'));
    }
    new MutationObserver(update).observe(source, {attributeFilter: [
      'data-crimson-core', 'data-crimson-core-art', 'data-crimson-core-animated', 'data-crimson-core-opacity',
      'data-crimson-core-reduce', 'data-crimson-core-intensity', 'data-crimson-core-speed', 'data-crimson-core-particles'
    ]});
    reduced.addEventListener('change', update);
    if (source === root) desktop.addEventListener('change', update);
    update();
  }

  const header = document.getElementById('header');
  const sample = document.getElementById('crimson-core-sample');
  if (header) watch(root, header);
  if (sample) watch(sample, sample.querySelector('.crimson-core-brand'));
})();
