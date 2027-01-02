// Loaded by the companion's native settings panel before the shared editor.
(() => {
  'use strict';
  const form = document.getElementById('crimson-core-settings');
  if (!form?.dataset.companion || typeof form.ccLoginPlan !== 'function') return;
  const {defaults, revision, gallery, preview} = JSON.parse(form.dataset.companion);
  if (typeof revision !== 'string' || !/^[a-f0-9]{64}$/.test(revision)) return;
  const keys = Object.keys(defaults);
  const service = '/plugins/crimson-core-login/';
  // Keep the Core-only dialogs if either companion dependency fails to load.
  const picker = form.querySelector('#cc-gallery');
  const holidays = form.querySelector('#cc-holiday-manager');
  if (picker && gallery) picker.dataset.gallerySrc = gallery;
  if (holidays && preview) holidays.dataset.preview = preview;
  // If the second request fails, keep the companion draft. Discard and retry
  // must use the WebGUI preferences that were actually committed.
  function committed(core, saved) {
    form.dataset.revision = saved.revision;
    for (const el of form.elements) {
      if (!Object.hasOwn(core, el.name)) continue;
      if (el.options) {
        for (const option of el.options) option.defaultSelected = option.value === core[el.name];
      } else if (el.type === 'checkbox' || el.type === 'radio') el.defaultChecked = el.checked;
      else el.defaultValue = el.value;
    }
  }
  form.ccCompanion = {
    service,
    coreOnly: cfg => Object.fromEntries(Object.entries(cfg).filter(([key]) => !Object.hasOwn(defaults, key))),
    bind(persist, uploads) {
      if (uploads.login) form.ccLoginUrl = service + 'picture.php?slot=login&v=' + encodeURIComponent(uploads.login);
      for (const button of form.querySelectorAll('[data-cc-login-action]')) {
        button.addEventListener('click', () => {
          const {canNavigate, t} = form.crimsonCoreEditor;
          if (canNavigate()) persist(button.dataset.ccLoginAction, true);
          else form.querySelector('#crimson-core-feedback').textContent =
            t('Save or discard pending changes before repairing login styling.');
        });
      }
    },
    async save(action, cfg, baseline, send, advance) {
      if (action !== 'save') return send(action, null, revision);
      const changed = key => cfg[key] !== baseline[key];
      const core = this.coreOnly(cfg);
      const loginChanged = keys.some(changed);
      const saved = Object.keys(core).some(changed) && await send('save', core);
      try {
        // The companion worker reads the persisted Core calendar, palette and
        // rotation. Refresh those even when only the WebGUI draft changed.
        return loginChanged
          ? await send('save', Object.fromEntries(keys.map(k => [k, cfg[k]])), revision)
          : await send('sync', null, revision);
      } catch (error) {
        // No companion draft to preserve. Reload the saved WebGUI settings
        // and re-detect Login in case it was removed while editing. If still
        // installed, the existing warning offers a path to retry the sync.
        if (saved && !loginChanged) return {...saved, loginWarning:true};
        if (saved) {
          committed(core, saved);
          advance({...baseline, ...core});
          const {t} = form.crimsonCoreEditor;
          const text = error.name === 'Error' ? error.message : t('Save unconfirmed. Refresh and check your session.');
          throw new Error('WebGUI · ' + t('Saved') + '. Crimson Core Login · ' + text);
        }
        throw error;
      }
    }
  };
})();
