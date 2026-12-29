#!/usr/bin/env node
'use strict';

// Full-height artwork for the login page. All composition happens at build
// time. The WebGUI needs only the resulting SVG for the current holiday.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const src = path.join(__dirname, '..', 'src');
const output = path.join(src, 'assets', 'login-holidays');
const check = process.argv.includes('--check');
const read = file => fs.readFileSync(path.join(__dirname, file), 'utf8');
const shared = vm.createContext({});
vm.runInContext(read('design.js'), shared);
vm.runInContext(fs.readFileSync(path.join(src, 'festivals.js'), 'utf8'), shared);

// Expose the original vector shapes while compiling, without adding fields,
// code or weight to the theme script delivered to every WebGUI page.
const art = read('holiday-art.js');
const result = 'return {name, colors, svg};';
assert(art.includes(result), 'Check the holiday artwork interface');
vm.runInContext(art.replace(result,
  'return {name, colors, emblem, motif, a, b, ink, land, fireworks};'), shared);

const mix = shared.mixHex;
const repeat = (n, draw) => Array.from({length: n}, (_, i) => draw(i)).join('');
const group = (attrs, body) => `<g ${attrs}>${body}</g>`;
const at = (x, y, body, scale = 1) => group(`transform="translate(${x} ${y}) scale(${scale})"`, body);
const symbol = (id, body) => group(`id="${id}"`, body);
const use = (id, x, y, size = 1) => `<use href="#${id}" transform="translate(${x} ${y}) scale(${size})"/>`;
const layer = (opacity, body) => group(`opacity="${opacity}"`, body);
const motion = (name, body) => group(`class="${name}"`, body);
// WebKit plays native SVG timelines even when CSS keyframes in background
// images are frozen. Each layer fades at both ends to hide the loop seam.
function cycle(type, values, seconds, offset, fade, body, stillOpacity = .75) {
  const timing = `dur="${seconds}s" begin="-${offset}s" repeatCount="indefinite"`;
  return group(`opacity="${stillOpacity}"`,
    `<animateTransform attributeName="transform" type="${type}" values="${values}" ${timing}/>` +
    `<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;${fade};${1 - fade};1" ${timing}/>` + body);
}
const fill = (color, d) => `<path fill="${color}" d="${d}"/>`;
const line = (color, d, width = 1) => `<path fill="none" stroke="${color}" stroke-width="${width}" d="${d}"/>`;
const dot = (color, x, y, r) => `<circle fill="${color}" cx="${x}" cy="${y}" r="${r}"/>`;
const oval = (color, x, y, w, h) => `<ellipse fill="${color}" cx="${x}" cy="${y}" rx="${w}" ry="${h}"/>`;
const stop = (offset, color, opacity = 1) => `<stop offset="${offset}" stop-color="${color}" stop-opacity="${opacity}"/>`;
const gradient = (id, stops, end = 'x2="0" y2="1"') =>
  `<linearGradient id="${id}" ${end}>${stops.map(s => stop(...s)).join('')}</linearGradient>`;
const light = (id, inner, outer) => `<radialGradient id="${id}">${stop(0, inner)}${stop(.4, outer, .54)}${stop(1, outer, 0)}</radialGradient>`;
const ring = (r, color, dash, width = 1) =>
  `<circle r="${r}" fill="none" stroke="${color}" stroke-width="${width}" stroke-dasharray="${dash}"/>`;

// Only transform/opacity animations. Group the stars, water and windblown
// elements into layers so motion cost is independent of the number of lights.
const style = `<style>
@keyframes ebb{to{opacity:.34}}
@keyframes breeze{to{transform:translateX(47px)}}
@keyframes shimmer{from{transform:skewX(-4deg) scaleY(.975)}to{transform:skewX(4deg) scaleY(1.025);opacity:.48}}
@keyframes curtain{from{transform:translate(-64px,-34px) skewX(-7deg);opacity:.6}to{transform:translate(60px,41px) skewX(9deg)}}
@keyframes meteor{0%{transform:translate(160px,-64px);opacity:0}4%{opacity:1}14%,100%{transform:translate(-360px,144px);opacity:0}}
@keyframes orbit{to{transform:rotate(360deg)}}
.glint{animation:ebb 3.7s ease-in-out infinite alternate}
.light{animation:ebb 6s -4s ease-in-out infinite alternate}
.cloud{animation:breeze 8s -4s ease-in-out infinite alternate}
.curtain{animation:curtain 7s -3s ease-in-out infinite alternate}
.meteor{opacity:0;animation:meteor 10s linear infinite}
.water{transform-origin:1320px 737px;animation:shimmer 3s -1.5s ease-in-out infinite alternate}
.backwash{animation-duration:2.2s;animation-direction:alternate-reverse}
.orbit,.spin{animation:orbit 46s linear infinite}
.late{animation-delay:-6s;animation-duration:6.7s}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>`;

