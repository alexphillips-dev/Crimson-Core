(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const icons = {
    server: 'M2 4h20v6H2zM2 14h20v6H2zM6 7h1m-1 10h1',
    cpu: 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
    network: 'M3 7l4-4 4 4m-4-4v17m6-3 4 4 4-4m-4 4V4',
    disk: 'M2 14l3-10h14l3 10v6H2zM2 14h20M6 17h1m3 0h1',
    docker: 'M2 7l10-5 10 5v10l-10 5-10-5zM2 7l10 5 10-5M12 12v10M7 4.5l10 5',
    pool: 'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5'
  };
  const icon = id => '<svg width="21" height="21" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.6"><path d="' + icons[id] + '"/></svg>';
  function tile(i, title, meta, content) {
    return '<table class="dashboard"><tbody><tr><td><span class="tile-header"><span class="tile-header-left"><i class="f32">' +
      icon(i) + '</i><span class="section"><span class="tile-header-main">' + title +
      '</span></span></span><span class="tile-header-right">' + meta +
      '</span></span></td></tr><tr><td>' + content + '</td></tr></tbody></table>';
  }
  function line(label, value) {
    return '<div class="demo-flex"><span class="demo-label">' + label + '</span><span>' + value + '</span></div>';
  }
  function meter(n, level = '') {
    return '<div class="usage-disk sys"><span' + (level ? ' class="' + level + 'bar"' : '') +
      ' style="width:' + n + '%"></span><span></span></div>';
  }
  function chart(name, path, secondary = '') {
    const id = 'fill-' + name;
    return '<svg id="' + name + '" class="demo-chart cc-chart" aria-label="Sample activity over one minute" role="img" viewBox="0 0 360 100" preserveAspectRatio="none"><defs><linearGradient id="' +
      id + '" x1="0" y1="0" x2="0" y2="1"><stop stop-color="var(--crimson-core-accent,#f90)" stop-opacity=".45"/><stop offset="1" stop-color="var(--crimson-core-accent,#f90)" stop-opacity=".01"/></linearGradient></defs>' +
      '<path d="M0 25H360M0 50H360M0 75H360M60 0V100M120 0V100M180 0V100M240 0V100M300 0V100" stroke="var(--crimson-core-line,#555)" stroke-dasharray="3 3" fill="none"/>' +
      '<path fill="url(#' + id + ')" d="M' + path + ' V100H0Z"/><path d="M' + path +
      '" stroke="var(--crimson-core-soft,#f90)" fill="none" stroke-width="1.8"/>' +
      (secondary ? '<path d="M' + secondary + '" stroke="var(--crimson-core-success,#65dba3)" fill="none" stroke-width="1.8"/>' : '') +
      '</svg><div class="demo-axis"><span>60s</span><span>30s</span><span>Now</span></div>';
  }
  const apps = [
    ['Plex', '#f5b237', 'M9 4h6l5 8-5 8H9l5-8z', 'bridge', '32400', '1.28 GB', '4.3%'],
    ['Sonarr', '#73ccf6', 'M4 4h6l2 3-3 4zm16 0-5 7-3-4 2-3zM4 20l5-7 3 4-2 3zm16 0h-6l-2-3 3-4z', 'bridge', '8989', '340 MB', '0.7%'],
    ['Radarr', '#ffcc3c', 'M5 3h11l5 6-5 6 4 6h-6L8 11h6l2-2-2-2H5z', 'bridge', '7878', '285 MB', '0.5%'],
    ['Pi-hole', '#70ce8a', 'M11 9Q1 7 5 1Q13 2 11 9M13 9Q14 1 21 2Q21 9 13 9M5 11h14l-2 7-5 5-5-5z', 'br0', '53', '104 MB', '0.1%'],
    ['Vaultwarden', '#e7ddea', 'M12 2 21 5v6q0 7-9 11-9-4-9-11V5zM12 6v12q6-3 6-8V7z', 'bridge', '8080', '62 MB', '0.1%']
  ];
  function appIcon(row) {
    return '<svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="5" fill="#221f25"/><path fill-rule="evenodd" d="' +
      row[2] + '" fill="' + row[1] + '"/></svg>';
  }
  const items = apps.map(row => '<div class="demo-app">' + appIcon(row) + '<span>' + row[0] +
    '</span><span class="green-text">● Running</span></div>').join('');
  const disks = [
    ['Disk 1', '10 TB', 64, 31, 'green'], ['Disk 2', '10 TB', 72, 33, 'orange'],
    ['Disk 3', '10 TB', 98.4, 36, 'red'], ['Disk 4', '10 TB', 53, 30, 'green'],
    ['Disk 5', '10 TB', 52, 30, 'green'], ['Disk 6', '10 TB', 32.6, 32, 'green']
  ];
  const pools = [['cache_apps', '1 TB', 34], ['cache_data', '2 TB', 58], ['cache', '1 TB', 23]];
  const demo = [
    tile('server', 'System', '01 / 06',
      '<div class="demo-person"><img alt="" src="@@DIAL@@"><div><strong>CROWNED</strong><span>UNRAID OS / 7.2.0</span></div></div>' +
      line('Uptime', '18d 06h 43m') + line('Processor', '16 cores / 32 threads') + line('Memory', '64 GB ECC')),
    tile('cpu', 'Processor', '02 / 06',
      '<div class="demo-values"><div class="demo-stat">24%<small> load</small></div><div><b id="cpu-temp0">47 °C</b><small>Package</small></div></div>' +
      chart('cpuchart', '0 76 9 71 18 73 27 47 36 62 45 59 54 73 63 66 72 61 81 62 90 55 99 31 108 35 117 22 126 40 135 51 144 47 153 63 162 59 171 66 180 59 189 57 198 63 207 52 216 53 225 18 234 49 243 42 252 51 261 39 270 63 279 57 288 62 297 71 306 60 315 67 324 70 333 61 342 68 351 56 360 76') +
      line('Memory', '26.2 / 64 GB') + meter(41)),
    tile('network', 'Network', '03 / 06',
      '<div class="demo-values"><div><b style="color:var(--crimson-core-soft,#f90)">↓ 428 Mbps</b><small>Receive</small></div><div><b class="green-text">↑ 86 Mbps</b><small>Transmit</small></div></div>' +
      chart('netchart', '0 74 15 60 30 67 45 53 60 57 75 67 90 64 105 28 120 33 135 12 150 38 165 43 180 61 195 56 210 51 225 61 240 58 255 38 270 43 285 20 300 31 315 53 330 42 345 58 360 44', '0 89 15 77 30 86 45 72 60 81 75 79 90 83 105 81 120 71 135 77 150 66 165 75 180 73 195 86 210 81 225 75 240 86 255 66 270 79 285 68 300 74 315 77 330 70 345 87 360 82') +
      line('Interface', 'eth0 · 10 Gbps')),
    tile('disk', 'Array', '04 / 06',
      '<div class="demo-values"><div class="demo-stat">62% <small>used</small></div><div><b>37.2 TB</b><small>of 60 TB</small></div></div>' +
      meter(62) + line('Data disks', '6 online') + line('Parity', '<span class="green-text">✓ Valid</span>') +
      line('Free space', '22.8 TB') + line('Highest utilization', '<span class="red-text">▲ Disk 3 · 98.4%</span>') +
      '<a class="demo-link" href="#main">View disks →</a>'),
    tile('docker', 'Docker', '05 / 06', items + '<a class="demo-link" href="#docker">View containers →</a>'),
    tile('pool', 'Cache pools', '06 / 06',
      pools.map(([name, cap, used]) => '<div class="demo-disk"><div class="demo-flex"><strong>' +
        name + '</strong><span class="demo-subtle">' + used + '% of ' + cap + '</span></div>' + meter(used) + '</div>').join('') +
        line('File system', 'ZFS') + line('Pool health', '<span class="green-text">● Online</span>'))
  ];
  $('demo-grid').innerHTML = demo.join('');
  function table(title, headings, rows, attrs, bodyId) {
    const cell = bodyId === 'array_devices' ? 'td' : 'th';
    return '<div class="title">' + title + '</div><div class="TableContainer"><table ' + attrs +
      '><thead><tr>' + headings.map(text => '<' + cell + '>' + text + '</' + cell + '>').join('') +
      '</tr></thead><tbody id="' + bodyId + '">' + rows.join('') + '</tbody></table></div>';
  }
  const row = (values, cls) => '<tr class="sortable">' + values.map((v, i) =>
    '<td' + (i === 0 ? ' class="' + cls + '"' : '') + '>' + v + '</td>').join('') + '</tr>';
  function storage(pct, size, level) {
    const amount = pct * size / 100;
    const label = amount < 1 ? Math.round(amount*1000)+' GB' : Number(amount.toFixed(2))+' TB';
    return '<div class="usage-disk"><span style="width:'+pct+'%" class="'+level+'bar"></span><span>'+label+'</span></div>';
  }
  const deviceRows = disks.map(([name,cap,used,temp,level]) => row([
    '<span class="green-text">●</span> '+name,'XFS',temp+' °C',cap,storage(used,10,level),storage(100-used,10,level)
  ],'device'));
  deviceRows.push('<tr class="tr_last"><td>Total</td><td></td><td></td><td>60 TB</td><td>'+
    storage(62,60,'green')+'</td><td>'+storage(38,60,'green')+'</td></tr>');
  $('main').innerHTML = table('Array devices', ['Device','File system','Temperature','Size','Used','Free'],
    deviceRows,'class="unraid disk_status"', 'array_devices');
  $('docker').innerHTML = table('Docker containers', ['Name', 'Status', 'Network', 'Port', 'Memory', 'CPU'],
    apps.map(app => row(['<span class="demo-app">' + appIcon(app) + '<span class="appname">' + app[0] +
      '</span></span>', '<span class="green-text">● Running</span>', ...app.slice(3)], 'ct-name')),
    'id="docker_containers" class="tablesorter shift"', 'docker_list');
  $('vms').innerHTML = table('Virtual machines', ['Name', 'State', 'vCPUs', 'Memory', 'Disk', 'Autostart'],
    [row(['Ubuntu Server', '<span class="green-text">▶ Running</span>', 4, '8 GB', '120 GB', 'Yes'], 'vm-name'),
     row(['Windows 11', '<span class="red-text">■ Stopped</span>', 8, '16 GB', '256 GB', 'No'], 'vm-name'),
     row(['Debian Lab', '<span class="orange-text">Ⅱ Paused</span>', 2, '4 GB', '40 GB', 'No'], 'vm-name')],
    'id="kvm_table" class="tablesorter"', 'kvm_list');

  function navigate() {
    const hash = location.hash.slice(1);
    const target = ['dashboard','main','docker','vms','apps','settings'].includes(hash) ? hash : 'dashboard';
    document.querySelectorAll('#displaybox > section').forEach(section => section.hidden = section.id !== target);
    document.querySelectorAll('.nav-item').forEach(item => item.classList.toggle('active', item.firstChild.hash === '#' + target));
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', navigate);
  navigate();

  const root = document.documentElement;
  const panel = $('crimson-core-settings');
  for (const radio of panel.querySelectorAll('input[name="palette"]')) {
    $('demo-palette').add(new Option(radio.labels[0].textContent.trim(), radio.value));
  }
  const styles = $('demo-cards');
  for (const option of panel.elements.apps.options) styles.add(option.cloneNode(true));
  styles.onchange = () => {
    panel.elements.apps.value = styles.value;
    panel.dispatchEvent(new Event('change'));
    apply();
  };
  function apply() {
    const enabled = panel.elements.enabled.checked;
    if (!enabled) delete root.dataset.crimsonCore;
    else if (!root.hasAttribute('data-crimson-core')) {
      // The shared settings handler skips the root during native preview.
      // Reapply every control now, including changes made while it was off.
      root.dataset.crimsonCore = panel.dataset.crimsonCore;
      panel.dispatchEvent(new Event('change'));
    }
    $('crimson-core-state').textContent = enabled ? 'Preview active' : 'Native preview';
    document.dispatchEvent(new Event('crimson-core:appearance'));
  }
  function syncControls() {
    $('demo-palette').value = panel.elements.palette.value;
    styles.value = panel.elements.apps.value;
    styles.disabled = !panel.elements.enabled.checked || !panel.elements.integration.checked ||
      !panel.elements.linkca.checked;
  }
  panel.addEventListener('change', syncControls);
  document.addEventListener('crimson-core:appearance', syncControls);
  $('demo-palette').addEventListener('change', event => {
    panel.elements.palette.value = event.target.value;
    panel.elements.enabled.checked = true;
    panel.dispatchEvent(new Event('change'));
    apply();
  });
  // Intercept the demo in the capture phase. CSP also forbids connections and submissions.
  function applyPreview(event) {
    event.preventDefault();
    event.stopImmediatePropagation();
    // Finish comparing before applying. Otherwise the hash change back to
    // the dashboard would restore the theme over the native preview.
    if (panel.hasAttribute('data-cc-comparing')) $('cc-compare').click();
    if (event.currentTarget.value === 'restore') panel.elements.enabled.checked = false;
    panel.dispatchEvent(new Event('change'));
    apply();
    $('crimson-core-feedback').textContent = 'Applied to this preview';
    location.hash = '#dashboard';
  }
  panel.addEventListener('submit', applyPreview, true);
  panel.querySelector('[value="restore"]').addEventListener('click', applyPreview);
  panel.addEventListener('reset', () => setTimeout(apply, 0));
  panel.querySelector('.crimson-core-help').textContent = 'This offline example resets when you reload. Integration with other plugins requires Unraid.';
  panel.querySelector('[value="save"]').textContent = 'Apply to preview';
  panel.querySelector('[type="reset"]').textContent = 'Reset preview';
  panel.querySelector('[value="restore"]').textContent = 'Preview native layout';
  apply();
})();

