(() => {
  'use strict';
  // Preserve dynamic English labels even if the separate locale script fails.
  const t = window.crimsonCoreText || ((s, values) => values ? s.replace(/\{(\w+)\}/g, (part, key) => values[key] ?? part) : s);
  const form = document.getElementById('crimson-core-settings');
  if (!form || form.dataset.bound) return;
  form.dataset.bound = '1';
  const one = selector => form.querySelector(selector);
  const all = selector => [...form.querySelectorAll(selector)];
  const create = tag => document.createElement(tag);
  const onClick = (target, fn) => target.addEventListener('click', fn);
  const sample = one('#crimson-core-sample');
  const feedback = one('#crimson-core-feedback');
  const save = one('[value="save"]');
  const discard = one('[type="reset"]');
  const restore = one('[value="restore"]');
  const sessionButton = one('[form="cc-session-form"]');
  const offline = form.getAttribute('action') === '#settings';
  const navChoice = one('#cc-navigation');
  const navError = () => {
    one('#cc-nav-status').textContent = t('Could not load the sidebar. Reload this page to retry.');
  };
  if (navChoice && !navChoice.dataset.bound && document.getElementById('cc-nav-style')) navError();
  // Load on first use. Servers and browsers using Unraid's own layout need no extra requests.
  if (!offline && navChoice) navChoice.addEventListener('change', () => {
    if (navChoice.dataset.bound || navChoice.dataset.pending) return;
    // Recovery pages do not load the controller. Allow reset even there.
    if (navChoice.value === 'native') {
      try { document.cookie = 'cc_nav=; Path=/; Max-Age=0; SameSite=Lax'; } catch {}
      for (const option of navChoice.options) option.defaultSelected = option.value === 'native';
      one('#cc-nav-status').textContent = '';
      return;
    }
    document.getElementById('cc-nav-style')?.remove();
    const sheet = create('link');
    const script = create('script');
    const failed = () => {
      delete navChoice.dataset.pending;
      sheet.remove();
      script.remove();
      navChoice.value = 'native';
      navError();
    };
    navChoice.dataset.pending = '1';
    sheet.id = 'cc-nav-style';
    sheet.rel = 'stylesheet';
    sheet.href = navChoice.dataset.style;
    sheet.onerror = script.onerror = failed;
    script.onload = () => { if (!navChoice.dataset.bound) failed(); };
    script.src = navChoice.dataset.script;
    sheet.onload = () => document.head.append(script);
    document.head.append(sheet);
  });
  const flagNames = ['wordmark', 'compact', 'glow', 'scan', 'motion', 'animated', 'particles'];
  const defaults = JSON.parse(form.dataset.defaults);
  const companion = form.ccCompanion;
  if (form.dataset.companion && !companion) {
    // Never send companion settings to Core if the extension script failed.
    for (const k of Object.keys(JSON.parse(form.dataset.companion).defaults)) delete defaults[k];
    delete form.ccLoginPlan;
    delete form.ccLoginAsset;
    const panel = one('#cc-section-login');
    panel.replaceChildren(panel.firstElementChild, t('Reload settings to restore the appearance editor.'));
    one('#cc-login-monitor')?.remove();
    one('#cc-view option[value=Login]')?.remove();
  }
  const coreOnly = companion?.coreOnly || (cfg => cfg);
  const privateFields = new Set(['paletteName', 'profiles', 'rotationList', 'clockDay', 'clockNight', 'dayProfile', 'nightProfile']);
  const fields = [...form.elements].filter(el => Object.hasOwn(defaults, el.name) && el.type !== 'hidden');
  let busy = false, uploading = false;
  // Presets own several controls in other sections. Keep this dependency in
  // the main editor so it also works when the optional profile UI is missing.
  const tools = one('#cc-profile-tools');
  const rates = JSON.parse(tools.dataset.motionRates);
  const presets = {
    maximum:{animated:true,particles:true,intensity:'dynamic',ambientMotion:true,effects:true,/* CC_COMBINED_ONLY */ loginMotion:true, /* CC_END_COMBINED */motion:true},
    balanced:{animated:true,particles:true,intensity:'subtle',ambientMotion:true,effects:true,/* CC_COMBINED_ONLY */ loginMotion:true, /* CC_END_COMBINED */motion:true},
    light:{animated:false,particles:false,intensity:'subtle',ambientMotion:false,effects:false,/* CC_COMBINED_ONLY */ loginMotion:false, /* CC_END_COMBINED */motion:false,imageMove:false}
  };
  for (const [key, preset] of Object.entries(presets)) preset.motionRate = rates[key];
  const motionFields = Object.keys({...presets.maximum,...presets.light});
  const uploads = JSON.parse(tools.dataset.images);
  const fontRoles = ['font','heading','numbers','code'];
  for (const option of all('[name=font] optgroup option')) uploads[option.value] = option.dataset.revision;
  function available(slot) {
    const revision = uploads[slot];
    if (offline && revision === true) return true;
    return /^[a-f0-9]{64}$/.test(revision) && (!slot.startsWith('font-') || revision.startsWith(slot.slice(5)));
  }
  function missingMedia(patch) {
    // Snapshots include the master login switch. Profiles and imports leave
    // it unchanged, so use the current draft's switch for those previews.
    const loginEnabled = form.elements.login && (patch.login ?? form.elements.login.checked);
    if ((patch.art === 'upload' && !available('header')) ||
        (loginEnabled && patch.loginArt === 'upload' && !available('login'))) {
      if (!form.elements.login) return t('This look needs a stored image. Upload the matching header first.');
      return t('This look needs a stored image. Upload the matching header or login image first.');
    }
    if ((patch.ambient === 'upload' && !available('background')) ||
        fontRoles.some(k => patch[k]?.startsWith('font') && !available(patch[k]))) {
      return t('This look needs a stored background or font. Upload the missing files first.');
    }
    return '';
  }

  for (const id of ['cpu','ram']) {
    const low = form.elements[id+'Warm'], high = form.elements[id+'Hot'];
    for (const input of [low,high]) input?.addEventListener('change', () => {
      if (!input.validity.valid || !Number.isInteger(input.valueAsNumber)) input.value = input.defaultValue;
      if (+low.value >= +high.value) input.value = input === low ? +high.value-1 : +low.value+1;
    });
  }
  function read() {
    const values = {};
    if (paletteName.validity.valid) validName = paletteName.value;
    for (const el of fields) {
      if (el.type === 'radio' && !el.checked) continue;
      values[el.name] = el === paletteName ? validName : el.type === 'checkbox' ? el.checked : typeof defaults[el.name] === 'number' ? Number(el.value) : el.value;
    }
    return values;
  }
  const pickers = new Map();
  const bands = all('.cc-band');
  const editPalette = one('#cc-edit-palette');
  const paletteLabel = one('#cc-palette-label');
  const paletteName = form.elements.paletteName;
  const deviceFont = form.elements.deviceFont;
  let checkedFamily, fontTimer;
  const hint = one('#cc-device-note');
  function checkFamily(family) {
    if (checkedFamily === family) return;
    checkedFamily = family;
    clearTimeout(fontTimer);
    hint.textContent = '';
    if (!family) return;
    if (!deviceFont.validity.valid) {
      hint.textContent = t('Enter one font family without quotes or commas.');
      return;
    }
    // Only probe the name entered here. Never enumerate installed fonts or register a test face.
    fontTimer = setTimeout(async () => {
      let found = false;
      try {
        await new FontFace('CC Device Preview', 'local("' + family + '")').load();
        found = true;
      } catch {}
      if (checkedFamily === family) hint.textContent = found ? t('Font available on this device.') :
        t('Could not verify this font. The system font is the fallback.');
    }, 300);
  }
  let validName = paletteName.value;
  paletteName.addEventListener('blur', () => {
    if (!paletteName.validity.valid) {
      paletteName.value = validName;
      update();
    }
  });
  const demoName = document.querySelector('#demo-palette option[value=named]');
  editPalette.onclick = () => {
    apply({palette:'named'});
    paletteName.select();
  };
  for (const color of all('.crimson-core-picker [type=color]')) {
    const hex = color.nextElementSibling;
    pickers.set(hex, color);
    hex.onblur = () => {
      hex.removeAttribute('aria-invalid');
      hex.value = color.value;
    };
  }
  one('.cc-swatches').addEventListener('keydown', e => {
    if (!e.target.closest('.cc-band')) return;
    if (e.key === 'Enter' && e.target.type === 'text' && !e.isComposing) {
      e.preventDefault();
      e.target.blur();
    }
  });
  function updatePalette(cfg) {
    const selected = cfg.palette === 'named';
    editPalette.hidden = selected;
    for (const box of bands) box.hidden = !selected;
    const name = cfg.paletteName === defaults.paletteName ? t('My palette') : cfg.paletteName;
    if (!selected) paletteName.value = validName;
    if (paletteLabel.textContent !== name) {
      paletteLabel.textContent = name;
      if (demoName) demoName.textContent = name;
    }
    const swatch = paletteLabel.parentElement.style;
    for (const role of ['Border','Accent','Soft']) {
      const key = 'palette' + role;
      const property = '--crimson-core-' + role.toLowerCase();
      if (swatch.getPropertyValue(property) !== cfg[key]) swatch.setProperty(property, cfg[key]);
    }
  }
  let initial = JSON.stringify(read());

  const ranges = fields.filter(el => el.type === 'range');
  let pending = 0, previous, previousJSON;
  function update() {
    if (pending) cancelAnimationFrame(pending);
    pending = 0;
    const cfg = read();
    for (const range of ranges) {
      if (previous?.[range.name] !== cfg[range.name]) {
        range.nextElementSibling.value = range.value + '%';
        numeric.get(range).value = range.value;
      }
    }
    const root = document.documentElement;
    const cards = cfg.integration && (cfg.linkca || cfg.linkmodern) ? cfg.apps : 'native';
    if (sample.dataset.ccApps !== cards) sample.dataset.ccApps = cards;
    const targets = [form, sample];
    if (root.hasAttribute('data-crimson-core')) targets.push(root);
    // The calendar owns the effective art and palette, even during unsaved
    // edits. Keep the form values available for its midnight restoration.
    for (const [name, value] of Object.entries(cfg)) {
      // Restore all attributes after comparison/reset. Integration also owns
      // the Apps attribute, even when the selected card style did not change.
      // The standalone demo also activates the theme from outside this editor.
      if (!offline && previous?.[name] === value && !(name === 'apps' && previous.integration !== cfg.integration)) continue;
      if (privateFields.has(name) || name.startsWith('login') || ['palette','art','enabled','integration','holidays'].includes(name)) continue;
      const key = 'crimsonCore' + name[0].toUpperCase() + name.slice(1);
      for (const target of targets) {
        if (flagNames.includes(name)) {
          target.toggleAttribute('data-crimson-core-' + name, value);
        } else if (target === root && name === 'apps' && !cfg.integration) {
          if (key in target.dataset) delete target.dataset[key];
        } else if (target.dataset[key] !== String(value)) {
          target.dataset[key] = value;
        }
      }
    }
    // Keep preview effects independent of the native comparison and disabled theme.
    for (const key of ['crimsonCoreAmbient', 'crimsonCoreAmbientOpacity', 'crimsonCoreAmbientMotion',
                       'crimsonCoreMotionRate', 'crimsonCoreReduce', 'crimsonCoreContrast']) {
      if (background.dataset[key] !== form.dataset[key]) background.dataset[key] = form.dataset[key];
    }
    const pattern = form.elements.ambient.selectedOptions[0].label;
    const caption = cfg.contrast ? t('High contrast hides background effects.') :
      ['off', 'oled'].includes(cfg.ambient) ? pattern :
      cfg.ambient === 'upload' ? t('{pattern} · {opacity}% opacity', {pattern, opacity:cfg.ambientOpacity}) :
      t('{pattern} · {opacity}% opacity · {scale}% scale', {pattern, opacity:cfg.ambientOpacity, scale:cfg.ambientScale});
    if (backgroundCaption.textContent !== caption) {
      backgroundCaption.textContent = caption;
      background.setAttribute('aria-label', caption);
    }
    const serialized = JSON.stringify(cfg);
    if (!previous || previousJSON !== serialized) {
      previous = cfg;
      previousJSON = serialized;
      document.dispatchEvent(new Event('crimson-core:appearance'));
      updateEditor(cfg);
    }
    // Reapplying defaults after Preview native layout is also an edit.
    const changed = initial !== serialized || (offline && cfg.enabled !== (comparing || root.hasAttribute('data-crimson-core')));
    unsaved = changed;
    const tooLarge = serialized.length * 3 >= tools.dataset.limit &&
      new TextEncoder().encode(companion ? JSON.stringify(coreOnly(cfg)) : serialized).length + Number(cfg.enabled) > tools.dataset.limit;
    const disabled = busy || uploading || !changed;
    if (sessionButton) sessionButton.disabled = busy || uploading || changed;
    if (save.disabled !== (disabled || tooLarge)) save.disabled = disabled || tooLarge;
    if (discard.disabled !== disabled) discard.disabled = disabled;
    if (restore.disabled !== (busy || uploading)) restore.disabled = busy || uploading;
    feedback.removeAttribute('data-error');
    if (tooLarge && !busy && !uploading) {
      feedback.dataset.error = 'true';
      feedback.textContent = t('Settings exceed the storage limit. Remove a profile or reduce holiday selections.');
      return;
    }
    const message = busy ? t('Saving…') : uploading ? (form.classList.contains('cc-font-uploading') ? t('Updating font…') : t('Updating image…')) : changed ? t('Unsaved changes') : t('No changes');
    if (feedback.textContent !== message) feedback.textContent = message;
  }
  form.addEventListener('crimson-core:upload-busy', event => {
    uploading = event.detail === true;
    setDisabled(galleries.get(form.elements.font), galleryLocked(form.elements.font));
    update();
  });
  function queuePreview() {
    if (!pending) pending = requestAnimationFrame(update);
  }
  form.addEventListener('input', ({target}) => {
    if (target.type === 'range' || target.type === 'time' || target.type === 'number') return queuePreview();
    if (target === paletteName || target === deviceFont) return update();
    const picker = pickers.get(target) || target;
    if (!picker.closest('.crimson-core-picker') || picker.type !== 'color') return;
    const hex = picker.nextElementSibling;
    if (target === hex) {
      if (!/^#?(?:[a-f0-9]{3}){1,2}$/i.test(hex.value)) {
        hex.setAttribute('aria-invalid','true');
        return;
      }
      hex.removeAttribute('aria-invalid');
      const digits = hex.value.replace('#', '');
      picker.value = '#' + (digits.length === 3 ? digits.replace(/./g, '$&$&') : digits);
    } else hex.value = picker.value;
    form.elements.palette.value = picker.name === 'custom' ? 'custom' : 'named';
    if (target === hex) update();
    else queuePreview();
  });
  form.addEventListener('change', ({target}) => {
    if (target !== form && !fields.includes(target) && !pickers.has(target)) return;
    if (target === form.elements.apps && view.value !== 'Apps') selectView('Apps');
    if (target === form.elements.performance && presets[target.value]) {
      apply({performance:target.value}, 'reset');
      return;
    }
    if (motionFields.includes(target.name)) form.elements.performance.value = 'custom';
    // Programmatic edits (including removing a scheduled profile) dispatch
    // change on the form. Keep disabled hours valid before taking a snapshot.
    for (const [mode, start, end] of clocks) {
      if ((target !== form && target !== mode) || mode.value === 'time') continue;
      if (!start.value) start.value = start.defaultValue;
      if (!end.value) end.value = end.defaultValue;
    }
    update();
    remember();
  });
  form.addEventListener('reset', event => {
    if (uploading || busy) return event.preventDefault();
    if (pending) cancelAnimationFrame(pending);
    pending = 0;
    setTimeout(() => {
      if (comparing) compare();
      for (const hex of pickers.keys()) hex.removeAttribute('aria-invalid');
      search.value = '';
      selectView(loginMonitor && selected === 'login' ? 'Login' : 'Dashboard');
      filterSections();
      // A native reset also clears the dynamically created number inputs.
      // Repaint every linked value, even when its slider didn't change.
      previous = null;
      update();
      resetHistory();
    }, 0);
  });

  // Section navigation leaves every setting mounted so native form state,
  // accessibility labels and third-party sections all use the same inputs.
  const integrationOptions = one('#cc-integration-options');
  let syncPlugins, filterPlugins;
  const editor = one('.cc-editor');
  const search = one('.cc-search input');
  const jump = one('#cc-jump');
  const navigation = all('[data-cc-go]');
  const sections = new Map(all('[data-cc-section]').map(el => [el.dataset.ccSection, el]));
  const login = one('#crimson-core-login-options');
  const loginMonitor = one('#cc-login-monitor');
  // A manual install always requires a separate action in Plugin Manager.
  // Copy with a user gesture, falling back to a selection on plain HTTP.
  const address = one('#cc-companion-url');
  if (address) {
    address.onclick = () => address.select();
    onClick(one('#cc-copy-companion'), async () => {
      const result = one('#cc-copy-result');
      try {
        await navigator.clipboard.writeText(address.value);
        result.textContent = t('URL copied.');
      } catch {
        address.focus();
        address.select();
        result.textContent = t('URL selected. Use your device’s Copy command.');
      }
    });
  }
  const view = one('#cc-view');
  const backgroundMonitor = one('#cc-background-monitor');
  const background = one('#cc-background-renderer');
  const backgroundDialog = one('#cc-background-dialog');
  const backgroundCaption = one('#cc-background-caption');
  let beforeBackground;
  onClick(one('#cc-background-expand'), () => {
    backgroundDialog.append(background);
    backgroundDialog.showModal();
  });
  onClick(backgroundDialog.querySelector('button'), () => backgroundDialog.close());
  backgroundDialog.addEventListener('close', () => one('#cc-background-slot').append(background));
  const root = document.documentElement;
  const compareButton = one('#cc-compare');
  const undo = one('#cc-undo'), redo = one('#cc-redo');
  let comparing = false;
  let unsaved = false;
  const lastSection = 'crimson-core:section';

  const categories = [...jump.options];
  const keywords = new Map();
  const labels = new Map();
  let selected = 'overview';
  let beforeSearch;
  const normalize = value => value.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/\s+/g, ' ').trim();
  const englishLabels = el => form.lang === 'en' ? '' : [el, ...el.querySelectorAll('[data-cc-english]')]
    .map(node => node.dataset.ccEnglish).filter(Boolean).join('|');
  function indexSections() {
    for (const [id, el] of sections) {
      // A shortcut describes its destination, not an Overview setting.
      let text = el.textContent;
      if (id === 'overview') text = text.replace(el.querySelector('.cc-shortcuts').textContent, '');
      if (id === 'colors') text += ' palette ' + one('.cc-swatches').textContent + ' ' +
        (one('#cc-colors')?.dataset.keywords || '');
      // Keep English control names from support guides searchable in every language.
      const english = englishLabels(el);
      if (id === 'profiles') text += ' ' + (one('#cc-presets')?.dataset.keywords || '');
      keywords.set(id, normalize(text + ' ' + english));
      labels.set(id, new Set([...el.querySelectorAll('strong,summary,legend')].map(node => node.textContent)
        .concat(english.split('|')).map(normalize)));
    }
  }

  // Keep successful and in-flight dependencies. Only failed assets are
  // removed, so reopening the tab retries them without rebinding listeners.
  function sectionAsset(host, key, style=false) {
    const id = key === 'festivals' ? 'cc-festival-art' : 'cc-hm-' + key;
    if (document.getElementById(id) || (key === 'festivals' && globalThis.ccPanorama)) return;
    const el = create(style ? 'link' : 'script');
    el.id = id;
    if (style) { el.rel = 'stylesheet'; el.href = host.dataset[key]; }
    else { el.async = false; el.src = host.dataset[key]; }
    el.onerror = () => {
      el.remove();
      if (key === 'script' && !host.dataset.bound) host.textContent = t('Reload settings to restore the appearance editor.');
    };
    document.head.append(el);
  }
  function deviceStyles() {
    const h = one('#cc-temps');
    if (!offline && h?.dataset.thermal) {
      sectionAsset(h,'thermalCss',true);
      sectionAsset(h,'thermal');
    }
    return h;
  }
  // Keep all draft inputs mounted. Only the selected panel participates in
  // layout and keyboard navigation, regardless of how many tabs match a search.
  function showSection(id) {
    for (const tab of navigation) {
      const active = tab.dataset.ccGo === id;
      if (tab.getAttribute('aria-selected') === String(active)) continue;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      sections.get(tab.dataset.ccGo).hidden = !active;
    }
    if (jump.value !== id) jump.value = id;
    jump.toggleAttribute('disabled', !id);
    if (id === 'colors') deviceStyles();
    if (id === 'holidays') {
      const host = one('#cc-holiday-manager');
      if (host?.dataset.script) {
        for (const key of ['css','style']) sectionAsset(host, key, true);
        for (const key of ['festivals','preview','script']) sectionAsset(host, key);
      }
    }
    sections.get(id)?.dispatchEvent(new Event('crimson-core:section'));
    one('#cc-no-results').toggleAttribute('hidden', !!id);
    editor.scrollTop = 0;
    if (id === 'background' && view.value !== 'Background') {
      beforeBackground = view.value === 'Login' ? 'Dashboard' : view.value;
      selectView('Background');
      backgroundMonitor.closest('.cc-monitor').scrollTop = 0;
    } else if (id !== 'background' && beforeBackground) {
      if (view.value === 'Background') selectView(beforeBackground);
      beforeBackground = null;
    }
    if (id === 'login' && login) {
      if (loginMonitor) selectView('Login');
      else login.open = true;
    }
    if (id === 'integrations' && integrationOptions) {
      if (!syncPlugins) bindPlugins();
      syncPlugins(read());
    }
    if (id === 'advanced') {
      const health = one('[data-health-src]');
      if (health && !health.dataset.loading) {
        health.dataset.loading = '1';
        const script = create('script');
        script.src = health.dataset.healthSrc;
        script.onload = () => { health.inert = false; };
        script.onerror = () => {
          delete health.dataset.loading;
          health.querySelector('#crimson-core-health-message').textContent =
            t('Diagnostics could not load. Reopen Advanced to retry.');
        };
        document.head.append(script);
      }
    }
    if (view.value === 'Login' && ['header','effects','layout'].includes(id)) selectView('Dashboard');
  }
  function goTo(id) {
    if (!sections.has(id)) return;
    selected = id;
    if (beforeSearch) {
      // Keep the matching disclosure open when following a search result.
      for (const detail of sections.get(id).querySelectorAll('details[open]')) beforeSearch.add(detail);
      search.value = '';
      filterSections();
    } else showSection(id);
    try { sessionStorage.setItem(lastSection, id); } catch { /* Storage may be disabled. */ }
  }
  for (const tab of navigation) {
    onClick(tab, () => goTo(tab.dataset.ccGo));
    tab.addEventListener('keydown', event => {
      const visible = navigation.filter(item => !item.hidden);
      const i = visible.indexOf(tab);
      const next = {ArrowDown:(i + 1) % visible.length, ArrowUp:(i + visible.length - 1) % visible.length,
                    Home:0, End:visible.length - 1}[event.key];
      if (next === undefined) return;
      event.preventDefault();
      const target = visible[next];
      if (beforeSearch) showSection(target.dataset.ccGo);
      else goTo(target.dataset.ccGo);
      target.focus();
    });
  }
  for (const link of all('[data-cc-link]')) {
    onClick(link, () => {
      goTo(link.dataset.ccLink);
      const heading = sections.get(selected).querySelector('[role=heading]');
      heading.focus({preventScroll:true});
      // On phones the whole page scrolls and a lower shortcut can leave
      // the new heading above the sticky category picker.
      const nav = one('.cc-navigation');
      // Some Unraid layouts let the picker scroll offscreen with the page.
      const top = getComputedStyle(nav).position === 'sticky' ? Math.max(0, nav.getBoundingClientRect().bottom) : 0;
      if (heading.getBoundingClientRect().top < top) {
        heading.scrollIntoView({block:'start'});
      }
    });
  }
  jump.addEventListener('change', () => goTo(jump.value));

  // Filters change visibility only. Drafts, undo and save still see every switch.
  function bindPlugins() {
    const groups = all('#cc-integration-options details[data-cc-group]');
    const filters = all('#cc-integration-options [data-cc-filter]');
    const rows = all('#cc-integration-options [data-cc-plugin]');
    const installed = rows.filter(row => row.hasAttribute('data-cc-installed')).map(row => row.dataset.ccPlugin);
    const keys = rows.map(row => row.dataset.ccPlugin);
    const patch = Object.fromEntries(keys.map(key => [key, defaults[key]]));
    const count = one('#cc-plugins-enabled');
    const enable = one('#cc-enable-installed');
    const reset = one('#cc-reset-plugins');
    onClick(enable, () => apply(Object.fromEntries(installed.map(key => [key, true]))));
    onClick(reset, () => apply(patch));
    syncPlugins = cfg => {
      const enabled = installed.filter(key => cfg[key]).length;
      const total = String(cfg.integration ? enabled : 0);
      if (count.textContent !== total) count.textContent = total;
      setDisabled(enable, enabled === installed.length);
      setDisabled(reset, !keys.some(key => cfg[key] !== defaults[key]));
    };
    const storageKey = 'crimson-core:integration-groups';
    let saved = {};
    try { saved = JSON.parse(localStorage.getItem(storageKey)) || {}; } catch {}
    const state = {};
    for (const group of groups) {
      const name = group.dataset.ccGroup;
      if (typeof saved[name] === 'boolean') {
        state[name] = saved[name];
        if (beforeSearch) {
          if (saved[name]) beforeSearch.add(group);
          else beforeSearch.delete(group);
        } else group.open = saved[name];
      }
      group.addEventListener('toggle', () => {
        if (beforeSearch || state[name] === group.open) return;
        state[name] = group.open;
        try { localStorage.setItem(storageKey, JSON.stringify(state)); } catch {}
      });
    }
    filterPlugins = mode => {
      for (const button of filters) button.setAttribute('aria-pressed', String(button.dataset.ccFilter === mode));
      for (const row of rows) row.hidden = mode !== 'all' && !row.hasAttribute('data-cc-' + mode);
      let visible = 0;
      for (const group of groups) {
        const size = group.querySelectorAll('[data-cc-plugin]:not([hidden])').length;
        group.hidden = !size;
        group.querySelector('summary span').textContent = size;
        visible += size;
      }
      for (const note of all('[data-cc-empty]')) note.hidden = visible > 0 || mode !== note.dataset.ccEmpty;
    };
    for (const button of filters) onClick(button, () => filterPlugins(button.dataset.ccFilter));
  }

  function filterSections() {
    const q = normalize(search.value);
    if (q && !beforeSearch) {
      // A previous Installed filter must not hide a global settings match.
      filterPlugins?.('all');
      // Index only when searching, after lazy tools and custom profile names
      // have had a chance to appear. Reuse the index as the user types.
      indexSections();
      beforeSearch = new Set(all('details[open]'));
    }
    const matches = categories.filter(option => !q || keywords.get(option.value).includes(q));
    for (const tab of navigation) tab.toggleAttribute('hidden', !!q && !keywords.get(tab.dataset.ccGo).includes(q));
    // Native pickers can display hidden options. Only rebuild when the set
    // changes, even if several keystrokes refine the same results.
    if (jump.options.length !== matches.length || matches.some((option, i) => jump.options[i] !== option)) {
      jump.replaceChildren(...matches);
    }
    for (const detail of all('.cc-editor details')) {
      // The login disclosure also controls the independent preview.
      if (detail === login) continue;
      if (q) detail.toggleAttribute('open', normalize(detail.textContent + ' ' + englishLabels(detail)).includes(q));
      else if (beforeSearch) detail.toggleAttribute('open', beforeSearch.has(detail));
    }
    if (!q) beforeSearch = null;
    // Prefer the control itself over incidental matches in another tab's help.
    const exact = q && matches.find(option => labels.get(option.value).has(q));
    showSection(q ? (exact || matches[0])?.value || '' : selected);
  }
  search.addEventListener('input', filterSections);
  search.addEventListener('keydown', e => {
    if (e.key === 'Escape' && search.value) {
      e.preventDefault();
      search.value = '';
      filterSections();
    } else if (e.key === 'Enter') {
      e.preventDefault();
      sections.get(jump.value)?.querySelector('[role=heading]').focus({preventScroll:true});
    }
  });
  // If a native constraint fails, expose that field before the browser focuses it.
  form.addEventListener('invalid', e => {
    const panel = e.target.closest('[data-cc-section]');
    if (panel) goTo(panel.dataset.ccSection);
    const details = e.target.closest('details');
    if (details) details.open = true;
  }, true);
  try {
    const url = new URL(location.href);
    if (!offline && url.searchParams.get('section') === 'login') {
      selected = 'login';
      sessionStorage.setItem(lastSection, selected);
      url.searchParams.delete('section');
      window.history.replaceState(window.history.state, '', url);
    } else {
      const id = sessionStorage.getItem(lastSection);
      if (sections.has(id)) selected = id;
    }
  } catch { /* Storage may be disabled. */ }

  function clearWebGuiTheme() {
    root.removeAttribute('data-crimson-core');
    root.removeAttribute('data-crimson-core-light');
  }
  // The native comparison belongs only to this tab. Keep the sample and
  // controls bound to the draft so the exit action always stays available.
  function setComparing(active) {
    comparing = active;
    form.toggleAttribute('data-cc-comparing', comparing);
    compareButton.setAttribute('aria-pressed', String(comparing));
    compareButton.textContent = comparing ? t('Return to theme') : t('Compare with Unraid');
  }
  function compare() {
    if (busy) return;
    if (!comparing && !root.hasAttribute('data-crimson-core')) return;
    setComparing(!comparing);
    if (comparing) {
      clearWebGuiTheme();
    } else if (!form.elements.enabled.disabled) {
      root.dataset.crimsonCore = sample.dataset.crimsonCore;
      previous = null;
      update();
    }
  }
  onClick(compareButton, compare);
  document.addEventListener('keydown', e => {
    if (comparing && !e.defaultPrevented && e.key === 'Escape' && !one('dialog[open]')) compare();
  });
  if (!offline) {
    window.addEventListener('beforeunload', e => {
      if (!unsaved && !uploading) return;
      e.preventDefault();
      e.returnValue = true;
    });
  } else {
    window.addEventListener('hashchange', () => {
      if (comparing) compare();
      compareButton.disabled = !root.hasAttribute('data-crimson-core');
    });
  }

  // Only mount one sample. The existing login preview remains a separate
  // inert shadow tree that loads its artwork on demand.
  const originalSample = Array.from(sample.children).slice(1);
  const resources = all('.cc-resource');
  const review = one('#cc-review');
  function compareDraft() {
    if (!review?.open) return;
    if (window.ccReview) return window.ccReview(form, JSON.parse(initial), read());
    if (offline || document.getElementById('cc-hm-review')) return;
    sectionAsset(review, 'review');
    const script = document.getElementById('cc-hm-review');
    script.onload = compareDraft;
    script.addEventListener('error', () => one('#cc-review-list').textContent = t('Close and reopen to retry.'));
  }
  review?.addEventListener('toggle', compareDraft);
  const displays = {
    Apps: [['Media tools','Running','Actions','Organize and stream your media.'],
           ['File browser','Update','Update','Browse files on your array.']],
    Settings: [['Display settings','Dark'], ['Notifications','Enabled'], ['Scheduler','02:00']],
    Notifications: [['Array started','Online'], ['Parity check','Completed'], ['Drive temperature','Check']]
  };
  const span = (kind, text) => {
    const el = create('span');
    el.className = kind;
    el.textContent = text;
    return el;
  };
  // Keep the catalog stylesheet and store scripts off Settings. Only the
  // Apps view and picker need these inert, localized sample cards.
  function appCard([name, state, action, description]) {
    if (!offline && view.dataset.style && !document.getElementById('cc-apps-preview')) {
      const sheet = Object.assign(create('link'), {id:'cc-apps-preview', rel:'stylesheet', href:view.dataset.style});
      sheet.onerror = () => sheet.remove();
      document.head.append(sheet);
    }
    const card = span('cc-demoapp', '');
    card.dataset.state = state;
    const icon = span('cc-demo-icon', state === 'Running' ? '▶' : '▤');
    icon.setAttribute('aria-hidden','true');
    const footer = span('cc-demo-footer','');
    footer.append(span('',state === 'Update' ? t('Plugin') : 'Docker'), span('',t('Details')), span('',t(action)));
    card.append(icon, span('cc-demo-title',t(name)), span('cc-demo-repo','Crimson Core'),
                span('cc-demo-status', t(state)), span('cc-demo-copy',t(description)), footer);
    return card;
  }
  // The offline demo embeds the renderer. Installed pages load it once on
  // demand and let the user retry a failed request by reopening the preview.
  let loginReady;
  if (loginMonitor) form.ccLoadLoginPreview = loadLoginPreview;
  function loadLoginPreview() {
    if (!login.dataset.previewSrc || login.dataset.loading) return loginReady;
    login.dataset.loading = '1';
    const caption = one('#crimson-core-login-caption');
    caption.textContent = t('Loading login preview…');
    one('#crimson-core-login-expand').disabled = true;
    const script = create('script');
    script.src = login.dataset.previewSrc;
    loginReady = new Promise(resolve => {
      script.onload = () => resolve(true);
      script.onerror = () => {
        script.remove();
        delete login.dataset.loading;
        caption.textContent = t('Preview could not load. Close and reopen the login preview to retry.');
        resolve(false);
      };
    });
    document.head.append(script);
    return loginReady;
  }
  function selectView(name) {
    const showLogin = name === 'Login' && !!loginMonitor;
    view.value = name;
    if (loginMonitor) loginMonitor.hidden = !showLogin;
    backgroundMonitor.hidden = name !== 'Background';
    sample.hidden = showLogin || !backgroundMonitor.hidden;
    if (showLogin) {
      login.open = true;
      loadLoginPreview();
      return;
    }
    if (loginMonitor && login.open) login.open = false;
    if (!backgroundMonitor.hidden) return;
    for (const child of [...sample.children].slice(1)) child.remove();
    sample.dataset.preview = name;
    if (name === 'Dashboard') {
      sample.append(...originalSample);
      return;
    }
    const title = originalSample[0].cloneNode(true);
    title.firstElementChild.textContent = view.selectedOptions[0].label;
    sample.append(title);
    const template = one('#cc-example-' + name);
    if (template) return sample.append(template.content.cloneNode(true));
    if (name === 'Main') {
      sample.append(span('cc-drives', t('Disk 1') + ' · XFS · 42 GB / 100 GB'));
      deviceStyles()?.dispatchEvent(new Event('cc-drives'));
      return;
    }
    if (name === 'Apps') {
      const cards = span('cc-demoapps','');
      cards.append(...displays.Apps.map(appCard));
      sample.append(cards);
      return;
    }
    for (const [label, status, value] of displays[name]) {
      const row = create('div');
      row.className = 'crimson-core-sample-row';
      const kind = status === 'Check' ? 'check' : status === 'Online' ? 'ok' : 'neutral';
      row.append(span('', t(label)), span('crimson-core-' + kind, t(status)));
      if (value) row.append(span('', value));
      sample.append(row);
    }
  }
  view.addEventListener('change', () => selectView(view.value));
  login?.addEventListener('toggle', () => {
    if (!loginMonitor) return;
    if (login.open) selectView('Login');
    else if (view.value === 'Login') selectView('Dashboard');
  });

  // Restoring the Background tab needs the initialized preview components.
  showSection(selected);

  // Capture complete changes, never every frame of a range or color drag.
  const history = [JSON.parse(initial)];
  let cursor = 0, stepping = false;
  function refreshHistory() {
    undo.disabled = cursor === 0;
    redo.disabled = cursor === history.length - 1;
  }
  function resetHistory() {
    history.splice(0, history.length, read());
    cursor = 0;
    refreshHistory();
  }
  function remember() {
    if (stepping || busy) return;
    const state = read();
    if (JSON.stringify(state) === JSON.stringify(history[cursor])) return;
    history.splice(cursor + 1, history.length, state);
    if (history.length > 40) history.shift();
    cursor = history.length - 1;
    refreshHistory();
  }
  function resolveEffects(patch, intent) {
    // Replay is exact. A preset selection expands to all its controls. An
    // imported look or recovery snapshot must preserve explicit overrides.
    if (intent === 'history') return patch;
    const preset = presets[patch.performance];
    if (intent === 'reset' && preset) return {...patch, ...preset};
    if (preset) {
      return Object.keys(preset).some(key => Object.hasOwn(patch,key) && patch[key] !== preset[key])
        ? {...patch, performance:'custom'} : patch;
    }
    if (patch.performance || !motionFields.some(key => Object.hasOwn(patch,key))) return patch;
    const current = read();
    return motionFields.some(key => Object.hasOwn(patch,key) && patch[key] !== current[key])
      ? {...patch, performance:'custom'} : patch;
  }
  function apply(patch, intent) {
    if (busy) return;
    patch = resolveEffects(patch, intent);
    for (const el of fields) {
      if (!Object.hasOwn(patch, el.name) || (el.name === 'enabled' && el.disabled)) continue;
      const value = patch[el.name];
      if (el.type === 'checkbox') el.checked = value;
      else if (el.type === 'radio') el.checked = el.value === value;
      else {
        el.value = value;
        // Undo may refer to a font removed from the server after this edit.
        if (el.type === 'select-one' && el.selectedIndex < 0) el.value = defaults[el.name];
      }
    }
    for (const id of ['cpu','ram']) {
      const low=form.elements[id+'Warm'], high=form.elements[id+'Hot'];
      if (low && +low.value >= +high.value) {
        if (Object.hasOwn(patch,low.name)) high.value = +low.value+1;
        else low.value = +high.value-1;
      }
    }
    for (const [hex,picker] of pickers) {
      hex.removeAttribute('aria-invalid');
      hex.value = picker.value;
    }
    form.dispatchEvent(new Event('change', {bubbles:true}));
  }
  function step(direction) {
    if (busy || !history[cursor + direction]) return;
    cursor += direction;
    stepping = true;
    try { apply(history[cursor], 'history'); } finally { stepping = false; }
    refreshHistory();
  }
  function forgetUpload(names, value) {
    // A successful server deletion cannot be undone. Retain unrelated edits
    // on both sides of the cursor and merge steps that now represent one look.
    let next;
    for (let i = history.length - 1; i >= 0; i--) {
      const state = history[i];
      for (const name of names) if (state[name] === value) state[name] = defaults[name];
      const key = JSON.stringify(state);
      if (next === key) {
        history.splice(i + 1, 1);
        if (cursor > i) cursor--;
      }
      next = key;
    }
    refreshHistory();
  }
  onClick(undo, () => step(-1));
  onClick(redo, () => step(1));
  form.crimsonCoreEditor = {t, read, apply, goTo, forgetUpload, missingMedia, uploads, rates, fontRoles, defaults, coreOnly,
    canNavigate: () => !unsaved && !busy && !uploading && !pending};

  const numeric = new Map();
  for (const range of ranges) {
    const number = create('input');
    number.type = 'number';
    number.className = 'cc-value';
    number.inputMode = 'numeric';
    number.min = range.min;
    number.max = range.max;
    number.step = range.step || '1';
    number.setAttribute('aria-label', t('{label} percent', {label:range.closest('label').querySelector('strong').textContent}));
    number.addEventListener('input', () => {
      if (!number.value || !number.validity.valid) return;
      range.value = number.value;
      queuePreview();
    });
    function commit() {
      if (number.value) range.value = number.value;
      number.value = range.value;
      range.dispatchEvent(new Event('change', {bubbles:true}));
    }
    number.addEventListener('change', commit);
    number.addEventListener('keydown', e => {
      if (e.key === 'Enter') {
        e.preventDefault();
        commit();
      }
    });
    range.nextElementSibling.hidden = true;
    range.closest('label').after(number);
    numeric.set(range, number);
  }
  const resets = new Map();
  // One handler covers the reset buttons for all current and future settings.
  const resetTargets = new WeakMap();
  onClick(form, event => {
    const key = resetTargets.get(event.target);
    if (key) resetDefaults({[key]:defaults[key]});
  });
  const galleries = new Map();
  function resetDefaults(patch) {
    apply(patch, 'reset');
  }
  function makeButton(text, label) {
    const button = create('button');
    button.type = 'button';
    button.title = label;
    button.setAttribute('aria-label', label);
    button.textContent = text;
    return button;
  }
  for (const label of all('label.crimson-core-option')) {
    const input = label.querySelector('input[name],select[name]');
    if (!input || !fields.includes(input)) continue;
    const row = create('div');
    row.className = 'cc-row';
    label.before(row);
    row.append(label);
    if (numeric.has(input)) row.append(numeric.get(input));
    const title = label.querySelector('strong').textContent;
    if (['art','loginArt','surface','ambient','font','apps','intensity'].includes(input.name)) {
      const gallery = makeButton('▦', t('Browse {title}', {title}));
      gallery.className = 'cc-gallery-button';
      gallery.setAttribute('aria-haspopup', 'dialog');
      onClick(gallery, () => galleryFor(input, title));
      row.append(gallery);
      galleries.set(input, gallery);
    }
    const reset = makeButton('↺', t('Reset {title}', {title}));
    reset.className = 'cc-reset';
    resetTargets.set(reset,input.name);
    row.append(reset);
    resets.set(input, reset);
  }

  const resetSections = new Map();
  for (const [id, section] of sections) {
    const names = fields.filter(el => section.contains(el)).map(el => el.name);
    if (id === 'colors') names.push('palette', 'custom', 'paletteName', 'paletteBorder', 'paletteAccent', 'paletteSoft');
    const reset = section.querySelector('[data-cc-reset-section]');
    const patch = Object.fromEntries(names.filter(key => key !== 'profiles').map(key => [key, defaults[key]]));
    onClick(reset, () => resetDefaults(patch));
    resetSections.set(reset, patch);
  }
  onClick(one('#cc-factory'), () => {
    const {profiles, enabled, ...appearance} = coreOnly(defaults);
    apply(appearance);
  });
  const deviation = one('#cc-deviations');
  function setDisabled(input, value) {
    if (input.disabled !== value) input.disabled = value;
  }
  // Bind each explanation once. Keep inactive values in read() and in history
  // so changing a parent option never silently discards a saved preference.
  const dependencies = [];
  function explain(names, message, inactive, lock = true) {
    const controls = names.split(' ').map(name => form.elements.namedItem(name)).filter(Boolean);
    if (!controls.length) return;
    const note = create('small');
    note.id = 'cc-help-' + controls[0].name;
    note.className = 'cc-dependency';
    note.hidden = true;
    if (typeof message === 'string') note.textContent = t(message);
    controls[0].closest('.cc-row,.cc-tools').before(note);
    const targets = controls.flatMap(input => [input, numeric.get(input), galleries.get(input)]).filter(Boolean);
    dependencies.push(cfg => {
      const disabled = inactive(cfg);
      if (disabled && typeof message === 'function') note.textContent = t(message(cfg));
      if (note.hidden === disabled) {
        note.hidden = !disabled;
        for (const target of targets) {
          if (disabled) target.setAttribute('aria-describedby', note.id);
          else target.removeAttribute('aria-describedby');
        }
      }
      if (lock) for (const input of controls) setDisabled(input, disabled);
    });
  }
  const seasonal = () => sample.dataset.crimsonCore?.startsWith('holiday-') === true;
  const nativeBanner = cfg => cfg.art === 'none' && !seasonal();
  // The calendar owns the art picker and the header effect switches.
  explain('art', 'Turn off Holidays to change today’s artwork.', seasonal, false);
  explain('presentation wordmark scan motion', 'Choose a Crimson Core scene to use header effects.', nativeBanner, false);
  explain('brightness saturation opacity vignette halo', 'Choose a scene under Header artwork to adjust its appearance.', nativeBanner, false);
  explain('animated', 'The custom Unraid banner uses its original image. Choose a scene to animate the header.', nativeBanner, false);
  explain('particles intensity speed', 'Turn on Animated artwork to adjust the motion.', cfg => !cfg.animated && !nativeBanner(cfg), false);
  explain('strength', 'Turn on Accent glow to set its intensity.', cfg => !cfg.glow);
  explain('rotateLogin', 'Choose a timed rotation to match the login scene. Browser sessions only change the header.',
    cfg => ['off','session'].includes(cfg.rotation));
  explain('loginArt', cfg => cfg.login ? 'Turn off Holidays to change today’s artwork.'
    : 'Turn on Theme the login screen to adjust the sign-in page.', cfg => !cfg.login || seasonal());
  explain('loginLayout loginStyle loginDim loginMotion', 'Turn on Theme the login screen to adjust the sign-in page.', cfg => !cfg.login);
  explain('loginIntensity loginRate loginIdle loginHoliday', 'Enable login styling and Animate background to adjust login motion.',
    cfg => !cfg.login || !cfg.loginMotion);
  explain('loginEnvironment loginParticles loginLighting loginReflections loginEvents',
    'Enable login animation and select a built-in or holiday scene to adjust effects.',
    cfg => !cfg.login || !cfg.loginMotion || (cfg.loginArt === 'upload' && !seasonal() &&
      !(cfg.rotateLogin && ['daily','hour','quarter'].includes(cfg.rotation))));
  explain('ambientOpacity', 'Choose a patterned background to adjust its opacity and scale.',
    cfg => ['off','oled'].includes(cfg.ambient));
  explain('ambientScale', 'Uploaded backgrounds fit the screen automatically. Choose a pattern to adjust scale.',
    cfg => ['off','oled','upload'].includes(cfg.ambient));
  explain('ambientMotion', 'Background motion follows the selected pattern.',
    cfg => !['dust','rain','match'].includes(cfg.ambient));
  explain('apps', 'Turn on Plugin integration to customize Apps and companion plugins.', cfg => !cfg.integration);
  explain('clockDay clockNight', 'Choose Server clock to edit the day and night start times.', cfg => cfg.schedule !== 'time', false);
  const schemeHours = one('#cc-scheme-hours');
  const {scheme, lightStart, darkStart, schedule, clockDay, clockNight} = form.elements;
  const clocks = [[scheme, lightStart, darkStart], [schedule, clockDay, clockNight]];
  function updateEditor(cfg) {
    compareDraft();
    for (const meter of resources) {
      const id = meter.dataset.resource;
      const n = parseInt(meter.querySelector('span').textContent,10);
      const tone = !cfg.widgetAlerts ? '' : n >= cfg[id+'Hot'] ? 'hot' : n >= cfg[id+'Warm'] ? 'warm' : id;
      if (meter.dataset.tone !== tone) meter.dataset.tone = tone;
    }
    checkFamily(cfg.deviceFont);
    updatePalette(cfg);
    for (const sync of dependencies) sync(cfg);
    const timed = cfg.scheme === 'time';
    if (schemeHours.hidden === timed) schemeHours.hidden = !timed;
    for (const input of [lightStart, darkStart]) {
      setDisabled(input, !timed);
      if (input.required !== timed) input.required = timed;
    }
    darkStart.setCustomValidity(timed && cfg.darkStart && cfg.lightStart === cfg.darkStart ?
      t('Choose different start times for light and dark mode.') : '');
    setDisabled(form.elements.presentation, nativeBanner(cfg));
    for (const k of ['cpuWarm','cpuHot','ramWarm','ramHot']) setDisabled(form.elements[k], !cfg.widgetAlerts);
    if (integrationOptions && integrationOptions.disabled === cfg.integration) {
      integrationOptions.disabled = !cfg.integration;
      if (cfg.integration) integrationOptions.removeAttribute('aria-describedby');
      else integrationOptions.setAttribute('aria-describedby', 'cc-help-apps');
    }
    if (syncPlugins && !sections.get('integrations').hidden) syncPlugins(cfg);
    setDisabled(compareButton, !comparing && !root.hasAttribute('data-crimson-core'));
    for (const [range, number] of numeric) setDisabled(number, range.disabled);
    for (const [input, item] of galleries) setDisabled(item, galleryLocked(input));
    for (const [input, item] of resets) {
      const changed = cfg[input.name] !== defaults[input.name];
      setDisabled(item, !changed || input.matches(':disabled'));
      item.parentElement.toggleAttribute('data-cc-changed', changed);
    }
    for (const [item, patch] of resetSections) {
      const hidden = !Object.keys(patch).some(name => cfg[name] !== patch[name] && !(name === 'enabled' && form.elements.enabled.disabled));
      if (item.hidden !== hidden) {
        item.hidden = hidden;
        one('[data-cc-go="' + item.dataset.ccResetSection + '"]').toggleAttribute('data-cc-changed', !hidden);
      }
    }
    const count = Object.keys(cfg).filter(k => k !== 'profiles' && cfg[k] !== defaults[k]).length;
    const message = !count ? t('Using the default appearance.') : count === 1
      ? t('{count} setting differs from defaults. Use ↺ to reset.', {count})
      : t('{count} settings differ from defaults. Use ↺ to reset.', {count});
    if (message !== deviation.textContent) deviation.textContent = message;
  }
  document.addEventListener('crimson-core:calendar', () => { if (previous) updateEditor(previous); });

  function galleryLocked(select) {
    return select.matches(':disabled') || (select.name === 'font' && form.classList.contains('cc-font-uploading'));
  }
  let openGallery, pendingGallery;
  function galleryFor(select, title) {
    if (!window.crimsonCoreGallery) {
      const host = one('#cc-gallery');
      pendingGallery = {select, title};
      if (host.dataset.gallerySrc && !document.getElementById('cc-hm-gallerySrc')) {
        sectionAsset(host, 'gallerySrc');
        const script = document.getElementById('cc-hm-gallerySrc');
        script.onload = () => {
          const pending = pendingGallery;
          pendingGallery = null;
          if (window.crimsonCoreGallery && pending.select.closest('[hidden]') === null && !one('dialog[open]')) galleryFor(pending.select, pending.title);
        };
        script.addEventListener('error', () => pendingGallery.select.focus());
      }
      return;
    }
    openGallery ??= window.crimsonCoreGallery({one, form, onClick, makeButton, t, span, appCard, create, offline, galleryLocked});
    openGallery(select, title);
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    persist('save');
  });
  onClick(restore, () => persist('restore'));
