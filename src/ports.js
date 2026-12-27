// Advisory feedback only. Never intercept Docker's submit, replace its controls,
// or send a typed value to the server.
(() => {
  'use strict';
  const lists = ['configLocation', 'configLocationAdvanced'].map(id => document.getElementById(id)).filter(Boolean);
  const network = document.querySelector('select[name="contNetwork"]');
  if (!lists.length || !network || !document.documentElement.hasAttribute('data-crimson-core')) return;

  const sockets = JSON.parse(document.currentScript.dataset.ports);
  const dialog = document.getElementById('dialogAddConfig');
  const existing = document.querySelector('input[name="existingContainer"]')?.value;
  const driver = name => window.drivers?.[name] || name;
  const shared = name => ['bridge', 'host'].includes(driver(name));
  const protocol = mode => (mode || 'tcp').toLowerCase();
  const decorations = new WeakMap();
  let editing = null;
  let counter = 0;

  function range(text) {
    const match = /^(\d+)(?:-(\d+))?$/.exec(text.trim());
    if (!match) return null;
    const start = Number(match[1]);
    const end = Number(match[2] || match[1]);
    return start >= 1 && end <= 65535 && start <= end ? {start, end} : null;
  }

  // getAllocations() supplies three spans with network, IP and port numbers.
  // It drops protocol and includes stopped containers. Treat a mapping without
  // a matching listener as a reason to review, not a confirmed bind failure.
  const mappings = [];
  let complete = Array.isArray(window.Allocations);
  if (complete) {
    for (const entry of window.Allocations) {
      const parts = /^<span>([^<]*)<\/span><span>[^<]*<\/span><span>([^<]*)<\/span>$/.exec(entry?.Port);
      if (!parts) { complete = false; continue; }
      if (!shared(parts[1]) || parts[2] === '???') continue;
      for (const value of parts[2].split(',')) {
        const port = Number(value);
        if (port >= 1 && port <= 65535) mappings.push({name: entry.Name, port});
        else complete = false;
      }
    }
  }
  // The editable name and a prefilled new template are never proof of ownership.
  const original = existing && shared(window.Settings?.Network) && Array.isArray(window.Settings?.Config)
    ? window.Settings.Config.filter(c => c.Type === 'Port').map(c => ({
        proto: protocol(c.Mode), span: range(String(c.Value || ''))
      })) : [];
  const contains = (span, port) => span && port >= span.start && port <= span.end;

  function check(item, others) {
    const {field, proto, span, required} = item;
    if (!field.value.trim()) return required ? ['bad', 'Enter a host port.'] : ['', ''];
    if (!span) return ['bad', 'Use 1–65535 or an ascending range such as 8000-8010.'];
    const label = proto.toUpperCase();
    const twin = others.find(other => other !== item && other.proto === proto && other.span &&
      span.start <= other.span.end && span.end >= other.span.start);
    if (twin) return ['bad', label + ' port ' + Math.max(span.start, twin.span.start) + ' is repeated in this container.'];
    if (!shared(network.value)) return ['local', 'Valid format. Host ports aren’t checked on this network.'];

    const taken = mappings.find(m => m.name !== existing && contains(span, m.port));
    const busy = sockets[proto]?.find(port => contains(span, port) &&
      !(original.some(o => o.proto === proto && contains(o.span, port)) &&
        (window.Settings.Network === 'host' || mappings.some(m => m.port === port && m.name === existing))));
    if (busy) {
      const owner = mappings.find(m => m.port === busy && m.name !== existing);
      return ['bad', label + ' port ' + busy + ' is in use.' + (owner ? ' Mapped by ' + owner.name + '.' : '')];
    }
    if (taken) return ['review', 'Port ' + taken.port + ' is mapped by ' + taken.name + '. Check its protocol and running state.'];
    if (!complete || !Array.isArray(sockets[proto])) return ['review', 'Port availability could not be fully checked.'];
    return ['ok', label + ' · No conflict detected when the editor opened.'];
  }

  function display(field, state, text) {
    let ui = decorations.get(field);
    if (!ui) {
      const box = document.createElement('span');
      box.className = 'cc-port';
      const mark = document.createElement('span');
      mark.setAttribute('aria-hidden', 'true');
      const message = document.createElement('span');
      message.className = 'cc-port-note';
      message.id = 'cc-port-' + ++counter;
      message.setAttribute('role', 'status');
      const described = field.getAttribute('aria-describedby');
      field.before(box);
      box.append(field, mark);
      (box.closest('.flex-row') || box).after(message);
      ui = {box, mark, message, described};
      decorations.set(field, ui);
    }
    const {box, mark, message, described} = ui;
    if (box.dataset.state === state && message.textContent === text) return;
    box.dataset.state = message.dataset.state = state;
    box.title = message.textContent = text;
    mark.textContent = {ok: '✓', bad: '×', review: '!', local: 'i'}[state] || '';
    if (state) field.setAttribute('aria-describedby', [described, message.id].filter(Boolean).join(' '));
    else if (described !== null) field.setAttribute('aria-describedby', described);
    else field.removeAttribute('aria-describedby');
  }

  function refresh() {
    const rows = [];
    for (const list of lists) {
      // An in-place edit can nest a new ConfigNum inside the old one.
      // Each hidden type belongs to exactly one field, even with repeated IDs.
      for (const type of list.querySelectorAll('input[name="confType[]"]')) {
        const row = type.closest('[id^="ConfigNum"]');
        if (!row || type.value !== 'Port') continue;
        const get = key => row.querySelector('input[name="conf' + key + '[]"]');
        const field = get('Value');
        if (!field || field.type !== 'text') continue;
        rows.push({row, field, span: range(field.value), proto: protocol(get('Mode')?.value),
          required: field.required || get('Required')?.value === 'true'});
      }
    }
    for (const item of rows) display(item.field, ...check(item, rows));

    const field = dialog?.querySelector('input[name="Value"]');
    if (!field) return;
    if (dialog.querySelector('select[name="Type"]')?.value !== 'Port' || field.type !== 'text') {
      const ui = decorations.get(field);
      if (ui) {
        display(field, '', '');
        decorations.delete(field);
        ui.message.remove();
        ui.box.before(field);
        ui.box.remove();
      }
      return;
    }
    const item = {field, span: range(field.value), proto: protocol(dialog.querySelector('[name="Mode"]')?.value),
      required: dialog.querySelector('[name="Required"]')?.value === 'true'};
    display(field, ...check(item, rows.filter(item => item.row !== editing)));
  }

  // Unraid inserts the rows at jQuery ready, then replaces them after edits.
  // Observe just those lists and the existing configuration popup.
  const observer = new MutationObserver(records => {
    if (records.some(({target}) => target === dialog || lists.includes(target) || target.id.startsWith('ConfigNum'))) refresh();
  });
  for (const list of lists) {
    observer.observe(list, {childList: true, subtree: true});
    list.addEventListener('input', event => {
      if (event.target.matches('input[name="confValue[]"]')) refresh();
    });
  }
  if (dialog) {
    document.addEventListener('click', event => {
      const edit = event.target.closest('button[onclick*="editConfigPopup("]');
      if (edit) editing = edit.closest('[id^="ConfigNum"]');
      else if (!dialog.contains(event.target)) editing = null;
    }, true);
    observer.observe(dialog, {childList: true});
    dialog.addEventListener('input', refresh);
    dialog.addEventListener('change', refresh);
  }
  network.addEventListener('change', refresh);
  refresh();
})();
