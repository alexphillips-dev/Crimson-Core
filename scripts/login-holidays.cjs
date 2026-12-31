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
vm.runInContext(read('festivals.js'), shared);
vm.runInContext(read('holiday-landmarks.js'), shared);
vm.runInContext(read('holiday-art.js'), shared);
const paint = require('./login-effects.cjs');
const focus = require('./artwork/holiday-login/focus.json');

const mix = shared.mixHex;
const repeat = (n, draw) => Array.from({length: n}, (_, i) => draw(i)).join('');
const group = (attrs, body) => `<g ${attrs}>${body}</g>`;
const at = (x, y, body, scale = 1) => group(`transform="translate(${x} ${y}) scale(${scale})"`, body);
const symbol = (id, body) => group(`id="${id}"`, body);
const use = (id, x, y, size = 1) => `<use href="#${id}" transform="translate(${x} ${y}) scale(${size})"/>`;
const layer = (opacity, body) => group(`opacity="${opacity}"`, body);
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

// Both the moving and reduced-motion versions are embedded in full-rate
// login CSS. Keep only definitions reachable from this scene, including
// local references inside repeated motifs and nested gradients.
function usedDefinitions(defs, body) {
  const table = new Map();
  for (const definition of defs) {
    const key = definition.match(/^<\w+ id="([\w-]+)"/)?.[1];
    assert(key && !table.has(key), 'Invalid or duplicate SVG definition ' + key);
    table.set(key, definition);
  }
  const used = new Set();
  const collect = markup => {
    for (const [, key] of markup.matchAll(/(?:href="|url\()#([\w-]+)/g)) used.add(key);
  };
  collect(body);
  for (const key of used) {
    assert(table.has(key), 'Missing SVG definition ' + key);
    collect(table.get(key));
  }
  return [...table].filter(([key]) => used.has(key)).map(([,item]) => item).join('\n');
}

// There is no default scene. A new calendar image needs its own composition,
// distinct lighting, visual focus, and at least one independent native timeline.
function landscape(id, theme) {
  assert(/^[a-z]+$/.test(id) && Object.hasOwn(focus,id), 'Missing login focal point: '+id);
  const illustrate = require('./artwork/holiday-login/'+id+'.cjs');
  const {a,b,ink,name,colors} = theme;
  let seed = [...id].reduce((s,c)=>(s*31+c.charCodeAt(0))>>>0,1);
  const roll = n => {
    seed = (Math.imul(seed,1664525)+1013904223)>>>0;
    return Math.floor(n*seed/4294967296);
  };
  const defs = [gradient('dusk',[[0,colors.bg,.77],[.31,colors.bg,.55],[.57,colors.bg,0],[.92,colors.bg,0],[1,colors.bg,.17]],'x2="1" y2="0"')];
  const landmark = (key,x,y,scale) => at(x,y,shared.landmark(key,a,b,ink),scale);
  const graphics = paint({...theme,id,defs,roll,cycle,landmark,dot,oval,at,line,fill,layer,group,symbol,use,gradient,repeat,mix,light});
  const body = illustrate(graphics) + fill('url(#dusk)','M0 0H1920V1080H0Z');
  assert(body.includes('<animateTransform'), 'No movement in '+id);
  const style = '<style>@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>';
  // A capped countdown updates its hands once per second from the same
  // 11:55:15 illustration pose as the full SVG. Keep all pivots local.
  const clock = '<style>.mirrored .clock-face{transform:scaleX(-1)}' +
    '@keyframes tick{from{transform:rotate(0turn)}to{transform:rotate(1turn)}}' +
    '@media(prefers-reduced-motion:no-preference){[data-tick] .clock-hand{transform-origin:0 0;' +
    'animation:tick calc(var(--period)*1s) steps(var(--period)) -42915s infinite!important}}</style>';
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice">
<title>Crimson Core / ${name}</title>
${style}${id === 'countdown' ? clock : ''}
<defs>${usedDefinitions(defs, body)}</defs>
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
assert.equal(days.size, 57);
assert.deepEqual(Object.keys(focus).sort(),[...days]);
if (!check) fs.mkdirSync(output, {recursive: true});
const catalog = {};
for (const id of days) {
  const theme = shared.holidayParts(id, mix, true);
  const svg = landscape(id, theme);
  assert(Buffer.byteLength(svg) < 53000, 'Large login artwork: '+id+' '+Buffer.byteLength(svg));
  assert.doesNotMatch(svg, /undefined|NaN|<script|<foreignObject|href="(?!#)|url\((?!#)/i);
  catalog[id] = {name: theme.name, colors: theme.colors};
  emit(path.join(output, id + '.svg'), svg);
}
assert.deepEqual(fs.readdirSync(output).filter(x => x.endsWith('.svg')).sort(), [...days].map(id => id + '.svg').sort());
emit(path.join(src, 'login-holidays.json'), JSON.stringify(catalog, null, 2) + '\n');
console.log(`${check ? 'Verified' : 'Generated'} ${days.size} holiday login scenes and palettes`);
