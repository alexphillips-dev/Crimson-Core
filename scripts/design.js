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
function correctColors(colors) {
  const surface = ['bg', 'panel', 'raised', 'hover'].map(k => colors[k])
    .reduce((a,b) => luminance(a) > luminance(b) ? a : b);
  for (const name of ['text','muted','soft','success','warning','danger','info']) {
    colors[name] = readable(colors[name], surface);
  }
  colors.accent = readable(colors.accent, colors.bg);
  return colors;
}
function setupDesign(root, sample) {
  const form = document.getElementById('crimson-core-settings');
  const style = document.createElement('style');
  document.head.append(style);
  const rule = (selector, vars) => selector + '{' + Object.entries(vars).map(([key, value]) =>
    '--crimson-core-' + key + ':' + value + ';').join('') + '}';
  const scope = ':is(html,#crimson-core-settings,#crimson-core-sample)[data-crimson-core]';
  const prefix = '--crimson-core-';
  function applyDesign() {
    const source = sample?.dataset.crimsonCore ? sample : root;
    const d = source.dataset;
    const seed = d.crimsonCoreCustom || '#29b3fa';
    const swatch = rule('#crimson-core-settings .crimson-core-choice label[data-crimson-core="custom"]', customColors(seed));
    // Remove previous derived values before reading the new preset or calendar palette.
    style.textContent = '';
    const base = getComputedStyle(source);
    const colors = {};
    for (const key of ['bg','panel','raised','hover','line','border','accent','soft','text','muted','success','warning','danger','info']) {
      colors[key] = base.getPropertyValue(prefix + key).trim();
    }
    if (d.crimsonCore === 'custom') Object.assign(colors, customColors(seed));
    if (d.crimsonCoreAmbient === 'oled') colors.bg = '#000000';
    if (!Object.values(colors).every(v => /^#[a-f\d]{6}$/i.test(v))) return;
    correctColors(colors);
    const vars = {};
    for (const [name, value] of Object.entries(colors)) {
      vars[name] = value;
      vars['hsl-' + name] = hsl(value);
    }
    for (const role of ['Heading','Numbers','Code']) {
      const font = d['crimsonCore' + role];
      vars[role.toLowerCase()] = font && font !== 'inherit' ? 'var(--crimson-core-face-' + font + ')' : 'var(--crimson-core-font)';
    }
    for (const key of ['Brightness','Saturation','Opacity','Strength']) {
      vars[key.toLowerCase()] = Number(d['crimsonCore' + key] ?? 100) / 100;
    }
    vars.scale = {small: .9, large: 1.1, larger: 1.2}[d.crimsonCoreSize] || 1;
    vars.weight = {medium: 500, bold: 700}[d.crimsonCoreWeight] || 400;
    style.textContent = swatch + rule(scope + '[data-crimson-core="' + CSS.escape(d.crimsonCore) + '"]', vars);
    if (form) {
      for (const key of ['opacity','saturation','brightness','vignette','halo']) {
        form.elements[key].disabled = d.crimsonCoreArt === 'none';
      }
    }
  }
  document.addEventListener('crimson-core:appearance', applyDesign);
  document.addEventListener('crimson-core:calendar', applyDesign);
  applyDesign();
}
