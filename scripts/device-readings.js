// Native nchan/device_list has separate spans for rates and cumulative counts.
// Never infer whether a disk is spinning from its counters or device name.
function deviceReadings() {
  const lists = 'tbody:is(#array_devices,[id^="pool_device"],#boot_device)';
  const dirty = new Set();
  const progress = 'form[name=arrayOps] table.array_status td#line2';
  function counter(el, error=false) {
    // Locales may use narrow spaces, periods or commas as separators.
    const text = el.lastChild?.nodeType === 3 ? el.lastChild.data.trim() : '';
    const raw = text.match(/^([\d.,'’\s]+)(?:\s*[KMGTPE]?i?B\/s)?$/i)?.[1];
    const level = error && el.querySelector('.fa-exclamation-triangle') ? 'error'
      : !raw || !/\d/.test(raw) ? '' : !/[1-9]/.test(raw) ? 'zero' : error ? 'error' : 'busy';
    if (level === (el.dataset.ccIo || '')) return;
    if (level) el.dataset.ccIo = level;
    else delete el.dataset.ccIo;
  }
  function update(row) {
    const cells = row.cells;
    let fs = cells[6];
    if (row.matches('.pool_header')) fs = cells[3];
    else if (cells[3]?.querySelector(':scope > .diskio') && cells[4]?.querySelector(':scope > .diskio')) {
      for (const td of [cells[3],cells[4]]) {
        for (const field of td.querySelectorAll(':scope > .diskio,:scope > .number')) counter(field);
      }
      if (cells[5]?.colSpan === 1) counter(cells[5],true);
    } else return;
    const node = fs?.lastChild;
    if (fs?.colSpan !== 1 || node?.nodeType !== 3 || !/^(?:xfs|zfs|btrfs|ext4)$/i.test(node.data.trim())) return;
    const badge = document.createElement('span');
    badge.dataset.ccFs = node.data.trim().toLowerCase();
    badge.textContent = node.data;
    node.replaceWith(badge);
  }
  function parity(td) {
    const match = /\((\d{1,3}(?:[.,]\d+)?)\s*%\)\s*$/.exec(td.textContent);
    const value = match && Number(match[1].replace(',','.'));
    if (value !== null && value <= 100) td.style.setProperty('--cc-parity',value+'%');
    else td.style.removeProperty('--cc-parity');
  }
  // Reuse the capacity renderer, including native limits and the selected
  // unit, without installing observers on the settings sample.
  function previewDrives() {
    const host = form?.querySelector('.cc-drives');
    const table = host && form.querySelector('#cc-cap-preview > div')?.cloneNode(true);
    if (!table) return;
    for (const [i,n] of [31,39,48].entries()) {
      const disk = table.children[3+i*3];
      const temp = document.createElement('small');
      temp.textContent = (policy.unit === 'F' ? Math.round(n*9/5)+32 : n) + ' °' + policy.unit;
      if (active) colorText(temp, i===2 ? 'ssd' : 'hdd');
      disk.append(i===2 ? ' · ZFS' : ' · XFS', temp);
    }
    host.replaceChildren(table);
  }
  box?.addEventListener('cc-drives', previewDrives);
  return {
    previewDrives,
    queue(row, target) {
      if (row.parentElement?.matches(lists) && (!target || target.closest('td:nth-child(n+4):nth-child(-n+7)'))) dirty.add(row);
    },
    init(observer,opts,scope=document) {
      for (const td of scope.matches?.(progress) ? [scope] : scope.querySelectorAll(progress)) {
        parity(td);
        observer.observe(td,opts);
      }
    },
    changed(target) { if (target.matches(progress)) parity(target); },
    flush() {
      for (const row of dirty) if (row.isConnected) update(row);
      dirty.clear();
    },
    reset() {
      dirty.clear();
      for (const el of document.querySelectorAll('[data-cc-io]')) delete el.dataset.ccIo;
      for (const el of document.querySelectorAll('span[data-cc-fs]')) el.replaceWith(el.textContent);
      document.querySelector(progress)?.style.removeProperty('--cc-parity');
    }
  };
}