/* CC_COMBINED_ONLY */   form.crimsonCoreEditor.repairLogin = () => persist('repair-login'); /* CC_END_COMBINED */
  companion?.bind(persist, uploads);
  async function send(action, cfg, separate) {
    const token = window.csrf_token || '';
    // Unraid validates and removes csrf_token before save.php executes.
    const fields = new URLSearchParams({action, csrf_token: token});
    fields.set(separate ? 'crimson_core_login_csrf' : 'crimson_core_csrf', token);
    if (action === 'save') {
      fields.set('revision', separate || form.dataset.revision);
      fields.set('settings', JSON.stringify(cfg));
      if (separate) fields.set('imageRevision', uploads.login || '');
      else {
        for (const slot of ['header',/* CC_COMBINED_ONLY */ 'login', /* CC_END_COMBINED */'background']) fields.set('images[' + slot + ']', uploads[slot] || '');
        if (form.elements.enabled.disabled) fields.set('paused', '1');
      }
    }
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch(separate ? companion.service + 'save.php' : form.getAttribute('action'), {
        method: 'POST', body: fields, credentials: 'same-origin',
        mode: 'same-origin', redirect: 'error', signal: controller.signal
      });
      const data = await response.json();
      // Another tab may have installed a theme since this form loaded.
      // Keep unsaved edits available and retire the active theme immediately.
      if (response.status === 409 && data.conflicts?.length) {
        const banner = document.getElementById('crimson-core-conflict');
        const toggle = form.elements.enabled;
        toggle.checked = toggle.defaultChecked = false;
        initial = JSON.stringify({...JSON.parse(initial), enabled: false});
        previous = null;
        toggle.disabled = true;
        toggle.setAttribute('aria-describedby', banner.id);
        setComparing(false);
        clearWebGuiTheme();
        document.getElementById('crimson-core-state').textContent = t('Paused');
        banner.querySelector('b').textContent = data.conflicts.join(', ');
        banner.hidden = false;
        banner.scrollIntoView({block: 'center'});
      }
      if (!response.ok || data.ok !== true) {
        throw new Error(data.message || t('Could not save. Check the server and try again.'));
      }
      return data;
    } finally {
      clearTimeout(timeout);
    }
  }
  async function persist(action, separate = false) {
    if (busy || uploading) return;
    const cfg = read();
    if (action === 'restore' && initial !== JSON.stringify(cfg) &&
        !window.confirm(t('Discard unsaved changes and restore the native theme? Your saved appearance preferences will be kept.'))) return;
    busy = true;
    const controls = one('#crimson-core-controls');
    // A fieldset freezes editing without changing individual disabled states.
    controls.disabled = true;
    update();
    form.setAttribute('aria-busy', 'true');
    try {
      const data = companion && (action === 'save' || separate)
        ? await companion.save(action, cfg, JSON.parse(initial), send, state => initial = JSON.stringify(state))
        : await send(action, cfg);
      feedback.textContent = data.message;
      unsaved = false;
      const next = new URL(location.href);
      next.searchParams.delete('crimson-core');
      if (data.loginWarning) next.searchParams.set('crimson-core-login', 'warning');
      else next.searchParams.delete('crimson-core-login');
      // Returning from a comparison leaves a fragment. A fragment-only
      // navigation keeps the busy editor and its old revision alive.
      if (next.href === location.href) location.reload();
      else location.replace(next.href);
    } catch (error) {
      busy = false;
      controls.disabled = false;
      form.removeAttribute('aria-busy');
      update();
      feedback.dataset.error = 'true';
      feedback.textContent = error.name === 'Error' ? error.message : t('Save unconfirmed. Refresh and check your session.');
    }
  }
  update();
})();
