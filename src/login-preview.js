// Settings only. The real sign-in page receives CSS and one embedded illustration.
(() => {
  'use strict';
  const t = window.crimsonCoreText || (s => s);
  const options = document.getElementById('crimson-core-login-options');
  if (!options) return;
  const form = options.closest('form');
  const fields = form.elements;
  const sample = document.getElementById('crimson-core-sample');
  const view = document.getElementById('crimson-core-login-preview');
  const dialog = document.getElementById('crimson-core-login-dialog');
  const caption = document.getElementById('crimson-core-login-caption');
  if (!form.ccLoginPlan) {
    if (caption) caption.textContent = t('Preview unavailable. Reload and check the installed artwork.');
    return;
  }
  const bundled = null /*OFFLINE_LOGIN*/;
  if (bundled) form.ccLoginAssets = bundled;
  const cache = new Map();
  function asset(file) {
    if (bundled) return bundled[file];
    if (!cache.has(file)) {
      // Keep a small working set, even after touring all the animated scenes.
      if (cache.size >= 5) cache.delete([...cache.keys()].find(key => key !== 'login.css'));
      const request = fetch(form.ccLoginAsset(file), {
        mode: 'same-origin', redirect: 'error'
      }).then(response => {
        if (!response.ok) throw new Error('Missing login artwork');
        return response.text();
      }).then(text => {
        // A truncated response or a sign-in page can arrive with HTTP 200.
        // Reject it before either preview caches an unusable stylesheet.
        if (file === 'login.css' && (!text.includes('/*login-vars*/') ||
            !text.includes('@media all /*login-light*/') || !text.includes('.cc-screen[data-light]') ||
            !text.trimEnd().endsWith('}') || text.split('{').length !== text.split('}').length)) {
          throw new Error('Incomplete login styles');
        }
        return text;
      }).catch(error => {
        if (cache.get(file) === request) cache.delete(file);
        throw error;
      });
      cache.set(file, request);
    }
    return cache.get(file);
  }
  const mix = (a, b, weight) => '#' + [1, 3, 5].map(i => {
    const first = parseInt(a.slice(i, i + 2), 16);
    const last = parseInt(b.slice(i, i + 2), 16);
    return Math.round(first + (last - first) * weight).toString(16).padStart(2, '0');
  }).join('');
  const viewportStyle = css =>
    '.cc-device{position:absolute;inset:0 auto auto 0;container-type:size;transform-origin:0 0;overflow:hidden}' +
    css.replaceAll('@media (max-width:', '@container (max-width:')
      .replaceAll('@media (max-height:', '@container (max-height:')
      .replace('@media (min-width: 2560px), (min-height: 1440px), (min-resolution: 2dppx)',
        '@container (min-width: 2560px) or (min-height: 1440px)')
      .replace(/(\d)s?v([wh])\b/g, '$1cq$2') +
    '@media(min-resolution:2dppx){.cc-screen{--cc-fps-auto:15;--cc-auto-detail:none}}';
  function loginImage(svg, accent, timeline, side) {
    if (!svg.includes('<svg ') || !svg.trimEnd().endsWith('</svg>')) throw new Error('Incomplete login artwork');
    if (accent) {
      const colors = {'#ff4050':accent, '#ffadb0':mix(accent,'#ffffff',.54),
        '#85182e':mix('#100823',accent,.5), '#290c20':mix('#090618',accent,.14)};
      svg = svg.replace(/#ff4050|#ffadb0|#85182e|#290c20/g, value => colors[value]);
    }
    // Match loginCss() for SVG timelines as well as CSS keyframes.
    if (!timeline) svg = svg.replace(/<animate(?:Transform)?\b[^>]*\/>/g, '')
      .replace('</svg>', '<style>*{animation:none!important}</style></svg>');
    if (side === 'right') svg = svg.replace('<svg ', '<svg class="mirrored" ');
    return 'data:image/svg+xml,' + encodeURIComponent(svg);
  }
  const loginLight = () => form.ccLoginLight ?? form.ccAppearance?.light ?? (sample.dataset.crimsonCoreLight === 'on');
  function configureArt(screen, key, accent, motion, plan, uploaded = false) {
    const side = fields.loginLayout.value;
    const {rate} = plan;
    const scene = rate === 'full' ? 'full' : key;
    screen.dataset.artKey = key;
    screen.toggleAttribute('data-light', loginLight());
    const set = (name, value) => screen.style.setProperty('--cc-' + name, value);
    set('flip', !uploaded && side === 'right' ? '-1' : '1');
    set('shade-angle', uploaded && side === 'right' ? '270deg' : '90deg');
    set('accent', accent);
    plan.apply(screen, motion);
    set('fps', 'var(--cc-fps-' + rate + ')');
    set('sky', 'var(--cc-sky-' + scene + ',var(--cc-stars))');
    set('sky-path', motion && plan.particles ? 'var(--cc-path-' + scene + ',cc-login-drift)' : 'none');
    set('dim', fields.loginDim.value + '%');
    return set;
  }
  // The picker shares the login renderer without opening the Login tab or
  // mounting the editor's sample form. No fetched SVG enters the DOM.
  form.ccGalleryLogin = async (screen, key, accent, moving) => {
    const file = 'assets/login-' + key + '.svg';
    const [css, svg] = await Promise.all([asset('login.css'), asset(file)]);
    if (!css) throw new Error('Missing artwork styles');
    const plan = form.ccLoginPlan(false);
    moving = moving && plan.enabled && !matchMedia('(prefers-reduced-motion: reduce)').matches;
    const timeline = moving && plan.rate === 'full';
    configureArt(screen, key, accent || '#ff4050', moving, plan);
    try {
      const image = new Image();
      image.src = loginImage(svg, accent, timeline, fields.loginLayout.value);
      await image.decode();
      screen.style.setProperty('--cc-image', 'url("' + image.src + '")');
      return viewportStyle(css);
    } catch (error) {
      cache.delete(file);
      throw error;
    }
  };
  // Opening Login through the preview menu also opens the disclosure.
  // Keep its shadow tree, observer and listeners off all other settings tabs.
  function initialize() {
    if (!options.open) return;
    options.removeEventListener('toggle', initialize);
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    const gallery = document.getElementById('cc-gallery');
    const shadow = view.attachShadow({mode: 'open'});
    // Deliberately inert sample. Never render a second login form.
    shadow.innerHTML = `<style></style><div class="cc-device"><div class="cc-screen">
      <section id="login">
        <div class="logo"><div class="wordmark">UNRAID</div></div>
        <div class="content">
          <h1>unraid-server</h1><h2>Media server</h2>
          <div class="case"><svg viewBox="0 0 48 48" width="48" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M3 17 12 4h24l9 13v25H3zM3 17h42M3 25h42M3 33h42M9 21h4m-4 8h4m-4 8h4"/></svg></div>
          <div class="form"><span class="cc-field">Username</span><span class="cc-field">Password</span>
            <div class="button">Login</div></div>
          <span class="cc-link">Password recovery</span>
        </div>
      </section></div></div>`;
    // Keep translated copy out of the static login sample markup.
    for (const node of shadow.querySelectorAll('h2,.cc-field,.button,.cc-link')) node.textContent = t(node.textContent);
    const screen = shadow.querySelector('.cc-screen');
    const sheet = shadow.querySelector('style');
    // Scale a real viewport, so mobile rules, crop controls and ultrawide
    // anchors respond to the selected device independently of the editor.
    const device = screen.parentElement;
    const slot = view.parentElement;
    const toolbar = document.createElement('div');
    toolbar.className = 'cc-preview-buttons';
    toolbar.setAttribute('role', 'group');
    toolbar.setAttribute('aria-label', t('Login preview size'));
    toolbar.style.flexWrap = 'wrap';
    slot.before(toolbar);
    function control(label) {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = label;
      button.style.flex = '1 0 auto';
      toolbar.append(button);
      return button;
    }
    function press(button, active) {
      button.setAttribute('aria-pressed', String(active));
      button.style.borderColor = active ? 'var(--crimson-core-accent)' : '';
      button.style.boxShadow = active ? 'inset 0 -2px var(--crimson-core-accent)' : '';
    }
    const sizes = [[t('Desktop'),1440,810], [t('Ultrawide'),2560,1080], [t('Phone'),390,844]];
    const buttons = sizes.map(([label,w,h],i) => {
      const button = control(label);
      button.title = label + ' · ' + w + ' × ' + h;
      button.onclick = () => resize(i);
      return button;
    });
    let selected, available = 0;
    function scale() {
      device.style.transform = 'scale(' + available / sizes[selected][1] + ')';
    }
    function resize(i) {
      const [,w,h] = sizes[i];
      selected = i;
      buttons.forEach((button,index) => press(button,i === index));
      device.style.width = w + 'px';
      device.style.height = h + 'px';
      view.style.aspectRatio = w + '/' + h;
      view.style.marginInline = 'auto';
      view.style.width = w < h ? (dialog.open ? '100%' : 'min(100%, 27vh, 390px)') : '';
      dialog.style.width = w < h ? 'min(96vw, 39vh, 412px)' : '';
      scale();
    }
    resize(0);
    new ResizeObserver(([entry]) => {
      available = entry.contentRect.width;
      scale();
    }).observe(view);
    const artwork = control(t('Artwork only'));
    const panel = screen.querySelector('#login');
    press(artwork, false);
    artwork.onclick = () => {
      const hide = panel.style.visibility !== 'hidden';
      panel.style.visibility = hide ? 'hidden' : '';
      press(artwork, hide);
    };
    const expand = document.getElementById('crimson-core-login-expand');
    expand.addEventListener('click', () => {
      if (dialog.open) return;
      dialog.prepend(view);
      dialog.showModal();
      resize(selected);
    });
    dialog.querySelector('button').addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => {
      slot.append(view);
      resize(selected);
    });

    // Use PHP's exact shuffle on installed servers, including plain HTTP LANs.
    // Only a new, unsaved multi-scene selection needs a browser-side shuffle.
    const rotation = form.querySelector('.cc-rotation').dataset;
    const orders = new Map([['', rotation.defaultOrder.split(',')]]);
    if (rotation.savedOrder) orders.set(fields.rotationList.defaultValue, rotation.savedOrder.split(','));
    let draft, draftOrder, clockTimer, calendarDate;
    function orderFor(list) {
      if (orders.has(list)) return orders.get(list);
      if (!list.includes(',')) return [list];
      if (draft !== list) {
        draft = list;
        draftOrder = null;
        if (globalThis.crypto?.subtle) {
          const encoder = new TextEncoder();
          Promise.all(list.split(',').map(async id => {
            const hash = await crypto.subtle.digest('SHA-256', encoder.encode(list + id));
            return [Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, '0')).join(''), id];
          })).then(rows => {
            if (draft !== list) return;
            draftOrder = rows.sort().map(([,id]) => id);
            render();
          }, () => {}); // Keep the labeled sample if Web Crypto is unavailable.
        }
      }
      return draftOrder;
    }
    function rotatingScene(order, mode) {
      const now = window.ccHoliday?.now() ?? Date.now();
      const interval = mode === 'hour' ? 3600000 : 900000;
      let slot = Math.floor(now / interval);
      if (mode === 'daily') {
        const clock = document.getElementById('crimson-core-start')?.dataset;
        try {
          calendarDate ??= new Intl.DateTimeFormat('en-US', {timeZone:clock?.zone, year:'numeric',month:'numeric',day:'numeric'});
          const date = Object.fromEntries(calendarDate.formatToParts(now).map(p => [p.type,p.value]));
          slot = Date.UTC(+date.year,date.month-1,+date.day) / 86400000;
        } catch {
          slot = Math.floor((now + Number(clock?.utcOffset || 0)) / 86400000);
        }
      }
      if (order.length > 1) {
        const tick = mode === 'daily' ? 60000 : interval;
        clockTimer = setTimeout(render, tick + 10 - now % tick);
      }
      return order[slot % order.length];
    }
    let serial = 0, last, lastRender, decoded, visible = true;
    function clearScene() {
      last = lastRender = null;
      expand.disabled = true;
      delete view.dataset.scene;
      for (const name of ['image', 'sparks', 'upload-move', 'on0','on1','on2','on3','play0','play1','play2','play3','sky-path']) screen.style.removeProperty('--cc-' + name);
    }
    async function render() {
      clearTimeout(clockTimer);
      if (!options.open || document.hidden || view.closest('[hidden]')) {
        if (!lastRender) return;
        ++serial;
        clearScene();
        return;
      }
      const calendar = sample.dataset.crimsonCore || '';
      const holiday = calendar.startsWith('holiday-') && calendar.slice(8);
      const mode = fields.rotation.value;
      const timed = !holiday && fields.rotateLogin.checked && ['daily','hour','quarter'].includes(mode);
      const list = fields.rotationList.value;
      const order = timed && orderFor(list);
      const art = timed ? order ? rotatingScene(order, mode) : list.split(',')[0] : fields.loginArt.value;
      const file = holiday ? 'assets/login-holidays/' + holiday + '.svg' : 'assets/login-' + art + '.svg';
      const side = fields.loginLayout.value;
      const style = fields.loginStyle.value;
      const uploaded = !holiday && art==='upload';
      const plan = form.ccLoginPlan(holiday, uploaded);
      const motion = visible && plan.enabled && !reduced.matches && !gallery.open &&
        document.documentElement.style.getPropertyValue('--crimson-core-play') !== 'paused';
      const {rate} = plan;
      const timeline = motion && rate === 'full';
      const custom = uploaded ? form.ccLoginUrl || (!bundled && !form.dataset.companion && '/plugins/crimson-core/picture.php?slot=login') : '';
      const framing = uploaded ? [custom,fields.zoom.value,fields.imageX.value,fields.imageY.value,
        fields.mobileX.value,fields.mobileY.value,fields.imageTint.checked,fields.imageMove.checked].join('|') : '';
      // The shared resolver supplies the unmodified scene color before light
      // mode adjusts the foreground. A partially updated editor can use CSS.
      const appearance = form.ccAppearance;
      const accent = appearance?.vars['scene-accent'] || appearance?.vars.accent ||
        getComputedStyle(sample).getPropertyValue('--crimson-core-accent').trim() || '#ff4050';
      const event = holiday && document.getElementById('crimson-core-holiday-status')?.dataset.event;
      const inputs = [file, framing, calendar, event, accent, timed && mode, !!order,
        loginLight(), side, style, motion, rate, plan.key, fields.login.checked, fields.loginDim.value].join('/');
      if (inputs === lastRender) return;
      lastRender = inputs;
      const set = configureArt(screen, holiday || art, accent, motion, plan, uploaded);
      set('align', {left:'flex-start',right:'flex-end',center:'center'}[side]);
      set('edge', {glass:'1px',solid:'3px',terminal:'5px'}[style]);
      for (const [key,name] of [['upload-size','zoom'],['upload-x','imageX'],['upload-y','imageY'],['mobile-x','mobileX'],['mobile-y','mobileY']]) {
        if (uploaded) set(key,fields[name].value+'%');
        else screen.style.removeProperty('--cc-'+key);
      }
      set('upload-move',uploaded && fields.imageMove.checked && motion ? 'cc-upload-pan' : 'none');
      set('upload-tint',uploaded && fields.imageTint.checked ? '20%' : '0%');
      set('radius', style === 'terminal' ? '0px' : '18px');
      set('opacity', style === 'glass' ? '86%' : '100%');
      set('font', style === 'terminal' ? 'ui-monospace,monospace' : 'system-ui,sans-serif');
      const message = !fields.login.checked ? t('Preview only. Turn on login styling to apply this design.') :
        holiday ? (event ? t(event) + ' · ' : '') + t('Holiday artwork is active today. Your usual selection is saved.') :
        timed && !order ? t('Sample scene. Save this selection to see the server rotation order.') :
        timed ? fields.rotation.selectedOptions[0].textContent + ' · ' +
          [...fields.loginArt.options].find(item => item.value === art).textContent : t('Sample login screen');
      if (caption.textContent !== message) caption.textContent = message;
      // Uploaded image framing is CSS only. Avoid decoding it again on every drag.
      const tick = holiday === 'countdown' && motion && plan.tick;
      const key = uploaded ? (custom || null) : [file, accent, timeline, tick, side === 'right'].join('/');
      if (key && key === last) return;
      last = key;
      const ticket = ++serial;
      function show(url) {
        set('image', 'url("' + url + '")');
        view.dataset.scene = holiday ? calendar : art;
        expand.disabled = false;
      }
      // Restore only the last successfully decoded built-in scene. A hidden
      // tab still drops its background, and upload URLs never enter this cache.
      if (!uploaded && decoded?.key === key) return show(decoded.url);
      decoded = null;
      expand.disabled = true;
      try {
        let [css, svg] = await Promise.all([asset('login.css'), uploaded ? custom : asset(file)]);
        if (ticket !== serial) return;
        if (!css || !svg) throw new Error('Empty login asset');
        if (!sheet.textContent) sheet.textContent = viewportStyle(css);
        if (tick) svg = svg.replace('<svg ', '<svg data-tick="" ');
        const url = uploaded ? custom : loginImage(svg, holiday ? null : accent, timeline, side);
        // Decode the final image, including palette and timeline edits. A
        // slower previous selection must never publish over a newer one.
        const image = new Image();
        image.src = url;
        await image.decode();
        if (ticket !== serial) return;
        if (!uploaded) decoded = {key, url};
        show(url);
      } catch {
        if (ticket !== serial) return;
        if (!uploaded) cache.delete(file);
        clearScene();
        caption.textContent = t('Preview unavailable. Reload and check the installed artwork.');
      }
    }
    // SVG timelines inside a background image ignore animation-play-state.
    // Use the still scene while covered or offscreen. Track the preview
    // itself so opening and closing the full-size dialog also resumes it.
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(entries => {
        visible = entries.at(-1).isIntersecting;
        render();
      }).observe(view);
    }
    new MutationObserver(render).observe(gallery, {attributes:true, attributeFilter:['open']});
    document.addEventListener('crimson-core:upload',render);
    options.addEventListener('toggle', render);
    reduced.addEventListener('change', render);
    document.addEventListener('crimson-core:appearance', render);
    document.addEventListener('crimson-core:calendar', render);
    document.addEventListener('crimson-core:motion', render);
    document.addEventListener('visibilitychange', render);
    window.addEventListener('hashchange', render);
    render();
  }
  options.addEventListener('toggle', initialize);
  initialize();
})();
