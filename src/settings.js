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
  const offline = form.getAttribute('action') === '#settings';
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
  let initial = JSON.stringify(read());

  const ranges = [...form.querySelectorAll('input[type=range]')];
  let pending = 0, previous;
  function update() {
    if (pending) cancelAnimationFrame(pending);
    pending = 0;
    const cfg = read();
    for (const range of ranges) {
      if (previous?.[range.name] !== cfg[range.name]) range.nextElementSibling.value = range.value + '%';
    }
    if (form.elements.apps.disabled === cfg.integration) form.elements.apps.disabled = !cfg.integration;
    if (form.elements.strength.disabled === cfg.glow) form.elements.strength.disabled = !cfg.glow;
    const root = document.documentElement;
    const targets = [form, sample];
    if (root.hasAttribute('data-crimson-core')) targets.push(root);
    // The calendar owns the effective art and palette, even during unsaved
    // edits. Keep the form values available for its midnight restoration.
    for (const [name, value] of Object.entries(cfg)) {
      if (name.startsWith('login') || ['palette','art','enabled','integration','holidays'].includes(name)) continue;
      const key = 'crimsonCore' + name[0].toUpperCase() + name.slice(1);
      for (const target of targets) {
        if (flagNames.includes(name)) {
          target.toggleAttribute('data-crimson-core-' + name, value);
        } else if (target === root && name === 'apps' && !cfg.integration) {
          if (key in target.dataset) delete target.dataset[key];
        } else if (target.dataset[key] !== String(value)) {
          target.dataset[key] = value;
        }
      }
    }
    const serialized = JSON.stringify(cfg);
    if (!previous || JSON.stringify(previous) !== serialized) {
      previous = cfg;
      document.dispatchEvent(new Event('crimson-core:appearance'));
    }
    // Reapplying defaults after Preview native layout is also an edit.
    const changed = initial !== serialized || (offline && cfg.enabled !== root.hasAttribute('data-crimson-core'));
    const disabled = busy || !changed;
    if (save.disabled !== disabled) save.disabled = disabled;
    if (discard.disabled !== disabled) discard.disabled = disabled;
    if (restore.disabled !== busy) restore.disabled = busy;
    feedback.removeAttribute('data-error');
    const message = busy ? 'Saving…' : changed ? 'Unsaved changes' : 'No changes';
    if (feedback.textContent !== message) feedback.textContent = message;
  }
  function queuePreview() {
    if (!pending) pending = requestAnimationFrame(update);
  }
  form.addEventListener('input', ({target}) => {
    if (target.type === 'range') return queuePreview();
    if (target === hex) {
      if (!/^#?[a-f0-9]{6}$/i.test(hex.value)) return;
      picker.value = '#' + hex.value.replace('#', '');
    } else if (target === picker) {
      hex.value = picker.value;
    } else return;
    form.elements.palette.value = 'custom';
    // Text edits need immediate validation. Batch continuous picker drags.
    if (target === hex) update();
    else queuePreview();
  });
  hex.addEventListener('blur', () => { hex.value = picker.value; });
  form.addEventListener('change', update);
  form.addEventListener('reset', () => {
    if (pending) cancelAnimationFrame(pending);
    pending = 0;
    setTimeout(update, 0);
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    persist('save');
  });
  restore.addEventListener('click', () => persist('restore'));
  async function persist(action) {
    if (busy) return;
    const controls = form.querySelector('#crimson-core-controls');
    const token = window.csrf_token || '';
    // Unraid validates and removes csrf_token before save.php executes.
    const fields = new URLSearchParams({action, csrf_token: token, crimson_core_csrf: token});
    const banner = document.getElementById('crimson-core-conflict');
    if (action === 'save') {
      fields.set('revision', form.dataset.revision);
      fields.set('settings', JSON.stringify(read()));
      if (form.elements.enabled.disabled) fields.set('paused', '1');
    }
    busy = true;
    // A fieldset freezes editing without changing individual disabled states.
    controls.disabled = true;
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
      // Another tab may have installed a theme since this form loaded.
      // Keep unsaved edits available and retire the active theme immediately.
      if (response.status === 409 && data.conflicts?.length) {
        const toggle = form.elements.enabled;
        toggle.checked = toggle.defaultChecked = false;
        initial = JSON.stringify({...JSON.parse(initial), enabled: false});
        toggle.disabled = true;
        toggle.setAttribute('aria-describedby', banner.id);
        document.documentElement.removeAttribute('data-crimson-core');
        document.getElementById('crimson-core-state').textContent = 'Paused';
        banner.querySelector('b').textContent = data.conflicts.join(', ');
        banner.hidden = false;
        banner.scrollIntoView({block: 'center'});
      }
      if (!response.ok || data.ok !== true) {
        throw new Error(data.message || 'Could not save. Check the server and try again.');
      }
      feedback.textContent = data.message;
      const next = new URL(location.href);
      next.searchParams.delete('crimson-core');
      if (data.loginWarning) next.searchParams.set('crimson-core-login', 'warning');
      else next.searchParams.delete('crimson-core-login');
      location.replace(next.href);
    } catch (error) {
      busy = false;
      controls.disabled = false;
      form.removeAttribute('aria-busy');
      update();
      feedback.dataset.error = 'true';
      feedback.textContent = error.name === 'Error' ? error.message : 'Save unconfirmed. Refresh and check your session.';
    } finally {
      clearTimeout(timeout);
    }
  }
  update();
})();
