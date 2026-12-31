// Only opened on demand. Never put profile payloads, custom names, clocks,
// uploaded filenames, browser font names or form metadata in this summary.
window.ccReview = (form, saved, draft) => {
  'use strict';
  const list = form.querySelector('#cc-review-list');
  if (!list?.closest('details')?.open) return;
  const t = window.crimsonCoreText || (text => text);
  const groups = new Map(), seen = new Set();
  const node = (tag, text, className) => {
    const el = document.createElement(tag);
    if (text != null) el.textContent = text;
    if (className) el.className = className;
    return el;
  };
  const labels = {
    palette:t('Color palette'), profiles:t('Saved looks'), colors:t('Color overrides'),
    rotationList:t('Rotation scenes'), holidaySkip:t('Skipped holidays')
  };
  function show(field, value) {
    const key = field.name;
    if (key === 'profiles' || key === 'colors') {
      try { return String(Object.keys(JSON.parse(value)).length); } catch { return '—'; }
    }
    if (key === 'rotationList') return String(value.split(',').filter(Boolean).length);
    if (key === 'palette') {
      if (value === 'named') return t('Custom');
      const radio = [...form.elements.palette].find(input => input.value === value);
      return radio?.closest('label')?.textContent.trim() || '—';
    }
    if (field.type === 'checkbox') return value ? t('On') : t('Off');
    if (field.options) {
      const option = [...field.options].find(item => item.value === String(value));
      if (!option) return '—';
      return key !== 'region' && option.closest('optgroup') ? t('Custom') : option.label;
    }
    if (typeof value === 'number' || field.type === 'color') return String(value);
    return value ? '•••' : '—';
  }
  for (const field of form.elements) {
    const key = field.name;
    if (!key || seen.has(key) || !Object.hasOwn(saved,key) || !Object.hasOwn(draft,key) ||
        saved[key] === draft[key] || field.type === 'hidden') continue;
    seen.add(key);
    const section = field.closest('[data-cc-section]') || form.querySelector('[data-cc-section="colors"]');
    const title = section.querySelector('[role="heading"]').textContent;
    if (!groups.has(section)) {
      const group = node('div', null, 'cc-review-group');
      group.append(node('strong', title));
      groups.set(section, group);
    }
    const label = field.closest('label');
    if (key === 'holidaySkip' && [saved[key], draft[key]].some(raw => raw.startsWith('{'))) labels[key] = title;
    const name = labels[key] || label?.querySelector('strong')?.textContent ||
      field.getAttribute('aria-label') || form.querySelector('#cc-' + key)?.getAttribute('aria-label') ||
      label?.textContent.trim() || title;
    const previous = show(field, saved[key]), next = show(field, draft[key]);
    const row = node('div', null, 'cc-review-row');
    const old = node('del', previous);
    const fresh = node('ins', previous === next ? next + ' · ' + t('Changed') : next);
    old.setAttribute('aria-label', t('Saved') + ' ' + old.textContent);
    fresh.setAttribute('aria-label', t('Draft') + ' ' + fresh.textContent);
    row.append(node('span', name, 'cc-review-label'), old, fresh);
    groups.get(section).append(row);
  }
  list.replaceChildren(...(groups.size ? groups.values() : [t('No changes')]));
};
