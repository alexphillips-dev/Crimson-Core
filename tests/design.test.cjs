const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const context = {};
vm.runInNewContext(fs.readFileSync(__dirname + '/../src/festivals.js', 'utf8'), context);
for (const name of ['design', 'holidays']) {
  vm.runInNewContext(fs.readFileSync(__dirname + '/../scripts/' + name + '.js', 'utf8'), context);
}
const {customColors, correctColors, holidayArt} = context;
const css = fs.readFileSync(__dirname + '/../src/tokens.css', 'utf8');
const presets = css.split('}').filter(block => block.includes('--crimson-core-accent:')).map(block =>
  Object.fromEntries([...block.matchAll(/--crimson-core-([\w-]+):\s*(#[\da-f]{6})\s*(?:;|$)/gi)].map(m => m.slice(1))));

// Check output independently of the runtime's luminance and interpolation functions.
function check(theme) {
  const result = correctColors({...presets[0], ...theme});
  function light(name) {
    const value = parseInt(result[name].slice(1), 16);
    const [r,g,b] = [16,8,0].map(n => ((value >> n) & 255) / 255)
      .map(c => c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4));
    return .05 + .2126*r + .7152*g + .0722*b;
  }
  for (const ink of ['text','muted','soft','danger','success','warning','info']) {
    for (const surface of ['bg','panel','raised','hover']) {
      assert.ok(light(ink) / light(surface) >= 4.5, [result.accent, ink, surface].join(' '));
    }
  }
  assert.ok(light('accent') / light('bg') >= 4.5);
  assert.ok(light('soft') / light('bg') >= 4.5);
}
test('all standard and calendar palettes keep normal text readable', () => {
  assert.equal(presets.length, 9);
  for (const colors of presets) check(colors);
  const catalog = JSON.parse(fs.readFileSync(__dirname+'/../src/login-holidays.json','utf8'));
  assert.equal(Object.keys(catalog).length,57);
  const drawings = new Set();
  for (const [id,entry] of Object.entries(catalog)) {
    const {colors,svg} = holidayArt(id);
    check(colors);
    assert.ok(Buffer.byteLength(svg) <= 32768, id);
    const ids = [...svg.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
    assert.equal(new Set(ids).size, ids.length, id + ' has duplicate SVG IDs');
    for (const [,ref] of svg.matchAll(/(?:href="#|url\(#)([\w-]+)/g)) {
      assert.ok(ids.includes(ref), id + ' missing ' + ref);
    }
    const paths = [...svg.matchAll(/ d="([^"]+)"/g)].map(m => m[1]).join(' ');
    assert.ok(!drawings.has(paths), id + ' reuses an existing scene');
    drawings.add(paths);
    assert.deepEqual({...colors},entry.colors);
    assert.doesNotMatch(svg,/undefined|NaN|<script|<foreignObject|href="(?!#)/i);
  }
});
test('custom colors include dark, saturated and near-white extremes', () => {
  for (const r of ['00','44','88','cc','ff']) for (const g of ['00','44','88','cc','ff']) {
    for (const b of ['00','44','88','cc','ff']) check(customColors('#' + r + g + b));
  }
});
