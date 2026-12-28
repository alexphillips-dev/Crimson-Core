// The initial paint and midnight timer use the same server calendar and illustration.
function baseHoliday(year, month, day) {
  const weekday = new Date(Date.UTC(year, month - 1, day)).getUTCDay();
  const week = Math.ceil(day / 7);
  const fixed = {
    101: 'newyear', 214: 'valentine', 317: 'patrick', 619: 'juneteenth', 704: 'fourth',
    1031: 'halloween', 1111: 'veterans', 1224: 'eve', 1225: 'christmas', 1231: 'countdown'
  };
  if (weekday === 1) {
    if (month === 1 && week === 3) return 'king';
    if (month === 2 && week === 3) return 'presidents';
    if (month === 5 && day >= 25) return 'memorial';
    if (month === 9 && week === 1) return 'labor';
    if (month === 10 && week === 2) return 'october';
  }
  if (month === 11 && weekday === 4 && week === 4) return 'thanksgiving';
  if (weekday === 0) {
    if (month === 5 && week === 2) return 'mothers';
    if (month === 6 && week === 3) return day === 19 ? 'joint' : 'fathers';
    // Gregorian Easter (Meeus/Jones/Butcher). All arithmetic is calendar-only.
    if (month === 3 || month === 4) {
      const floor = Math.floor;
      const a = year % 19, b = floor(year / 100), c = year % 100;
      const g = floor((b - floor((b + 8) / 25) + 1) / 3);
      const h = (19*a + b - floor(b/4) - g + 15) % 30;
      const l = (32 + 2*(b % 4) + 2*floor(c/4) - h - c % 4) % 7;
      const date = h + l - 7*floor((a + 11*h + 22*l)/451) + 114;
      if (month === floor(date / 31) && day === date % 31 + 1) return 'easter';
    }
  }
  return fixed[month * 100 + day] || null;
}

function holidayOn(year, month, day, region = 'us', skip = '') {
  let id = baseHoliday(year, month, day);
  const excluded = skip.split(',');
  if (id === 'joint') {
    const dad = !excluded.includes('fathers');
    const june = region === 'us' && !excluded.includes('juneteenth');
    id = dad ? (june ? 'joint' : 'fathers') : (june ? 'juneteenth' : null);
  }
  const shared = ['newyear','valentine','patrick','easter','halloween','eve','christmas','countdown'];
  const family = id === 'mothers' || (id === 'fathers' && region === 'ca');
  if (region !== 'us' && !shared.includes(id) && !(family && region !== 'international')) {
    if (region === 'ca') {
      if (month === 7 && day === 1) id = 'canada';
      else if (id === 'october') id = 'thanksgiving';
      else if (id !== 'labor') id = null;
    } else if (region === 'au') {
      if (month === 1 && day === 26) id = 'australia';
      else if (month === 9 && day <= 7 && !new Date(Date.UTC(year, 8, day)).getUTCDay()) id = 'fathers';
      else id = null;
    } else id = null;
  }
  return excluded.includes(id) ? null : id;
}

function calendarFormat(zone) {
  return new Intl.DateTimeFormat('en-US', {
    timeZone: zone, year: 'numeric', month: 'numeric', day: 'numeric'
  });
}

function holidayAt(formatter, now, region, skip) {
  const parts = Object.fromEntries(formatter.formatToParts(now).map(p => [p.type, Number(p.value)]));
  return holidayOn(parts.year, parts.month, parts.day, region, skip);
}

function installHoliday(key, theme) {
  const existing = document.getElementById('crimson-core-season');
  if (existing?.dataset.key === key) return existing;
  existing?.remove();
  // Use the very same composition as a still image for reduced motion.
  const image = svg => 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")';
  const title = '' /*WORDMARK*/;
  const style = document.createElement('style');
  style.id = 'crimson-core-season';
  style.dataset.key = key;
  style.scene = theme.svg;
  // The panel can be parsed before its deferred preview handler runs.
  const match = '[data-crimson-core="' + key + '"]';
  const selector = ':is(html' + match + ',html' + match + ' :is(#crimson-core-settings,#crimson-core-sample),' +
    ':is(#crimson-core-settings,#crimson-core-sample)' + match + ')';
  style.textContent = selector + '{--crimson-core-art:none;--crimson-core-panorama:' +
    image(theme.svg) + ';}' + selector + '[data-crimson-core-wordmark]{--crimson-core-title:' +
    image(title.replace('#ff343e', theme.colors.accent)) + ';}';
  document.head.append(style);
  return style;
}
