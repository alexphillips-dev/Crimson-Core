// The same event records drive the WebGUI, login and settings calendar.
const calendars = globalThis.ccCalendars ??= {};
function holidayPreferences(raw, region) {
  return raw?.startsWith('{') ? JSON.parse(raw)[region] || {} : {off:raw};
}
function holidayDate(rule, year) {
  if (Array.isArray(rule)) return rule[year-2024] || 0;
  if (typeof rule === 'number') return rule;
  if (rule === 'easter') {
    const floor = Math.floor;
    const a = year % 19, b = floor(year / 100), c = year % 100;
    const g = floor((b - floor((b + 8) / 25) + 1) / 3);
    const h = (19*a + b - floor(b/4) - g + 15) % 30;
    const l = (32 + 2*(b % 4) + 2*floor(c/4) - h - c % 4) % 7;
    const easter = h + l - 7*floor((a + 11*h + 22*l)/451) + 114;
    return floor(easter/31)*100 + easter%31 + 1;
  }
  const [m,w,n] = rule.split(':').map(Number);
  const d = 1 + (w+7-new Date(Date.UTC(year,m-1,1)).getUTCDay())%7;
  return m*100+d+7*(n?n-1:Math.floor((new Date(Date.UTC(year,m,0)).getUTCDate()-d)/7));
}
function holidayEnabled(e,p) {
  return !(p.off||'').split(',').includes(e.id) && ((p.on||'').split(',').includes(e.id) ||
    !(p.groups??'international').split(',').includes(e.category));
}
function holidayDates(e,y,p) {
  const date = holidayDate(e.date,y);
  const shifts = p.mode && p.mode!=='actual' && e.observed;
  const shift = shifts && shifts[y-2024];
  const list = [];
  if (date && (!shift || p.mode!=='observed')) {
    list.push(date);
    if (e.days && p.span!=='first') {
      for (let i=1;i<e.days;i++) {
        const d = new Date(Date.UTC(y,Math.floor(date/100)-1,date%100+i));
        if (d.getUTCFullYear()===y) list.push((d.getUTCMonth()+1)*100+d.getUTCDate());
      }
    }
  }
  if (shifts) {
    if (shift && shift<=1231) list.push(shift);
    for (const n of [y-1,y+1]) {
      const adjacent = shifts[n-2024];
      if (Math.floor(adjacent/10000)===y) list.push(adjacent%10000);
    }
  }
  return [...new Set(list)].sort((a,b)=>a-b);
}
function holidayMatch(events,y,day,p) {
  let best=null,rank=-1,june,father;
  for (const e of events) {
    if ((e.areas && !e.areas.includes(p.area)) || !holidayEnabled(e,p) || !holidayDates(e,y,p).includes(day)) continue;
    if (e.id==='juneteenth') june=true;
    if (e.id==='fathers') father=true;
    const score = ({regional:4,national:3,international:0})[e.category] ?? (['newyear','christmas'].includes(e.id)?2:1);
    if (score>rank) { rank=score; best=e; }
  }
  return june && father ? {id:'joint',name:'Juneteenth and Father’s Day',art:'joint'} : best;
}
function holidayOn(year,month,day,region='us',skip='') {
  const event=holidayMatch(calendars[region]?.events||[],year,month*100+day,holidayPreferences(skip,region));
  holidayOn.label=event?.name;
  return event?.art || null;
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

// Path construction lives in the seasonal bundle, off the ordinary startup path.
function holidayArt(id) {
  return globalThis.ccPanorama(id, mixHex);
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
