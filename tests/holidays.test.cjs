const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ccCalendars = Object.fromEntries(fs.readdirSync(__dirname+'/../src/calendars').map(file =>
  [file.slice(0,-5),JSON.parse(fs.readFileSync(__dirname+'/../src/calendars/'+file,'utf8'))]));
const calendar = {ccCalendars};
for (const file of ['../src/festivals.js', 'design.js', 'holidays.js']) {
  vm.runInNewContext(fs.readFileSync(__dirname + '/../scripts/' + file, 'utf8'), calendar);
}
const {holidayOn, holidayArt} = calendar;

test('every seasonal header has a matching login scene and stable artwork at rest', () => {
  const source = __dirname + '/../scripts/artwork/holiday-header/';
  const subjects = fs.readdirSync(source).filter(file => file.endsWith('.inc')).sort();
  const catalog = JSON.parse(fs.readFileSync(__dirname + '/../src/login-holidays.json', 'utf8'));
  assert.deepEqual(subjects, Object.keys(catalog).map(id => id + '.inc').sort());
  for (const file of subjects) {
    const id = file.slice(0,-4);
    assert.ok(fs.readFileSync(source + file, 'utf8').includes("case '" + id + "':"), file);
    const {svg} = holidayArt(id);
    assert.equal(holidayArt(id).svg, svg, id + ' changed across renders');
    assert.match(svg, /viewBox="-345 0 690 100"/, id);
    assert.doesNotMatch(svg, /--offset:--|Infinity|<animate|<image/i, id);
    assert.match(svg, /<title>Crimson Core \/ [^<>]+<\/title>/, id);
  }
});

test('only the actual 2026 calendar dates trigger an override', () => {
  const dates = {};
  for (let t = Date.UTC(2026, 0, 1); t < Date.UTC(2027, 0, 1); t += 86400000) {
    const d = new Date(t);
    const id = holidayOn(2026, d.getUTCMonth() + 1, d.getUTCDate());
    if (id) dates[d.toISOString().slice(5, 10)] = id;
  }
  assert.deepEqual(dates, {
    '01-01':'newyear', '01-19':'king', '02-14':'valentine', '02-16':'presidents',
    '03-17':'patrick', '04-05':'easter', '05-10':'mothers', '05-25':'memorial',
    '06-19':'juneteenth', '06-21':'fathers', '07-04':'fourth', '09-07':'labor',
    '10-12':'october', '10-31':'halloween', '11-11':'veterans', '11-26':'thanksgiving',
    '12-24':'eve', '12-25':'christmas', '12-31':'countdown'
  });
  const themes = [...Object.values(dates), 'joint'].map(holidayArt);
  assert.equal(new Set(themes.map(t=>t.colors.accent)).size, themes.length);
  assert.equal(new Set(themes.map(t=>t.svg)).size, themes.length);
  for (const {svg} of themes) {
    assert.doesNotMatch(svg, /undefined|NaN|<script|<foreignObject|href="(?!#)/i);
    for (const [,id] of svg.matchAll(/(?:href="|url\()#([\w-]+)/g)) assert.ok(svg.includes('id="' + id + '"'));
  }
  for (const id of ['countdown','fourth','labor','valentine','newyear','juneteenth','veterans']) {
    assert.match(holidayArt(id).svg, /<circle class="ring"[^>]*r="42"/, id);
  }
});

test('movable dates, leap years, overlapping celebrations and actual weekend dates', () => {
  for (const [year,month,day] of [[2024,3,31],[2025,4,20],[2027,3,28],[2038,4,25],[2285,3,22]]) {
    assert.equal(holidayOn(year,month,day), 'easter');
  }
  assert.equal(holidayOn(2033,6,19), 'joint');
  assert.equal(holidayOn(2027,5,31), 'memorial');
  assert.equal(holidayOn(2028,11,23), 'thanksgiving');
  assert.equal(holidayOn(2027,7,5), null);
  assert.equal(holidayOn(2028,2,29), null);
});

test('regional choices keep local observances and resolve overlapping exclusions', () => {
  assert.equal(holidayOn(2033, 6, 19, 'us', 'fathers'), 'juneteenth');
  assert.equal(holidayOn(2033, 6, 19, 'us', 'juneteenth'), 'fathers');
  assert.equal(holidayOn(2033, 6, 19, 'us', 'fathers,juneteenth'), null);
  assert.equal(holidayOn(2033, 6, 19, 'ca'), 'fathers');
  assert.equal(holidayOn(2026, 10, 12, 'ca'), 'thanksgiving');
  assert.equal(holidayOn(2026, 7, 1, 'ca'), 'canada');
  assert.equal(holidayOn(2026, 7, 4, 'ca'), null);
  assert.equal(holidayOn(2026, 9, 6, 'au'), 'fathers');
  assert.equal(holidayOn(2026, 1, 26, 'au'), 'australia');
  assert.equal(holidayOn(2026, 7, 4, 'international'), null);
  assert.equal(holidayOn(2026, 12, 25, 'international'), 'christmas');
  assert.equal(holidayOn(2026, 12, 25, 'international', 'christmas'), null);
});
