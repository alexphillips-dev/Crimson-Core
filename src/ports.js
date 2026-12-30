// Advisory feedback only. Never intercept Docker's submit, replace its controls,
// or send a typed value to the server.
(() => {
  'use strict';
  const lists = ['configLocation', 'configLocationAdvanced'].map(id => document.getElementById(id)).filter(Boolean);
  const network = document.querySelector('select[name="contNetwork"]');
  if (!lists.length || !network || !document.documentElement.hasAttribute('data-crimson-core')) return;

  const t = window.crimsonCoreText || ((s, fields) => s.replace(/\{(\w+)\}/g, (_, key) => fields[key]));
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
  const allocations = [];
  let complete = Array.isArray(window.Allocations);
  if (complete) {
    for (const entry of window.Allocations) {
      const parts = /^<span>([^<]*)<\/span><span>([^<]*)<\/span><span>([^<]*)<\/span>$/.exec(entry?.Port);
      if (!parts || typeof entry.Name !== 'string') { complete = false; continue; }
      const [, net, address, text] = parts;
      const values = text === '???' ? [] : text.split(',').map(range);
      const ports = values.filter(Boolean);
      if (ports.length !== values.length) complete = false;
      const item = {name:entry.Name, net, address, text, ports};
      allocations.push(item);
      if (shared(net)) mappings.push(item);
    }
  }
  // The editable name and a prefilled new template are never proof of ownership.
  const original = existing && shared(window.Settings?.Network) && Array.isArray(window.Settings?.Config)
    ? window.Settings.Config.filter(c => c.Type === 'Port').map(c => ({
        proto: protocol(c.Mode), span: range(String(c.Value || ''))
      })) : [];
  const contains = (span, port) => span && port >= span.start && port <= span.end;
  const overlaps = (a, b) => a.start <= b.end && b.start <= a.end;

  function check(item, others) {
    const {field, proto, span, required} = item;
    if (!field.value.trim()) return required ? ['bad', t('Enter a host port.'), true] : ['', ''];
    if (!span) return ['bad', t('Use 1–65535 or an ascending range such as 8000-8010.'), true];
    const label = proto.toUpperCase();
    const twin = others.find(other => other !== item && other.proto === proto && other.span && overlaps(span, other.span));
    if (twin) return ['bad', t('{protocol} port {port} is repeated in this container.',
      {protocol:label, port:Math.max(span.start, twin.span.start)}), true];
    if (!shared(network.value)) return ['local', t('Valid format. Host ports aren’t checked on this network.')];

    const taken = mappings.find(m => m.name !== existing && m.ports.some(p => overlaps(span, p)));
    let uncertain;
    const busy = sockets[proto]?.find(port => {
      if (!contains(span, port)) return false;
      if (!original.some(o => o.proto === proto && contains(o.span, port))) return true;
      // A matching original bridge mapping can belong to a stopped container.
      // Neither network mode proves who owns a socket. Keep checking the rest
      // of the range so an ambiguous port cannot hide a new conflict.
      uncertain ??= port;
      return false;
    });
    if (busy) {
      // An allocation lists the number without protocol or running state.
      const match = mappings.find(m => m.name !== existing && m.ports.some(p => contains(p, busy)));
      return ['bad', match
        ? t('{protocol} port {port} is in use. {name} lists this number, but ownership is unknown.', {protocol:label, port:busy, name:match.name})
        : t('{protocol} port {port} is in use.', {protocol:label, port:busy})];
    }
    if (taken) {
      const port = Math.max(span.start, taken.ports.find(p => overlaps(span, p)).start);
      return ['review', t('Port {port} is mapped by {name}. Check its protocol and running state.', {port, name:taken.name})];
    }
    if (uncertain) return ['review', t('{protocol} port {port} is in use. Check whether this container owns it.',
      {protocol:label, port:uncertain})];
    if (!complete || !Array.isArray(sockets[proto])) return ['review', t('Port availability could not be fully checked.')];
    return ['ok', t('{protocol} · No conflict detected when the editor opened.', {protocol:label})];
  }

  function display(field, state, text, invalid = false) {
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
      ui = {box, mark, message, described, priorInvalid:field.getAttribute('aria-invalid')};
      decorations.set(field, ui);
    }
    const {box, mark, message, described} = ui;
    if (box.dataset.state === state && message.textContent === text) return;
    box.dataset.state = message.dataset.state = state;
    box.title = message.textContent = text;
    mark.textContent = {ok: '✓', bad: '×', review: '!', local: 'i'}[state] || '';
    // Only mark actual input errors invalid. Snapshot conflicts are advisory.
    if (invalid) field.setAttribute('aria-invalid', 'true');
    else if (ui.priorInvalid !== null) field.setAttribute('aria-invalid', ui.priorInvalid);
    else field.removeAttribute('aria-invalid');
    if (state) field.setAttribute('aria-describedby', [described, message.id].filter(Boolean).join(' '));
    else if (described !== null) field.setAttribute('aria-describedby', described);
    else field.removeAttribute('aria-describedby');
  }

  // Build only when the native disclosure opens. CreateDocker.php fills one
  // definition list per allocation at jQuery ready, after this deferred script.
  // Unknown host markup or incomplete data keeps the original list untouched.
  let showOverlaps;
  let fields = [];
  function explorer(box) {
    const entries = Array.from(box.children);
    if (!complete || !entries.length || entries.length !== allocations.length) return;
    const rows = [];
    for (const [index, element] of entries.entries()) {
      const row = element.querySelector('.docker-allocation-row');
      const {name, net, address, text, ports} = allocations[index];
      if (element.tagName !== 'DL' || row?.children.length !== 4 ||
          [name, net, address, text].some((s,i) => row.children[i].textContent.trim() !== s.trim()) ||
          row.lastElementChild.children.length) return;
      // Group consecutive numbers without expanding ranges or changing the
      // original snapshot used for protocol and ownership checks.
      const spans = [];
      for (const span of [...ports].sort((a,b) => a.start - b.start)) {
        const last = spans.at(-1);
        if (last && span.start <= last.end + 1) last.end = Math.max(last.end, span.end);
        else spans.push({...span});
      }
      rows.push({element, row, name, net, address, spans, index,
        terms:[name, net, address].join(' ').toLowerCase()});
    }
    const tools = document.createElement('div');
    tools.className = 'cc-allocations';
    // No named controls or form association. Enter must never submit Docker.
    tools.innerHTML = '<input type="search" form="" autocomplete="off" spellcheck="false">' +
      '<select form=""></select><button type="button" form="" aria-pressed="false" disabled>↑</button>' +
      '<span role="status"></span><small></small>';
    const [query, sort, reverse, count, help] = tools.children;
    query.setAttribute('aria-label', t('Filter Docker allocations'));
    query.placeholder = t('Container, network, IP or port');
    sort.setAttribute('aria-label', t('Sort allocations by'));
    sort.append(new Option(t('Unraid order'), ''), new Option(t('Container'), 'name'), new Option(t('Network'), 'net'),
      new Option(t('IP address'), 'address'), new Option(t('Port'), 'ports'));
    reverse.setAttribute('aria-label', t('Descending order'));
    help.textContent = t('Grouped ports from this page load. ! marks a possible overlap. Check protocol and running state.');
    const collator = new Intl.Collator(undefined, {numeric:true, sensitivity:'base'});
    function reorder() {
      const key = sort.value;
      const desc = reverse.getAttribute('aria-pressed') === 'true';
      reverse.textContent = desc ? '↓' : '↑';
      reverse.disabled = !key;
      const ordered = [...rows].sort((a,b) => {
        if (!key) return a.index - b.index;
        if (key === 'ports' && (!a.spans.length || !b.spans.length)) {
          return Number(!a.spans.length) - Number(!b.spans.length) || a.index - b.index;
        }
        const diff = key === 'ports' ? a.spans[0].start - b.spans[0].start : collator.compare(a[key], b[key]);
        return (desc ? -diff : diff) || a.index - b.index;
      });
      box.append(...ordered.map(item => item.element));
    }
    function filter() {
      const tokens = query.value.trim().toLowerCase().split(/\s+/).map(word => ({word, port:range(word)}));
      let matches = 0;
      for (const item of rows) {
        const match = tokens.every(({word, port}) => item.terms.includes(word) ||
          (port && item.spans.some(span => overlaps(span, port))));
        if (match) matches++;
        if (item.element.hidden === match) item.element.hidden = !match;
      }
      count.textContent = t('{shown} of {total}', {shown:matches, total:rows.length});
    }
    query.addEventListener('input', filter);
    query.addEventListener('keydown', event => {
      if (event.key === 'Enter') event.preventDefault();
      if (event.key === 'Escape' && query.value) {
        event.preventDefault();
        event.stopPropagation();
        query.value = '';
        filter();
      }
    });
    sort.addEventListener('change', () => {
      reverse.setAttribute('aria-pressed', 'false');
      reorder();
    });
    reverse.addEventListener('click', () => {
      reverse.setAttribute('aria-pressed', String(reverse.getAttribute('aria-pressed') !== 'true'));
      reorder();
    });
    const chips = [];
    for (const {name, net, spans, row} of rows) {
      if (!spans.length) continue;
      const cell = row.lastElementChild;
      cell.replaceChildren();
      for (const span of spans) {
        const chip = document.createElement('span');
        chip.className = 'cc-allocated';
        chip.textContent = span.start === span.end ? String(span.start) : span.start + '–' + span.end;
        cell.append(chip, ' ');
        if (name !== existing && shared(net)) chips.push({chip,span});
      }
    }
    showOverlaps = () => {
      const host = shared(network.value);
      for (const {chip,span} of chips) {
        const hit = host && fields.some(field => overlaps(field, span));
        chip.classList.toggle('cc-overlap', hit);
        if (hit) chip.title = t('Overlaps a port in this form. Check protocol and running state.');
        else if (chip.hasAttribute('title')) chip.removeAttribute('title');
      }
    };
    box.prepend(tools);
    box.classList.add('cc-port-list');
    filter();
  }

  const panel = document.getElementById('dockerAllocations');
  const toggle = document.querySelector('#allocations_toggle a[onclick*="toggleAllocations"]');
  if (panel && toggle) {
    toggle.setAttribute('aria-controls', panel.id);
    toggle.setAttribute('aria-expanded', String(panel.style.display !== 'none'));
    if (!toggle.hasAttribute('href')) {
      toggle.tabIndex = 0;
      toggle.setAttribute('role', 'button');
      toggle.addEventListener('keydown', event => {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        if (!event.repeat) toggle.click();
      });
    }
    toggle.addEventListener('click', () => {
      const open = toggle.closest('#allocations_toggle').classList.contains('readmore_collapsed');
      toggle.setAttribute('aria-expanded', String(open));
      if (open) {
        if (!showOverlaps) explorer(panel);
        showOverlaps?.();
      }
    }, true);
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
    fields = rows.map(item => item.span).filter(Boolean);
    if (showOverlaps && toggle.getAttribute('aria-expanded') === 'true') showOverlaps();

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