(() => {
  const catalog = [
    ['Harbor', 'Media', 'Film and series library with local streaming and watch history.', '#fead54', [['beta','Update available','update'], ['installed','Running','running']], null, 'M4 4h16v16H4zm5 3v10l8-5z'],
    ['Relay', 'Network', 'Monitor local DNS requests and filter unwanted domains.', '#66e0ba', [['official','Docker Official']], 'Nov 2026', 'M12 2 22 8v8l-10 6-10-6V8zm0 4-6 4v4l6 4 6-4v-4z'],
    ['Nightwatch', 'Tools', 'Track array temperatures and explore historical disk activity.', '#a89aff', [['LTOfficial','Unraid Official'], ['beta','Beta','beta']], null, 'M2 15 7 9l3 4 4-10 8 14-4 1-4-8-3 10-4-6-3 4z'],
    ['Frame', 'Media', 'Organize photos into shared albums and browse your timeline.', '#ff739e', [], 'Oct 2026', 'M2 3h20v18H2zm2 15h16l-5-9-4 6-3-4z'],
    ['Cascade', 'Storage', 'Schedule snapshots and browse incremental backup history.', '#79c7ff', [['stopped','Stopped'], ['spotlight','Digitally signed']], null, 'M2 7l10-5 10 5-10 5zm0 5 3-1 7 4 7-4 3 1-10 6zm0 5 3-1 7 4 7-4 3 1-10 6z'],
    ['Gatehouse', 'Network', 'Manage private network routes and local service addresses.', '#f1c873', [['warning','Incompatible']], null, 'M12 2 21 5v6q0 7-9 11-9-4-9-11V5zm0 4v12q5-4 5-8V8z']
  ];
  const grid = document.querySelector('#apps .ca_templatesDisplay');
  const menu = document.querySelector('#apps .caMenu');
  const field = document.getElementById('searchBox');
  const detail = document.getElementById('demo-detail');
  let category = 'All apps';
  function filter() {
    for (const [index, item] of catalog.entries()) {
      grid.children[index].hidden = (category !== 'All apps' && category !== item[1]) ||
        !item.slice(0,3).join(' ').toLowerCase().includes(field.value.trim().toLowerCase());
    }
    grid.lastElementChild.hidden = !!grid.querySelector('article:not([hidden])');
  }
  for (const label of new Set(['All apps', ...catalog.map(item => item[1])])) {
    const button = document.createElement('button');
    button.textContent = label;
    button.className = 'caMenuItem' + (category === label ? ' ca_selectedMenu' : '');
    button.onclick = () => {
      menu.querySelector('.ca_selectedMenu').classList.remove('ca_selectedMenu');
      button.classList.add('ca_selectedMenu');
      category = label;
      filter();
    };
    menu.append(button);
  }
  // Only fixed demo data is rendered. No install handlers or network requests.
  for (const [name, type, description, color, flags, month, path] of catalog) {
    const badges = flags.map(([kind, label, status]) =>
      '<div class="' + kind + 'CardBackground"' + (status ? ' data-cc-status="' + status + '"' : '') +
      '><span class="installedCardText">' + label + '</span></div>').join('');
    const date = month ? '<div class="spotlightDate">' + month + '</div>' : '';
    const item = document.createElement('article');
    const plugin = type === 'Tools' || type === 'Storage';
    const action = flags.some(([kind]) => kind === 'installed') ? 'Update' :
      flags.some(([kind]) => kind === 'stopped') ? 'Manage' : 'Install';
    const state = action === 'Manage' ? 'isInstalled' : action === 'Update' ? 'actionsUpdate' : 'notInstalled';
    const unavailable = flags.some(([kind]) => kind === 'warning');
    item.innerHTML = '<div class="ca_holder ca_appTemplate">' +
      (badges ? '<div class="cardFlagStack">' + badges + '</div>' : '') +
      '<div class="ca_bottomLine"><button class="caButton infoButton">Details</button>' +
      '<button class="caButton actionsButton ' + state + '"' + (unavailable ? ' disabled' : '') + '>' + action + '</button>' +
      '<span class="' + (plugin ? 'appPlugin' : 'appDocker') + '">' +
      (plugin ? '<svg viewBox="0 0 24 24"><path d="M7 3v5m10-5v5M5 8h14v3a7 7 0 0 1-14 0Zm7 10v4"/></svg>' :
        '<svg viewBox="0 0 24 24"><path d="m12 2 10 5v10l-10 5-10-5V7Zm0 10L2 7m10 5 10-5M12 12v10M7 5l10 5"/></svg>') +
      '</span></div><div class="ca_appPopup ca_backgroundClickable"><div class="ca_iconArea">' +
      '<svg class="ca_displayIcon" viewBox="0 0 24 24" aria-hidden="true">' +
      '<path fill-rule="evenodd" d="' + path + '" fill="' + color + '"/></svg></div>' +
      '<h3 class="ca_applicationName">' + name + '</h3><div class="ca_author">' + type + ' Repository</div></div>' +
      '<div class="cardDescription"><div class="cardDesc">' + description + '</div></div>' +
      (date ? '<div class="homespotlightIconArea">' + date + '</div>' : '') + '</div>';
    for (const button of item.querySelectorAll('button')) button.onclick = () => {
      detail.querySelector('.sidebarFlagStack').innerHTML = badges +
        (date ? '<div class="spotlightPopup"><div class="spotlightIconArea">' + date + '</div></div>' : '');
      detail.querySelector('h2').textContent = name;
      detail.querySelector('p').textContent = description + ' Sample only. Installation is unavailable in this preview.';
      detail.showModal();
    };
    grid.append(item);
  }
  grid.insertAdjacentHTML('beforeend', '<p class="ca_NoAppsFound" hidden>No matching apps.</p>');
  field.oninput = filter;
})();
