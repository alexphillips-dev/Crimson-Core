const test = require('node:test');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const vm = require('node:vm');
const ccCalendars = Object.fromEntries(fs.readdirSync(__dirname+'/../src/calendars').map(file =>
  [file.slice(0,-5),JSON.parse(fs.readFileSync(__dirname+'/../src/calendars/'+file,'utf8'))]));

const web = {ccCalendars};
for (const file of ['holidays.js', 'design.js']) {
  vm.runInNewContext(fs.readFileSync(__dirname + '/../scripts/' + file, 'utf8'), web);
}

// Evaluate a whole batch in one CLI process, without writing any login styles.
function php(code, input = []) {
  return JSON.parse(execFileSync('php', ['-r', "require 'src/lib/Login.php';\n" + code], {
    cwd: __dirname + '/..', encoding: 'utf8', input: JSON.stringify(input),
  }));
}

test('login and WebGUI holidays agree on every local calendar day from 2024 through 2050', () => {
  const dates = php(String.raw`
    $zone = new DateTimeZone('America/New_York');
    $start = new DateTimeImmutable('2024-01-01', $zone);
    $end = new DateTimeImmutable('2051-01-01', $zone);
    foreach (new DatePeriod($start, new DateInterval('P1D'), $end) as $date) {
        $days[$date->format('Y-m-d')] = \CrimsonCore\loginHoliday($date);
    }
    echo json_encode($days, JSON_THROW_ON_ERROR);
  `);
  const themes = new Set();
  for (let t = Date.UTC(2024, 0, 1); t < Date.UTC(2051, 0, 1); t += 86400000) {
    const date = new Date(t);
    const key = date.toISOString().slice(0, 10);
    const expected = web.holidayOn(date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate());
    assert.equal(dates[key], expected, key);
    if (expected) themes.add(expected);
  }
  assert.equal(dates['2033-06-19'], 'joint');
  assert.equal(themes.size, 20);
});

test('login custom accents match WebGUI contrast correction across the RGB range', () => {
  const seeds = ['#29b3fa', '#19b6ce', '#010203', '#ABCDEF'];
  const levels = ['00', '11', '33', '55', '77', '99', 'bb', 'dd', 'ff'];
  for (const r of levels) for (const g of levels) for (const b of levels) seeds.push('#' + r + g + b);
  const colors = php(String.raw`
    $seeds = json_decode(stream_get_contents(STDIN), true, 8, JSON_THROW_ON_ERROR);
    foreach ($seeds as $seed) $colors[] = \CrimsonCore\loginAccent($seed);
    echo json_encode($colors, JSON_THROW_ON_ERROR);
  `, seeds);
  assert.equal(colors.length, seeds.length);
  seeds.forEach((seed, i) => assert.equal(colors[i], web.customColors(seed).accent, seed));
});

test('regional calendars and shared-date exclusions match in PHP and JavaScript', () => {
  for (const [region, skip] of [['us', 'fathers'],['us','juneteenth'],['us','juneteenth,fathers'],
    ['ca',''],['au',''],['international','christmas']]) {
    const days = php(String.raw`
      [$region, $skip] = json_decode(stream_get_contents(STDIN), true, 8, JSON_THROW_ON_ERROR);
      $date = new DateTimeImmutable('2024-01-01', new DateTimeZone('Australia/Sydney'));
      $cfg = ['region' => $region, 'holidaySkip' => $skip];
      for ($i = 0; $i < 9850; ++$i) {
          $days[] = \CrimsonCore\loginHoliday($date, $cfg);
          $date = $date->modify('+1 day');
      }
      echo json_encode($days, JSON_THROW_ON_ERROR);
    `, [region, skip]);
    days.forEach((v, i) => {
      const d = new Date(Date.UTC(2024, 0, 1+i));
      assert.equal(web.holidayOn(d.getUTCFullYear(), d.getUTCMonth()+1, d.getUTCDate(), region, skip),
                   v, [region,skip,d.toISOString()].join(' '));
    });
  }
});
