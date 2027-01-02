// Loaded only when a picker opens. The native select remains usable if loading fails.
window.crimsonCoreGallery = function({one, form, onClick, makeButton, t, span, appCard, create, offline, galleryLocked}) {
  const gallery = one('#cc-gallery');
  // Deliver dialog-only CSS with the deferred script. Keep the native selects
  // independent of the picker and avoid a separate stylesheet request.
  const sheet = document.createElement('style');
  sheet.textContent = '' /*GALLERY_STYLES*/;
  gallery.prepend(sheet);
  const grid = one('.cc-gallery-grid');
  let posters, collection;
  function clearGallery() {
    posters?.disconnect();
    posters = null;
    collection?.dispose();
    collection = null;
    grid.replaceChildren();
  }
  onClick(one('#cc-gallery-close'), () => gallery.close());
  gallery.addEventListener('close', () => { if (!gallery.open) clearGallery(); });
  function galleryFor(select, title) {
    if (galleryLocked(select)) return;
    one('#cc-gallery-title').textContent = title;
    clearGallery();
    grid.dataset.gallery = select.name;
    const artwork = select.name === 'art' || select.name === 'loginArt';
    if (artwork) collection = catalog(select);
    // A phone only shows a few scenes. Start decoding as each card approaches
    // the scroll window and keep its still frame until this gallery closes.
    if ((artwork || select.name === 'font') && typeof IntersectionObserver === 'function') {
      posters = new IntersectionObserver((entries, observer) => {
        if (!gallery.open || observer !== posters) return;
        for (const {target, isIntersecting} of entries) {
          if (!isIntersecting) continue;
          observer.unobserve(target);
          const id = target.parentElement.dataset.choice;
          if (artwork) poster(target, id, select.name === 'loginArt');
          else target.style.fontFamily = 'var(--crimson-core-face-' + id + ')';
        }
      }, {root: grid, rootMargin: '96px 0px'});
    }
    for (const option of select.options) {
      if (option.disabled) continue;
      const uploaded = select.name === 'font' && option.parentElement.tagName === 'OPTGROUP';
      const label = uploaded ? option.label + ' · ' + option.parentElement.label : option.label;
      const button = makeButton('', label);
      button.dataset.choice = option.value;
      button.setAttribute('aria-pressed', String(option.selected));
      const preview = span('cc-card-image', '');
      preview.setAttribute('aria-hidden', 'true');
      if (artwork) {
        if (['none','upload'].includes(option.value)) preview.textContent = '▧';
        else if (posters) {
          posters.observe(preview);
          // Keyboard focus can reach a card before the scroll observer reports it.
          button.onfocus = () => poster(preview, option.value, select.name === 'loginArt');
        } else poster(preview, option.value, select.name === 'loginArt');
      } else if (select.name === 'ambient' && option.value === 'match') {
        preview.classList.add('cc-art-match');
        preview.dataset.crimsonCoreAmbient = 'match';
        const sample = one('#crimson-core-sample');
        preview.dataset.crimsonCoreArt = sample.dataset.crimsonCoreArt || form.elements.art.value;
        preview.append(span('cc-background-canvas', ''));
      } else if (select.name === 'font') {
        // A font library can be much larger than the built-in collection.
        if (uploaded && posters) posters.observe(preview);
        else preview.style.fontFamily = 'var(--crimson-core-face-' + option.value + ')';
        preview.textContent = 'Aa  34 °C   82%';
      } else if (select.name === 'intensity') {
        const count = {subtle:1, cinematic:2, dynamic:3}[option.value];
        for (let i = 0; i < count; i++) preview.append(span('', ''));
      } else if (select.name === 'apps') {
        button.dataset.ccApps = option.value;
        preview.className = 'cc-demoapps';
        preview.append(appCard(['Search','Beta','Install','Search your collection.']));
      } else if (select.name === 'surface') {
        // Resolve each finish in the current palette without changing form state.
        if (form.dataset.crimsonCoreContrast !== 'true') {
          const colors = form.ccAppearance?.surface?.(option.value);
          if (colors) for (const key of ['bg','panel','raised','line','border','text','success','accent']) {
            preview.style.setProperty('--crimson-core-' + key, colors[key]);
          }
        }
        const head = span('', t('Array'));
        head.append(span('', '●'));
        const disk = span('', t('Disk 1'));
        disk.append(span('', '60%'));
        preview.append(head, disk, span('', ''));
      }
      button.append(preview, span('', option.label));
      if (uploaded) button.append(span('cc-font-tag', t('Uploaded')));
      onClick(button, () => {
        if (!galleryLocked(select) && select.contains(option) && !option.disabled) {
          select.value = option.value;
          select.dispatchEvent(new Event('change', {bubbles:true}));
        }
        gallery.close();
      });
      if (artwork) collection.add(button, preview, option);
      else grid.append(button);
    }
    gallery.showModal();
    grid.scrollTop = 0;
    const current = grid.querySelector('[aria-pressed=true]');
    const firstUpload = grid.querySelector('.cc-font-tag')?.parentElement;
    // Keep the beginning of a long library visible on first open.
    (firstUpload && !current?.querySelector('.cc-font-tag') ? firstUpload : current)?.focus();
  }
  const requested = new WeakSet();
  async function poster(preview, key, isLogin, width = 640, height = isLogin ? 360 : 160) {
    if (requested.has(preview)) return;
    requested.add(preview);
    // Decode only when the gallery is opened. Drawing a single frame keeps
    // every thumbnail still even for SVG login files with embedded animation.
    const image = new Image();
    /* CC_COMBINED_ONLY */
    if (isLogin && !form.ccLoginAsset) { preview.textContent = '▧'; return; }
    const path = 'assets/login-' + key + '.svg';
    /* CC_END_COMBINED */
    const isLayered = !isLogin && ['dial','orbit','reactor','relay','horizon'].includes(key);
    const subject = isLayered ? new Image() : null;
    if (offline) {
      const parts = /* CC_COMBINED_ONLY */ isLogin ? [form.ccLoginAssets?.[path]] : /* CC_END_COMBINED */ form.ccHeaderAssets?.[key]?.match(/<svg\b[\s\S]*?<\/svg>/g);
      if (!parts?.[0]) { preview.textContent = '▧'; return; }
      image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(parts[0]);
      if (subject) subject.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(parts[1]);
    } else {
      const file = key === 'tower' ? 'signal-tower' : key + '-wide';
      image.src = /* CC_COMBINED_ONLY */ isLogin ? form.ccLoginAsset(path) : /* CC_END_COMBINED */ '/plugins/crimson-core/assets/' + file + '.svg';
      if (subject) subject.src = '/plugins/crimson-core/assets/' + key + '.svg';
    }
    try {
      await Promise.all([image.decode(), subject?.decode()]);
      if (!gallery.open || !preview.isConnected) return;
      const canvas = create('canvas');
      canvas.width = width;
      canvas.height = height;
      const context = canvas.getContext('2d');
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      if (subject) {
        const width = Math.min(canvas.width, canvas.height * subject.naturalWidth / subject.naturalHeight);
        context.drawImage(subject, (canvas.width-width)/2, 0, width, canvas.height);
      }
      preview.append(canvas);
    } catch { preview.textContent = '▧'; }
  }
  // Scene keys are the shared identity of a header and its companion login.
  // Keep this catalog in the deferred picker so ordinary pages pay no cost.
  const scenes = {
    tower: ['Signature', 'A transmission tower above a mountain lake.'],
    dial: ['Signature', 'Telemetry rings trace a signal around the dial.'],
    relay: ['Space', 'Radio dishes listen for a distant transmission.'],
    reactor: ['Industrial', 'Containment rings surround a suspended energy core.'],
    orbit: ['Space', 'Orbiting moons pass a ringed planet.'],
    horizon: ['Cyberpunk', 'A striped sun sinks into a distant horizon.'],
    storm: ['Atmospheric', 'Rain sweeps through a coastal storm.'],
    neon: ['Cyberpunk', 'City lights reflect in the rain.'],
    singularity: ['Space', 'A luminous disk bends around a black hole.'],
    ghost: ['Atmospheric', 'A deserted station waits in the fog.'],
    divide: ['Nature', 'Aurora curtains above an icy mountain pass.'],
    iron: ['Industrial', 'Furnaces illuminate a towering steelworks.'],
    grid: ['Cyberpunk', 'A midnight drive on a neon highway.'],
    forest: ['Nature', 'Fireflies light a moonlit forest.'],
    station: ['Space', 'A research station turns above the planet.'],
    stream: ['Abstract', 'Packets of light travel through a network.']
  };
  const favoriteKey = 'crimson-core.gallery.favorites';
  let favorites;
  function getFavorites() {
    if (!favorites) {
      favorites = new Set();
      try {
        const saved = JSON.parse(localStorage.getItem(favoriteKey));
        if (Array.isArray(saved)) for (const key of saved) {
          if (typeof key === 'string' && Object.hasOwn(scenes, key)) favorites.add(key);
        }
      } catch { /* Private windows can still favorite scenes in memory. */ }
    }
    return favorites;
  }
  function catalog(select) {
    const fields = form.elements;
    const login = select.name === 'loginArt';
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    const favorites = getFavorites();
    const records = new Map();
    const bar = span('cc-art-bar', '');
    const empty = span('cc-art-empty', t('No favorites yet. Open a scene comparison to add one.'));
    const inspector = create('div');
    inspector.id = 'cc-art-inspector';
    const heading = one('#cc-gallery-title');
    const title = heading.textContent;
    const listeners = new AbortController();
    const signal = listeners.signal;
    const menu = (label, options) => {
      const item = create('select');
      item.setAttribute('aria-label', label);
      for (const [value, text] of options) item.add(new Option(text, value));
      return item;
    };
    const categories = menu(t('Artwork category'), [
      ['all', t('All scenes')], ['favorites', t('Favorites')],
      ...Array.from(new Set(Object.values(scenes).map(([group]) => group)), group => [group, t(group)])
    ]);
    const hover = makeButton(t('Animate on hover or focus'), t('Animate on hover or focus'));
    hover.setAttribute('aria-pressed', 'false');
    hover.onclick = () => {
      stop();
      hover.setAttribute('aria-pressed', String(hover.getAttribute('aria-pressed') !== 'true'));
    };
    const back = makeButton(t('Back to gallery'), t('Back to gallery'));
    const prev = makeButton('‹', t('Previous scene'));
    const next = makeButton('›', t('Next scene'));
    const star = makeButton('', t('Favorite on this browser'));
    const action = /* CC_COMBINED_ONLY */ login ? t('Use on login screen') : /* CC_END_COMBINED */ t('Use as header');
    const use = makeButton(action, action);
    const status = span('cc-art-note', '');
    status.setAttribute('role','status');
    const frames = {desktop:[1440,810], wide:[2560,1080], phone:[390,844]};
    const size = menu(t('Login preview size'), [['desktop',t('Desktop')],['wide',t('Ultrawide')],['phone',t('Phone')]]);
    const color = menu(t('Artwork colors'), [['palette',t('Current palette')],['original',t('Original colors')]]);
    if (fields.presentation.value === 'original') color.value = 'original';
    const intensity = menu(t('Header motion'), Array.from(fields.intensity.options, option => [option.value, option.label]));
    intensity.value = fields.intensity.value;
    const play = makeButton('', t('Pause motion'));
    const row = span('cc-art-bar', '');
    const controls = span('cc-art-bar', '');
    const landscape = span('cc-art-landscape', '');
    const screen = span('cc-art-screen', '');
    const caption = span('cc-art-note', '');
    caption.setAttribute('aria-live','polite');
    const stage = span('cc-art-stage', '');
    let focus, moving = true, active, timer, resize;
    gallery.dataset.catalog = '';
    grid.before(bar);
    grid.after(empty, inspector);
    bar.append(categories,hover);
    row.append(back,prev,next,star,use);
    controls.append(/* CC_COMBINED_ONLY */ size, /* CC_END_COMBINED */color,intensity,play);
    stage.append(landscape/* CC_COMBINED_ONLY */ ,screen /* CC_END_COMBINED */);
    inspector.append(row,caption,controls,stage,status);
    inspector.hidden = empty.hidden = true;
    function permitted() {
      return !reduced.matches && !fields.reduce.checked;
    }
    function awake() {
      return gallery.open && !document.hidden && permitted() &&
        document.documentElement.style.getPropertyValue('--crimson-core-play') !== 'paused';
    }
    function headerMotion() {
      return fields.animated.checked && fields.opacity.value !== '0' && !!form.ccGalleryScene;
    }
    function stop() {
      clearTimeout(timer);
      resize?.disconnect();
      resize = null;
      // As in scenes.js, release the SVG while its host is still connected.
      for (const layer of gallery.querySelectorAll('.cc-art-frame,.cc-art-frame > .crimson-core-live')) {
        layer.shadowRoot?.replaceChildren();
      }
      active?.remove();
      active = null;
    }
    function refresh() {
      stop();
      hover.disabled = !permitted() || !(login ? form.ccLoginPlan?.(false).enabled : headerMotion());
      if (focus) render();
    }
    function filter() {
      let count = 0;
      for (const [key, record] of records) {
        const visible = categories.value === 'all' || (categories.value === 'favorites' ?
          favorites.has(key) : scenes[key]?.[0] === categories.value);
        record.card.hidden = !visible;
        if (visible) count++;
      }
      empty.hidden = count !== 0;
      grid.hidden = count === 0;
    }
    categories.onchange = () => { stop(); filter(); grid.scrollTop = 0; };
    function updateStar() {
      const saved = favorites.has(focus.key);
      star.textContent = saved ? '★ ' + t('Favorite') : '☆ ' + t('Add favorite');
      star.setAttribute('aria-pressed', String(saved));
      focus.card.toggleAttribute('data-favorite',saved);
    }
    star.onclick = () => {
      if (favorites.has(focus.key)) favorites.delete(focus.key);
      else favorites.add(focus.key);
      updateStar();
      try { localStorage.setItem(favoriteKey, JSON.stringify([...favorites])); }
      catch { status.textContent = t('Browser storage is unavailable.'); }
    };
    function leave() {
      stop();
      const last = focus;
      focus = null;
      landscape.replaceChildren();
      screen.replaceChildren();
      inspector.hidden = true;
      delete gallery.dataset.inspecting;
      heading.textContent = title;
      bar.hidden = false;
      filter();
      (last.card.hidden ? categories : last.inspect).focus();
    }
    back.onclick = leave;
    gallery.addEventListener('cancel', e => {
      if (focus) { e.preventDefault(); leave(); }
    }, {signal});
    function inspect(record) {
      stop();
      const opening = !focus;
      focus = record;
      gallery.dataset.inspecting = '';
      grid.hidden = bar.hidden = true;
      inspector.hidden = false;
      gallery.scrollTop = 0;
      const key = focus.key;
      const names = [fields.art/* CC_COMBINED_ONLY */ , fields.loginArt /* CC_END_COMBINED */].map(list =>
        Array.from(list.options).find(item => item.value === key)?.label || focus.label);
      heading.textContent = [...new Set(names)].join(' / ');
      caption.textContent = t(scenes[key][1]);
      status.textContent = '';
      updateStar();
      render();
      if (opening) back.focus();
    }
    function step(delta) {
      const items = [...records.values()].filter(row => row.inspect && !row.card.hidden);
      inspect(items[(items.indexOf(focus) + delta + items.length) % items.length]);
    }
    prev.onclick = () => step(-1);
    next.onclick = () => step(1);
    use.onclick = () => focus.button.click();
    play.onclick = () => { moving = !moving; render(); };
    for (const control of [/* CC_COMBINED_ONLY */ size, /* CC_END_COMBINED */color,intensity]) control.onchange = render;
    function render() {
      if (!focus) return;
      stop();
      const {key} = focus;
      const original = color.value === 'original';
      const live = moving && awake();
      play.disabled = !permitted() || !(headerMotion()/* CC_COMBINED_ONLY */  || form.ccLoginPlan?.(false).enabled /* CC_END_COMBINED */);
      play.title = play.textContent = moving && !play.disabled ? t('Pause motion') : t('Resume motion');
      play.setAttribute('aria-label', play.title);
      intensity.disabled = !headerMotion() || !permitted();
      const [w,h] = frames[size.value];
      const view = span('cc-art-frame','');
      const band = span('cc-art-frame','');
      landscape.replaceChildren(band);
      screen.replaceChildren(view);
      screen.style.setProperty('--cc-screen-ratio',String(w/h));
      landscape.style.setProperty('--cc-bar-ratio',String(Math.max(w,1440) / 90));
      landscape.toggleAttribute('data-tinted', !original && fields.palette.value !== 'crimson');
      if (live && headerMotion()) {
        form.ccGalleryScene(band,key,intensity.value).catch(() => {
          if (band.isConnected) poster(band,key,false,Math.max(w,1440),90);
        });
      } else poster(band,key,false,Math.max(w,1440),90);
/* CC_COMBINED_ONLY */       renderLogin(view,key,original,live && fields.loginMotion.checked,w,h); /* CC_END_COMBINED */
    }
/* CC_COMBINED_ONLY */
    async function renderLogin(view,key,original,live,w,h) {
      try {
        if (!form.ccGalleryLogin) await form.ccLoadLoginPreview();
        if (!view.isConnected) return;
        const colors = form.ccAppearance?.vars;
        const accent = original ? null : colors?.['scene-accent'] || colors?.accent;
        const panel = create('div');
        panel.className = 'cc-screen';
        const css = await form.ccGalleryLogin(panel,key,accent,live);
        if (!view.isConnected) return;
        const shadow = view.attachShadow({mode:'open'});
        const sheet = create('style');
        sheet.textContent = css;
        const device = create('div');
        device.className = 'cc-device';
        device.append(panel);
        shadow.append(sheet,device);
        device.style.width = w + 'px';
        device.style.height = h + 'px';
        const fit = () => { device.style.transform = 'scale(' + view.clientWidth / w + ')'; };
        fit();
        resize = new ResizeObserver(fit);
        resize.observe(view);
      } catch {
        if (!view.isConnected) return;
        if (view === active) return stop();
        status.textContent = t('Preview unavailable. Reload and check the installed artwork.');
        poster(view,key,true);
      }
    }
/* CC_END_COMBINED */
    function add(button, preview, option) {
      const key = option.value;
      const card = create('div');
      card.className = 'cc-art-card';
      card.append(button);
      grid.append(card);
      const record = {key,card,button,label:option.label};
      records.set(key,record);
      if (!Object.hasOwn(scenes,key)) return;
      const inspectLink = create('a');
      record.inspect = inspectLink;
      inspectLink.href = '#cc-art-inspector';
      inspectLink.textContent = t('Compare');
      inspectLink.setAttribute('aria-label',t('Compare {name}', {name:option.label}));
      inspectLink.onclick = e => { e.preventDefault(); inspect(record); };
      card.toggleAttribute('data-favorite',favorites.has(key));
      card.append(inspectLink);
      button.append(span('cc-art-note',t(scenes[key][1])));
      function start() {
        if (focus) return;
        stop();
        if (hover.getAttribute('aria-pressed') !== 'true' || hover.disabled || !awake()) return;
        timer = setTimeout(() => {
          if (!awake() || focus || !button.isConnected) return;
          active = span('cc-art-frame','');
          preview.append(active);
          timer = setTimeout(stop,6000);
          /* CC_COMBINED_ONLY */ if (login) renderLogin(active,key,true,true,1440,810);
          else /* CC_END_COMBINED */ if (form.ccGalleryScene) form.ccGalleryScene(active,key,fields.intensity.value).catch(() => {});
        },300);
      }
      button.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') start(); });
      button.addEventListener('focus',start);
      function end() { if (!focus) stop(); }
      button.addEventListener('pointerleave',end);
      button.addEventListener('blur',end);
    }
    document.addEventListener('visibilitychange',refresh,{signal});
    document.addEventListener('crimson-core:motion',refresh,{signal});
    /* CC_COMBINED_ONLY */ document.addEventListener('crimson-core:appearance',refresh,{signal}); /* CC_END_COMBINED */
    reduced.addEventListener('change',refresh,{signal});
    refresh();
    return {add, dispose() {
      listeners.abort();
      stop();
      focus = null;
      inspector.remove();
      empty.remove();
      bar.remove();
      grid.hidden = false;
      delete gallery.dataset.catalog;
      delete gallery.dataset.inspecting;
    }};
  }
  return galleryFor;
};
