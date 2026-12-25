(() => {
  'use strict';
  const form = document.getElementById('crimson-core-settings');
  if (!form || form.dataset.bound) return;
  form.dataset.bound = '1';
  const sample = form.querySelector('#crimson-core-sample');
  const feedback = form.querySelector('#crimson-core-feedback');
  const save = form.querySelector('[value="save"]');
  const discard = form.querySelector('[type="reset"]');
  const restore = form.querySelector('[value="restore"]');
  const flagNames = ['wordmark', 'compact', 'glow', 'scan', 'motion', 'animated', 'particles'];
  let busy = false;

  function read() {
    const values = {};
    for (const el of form.elements) {
      if (!el.name || el.type === 'hidden' || (el.type === 'radio' && !el.checked)) continue;
      values[el.name] = el.type === 'checkbox' ? el.checked : el.type === 'range' ? el.valueAsNumber : el.value;
    }
    return values;
  }
  const hex = form.querySelector('#crimson-core-hex');
  const picker = form.elements.custom;
  const initial = JSON.stringify(read());

  function update() {
    const cfg = read();
    for (const range of form.querySelectorAll('input[type=range]')) {
      range.nextElementSibling.value = range.value + '%';
    }
    form.elements.apps.disabled = !cfg.integration;
    form.elements.strength.disabled = !cfg.glow;
    // Never re-apply the saved palette between holiday updates. The calendar
    // owns both attributes until it restores the normal selection.
    const root = document.documentElement;
    const seasonal = (root.dataset.crimsonCore || sample.dataset.crimsonCore || '').startsWith('holiday-');
    form.elements.wordmark.disabled = cfg.art === 'none';
    form.elements.animated.disabled = form.elements.motion.disabled = cfg.art === 'none';
    for (const key of ['intensity', 'speed', 'particles']) {
      form.elements[key].disabled = !cfg.animated || cfg.art === 'none';
    }
    const targets = [form, sample];
    if (root.hasAttribute('data-crimson-core')) targets.push(root);
    for (const target of targets) {
      if (!seasonal) {
        target.dataset.crimsonCore = cfg.palette;
        target.dataset.crimsonCoreArt = cfg.art;
      }
      for (const [name, value] of Object.entries(cfg)) {
        if (['palette', 'art', 'enabled', 'integration', 'holidays', ...flagNames].includes(name)) continue;
        target.dataset['crimsonCore' + name[0].toUpperCase() + name.slice(1)] = value;
      }
      for (const flag of flagNames) target.toggleAttribute('data-crimson-core-' + flag, cfg[flag]);
    }
    if (!cfg.integration) delete root.dataset.crimsonCoreApps;
    document.dispatchEvent(new Event('crimson-core:appearance'));
    const changed = initial !== JSON.stringify(cfg);
    save.disabled = discard.disabled = busy || !changed;
    restore.disabled = busy;
    feedback.removeAttribute('data-error');
    feedback.textContent = busy ? 'Saving…' : changed ? 'Unsaved changes' : 'No changes';
  }
  form.addEventListener('input', ({target}) => {
    if (target.type === 'range') return update();
    if (target === hex) {
      if (!/^#?[a-f0-9]{6}$/i.test(hex.value)) return;
      picker.value = '#' + hex.value.replace('#', '');
    } else if (target === picker) {
      hex.value = picker.value;
    } else return;
    form.elements.palette.value = 'custom';
    update();
  });
  hex.addEventListener('blur', () => { hex.value = picker.value; });
  form.addEventListener('change', update);
  form.addEventListener('reset', () => setTimeout(update, 0));
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy) return;
    const action = event.submitter === restore ? 'restore' : 'save';
    const token = window.csrf_token || '';
    // Unraid validates and removes csrf_token before save.php executes.
    const fields = new URLSearchParams({action, csrf_token: token, crimson_core_csrf: token});
    if (action === 'save') fields.set('settings', JSON.stringify(read()));
    busy = true;
    update();
    form.setAttribute('aria-busy', 'true');
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch(form.getAttribute('action'), {
        method: 'POST', body: fields, credentials: 'same-origin',
        mode: 'same-origin', redirect: 'error', signal: controller.signal
      });
      const data = await response.json();
      if (!response.ok || data.ok !== true) {
        throw new Error(data.message || 'Could not save. Check the server and try again.');
      }
      feedback.textContent = data.message;
      const next = new URL(location.href);
      next.searchParams.delete('crimson-core');
      location.replace(next.href);
    } catch (error) {
      busy = false;
      form.removeAttribute('aria-busy');
      update();
      feedback.dataset.error = 'true';
      feedback.textContent = error.name === 'Error' ? error.message : 'Save unconfirmed. Refresh and check your session.';
    } finally {
      clearTimeout(timeout);
    }
  });
  update();
})();
