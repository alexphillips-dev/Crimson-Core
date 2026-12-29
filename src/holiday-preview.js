// A temporary view inside the monitor. No draft controls, dates or global
// appearance tokens are changed by browsing holidays.
(() => {
  'use strict';
  const manager = document.getElementById('cc-holiday-manager');
  const tab = manager?.closest('[data-cc-section]');
  const form = manager?.closest('form');
  const monitor = form?.querySelector('.cc-monitor');
  if (!tab || !monitor || monitor.querySelector('#cc-holiday-preview')) return;
  const t = window.crimsonCoreText || (text => text);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const version = document.currentScript?.src.split('?')[1] || 'v=' + encodeURIComponent(manager.dataset.version);
  const node = (tag, name, text) => {
    const el = document.createElement(tag);
    if (name) el.className = 'cc-hp-' + name;
    if (text) el.textContent = text;
    return el;
  };
  const button = (id, label, glyph) => {
    const el = node('button', '', glyph || label);
    el.type = 'button';
    el.dataset.ccHp = id;
    if (glyph) {
      el.title = label;
      el.setAttribute('aria-label', label);
    }
    return el;
  };
  const panel = node('div');
  panel.id = 'cc-holiday-preview';
  panel.hidden = true;
  const heading = node('div', 'heading');
  const title = node('strong');
  title.setAttribute('role', 'status');
  heading.append(node('span','',t('Holiday preview')), title);
  const navigation = node('div', 'tools');
  const prev = button('previous', t('Previous holiday'), '‹');
  const next = button('next', t('Next holiday'), '›');
  const scheduled = button('scheduled', t('Next scheduled'));
  const today = button('today', t('Today'));
  navigation.append(prev, today, scheduled, next);
  const sample = node('div', 'sample');
  const modes = node('div', 'tools');
  const header = button('header', t('Header'));
  const login = button('login', t('Login'));
  const pause = button('pause', t('Pause motion'));
  const replay = button('replay', t('Replay'), '↻');
  modes.append(header, login, pause, replay);
  const frame = node('div', 'frame');
  const image = node('img');
  image.alt = '';
  const card = node('div', 'card');
  // Deliberately inert. Never mount a second sign-in form.
  card.append(node('b','','UNRAID'), node('span','',t('Username')), node('span','',t('Password')), node('b','',t('Login')));
  frame.append(image, card);
  const dashboard = node('div', 'dashboard');
  dashboard.append(node('b','',t('Array')), node('span','',t('Sample data')),
    node('span','',t('Disk 1')), node('strong','','● ' + t('Online')), node('div','meter'));
  const colors = node('div', 'colors');
  colors.append(node('strong','',t('Color palette')));
  const tokens = ['bg','panel','raised','border','accent','soft','text'];
  for (const key of tokens) {
    const swatch = node('span');
    swatch.style.backgroundColor = 'var(--hp-' + key + ')';
    colors.append(swatch);
  }
  const note = node('small');
  note.setAttribute('role','status');
  sample.append(modes, frame, dashboard, colors, note);
  panel.append(heading, navigation, sample);
  monitor.prepend(panel);

  let events = [], date, year, upcoming, current, theme, request, loginImage, playing = true;
  let visible = !('IntersectionObserver' in window);
  const fields = form.elements;
  function motion() {
    if (!current) {
      frame.removeAttribute('data-moving');
      return;
    }
    const allowed = !reduced.matches && !fields.reduce.checked &&
      fields.holidayMotion.value !== 'still' && (card.hidden ? fields.animated.checked : fields.loginMotion.checked);
    const moving = allowed && playing && visible && !document.hidden && !tab.hidden &&
      document.documentElement.style.getPropertyValue('--crimson-core-play') !== 'paused';
    frame.toggleAttribute('data-moving', moving);
    pause.disabled = replay.disabled = !allowed;
    const caption = playing ? t('Pause motion') : t('Resume motion');
    if (pause.textContent !== caption) pause.textContent = caption;
    frame.toggleAttribute('data-no-particles', card.hidden && !fields.particles.checked);
    if (!card.hidden) {
      const side = fields.loginLayout.value;
      if (frame.dataset.side !== side) frame.dataset.side = side;
      const dim = String(1 - Number(fields.loginDim.value) / 100);
      if (image.style.opacity !== dim) image.style.opacity = dim;
    } else {
      delete frame.dataset.side;
      image.style.removeProperty('opacity');
    }
  }
  function fallback() {
    image.hidden = true;
    image.removeAttribute('src');
    note.textContent = t('Artwork unavailable. Showing a sample scene.');
  }
  function draw(svg) {
    // Data images isolate SVG IDs and prevent source markup from entering
    // the settings page. Keep just one moving accent layer over the still.
    image.src = 'data:image/svg+xml,' + encodeURIComponent(svg);
    image.hidden = false;
    note.textContent = t('Preview only. Your settings stay unchanged.');
  }
  image.addEventListener('error', () => { if (image.hasAttribute('src')) fallback(); });
  async function render(showLogin) {
    request?.abort();
    request = null;
    card.hidden = !showLogin;
    dashboard.hidden = showLogin;
    header.setAttribute('aria-pressed', String(!showLogin));
    login.setAttribute('aria-pressed', String(showLogin));
    motion();
    if (!current || !theme) return fallback();
    if (!showLogin) return draw(theme.svg);
    if (loginImage) return draw(loginImage);
    image.hidden = true;
    image.removeAttribute('src');
    const job = request = new AbortController();
    try {
      if (!/^[a-z0-9-]+$/.test(current.art)) throw Error();
      const path = 'assets/login-holidays/' + current.art + '.svg';
      let svg = form.ccLoginAssets?.[path];
      if (!svg && form.getAttribute('action') !== '#settings') {
        const response = await fetch('/plugins/crimson-core/' + path + '?' + version,
          {signal:job.signal, mode:'same-origin', redirect:'error'});
        if (!response.ok) throw Error();
        svg = await response.text();
      }
      if (request !== job) return;
      if (!svg || !svg.includes('<svg ') || !svg.trimEnd().endsWith('</svg>')) throw Error();
      loginImage = svg.replace(/<animate(?:Transform)?\b[^>]*\/>/g, '')
        .replace('</svg>', '<style>*{animation:none!important}</style></svg>');
      draw(loginImage);
    } catch {
      if (request === job) fallback();
    } finally {
      if (request === job) request = null;
    }
  }
  function label() {
    title.textContent = current ? [t(current.name), current.caption + ' ' + year, !current.input.checked && t('Skipped')].filter(Boolean).join(' · ') : t('Today');
  }
  function choose(item) {
    current?.row.removeAttribute('data-previewed');
    current = item;
    current?.row.setAttribute('data-previewed','');
    theme = loginImage = null;
    sample.hidden = !item;
    monitor.classList.toggle('cc-hp-selected', !!item);
    today.setAttribute('aria-pressed', String(!item));
    label();
    if (!item) {
      request?.abort();
      request = null;
      image.removeAttribute('src');
      motion();
      return;
    }
    try { theme = globalThis.ccHoliday.holidayArt(item.art); } catch { /* Artwork may arrive in a later catalog. */ }
    for (const token of tokens) {
      sample.style.setProperty('--hp-' + token, theme?.colors[token] || 'var(--crimson-core-' + token + ')');
    }
    render(!card.hidden);
  }
  function adjacent(direction) {
    const i = events.indexOf(current);
    if (i >= 0) return events[(i + direction + events.length) % events.length];
    if (direction > 0) return events.find(e => e.dateKey >= date) || events[0];
    return events.filter(e => e.dateKey < date).at(-1) || events.at(-1);
  }
  prev.onclick = () => choose(adjacent(-1));
  next.onclick = () => choose(adjacent(1));
  today.onclick = () => choose(null);
  scheduled.onclick = () => choose(upcoming);
  header.onclick = () => render(false);
  login.onclick = () => render(true);
  pause.onclick = () => { playing = !playing; motion(); };
  replay.onclick = () => {
    playing = true;
    motion();
    for (const a of frame.getAnimations({subtree:true})) a.currentTime = 0;
  };
  card.hidden = true;

  let body;
  function sync() {
    panel.hidden = tab.hidden || body?.hidden || !events.length;
    if (panel.hidden || !events.includes(current)) choose(null);
    else label();
    scheduled.disabled = !upcoming;
  }
  document.addEventListener('cc:holiday-list', ({detail}) => {
    if (!body) {
      body = manager.querySelector('.cc-hm-body');
      if (body) new MutationObserver(sync).observe(body, {attributes:true, attributeFilter:['hidden']});
    }
    events = detail.joint ? [...detail.events,detail.joint].sort((a,b)=>a.dateKey-b.dateKey) : detail.events;
    date = detail.today;
    year = detail.year;
    upcoming = detail.upcoming;
    sync();
  });
  document.addEventListener('cc:holiday-preview', ({detail}) => {
    if (tab.hidden || !events.includes(detail)) return;
    choose(detail);
    monitor.scrollTop = 0;
    panel.scrollIntoView({block:'nearest'});
  });
  new MutationObserver(sync).observe(tab, {attributes:true, attributeFilter:['hidden']});
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => {
      visible = entries.at(-1).isIntersecting;
      motion();
    }).observe(frame);
  }
  for (const event of ['visibilitychange','crimson-core:motion','crimson-core:appearance']) {
    document.addEventListener(event, motion);
  }
  reduced.addEventListener('change', motion);
})();