function landscape(id, theme) {
  const {a, b, ink, name, colors, land, emblem, motif, fireworks} = theme;
  const snow = land === 'snow', town = land === 'city' || land === 'works';
  const night = colors.bg, glint = mix('#fff9e8', b, .26), black = mix(night, '#01030b', .63);
  const high = mix(ink, b, .4), low = mix(ink, a, .18);
  const summer = ['garden', 'poppies', 'autumn'].includes(land);
  let seed = [...id].reduce((s, c) => (s * 31 + c.charCodeAt(0)) >>> 0, 1);
  const roll = n => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return Math.floor(n * seed / 4294967296);
  };

  const defs = [
    gradient('sky', [[0, black], [.32, ink], [.66, mix(ink, b, .37)], [1, mix(a, b, .41)]]),
    gradient('dusk', [[0, black, .95], [.32, night, .7], [.61, night, 0], [.85, night, 0], [1, black, .36]], 'x2="1" y2="0"'),
    gradient('lake', [[0, mix(high, a, .28)], [.19, low], [.8, night], [1, black]]),
    gradient('sun', [[0, glint], [.48, mix(glint, b, .55)], [1, a]]),
    light('halo', glint, b), light('glow', colors.soft, a),
    symbol('star', fill(glint, 'M0-9 1-1 7 0 1 1 0 9-1 1-7 0-1-1Z')),
    symbol('icon', motif)
  ];

  function sky() {
    const stars = repeat(2, i => motion(i ? 'light' : 'glint',
      line(i ? glint : colors.soft, repeat(65, () => `M${roll(1920)} ${roll(595)}h${1 + roll(3)}`), i ? 2 : 1) +
      repeat(11, () => use('star', 590 + roll(1330), 30 + roll(460), .5 + roll(11) / 10))));
    const clouds = repeat(18, () => {
      const x = roll(2200) - 230, y = roll(380) + 265, w = 80 + roll(330);
      return `M${x} ${y}l${w} -${roll(12) + 4} ${roll(160)} 8Z`;
    });
    let lights = '';
    if (snow || land === 'alpine') {
      defs.push(gradient('aurora', [[0, b, 0], [.57, b, .14], [.9, a, .7], [1, a, .02]]));
      lights = layer(.66, motion('curtain', fill('url(#aurora)',
        'M165 355Q700 75 1040 240T2110 80V-60H165ZM200 495Q600 145 990 283T2160 116V-136H200Z')));
    }
    if (id === 'patrick') {
      lights = layer(.4, ['#ee6578','#ffc051','#4cebb7','#82c3ff','#8f7cdd'].map((color, i) =>
        line(color, `M498 ${667 + i * 10}A758 560 0 0 1 2002 ${667 + i * 10}`, 9)).join(''));
    }
    if (fireworks) {
      const burst = repeat(21, i => {
        const angle = i * Math.PI * 2 / 21, x = Math.round(Math.sin(angle) * 128), y = Math.round(Math.cos(angle) * 128);
        return `M${Math.round(x / 4)} ${Math.round(y / 4)}Q${x} ${y - 29} ${x} ${y}m0 7v4`;
      });
      defs.push(symbol('burst', line(glint, burst, 2.5) + dot('url(#halo)', 0, 0, 94)));
      const launch = (duration, delay) => cycle('scale', '.12;.94;1.16', duration, delay, .4, use('burst', 0, 0));
      lights = at(865, 234, launch(4, 1), 1.2) + at(1720, 179, launch(5.3, 3.8), .96);
    }
    if (!fireworks && !snow && !['remember', 'anzac'].includes(id)) {
      const trail = fill(glint, 'M0 0L188-75 2 3Z') + dot('url(#halo)', 0, 0, 13);
      lights += at(1010, 135, motion('meteor', trail)) + at(1670, 184, motion('meteor late', trail), .78);
    }
    return fill('url(#sky)', 'M0 0H1920V739H0Z') + lights + stars +
      layer(.14, motion('cloud', fill(b, clouds))) +
      oval('url(#glow)', 1320, 548, 860, 531) +
      layer(.84, oval('url(#halo)', 1320, 452, 470, 439));
  }

  // Place buildings and the campsite on land, while the celestial motifs
  // sit within a slowly revolving instrument dial above the distant ridges.
  const grounded = {presidents: 33, easter: 34, fathers: 24, joint: 24,
    halloween: 32, thanksgiving: 26, eve: 29, christmas: 35, memorial: 32,
    bastille: 32, heritage: 34, bonfire: 30, diwali: 33, remember: 32, anzac: 30};
  function focus() {
    if (grounded[id]) {
      const s = {presidents: 5.7, fathers: 6, joint: 5, eve: 6, christmas: 7.4, thanksgiving: 5}[id] || 5.35;
      const moon = dot('url(#sun)', 1320, 435, 232) + layer(.65, at(1320, 435,
        motion('orbit', ring(243, glint, '1 6', 3) + use('star', 243, 0, 2) + use('star', -243, 0, 2))));
      const shore = fill(ink, 'M814 739Q1060 707 1156 663L1290 644 1426 656Q1525 700 1786 739Z');
      return [moon, shore + at(1320, Math.round(675 - grounded[id] * s), emblem, s)];
    }
    const dial = motion('orbit', ring(224, glint, '24 4 2 5', 2) + ring(238, a, '1 11', 6) +
      use('star', 224, 0, 2.4) + use('star', -224, 0, 2.4));
    return [at(1320, 386, dot(ink, 0, 0, 213) + layer(.36, dot('url(#glow)', 0, 0, 212)) +
      dial + at(0, 0, emblem, id === 'october' || id === 'king' ? 4 : 4.7)), ''];
  }
  // Backlight each ridge from the same source as the lake reflection.
  function ridges() {
    const alpine = land === 'alpine' || snow;
    return repeat(3, k => {
      const base = 630 + k * 43, width = 230 + 30 * k;
      let peaks = '', facets = '', snowcaps = '';
      for (let left = -175 + roll(130); left < 1920; left += width) {
        const x = left + 40 + roll(width - 90);
        const distance = Math.max(0, Math.min(1, (Math.abs(1320 - x) - 154) / 334));
        const height = 14 + Math.round(distance * (alpine ? 291 : 158) * (1 - k / 4)) + roll(23 + Math.floor(43 * distance));
        const y = base - height, right = left + width;
        const side = x > 1320 ? -1 : 1;
        if (land === 'mesa') {
          peaks += `L${x - 60} ${base - 40} ${x - 42} ${y}h74L${x + 52} ${base - 55} ${right} ${base}`;
          facets += `M${x - 21} ${y}h53l22 ${height - 42}Z`;
        } else if (summer || land === 'hills') {
          peaks += `Q${x} ${y - height} ${right} ${base}`;
        } else {
          peaks += `L${x} ${y} ${right} ${base}`;
          facets += `M${x} ${y}L${side > 0 ? right : left} ${base}h${-side * 42}l${-side * 32} -27Z`;
          if (alpine && height > 125) {
            const cap = Math.round(height * .29);
            snowcaps += `M${x} ${y}l${Math.round((right-x)*.29)} ${cap}L${x+6} ${y+18}l-7 13-12-6L${x-Math.round((x-left)*.29)} ${y+cap}Z`;
          }
        }
      }
      const rock = mix(ink, high, [.97, .6, .3][k]);
      return fill(rock, `M-200 ${base}${peaks}V744H-200Z`) +
        (facets && fill(mix(rock, b, .16), facets)) + (snowcaps && fill(mix(glint, rock, .5), snowcaps));
    });
  }

  function skyline() {
    defs.push(`<pattern id="windows" patternUnits="userSpaceOnUse" width="31" height="42">` +
      fill(b, 'M0 2h3v5H0zM10 2h3v5h-3zM20 20h3v5h-3zM0 36h3v5H0z') +
      fill(a, 'M0 11h3v5H0zM10 11h3v5h-3zM10 28h3v5h-3zM20 36h3v5h-3z') + '</pattern>');
    const blocks = repeat(37, i => {
      const x = 53 * i, y = 657 - roll(39 + Math.min(195, Math.abs(x - 1320) * .36));
      return `M${x} 734V${y}h12v-14h17v14h${15 + roll(11)}V734Z`;
    });
    let landmark;
    if (land === 'works') {
      const crane = line(ink, 'M-15 0 0-290 18 0M-84-206H153L0-290-84-206V-194H154V-206M97-206V-99', 7) +
        line(ink, 'M-7-124 7-87-10-47 12-10M0-202 153-206M0-49V-240', 4) +
        fill(ink, 'M-25-188h57v34h-57zM72-99h49v28H72Z') + dot(a, 0, -290, 5);
      landmark = at(844, 720, crane) + at(1770, 719, crane, '-.87 .87') +
        fill(ink, 'M0 666l680 0 90-44v44l90-44v44l90-44v44h104V494h22v172h479V525h23v141h66l72-42v42l72-42v42h173v75H0Z') +
        line(b, repeat(29, i => `M${i*61+191} 684h39`), 5);
    } else {
      const bridge = fill(ink, 'M-18 0v-238h36V0h-10v-210H-8V0Z') +
        line(ink, 'M-390-24Q-158-32 0-237Q146-37 384-24M-398-48H400', 6) +
        line(ink, repeat(21, i => `M${i*28-280} -48V-${Math.round(37 + 194*(1-Math.abs(i-10)/12)**2)}`), 2) +
        line(a, 'M-398-53H408', 1.5) + dot(b, 0, -240, 4);
      landmark = at(865, 738, bridge) + at(1770, 739, bridge, .79);
      if (id === 'presidents') landmark = line(glint, 'M719 729H1918', 2);
      if (id === 'countdown') landmark += at(943, 731, fill(ink, 'M-40 0v-257h15v-18h18l7-117 7 117h18v18h15V0Z') +
        line(b, 'M-33-246H33M0-268V-321', 3) + dot(a, 0, -362, 7));
    }
    const lamps = line(b, repeat(79, i => `M${i*25} 721h${4+roll(16)}`), 3);
    return fill(ink, blocks) + layer(.51, fill('url(#windows)', blocks)) + landmark + motion('light', lamps);
  }

  function horizon() {
    if (town) return skyline();
    let shape, object = '';
    if (land === 'spooky') {
      shape = line(ink, 'M0 2 -3-40 6-66 -4-99M-3-40 -27-60 -33-83M5-63 30-85 32-100M-27-60 -43-64M30-85 23-98', 5);
      object = at(874, 708, fill(ink, 'M-95 0v-109h-21l74-80v-41h26v34l48 42h33v-83h-12l36-77 38 77h-12v133l18 19h-14V0Z') +
        fill(a, 'M82-216h11v28H82zM-50-114h12v20h-12zM-28-114h12v20h-12zM73-86h12v33H73zM13-8v-48q18-18 36 0v48Z'));
    } else if (land === 'mesa') {
      shape = line(ink, 'M0 0V-96M0-43Q-20-43-20-59V-78M0-22Q19-22 19-39V-62', 10);
    } else if (summer || land === 'hills') {
      shape = fill(ink, 'M-5 0-3-44C-54-26-64-72-38-81Q-33-124 4-113Q28-123 36-93C75-72 53-38 5-44L7 0Z');
      if (id === 'patrick') {
        const keep = fill(ink, 'M0 0v-188h-6v-24H6v10h9v-10h12v10h9v-10h10v24h-6V0Z') + line(b, 'M17-165v23M24-91v18', 6);
        object = at(806, 681, fill(ink, 'M0 0v-132h190V0Z') + keep + use('icon', 96, -81, 1.4) + at(76, 0, keep, 1.25) + at(151, 0, keep));
      } else if (id === 'thanksgiving') {
        object = at(876, 707, fill(ink, 'M-105 0v-113l39-65 66-26 67 26 38 65V0Z') +
          line(a, 'M-114-110-66-178 0-204 67-178 114-110M-40 0V-86H40V0M-40-86 40 0M40-86-40 0', 5) +
          dot(b, 0, -145, 15));
      }
    } else {
      shape = fill(ink, 'M0-126 18-80 9-84 23-55 15-58 32-23 23-27 36-8 4-12 4 0H-4V-12L-36-8-23-27-32-23-15-58-23-55-9-84-18-80Z') +
        (snow ? line('#bae5ff', 'M-11-94 0-122 11-94M-18-66-8-82M10-82 19-66M-24-36-13-55M13-55 24-36', 4) : '');
    }
    if (snow) {
      const house = fill(ink, 'M-61 0v-61l61-49 61 49V0ZM22-70v-41h15v60Z') +
        line('#e9f7ff', 'M-70-55 0-110 70-55', 8) + fill('#ffcb7b', 'M-43-47h20v22h-20zM23-47h20v22H23zM-10 0v-43h20V0Z');
      object = at(819, 682, house, 1.36) + at(976, 704, house) + at(1734, 705, house, 1.34);
    }
    defs.push(symbol('tree', shape));
    let rows = '';
    if (land !== 'mesa') {
      const grove = repeat(24, i => {
        const y = roll(38) + 12;
        return `M${i*10} 0l7 -${y} 7 ${y}Z`;
      });
      defs.push(symbol('grove', fill(mix(ink, high, .12), grove)));
      rows += repeat(9, i => use('grove', i*236, 718 - Math.min(67, Math.abs(i-5)*29)));
    }
    for (let i = -5; i < 2010; i += (land === 'mesa' ? 100 : 47) + roll(20)) {
      const d = Math.abs(1320 - i);
      if (d < 305) continue;
      rows += use('tree', i, 713 - Math.min(72, Math.round(d/10)), .4 + roll(87) / 100);
    }
    return rows + fill(ink, 'M0 637H673Q1200 716 1320 735Q1660 697 1920 641V747H0Z') + object;
  }
  function water() {
    // A broken column of sunset light behind the near headlands.
    const shine = repeat(61, i => {
      const d = 20 + roll(160) + i;
      return `M${1320 - d - 24 + roll(52)} ${741 + i * 5}h${d*2}l-18 2Z`;
    });
    const ripples = repeat(99, () => `M${roll(1920)} ${740 + roll(287)}h${44 + roll(230)}`);
    const reflections = town ? layer(.34, motion('water', line(b, repeat(51, () => {
      const x = 600 + roll(1320);
      return repeat(8, i => `M${x+roll(13)} ${742+i*6}h${5+roll(12)}`);
    }), 2))) : '';
    const rings = [[1150, 854, 84, 8], [1423, 947, 121, 14], [1306, 792, 59, 5]].map(
      ([x, y, rx, ry], i) => at(x, y, repeat(2, j => cycle('scale', '.18;.8;1.18', 4,
        (i * 13 + j * 5) / 10, .4, `<ellipse rx="${rx}" ry="${ry}"/>`, 0)))).join('');
    return fill('url(#lake)', 'M0 737H1920V1080H0Z') + reflections +
      oval('url(#halo)', 1320, 748, 453, 239) +
      layer(.5, motion('water', fill(a, shine))) + layer(.34, line(ink, ripples, 2)) +
      layer(.76, motion('water backwash', line(glint, repeat(34, i =>
        `M${1290 - roll(69)} ${742 + i*7}h${40 + roll(113)}`), 2))) +
      group(`stroke="${glint}" stroke-width="2" fill="none" opacity=".72"`, rings);
  }

  function foreground() {
    const shore = fill(night, 'M0 713Q719 745 896 792L1126 816 695 838 816 887 0 953ZM1920 795Q1773 840 1508 871L1793 892 1920 934Z') +
      fill(black, 'M0 839Q789 857 1072 985L1234 1005 939 1016 1215 1080H0ZM1920 891Q1781 894 1488 1080H1920Z');
    let edge = '';
    if (summer || id === 'patrick') {
      defs.push(symbol('sprig', line(black, 'M0 0Q25-42 0-93', 5) +
        fill(black, 'M6-23Q-31-35-37-70Q-2-56 6-23M9-43Q15-73 46-77Q31-52 9-43Z') + use('icon', 0, -93, 1.48)));
      edge = repeat(16, i => use('sprig', 567 + i * 39, 951 + Math.round(i * 8), .56 + roll(141) / 100)) +
        repeat(8, i => use('sprig', 1615 + i * 48, 1080 - i * 16, 1 + roll(145) / 100));
    } else if (!town) {
      edge = use('tree', 622, 927, 3.95) + use('tree', 765, 944, 2.6) +
        use('tree', 1853, 960, 3.84) + use('tree', 1738, 1014, 2.2);
    } else {
      // Rooftop aerials and their suspension wires.
      const aerial = line(black, 'M-61 0 0-383 61 0M0-383V-435M-56-36 39-121-27-205 14-287-6-338M55-36-39-121 27-205-14-287 6-338M-53-274H53M-41-319H41', 6) +
        motion('glint', dot(a, 0, -438, 6) + dot('url(#glow)', 0, -438, 21));
      edge = at(727, 969, aerial, .84) + at(1854, 970, aerial, .51) +
        line(black, 'M-32 728Q326 849 683 739M771 739Q1280 947 1828 830M1880 830Q1963 848 2125 815', 3) +
        line(black, 'M-32 642Q326 829 693 701M761 701Q1271 918 1833 807M1875 807Q1963 833 2125 785', 1.5);
    }
    return shore + edge;
  }

  function air() {
    // Reuse the three wind layers for drifting confetti, lamps and embers.
    const lamps = ['lunar', 'midautumn', 'lanterns', 'diwali'].includes(id);
    const fall = !lamps && (snow || land === 'autumn' || id === 'carnival');
    const icons = lamps || snow || summer || ['patrick','halloween','carnival','bonfire'].includes(id);
    if (snow) {
      defs.push(symbol('flake', line(glint, 'M-8 0H8M-4-7 4 7M-4 7 4-7M-6-3-3 0-6 3M6-3 3 0 6 3', 1.5)));
    }
    const flecks = repeat(3, j => {
      const dust = line(glint, repeat(55, () => `M${roll(1920)} ${roll(1240)-80}h${1+roll(3)}`), j+1);
      const shapes = icons ?
        repeat(snow ? 24 : 10, i => use(snow ? 'flake' : 'icon',
          snow ? 480 + roll(1440) : (i%2 ? 652 : 1620) + roll(380), roll(1080), (lamps ? .6 : .28) + roll(70)/100)) : '';
      const wind = lamps ? '-20 215;16 0;4 -205' : fall ? '-70 -235;34 0;7 235' : '-55 120;82 -135';
      return cycle('translate', wind, [8, 6.7, 5.4][j], [4, 6, .9][j], .24, dust + shapes);
    });
    return layer(.82, flecks);
  }

  const [celestial, centerpiece] = focus();
  const body = sky() + celestial + ridges() + horizon() + centerpiece + water() +
    foreground() + air() + fill('url(#dusk)', 'M0 0H1920V1080H0Z');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice">
