// Shared by installed pages and the standalone preview. Color math uses sRGB.
function rgb(hex) {
  return [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
}
function mixHex(a, b, fraction) {
  const end = rgb(b);
  return '#' + rgb(a).map((v, i) => Math.round(v + (end[i] - v) * fraction)
    .toString(16).padStart(2, '0')).join('');
}
function luminance(hex) {
  return rgb(hex).reduce((sum, channel, i) => {
    const c = channel / 255;
    return sum + [0.2126, 0.7152, 0.0722][i] * (c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4);
  }, 0);
}
function readable(color, surface) {
  const target = (luminance(surface) + .05) * 4.55 - .05;
  for (let i = 0; i < 100; i++) {
    const shade = mixHex(color, '#ffffff', i / 100);
    if (luminance(shade) >= target) return shade;
  }
  return '#ffffff';
}
function customColors(seed) {
  const bg = mixHex('#030407', seed, .035);
  const accent = readable(seed, bg);
  const tint = strength => mixHex(bg, accent, strength);
  return {bg, accent, panel: tint(.07), raised: tint(.11), hover: tint(.16),
    line: tint(.19), border: tint(.36), soft: mixHex(accent, '#ffffff', .34),
    muted: mixHex('#babec9', accent, .19), text: mixHex('#fcfcff', accent, .09)};
}
// Unraid web components consume space-separated HSL channels, including in hsl(... / alpha).
function hsl(hex) {
  const [r, g, b] = rgb(hex).map(n => n / 255);
  const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min, l = (max + min) / 2;
  const h = !d ? 0 : max === r ? (g - b) / d : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  const s = d ? d / (1 - Math.abs(2 * l - 1)) : 0;
  return [(h * 60 + 360) % 360, s * 100, l * 100].map((n, i) => n.toFixed(2) + (i ? '%' : '')).join(' ');
}
const surfaces = ['bg', 'panel', 'raised', 'hover'];
function correctColors(colors, map = {}) {
  const surface = surfaces.map(k => colors[k])
    .reduce((a,b) => luminance(a) > luminance(b) ? a : b);
  for (const name of ['text','muted','soft','success','warning','danger','info']) {
    colors[name] = readable(colors[name], surface);
  }
  colors.accent = readable(colors.accent, colors.bg);
  colors.link = map.link ? readable(map.link, surface) : colors.soft;
  colors.tab = readable(map.tab || colors.accent, surface);
  colors.scroll = map.scroll ? readable(map.scroll, surface) : colors.muted;
  return colors;
}
// Extracted from tokens.css at build time. Reading computed styles here would
// force layout and require a second pass over the entire WebGUI.
const tokens = [] /*TOKENS*/;
const presets = {} /*PRESETS*/;
function preset(name) {
  const palette = presets[name];
  return Object.fromEntries(tokens.map((key, i) => [key, palette?.[i] || presets.crimson[i]]));
}

function setupDesign(scheme) {
  const style = document.createElement('style');
  style.id = 'crimson-core-design';
  document.head.append(style);
  function ruleFor(selector) {
    const sheet = style.sheet;
    return sheet.cssRules[sheet.insertRule(selector + '{}', sheet.cssRules.length)].style;
  }
  const shared = ruleFor(':is(html,#crimson-core-settings,#crimson-core-sample)[data-crimson-core],' +
    'html[data-crimson-core] :is(#crimson-core-settings,#crimson-core-sample)');
  const art = ruleFor('html[data-crimson-core] #header,#crimson-core-sample .crimson-core-brand,#cc-holiday-preview .cc-hp-frame');
  const cache = new Map();
  let lastVars, lastSeed, swatch;

  function set(rule, name, value) {
    const key = '--crimson-core-' + name;
    if (rule.getPropertyValue(key) !== String(value)) rule.setProperty(key, value);
  }
  // Resolve the same palette for the page, editor and an isolated preview.
  // A preview may supply another holiday without changing the active design.
  function palette(d, holiday, day, id) {
    const named = id === 'named';
    const custom = named || id === 'custom';
    const accent = named ? d.crimsonCorePaletteAccent : d.crimsonCoreCustom || '#29b3fa';
    const edge = (d.crimsonCoreEdge ?? 100)/100, tint = (d.crimsonCoreTint ?? 100)/100;
    const chroma = (d.crimsonCoreChroma ?? 100)/100;
    const surface = d.crimsonCoreSurface;
    const oled = surface === 'oled' || d.crimsonCoreAmbient === 'oled';
    const overrides = holiday ? '{}' : d.crimsonCoreColors || '{}';
    const key = [id, custom ? accent : '', named && d.crimsonCorePaletteBorder + d.crimsonCorePaletteSoft, oled, surface, edge, tint, chroma, overrides, d.crimsonCoreContrast, !!day].join('|');
    let vars = cache.get(key);
    if (!vars) {
      const colors = {...preset(id), ...(holiday?.colors || (custom && customColors(accent)))};
      const map = JSON.parse(overrides);
      const base = {carbon:'#15171a',midnight:'#08122a',industrial:'#191c20',oled:'#000000'}[surface];
      if (base) {
        for (const k of surfaces) colors[k] = mixHex(colors[k],base,.66);
      }
      if (named) {
        map.border = d.crimsonCorePaletteBorder;
        map.soft = d.crimsonCorePaletteSoft;
      }
      for (const token of ['bg','panel','raised','soft','muted','border','text','success','warning','danger','info']) {
        if (map[token]) colors[token]=map[token];
      }
      function saturate(hex, amount) {
        const [r,g,b] = rgb(hex), gray = .3*r + .59*g + .11*b;
        return '#' + [r,g,b].map(v => Math.max(0, Math.min(255, Math.round(gray+(v-gray)*amount))).toString(16).padStart(2,'0')).join('');
      }
      if (tint !== 1) for (const k of surfaces) colors[k] = saturate(colors[k],tint);
      if (chroma !== 1) for (const k of ['accent','soft']) colors[k] = saturate(colors[k],chroma);
      if (oled) colors.bg = '#000000';
      vars = correctColors(colors, map);
      vars.artTint = map.artTint || colors.accent;
      vars.beacon = map.light || colors.accent;
      vars.selection = readable(map.selection || colors.accent,colors.bg);
      // Scene colors precede browser-specific light-mode contrast adjustments.
      if (day) vars['scene-accent'] = vars.accent;
      day?.(vars, map, id, saturate, tint, chroma, base);
      if (edge !== 1 && d.crimsonCoreContrast !== 'true') {
        for (const k of ['line','border']) vars[k] = edge < 1 ? mixHex(vars.panel,vars[k],edge) : mixHex(vars[k],vars.text,edge-1);
      }
      for (const [name, value] of Object.entries(colors)) vars['hsl-' + name] = hsl(value);
      // A continuous color picker can produce thousands of unique seeds.
      if (cache.size >= 16) cache.delete(cache.keys().next().value);
      cache.set(key, vars);
    }
    return vars;
  }
  return function applyDesign(d, holiday, panel) {
    const day = scheme?.(d,panel);
    const vars = palette(d, holiday, day, d.crimsonCore);
    /*EDITOR*/
    if (panel && panel.ccAppearance?.vars !== vars) {
      set(shared, 'net-alt', parseInt(vars.accent.slice(1,3),16) > parseInt(vars.accent.slice(5),16) ? vars.info : vars.warning);
      panel.ccAppearance = {vars, light:!!day, surface:s=>palette({...d,crimsonCoreSurface:s},holiday,day,d.crimsonCore), holiday:(id, theme)=>palette(d, theme, day, 'holiday-' + id)};
    }
    const seed = d.crimsonCoreCustom || '#29b3fa';
    if (panel && seed !== lastSeed) {
      swatch ??= ruleFor('#crimson-core-settings .crimson-core-choice label[data-crimson-core="custom"]');
      lastSeed = seed;
      for (const [name, value] of Object.entries(customColors(seed))) set(swatch, name, value);
    }
    /*END_EDITOR*/
    if (vars !== lastVars) {
      for (const [name, value] of Object.entries(vars)) set(shared, name, value);
      lastVars = vars;
    }
    // A single family name is allowed. Never pass URLs, a CSS list or declarations through.
    const family = d.crimsonCoreDeviceFont;
    set(shared, 'face-device', family && /^[\p{L}\p{N}][\p{L}\p{M}\p{N} .()_-]{0,63}$/u.test(family)
      ? '"' + family + '", system-ui, sans-serif' : 'system-ui, sans-serif');
    for (const role of ['Heading','Numbers','Code']) {
      const font = d['crimsonCore' + role];
      set(shared, role.toLowerCase(), font && font !== 'inherit' ? 'var(--crimson-core-face-' + font + ')' : 'var(--crimson-core-font)');
    }
    set(shared, 'scale', {small: .9, large: 1.1, larger: 1.2}[d.crimsonCoreSize] || 1);
    set(shared, 'weight', {medium: 500, bold: 700}[d.crimsonCoreWeight] || 400);
    set(shared, 'strength', Number(d.crimsonCoreStrength ?? 100) / 100);
    const light = Number(d.crimsonCoreBrightness ?? 100) / 100;
    const color = Number(d.crimsonCoreSaturation ?? 100) / 100;
    const filter = [];
    if (light !== 1 || color !== 1) filter.push('brightness(' + light + ') saturate(' + color + ')');
    if (d.crimsonCorePresentation === 'mono') filter.push('grayscale(1)');
    if (d.crimsonCorePresentation === 'minimal') filter.push('contrast(1.7) brightness(.57) saturate(.45)');
    set(art, 'art-filter', filter.join(' ') || 'none');
    for (const name of ['ImageX','ImageY','MobileX','MobileY','Zoom']) {
      set(art, name, (d['crimsonCore'+name] || (name==='Zoom'?100:50))+'%');
    }
    set(art, 'opacity', Number(d.crimsonCoreOpacity ?? 100) / 100);
  };
}
