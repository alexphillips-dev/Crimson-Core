(() => {
  'use strict';
  const host = document.getElementById('cc-holiday-manager');
  const form = host?.closest('form');
  const editor = form?.crimsonCoreEditor;
  if (!editor || host.dataset.bound || !globalThis.ccHoliday) return;
  host.dataset.bound = '1';
  const {t, read, apply} = editor;
  const {holidayDates, holidayEnabled, holidayMatch, holidayPreferences} = globalThis.ccHoliday;
  const calendars = globalThis.ccCalendars ??= {};
  const clock = document.getElementById('crimson-core-start')?.dataset;
  const localDate = new Intl.DateTimeFormat('en-CA', {
    timeZone:clock?.zone, year:'numeric', month:'2-digit', day:'2-digit'
  });
  const serverNow = () => {
    const parts = Object.fromEntries(localDate.formatToParts(globalThis.ccHoliday.now()).map(p=>[p.type,Number(p.value)]));
    return [parts.year,parts.month,parts.day];
  };
  let [currentYear,month,day] = serverNow();
  let year = currentYear, cursor = month, today = month * 100 + day;
  const stamp = (year,md) => Date.UTC(year,Math.floor(md/100)-1,md%100);
  const format = options => new Intl.DateTimeFormat(form.lang || 'en', {...options, timeZone:'UTC'});
  const monthName = format({month:'long'});
  const dateLabel = format({month:'short', day:'numeric'});
  const categories = {
    national:t('National'), regional:t('Regional'), memorial:t('Commemoration'),
    family:t('Family'), cultural:t('Cultural'), seasonal:t('Seasonal'), international:t('International')
  };
  const filters = {all:t('All'), enabled:t('Enabled'), skipped:t('Skipped'), upcoming:t('Upcoming'), regional:t('Regional')};
  let region, area, requested, loading, last = '', filter = 'all';
  let events = [], months = [], shown = [], source = [], dateRules = '', joint;
  const byDate = new Map(), winners = new Map();
  const dateText = md => dateLabel.format(stamp(year, md));
  const ids = raw => new Set((raw || '').split(',').filter(Boolean));
  const node = (tag, className, text) => {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  };
  const button = (text, action) => {
    const item = node('button', '', text);
    item.type = 'button';
    item.dataset.ccHolidayAction = action;
    return item;
  };
  const status = node('small', 'cc-hm-status');
  status.setAttribute('role', 'status');
  const retry = button(t('Retry'), 'retry');
  retry.hidden = true;
  const body = node('div', 'cc-hm-body');
  const division = node('div', 'cc-row');
  const areaLabel = node('label', 'crimson-core-option');
  division.append(areaLabel);
  const selector = node('select');
  selector.id = 'cc-holiday-area';
  areaLabel.append(node('strong', '', t('State, province or region')), selector);
  const advanced = node('details', 'cc-hm-advanced');
  advanced.append(node('summary', '', t('Advanced calendar settings')));
  function preference(name, label, options) {
    const row = node('label', 'cc-hm-area');
    const select = node('select');
    select.id = 'cc-holiday-' + name;
    for (const [value, text] of Object.entries(options)) select.add(new Option(text, value));
    select.addEventListener('change', () => write(name));
    row.append(node('strong', '', label), select);
    advanced.append(row);
    return select;
  }
  const mode = preference('mode', t('Holiday dates'), {
    actual:t('Actual dates'), observed:t('Observed dates'), both:t('Actual and observed')
  });
  const span = preference('span', t('Multi-day holidays'), {
    full:t('All days'), first:t('First day only')
  });
  const categoryList = node('div', 'cc-hm-categories');
  const categoryInputs = new Map();
  for (const [key, title] of Object.entries(categories)) {
    const label = node('label');
    const input = node('input');
    input.type = 'checkbox';
    input.setAttribute('role', 'switch');
    input.dataset.ccCategory = key;
    input.addEventListener('change', () => write('groups', input));
    categoryInputs.set(key, input);
    label.append(node('span', '', title), input);
    categoryList.append(label);
  }
  advanced.append(node('strong', '', t('Holiday categories')), categoryList,
    node('small', '', t('Individual choices override their category. Observed dates use the actual date when no alternate date is listed.')));
  const overview = node('div', 'cc-hm-overview');
  const total = node('strong'), next = node('small');
  overview.setAttribute('role', 'status');
  overview.append(total, next);
  const choices = node('div', 'cc-hm-filters');
  choices.setAttribute('role', 'group');
  choices.setAttribute('aria-label', t('Filter holidays'));
  const tabs = {};
  for (const [key, title] of Object.entries(filters)) {
    const tab = node('button', '', title);
    tab.type = 'button';
    tab.dataset.ccHolidayFilter = key;
    tab.append(' ', node('span'));
    choices.append(tab);
    tabs[key] = tab;
  }
  const actions = node('div', 'cc-hm-actions');
  const enable = button(t('Enable all'), 'enable'), skip = button(t('Skip all'), 'skip');
  const reset = button(t('Reset calendar'), 'reset');
  const fold = button(t('Collapse'), 'collapse');
  actions.append(enable, skip, reset, fold);
  const empty = node('small', 'cc-hm-empty');
  const list = node('div', 'cc-hm-list');
  const navigator = node('details','cc-hm-calendar');
  const jump = node('summary','',t('Calendar view'));
  const tools = node('div','cc-hm-actions');
  const yearChoice = node('select');
  yearChoice.id = 'cc-holiday-year';
  yearChoice.setAttribute('aria-label',t('Preview year'));
  for (let y=Math.min(currentYear,2024); y<=Math.max(currentYear,2050); y++) yearChoice.add(new Option(y,y));
  yearChoice.value = year;
  const calendarMonth = node('strong');
  const grid = node('div','cc-hm-grid');
  const prev = button('‹','back'), forward = button('›','forward');
  prev.setAttribute('aria-label',t('Previous month'));
  forward.setAttribute('aria-label',t('Next month'));
  tools.append(prev,calendarMonth,yearChoice,forward,button(t('Today'),'today'));
  navigator.append(jump,tools,grid);
  // Keep the region row in the same sizing container as the calendar and motion rows.
  const details = node('div', 'cc-hm-details');
  details.append(overview, advanced, navigator, choices, actions, empty, list);
  body.append(division, details);

  function preview(event) {
    document.dispatchEvent(new CustomEvent('cc:holiday-preview',{detail:event}));
  }
  function calendarGrid() {
    if (!navigator.open) return;
    const first = new Date(Date.UTC(year,cursor-1,1));
    calendarMonth.textContent = monthName.format(first);
    const cells = document.createDocumentFragment();
    const weekday = format({weekday:'short'});
    for (let i=0;i<7;i++) cells.append(node('small','',weekday.format(Date.UTC(2024,0,1+i))));
    const count = new Date(Date.UTC(year,cursor,0)).getUTCDate();
    for (let d=1;d<=count;d++) {
      const md = cursor*100+d;
      const items = byDate.get(md) || [];
      const cell = items.length ? button(d,'preview') : node('span','',d);
      if (d===1) cell.style.gridColumnStart = (first.getUTCDay()+6)%7+1;
      if (year===currentYear && cursor*100+d===today) cell.setAttribute('aria-current','date');
      if (items.length) {
        const active = winners.get(md);
        cell.title = items.map(e=>t(e.name)).join(' · ');
        if (active && items.length > 1) cell.title += ' · ' + t('Uses {name}', {name:t(active.name)});
        cell.setAttribute('aria-label', d+' · '+cell.title);
        cell.classList.toggle('cc-hm-skipped',!active);
        cell.addEventListener('click',()=>preview(active || items[0]));
      }
      cells.append(cell);
    }
    grid.replaceChildren(cells);
  }
  function browse(y,m) {
    if (y<Number(yearChoice.options[0].value) || y>Number(yearChoice.options[yearChoice.length-1].value)) return;
    cursor = m;
    if (year===y) return calendarGrid();
    year = y;
    yearChoice.value = y;
    today = y===currentYear ? month*100+day : y<currentYear ? 1300 : 0;
    const cfg = read();
    build(calendars[region], holidayPreferences(cfg.holidaySkip, region));
    paint(cfg);
  }
  yearChoice.addEventListener('change',()=>browse(Number(yearChoice.value),cursor));
  navigator.addEventListener('toggle', calendarGrid);
  tools.addEventListener('click', e=>{
    const action=e.target.dataset.ccHolidayAction;
    if (action==='today') browse(currentYear,month);
    if (action==='back') browse(cursor===1 ? year-1 : year, cursor===1 ? 12 : cursor-1);
    if (action==='forward') browse(cursor===12 ? year+1 : year,cursor===12 ? 1 : cursor+1);
  });
  const thumbnails = new IntersectionObserver(entries=>{
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      const el=entry.target;
      thumbnails.unobserve(el);
      let art;
      try { art = globalThis.ccHoliday.holidayArt(el.dataset.art); }
      catch { continue; } // A partial upgrade should leave the text button usable.
      if (!art) continue;
      const thumb = node('img');
      thumb.alt = '';
      thumb.src='data:image/svg+xml,'+encodeURIComponent(art.svg);
      el.prepend(thumb);
    }
  });
  host.replaceChildren(status, retry, body);
  // A failed festival script leaves the editor usable without thumbnails.
  // Restore only the current calendar after either the timed or manual retry.
  if (!globalThis.ccPanorama) {
    document.addEventListener('load', function ready({target}) {
      if (target.id !== 'cc-festival-art' || !globalThis.ccPanorama) return;
      document.removeEventListener('load', ready, true);
      for (const button of body.querySelectorAll('[data-art]')) thumbnails.observe(button);
      document.dispatchEvent(new Event('crimson-core:appearance'));
    }, true);
  }

  // CSV exclusions apply to every matching event, including countries added
  // after CSV saves were introduced. Preserve them without fetching calendars.
  function preferences(raw) {
    if (raw.startsWith('{')) return JSON.parse(raw);
    if (!raw) return {};
    const result = {};
    const skipped = raw.split(',');
    for (const [list, regions] of Object.entries(JSON.parse(host.dataset.legacy))) {
      const allowed = ids(list);
      const off = skipped.filter(id => allowed.has(id)).join(',');
      if (off) for (const code of regions) result[code] = {off};
    }
    return result;
  }

  function write(action, items) {
    const cfg = read();
    if (cfg.region !== region || body.hidden) return;
    const all = preferences(cfg.holidaySkip);
    const row = action === 'reset' ? {} : all[region] || {};
    if (action === 'area') {
      if (selector.value) row.area = selector.value;
      else delete row.area;
    } else if (action === 'mode' || action === 'span') {
      const select = action === 'mode' ? mode : span;
      if (select.selectedIndex === 0) delete row[action];
      else row[action] = select.value;
    } else if (action === 'groups') {
      const groups = ids(row.groups ?? 'international');
      if (items.checked) groups.delete(items.dataset.ccCategory);
      else groups.add(items.dataset.ccCategory);
      row.groups = [...groups].sort().join(',');
      if (row.groups === 'international') delete row.groups;
    } else if (action !== 'reset') {
      // An explicit choice overrides its category only when they differ.
      // Preserve other dates, including those in a different subdivision.
      const overrides = {on:ids(row.on), off:ids(row.off)};
      const groups = ids(row.groups ?? 'international');
      for (const {id, category} of items) {
        overrides.on.delete(id);
        overrides.off.delete(id);
        if (action === 'enable' && groups.has(category)) overrides.on.add(id);
        if (action === 'skip' && !groups.has(category)) overrides.off.add(id);
      }
      for (const [key, values] of Object.entries(overrides)) {
        if (values.size) row[key] = [...values].sort().join(',');
        else delete row[key];
      }
    }
    if (Object.keys(row).length) all[region] = row;
    else delete all[region];
    const value = Object.keys(all).length ? JSON.stringify(all) : '';
    if (value.length > 16384) {
      status.textContent = t('Calendar preferences are full. Enable some skipped dates before saving more.');
      status.hidden = false;
      paint(cfg);
      return;
    }
    status.hidden = true;
    apply({holidaySkip:value});
  }

  // An initial preview script failure can leave this manager running alone.
  // Replay the current selection when the preview is successfully retried.
  host.addEventListener('cc:holiday-preview-ready', () => {
    if (region && !body.hidden) paint(read());
  });

  function syncFold() {
    const opened = months.some(group => !group.box.hidden && group.box.open);
    fold.dataset.ccHolidayAction = opened ? 'collapse' : 'expand';
    fold.textContent = opened ? t('Collapse') : t('Expand');
  }

  function build(calendar, prefs) {
    const switched = region !== calendar.region;
    region = calendar.region;
    area = prefs.area || '';
    dateRules = (prefs.mode || 'actual') + '/' + (prefs.span || 'full');
    if (switched) {
      filter = 'all';
      const areas = Object.entries(calendar.areas || {});
      division.hidden = !areas.length;
      selector.replaceChildren(new Option(t('National calendar only'), ''));
      for (const [key, name] of areas) selector.add(new Option(name, key));
    }
    selector.value = area;
    thumbnails.disconnect();
    source = calendar.events.filter(event => !event.areas || event.areas.includes(area));
    for (const [category, input] of categoryInputs) {
      input.parentElement.hidden = !source.some(event => event.category === category);
    }
    span.parentElement.hidden = !prefs.span && !source.some(event =>
      holidayDates(event, year, {...prefs, mode:'actual', span:'full'}).length > 1);
    byDate.clear();
    events = [];
    for (const record of source) {
      const dateKeys = holidayDates(record, year, prefs);
      if (!dateKeys.length) continue;
      const event = {...record, dateKeys, dateKey:dateKeys[0], caption:dateKeys.map(dateText).join(' · ')};
      events.push(event);
      for (const md of dateKeys) {
        if (!byDate.has(md)) byDate.set(md, []);
        byDate.get(md).push(event);
      }
      createRow(event);
    }
    events.sort((a, b) => a.dateKey - b.dateKey);
    regroup();
  }

  // Keep one row and one switch for each holiday. For Upcoming, group by
  // its next occurrence even if the first day was in a previous month.
  function regroup() {
    const grouped = new Map();
    const fragment = document.createDocumentFragment();
    for (const event of events) {
      const visibleDates = filter === 'upcoming' ? event.dateKeys.filter(md => md >= today) : event.dateKeys;
      event.displayDate = visibleDates[0] || event.dateKey;
      event.time.dateTime = new Date(stamp(year, event.displayDate)).toISOString().slice(0, 10);
      event.time.textContent = visibleDates.map(dateText).join(' · ');
    }
    for (const event of [...events].sort((a, b) => a.displayDate - b.displayDate)) {
      const number = Math.floor(event.displayDate / 100);
      const date = new Date(stamp(year, event.displayDate));
      let group = grouped.get(number);
      if (!group) {
        const box = node('details');
        box.dataset.ccMonth = String(number);
        box.open = true;
        const title = monthName.format(date);
        const heading = node('summary', '', title);
        const count = node('span');
        heading.append(' ', count);
        const tools = node('div', 'cc-hm-month-tools');
        const on = button(t('Enable month'), 'enable'), off = button(t('Skip month'), 'skip');
        for (const control of [on, off]) {
          control.setAttribute('aria-label', control.textContent + ' · ' + title);
          tools.append(control);
        }
        box.append(heading, tools);
        box.addEventListener('toggle', syncFold);
        group = {box, count, on, off, items:[]};
        grouped.set(number, group);
        fragment.append(box);
      }
      group.items.push(event);
      group.box.append(event.row);
    }
    months = [...grouped.values()];
    list.replaceChildren(fragment);
  }

  function createRow(event) {
      const row = node('div', 'cc-hm-row');
      row.dataset.ccEvent = event.id;
      row.dataset.ccArt = event.art;
      const label = node('label');
      const time = node('time');
      const desc = node('span');
      const overlap = node('small', 'cc-hm-overlap');
      const category = node('small');
      desc.append(node('strong', '', t(event.name)), category, overlap);
      const input = node('input');
      input.type = 'checkbox';
      input.setAttribute('role', 'switch');
      input.addEventListener('change', () => write(input.checked ? 'enable' : 'skip', [event]));
      label.append(time, desc, input);
      const sample = button(t('Preview'),'preview');
      sample.dataset.art = event.art;
      sample.setAttribute('aria-label',t('Preview')+' · '+t(event.name));
      sample.addEventListener('click',()=>preview(event));
      const inherit = button('↺', 'inherit');
      inherit.title = t('Use category setting');
      inherit.setAttribute('aria-label', inherit.title + ' · ' + t(event.name));
      inherit.addEventListener('click', () => write('inherit', [event]));
      row.append(label,inherit,sample);
      thumbnails.observe(sample);
      Object.assign(event, {row, input, time, categoryLabel:category, overlap, inherit});
  }

  function paint(cfg) {
    const prefs = holidayPreferences(cfg.holidaySkip, region);
    const overrides = ids([prefs.off, prefs.on].join(','));
    const disabled = ids(prefs.groups ?? 'international');
    yearChoice.value = year;
    for (const [key, input] of categoryInputs) input.checked = !disabled.has(key);
    selector.value = prefs.area || '';
    mode.value = prefs.mode || 'actual';
    span.value = prefs.span || 'full';
    winners.clear();
    const previousJoint = joint;
    joint = null;
    let upcomingDate;
    for (const [md, items] of byDate) {
      let winner = holidayMatch(items, year, md, prefs);
      if (!winner) continue;
      if (winner.id === 'joint') {
        joint = previousJoint?.row === items[0].row ? previousJoint : {
          ...winner, dateKey:md, dateKeys:[md], caption:dateText(md), row:items[0].row, input:items[0].input
        };
        winner = joint;
      }
      winners.set(md, winner);
      if (md >= today && (!upcomingDate || md < upcomingDate)) upcomingDate = md;
    }
    const counts = {all:events.length, enabled:0, skipped:0, upcoming:0, regional:0};
    const focused = document.activeElement;
    shown = [];
    for (const event of events) {
      const enabled = holidayEnabled(event, prefs);
      const regional = event.category === 'regional', upcoming = event.dateKeys.some(md => md >= today);
      event.input.checked = enabled;
      event.inherit.hidden = !overrides.has(event.id);
      event.categoryLabel.textContent = categories[event.category] + (event.inherit.hidden ? '' : ' · ' + t('Override'));
      const shared = event.dateKeys.filter(md => byDate.get(md).length > 1 && winners.has(md) &&
        (filter !== 'upcoming' || md >= today));
      event.overlap.hidden = !shared.length;
      event.overlap.textContent = shared.map(md => dateText(md) + ' · ' +
        t('Uses {name}', {name:t(winners.get(md).name)})).join(' / ');
      counts[enabled ? 'enabled' : 'skipped']++;
      if (regional) counts.regional++;
      if (upcoming) counts.upcoming++;
      const matches = {all:true, enabled, skipped:!enabled, upcoming, regional};
      event.row.hidden = !matches[filter];
      if (!event.row.hidden) shown.push(event);
    }
    total.textContent = year + ' · ' + t('{enabled} of {total} enabled', {enabled:counts.enabled, total:counts.all});
    calendarGrid();
    const upcoming = winners.get(upcomingDate);
    document.dispatchEvent(new CustomEvent('cc:holiday-list',{detail:{events,today,year,upcoming,joint}}));
    next.textContent = !cfg.holidays || !cfg.enabled ? t('Holiday themes are off. Your selections are saved with your settings.') :
      upcoming ? t('Next holiday') + ' · ' + dateText(upcomingDate) + ' · ' + t(upcoming.name) : t('No more enabled dates this year.');
    if (cfg.holidays && cfg.enabled && upcoming && year===currentYear) {
      const days = (stamp(year,upcomingDate)-stamp(year,today))/86400000;
      next.textContent += ' · ' + new Intl.RelativeTimeFormat(form.lang || 'en',{numeric:'auto'}).format(days,'day');
    }
    for (const [key, tab] of Object.entries(tabs)) {
      tab.setAttribute('aria-pressed', String(key === filter));
      tab.lastElementChild.textContent = counts[key];
    }
    for (const group of months) {
      const items = group.items.filter(e => !e.row.hidden);
      group.box.hidden = !items.length;
      const enabled = items.filter(e => e.input.checked).length;
      group.count.textContent = enabled + ' / ' + items.length;
      group.on.disabled = enabled === items.length;
      group.off.disabled = !enabled;
    }
    empty.hidden = shown.length > 0;
    empty.textContent = filter === 'regional' && !division.hidden && !area ?
      t('Choose a state, province or region to include local dates.') : t('No holidays match this filter.');
    enable.textContent = filter === 'all' ? t('Enable all') : t('Enable filtered dates');
    skip.textContent = filter === 'all' ? t('Skip all') : t('Skip filtered dates');
    enable.disabled = shown.every(e => e.input.checked);
    skip.disabled = shown.every(e => !e.input.checked);
    reset.disabled = !prefs.off && !prefs.on && !prefs.area && prefs.groups === undefined && !prefs.mode && !prefs.span;
    fold.disabled = !shown.length;
    syncFold();
    if (list.contains(focused) && focused.closest('[hidden]')) tabs[filter].focus({preventScroll:true});
  }

  selector.addEventListener('change', () => write('area'));
  host.addEventListener('click', event => {
    const control = event.target.closest('button');
    if (!control || control.disabled) return;
    if (control.dataset.ccHolidayFilter) {
      const wasUpcoming = filter === 'upcoming';
      filter = control.dataset.ccHolidayFilter;
      if (wasUpcoming !== (filter === 'upcoming')) regroup();
      paint(read());
      return;
    }
    const action = control.dataset.ccHolidayAction;
    if (action === 'retry') {
      last = '';
      refresh();
    } else if (action === 'expand' || action === 'collapse') {
      for (const group of months) if (!group.box.hidden) group.box.open = action === 'expand';
      syncFold();
    } else if (['enable', 'skip', 'reset'].includes(action)) {
      const box = control.closest('details');
      write(action, box ? shown.filter(item => box.contains(item.row)) : shown);
    }
  });

  // Full editor calendars arrive independently of the PHP first-paint plan.
  // Reject bad rows before replacing that plan or notifying the theme.
  function validCalendar(calendar, code) {
    if (calendar?.region !== code || calendar.partial || !Array.isArray(calendar.events) ||
        !calendar.events.length || !calendar.areas || typeof calendar.areas !== 'object') return false;
    const art = ids(host.dataset.art);
    const seen = new Set();
    const date = md => Number.isInteger(md) && md >= 101 && md <= 1231 &&
      md % 100 > 0 && md % 100 <= new Date(Date.UTC(2024,Math.floor(md/100),0)).getUTCDate();
    const series = (dates, observed) => Array.isArray(dates) && dates.length === 27 &&
      dates.every((md,i) => md === 0 || date(md) || (observed && Number.isInteger(md) &&
        Math.abs(Math.floor(md/10000) - (2024+i)) === 1 && date(md%10000)));
    return calendar.events.every(e => {
      if (!e || typeof e.id !== 'string' || !/^[a-z0-9]+$/.test(e.id) || seen.has(e.id)) return false;
      seen.add(e.id);
      return typeof e.name === 'string' && e.name && art.has(e.art) && Object.hasOwn(categories,e.category) &&
        (e.areas === undefined || (Array.isArray(e.areas) && e.areas.every(key=>Object.hasOwn(calendar.areas,key)))) &&
        (e.days === undefined || (Number.isInteger(e.days) && e.days > 0 && e.days <= 31)) &&
        (e.observed === undefined || series(e.observed,true)) &&
        (date(e.date) || series(e.date,false) || e.date === 'easter' ||
         (typeof e.date === 'string' && /^(?:[1-9]|1[0-2]):[0-6]:[0-4]$/.test(e.date)));
    });
  }

  let digests;
  async function load(code) {
    loading?.abort();
    const request = new AbortController();
    loading = request;
    const retrying = !retry.hidden;
    body.hidden = retry.hidden = true;
    status.hidden = false;
    status.textContent = t('Loading holiday calendar…');
    try {
      if (!/^[a-z]{2}$|^international$/.test(code) || form.getAttribute('action') === '#settings') throw Error();
      // Native Fetch integrity also works on HTTP Unraid hosts. Check the
      // manifest first because invalid integrity metadata is ignored by Fetch.
      digests ??= JSON.parse(host.dataset.integrity);
      const integrity = digests[code];
      if (!integrity || !integrity.split(' ').every(hash => /^sha256-[A-Za-z0-9+/]{43}=$/.test(hash))) throw Error();
      const response = await fetch('/plugins/crimson-core/calendars/' + code + '.json?v=' +
        encodeURIComponent(host.dataset.version), {signal:request.signal, mode:'same-origin', redirect:'error',
          integrity, cache:retrying ? 'reload' : 'default'});
      if (!response.ok) throw Error();
      const calendar = await response.json();
      if (request !== loading || read().region !== code) return;
      if (!validCalendar(calendar,code)) throw Error();
      calendars[code] = calendar;
      loading = null;
      last = '';
      // Recompute the active appearance even when only the page's partial
      // calendar has changed and the draft itself has not.
      document.dispatchEvent(new CustomEvent('crimson-core:appearance', {detail:{calendarLoaded:true}}));
    } catch {
      if (request !== loading || request.signal.aborted) return;
      loading = null;
      status.textContent = t('Could not load this holiday calendar.');
      retry.hidden = false;
    }
  }

  function refresh() {
    const cfg = read();
    const key = [cfg.region, cfg.holidaySkip, cfg.holidays, cfg.enabled].join('|');
    if (last === key) return;
    last = key;
    if (requested !== cfg.region) {
      loading?.abort();
      loading = null;
      requested = cfg.region;
    }
    const calendar = calendars[cfg.region];
    if (!calendar || calendar.partial) {
      if (!loading) load(cfg.region);
      return;
    }
    status.hidden = retry.hidden = true;
    body.hidden = false;
    const prefs = holidayPreferences(cfg.holidaySkip, cfg.region);
    const rules = (prefs.mode || 'actual') + '/' + (prefs.span || 'full');
    if (region !== cfg.region || (prefs.area || '') !== area || rules !== dateRules) build(calendar, prefs);
    paint(cfg);
  }

  // Discard resets dynamic inputs even when the serialized calendar didn't
  // change. Let the editor's post-reset appearance event restore their state.
  form.addEventListener('reset', () => { last = ''; });
  function checkDay() {
    const [y,m,d]=serverNow();
    if (y===currentYear && m===month && d===day) return;
    const follow = year===currentYear;
    currentYear=y; month=m; day=d;
    today = year===y ? m*100+d : year<y ? 1300 : 0;
    if (body.hidden) {
      if (follow && y!==year) {
        year = y;
        cursor = m;
        today = m*100+d;
        dateRules = '';
      }
      return;
    }
    if (follow && y!==year) browse(y,m);
    else {
      if (filter === 'upcoming') regroup();
      paint(read());
    }
  }
  // A day can change without changing artwork, even with Holidays off. Arm
  // one deadline while browsing, using the server zone through DST changes.
  const section = host.closest('[data-cc-section]');
  let midnight;
  function watchDay() {
    clearTimeout(midnight);
    if (document.hidden || section.hidden) return;
    checkDay();
    const now = globalThis.ccHoliday.now();
    let end = Number(clock?.midnight);
    if (!(now >= Number(clock?.dayStart) && now < end)) {
      const current = localDate.format(now);
      let start = now;
      end = now + 27 * 3600000;
      while (end - start > 1) {
        const mid = Math.floor((start + end) / 2);
        if (localDate.format(mid) === current) start = mid;
        else end = mid;
      }
    }
    midnight = setTimeout(watchDay, end - now + 10);
  }
  new MutationObserver(watchDay).observe(section, {attributes:true,attributeFilter:['hidden']});
  document.addEventListener('visibilitychange',watchDay);
  document.addEventListener('crimson-core:calendar',checkDay);
  document.addEventListener('crimson-core:appearance', refresh);
  refresh();
  watchDay();
})();
