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
    for (const name of ['palette', 'font', 'art', 'intensity', 'speed']) values[name] = form.elements[name].value;
    for (const name of ['enabled', ...flagNames, 'integration', 'holidays']) values[name] = form.elements[name].checked;
    return values;
  }
  const initial = JSON.stringify(read());

  function update() {
    const cfg = read();
    form.dataset.crimsonCore = cfg.palette;
    // Preview the active page without enabling a disabled or bypassed theme.
    const root = document.documentElement;
    if (root.hasAttribute('data-crimson-core')) root.dataset.crimsonCore = cfg.palette;
    sample.dataset.crimsonCore = cfg.palette;
    sample.dataset.crimsonCoreFont = cfg.font;
    sample.dataset.crimsonCoreArt = cfg.art;
    sample.dataset.crimsonCoreSpeed = cfg.speed;
    sample.dataset.crimsonCoreIntensity = cfg.intensity;
    form.elements.wordmark.disabled = cfg.art === 'none';
    form.elements.animated.disabled = form.elements.motion.disabled = cfg.art === 'none';
    for (const key of ['intensity', 'speed', 'particles']) {
      form.elements[key].disabled = !cfg.animated || cfg.art === 'none';
    }
    for (const flag of flagNames) sample.toggleAttribute('data-crimson-core-' + flag, cfg[flag]);
    if (root.hasAttribute('data-crimson-core')) {
      root.dataset.crimsonCoreArt = cfg.art;
      root.dataset.crimsonCoreSpeed = cfg.speed;
      root.dataset.crimsonCoreIntensity = cfg.intensity;
      for (const flag of ['animated', 'particles', 'wordmark', 'scan', 'motion']) {
        root.toggleAttribute('data-crimson-core-' + flag, cfg[flag]);
      }
    }
    document.dispatchEvent(new Event('crimson-core:appearance'));
    const changed = initial !== JSON.stringify(cfg);
    save.disabled = discard.disabled = busy || !changed;
    restore.disabled = busy;
    feedback.removeAttribute('data-error');
    feedback.textContent = busy ? 'Saving…' : changed ? 'Unsaved changes' : 'No changes';
  }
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