<title>Crimson Core / ${name}</title>
${style}
<defs>${defs.join('\n')}</defs>
${body}
</svg>
`;
}

function emit(file, data) {
  if (check) {
    if (fs.readFileSync(file, 'utf8') !== data) throw new Error(`Stale ${file}, run node scripts/login-holidays.cjs`);
  } else fs.writeFileSync(file, data);
}

// Include even rare subdivision events, plus the Father's Day and Juneteenth overlap.
const calendars = path.join(src, 'calendars');
const artwork = fs.readdirSync(calendars).filter(file => file.endsWith('.json')).flatMap(file =>
  JSON.parse(fs.readFileSync(path.join(calendars, file), 'utf8')).events.map(event => event.art));
const days = new Set(['joint', ...artwork].sort());
for (const id of Object.keys(shared.ccFestivals)) assert(days.has(id), 'Orphaned holiday artwork: ' + id);
assert.equal(days.size, 41);
if (!check) fs.mkdirSync(output, {recursive: true});
const catalog = {};
for (const id of days) {
  const theme = shared.holidayArt(id);
  const svg = landscape(id, theme);
  assert.doesNotMatch(svg, /undefined|NaN|<script|<foreignObject|href="(?!#)|url\((?!#)/i);
  for (const [, ref] of svg.matchAll(/(?:href="|url\()#([\w-]+)/g)) assert(svg.includes(`id="${ref}"`));
  catalog[id] = {name: theme.name, colors: theme.colors};
  emit(path.join(output, id + '.svg'), svg);
}
assert.deepEqual(fs.readdirSync(output).filter(x => x.endsWith('.svg')).sort(), [...days].map(id => id + '.svg').sort());
emit(path.join(src, 'login-holidays.json'), JSON.stringify(catalog, null, 2) + '\n');
console.log(`${check ? 'Verified' : 'Generated'} ${days.size} holiday login scenes and palettes`);
