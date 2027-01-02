/* CC_COMBINED_ONLY */
// Settings only. The unauthenticated page runs no plugin JavaScript.
(() => {
  'use strict';
  const form = document.getElementById('crimson-core-settings');
  if (!form) return;
  const f = form.elements;
  // The monitor, scene picker and holiday browser must all read the same
  // edition's artwork, including after an artwork-only update.
  const base = form.dataset.companion ? '/plugins/crimson-core-login/' : '/plugins/crimson-core/';
  const version = document.getElementById('crimson-core-login-options')?.dataset.previewSrc?.split('?')[1];
  form.ccLoginAsset = file => base + file + (version ? '?' + version : '');
  form.ccLoginPlan = (holiday, uploaded = false) => {
    const mode = holiday && f.loginHoliday.value !== 'follow' ? f.loginHoliday.value : f.loginIntensity.value;
    const subtle = mode === 'subtle';
    const rate = subtle ? '15' : f.loginRate.value === 'follow' ? f.motionRate.value : f.loginRate.value;
    const enabled = f.loginMotion.checked && !f.reduce.checked && mode !== 'still' &&
      !(holiday && f.holidayMotion.value === 'still');
    const planes = ['loginEnvironment','loginLighting','loginReflections','loginEvents'].map((name,i) =>
      !uploaded && f[name].checked && !(i && subtle) && !(i >= 2 && rate === '15'));
    const particles = f.loginParticles.checked;
    const tempo = {subtle:'1.35',dynamic:'.8',maximum:'.65'}[mode] || '1';
    const tick = holiday && enabled && planes[0] && !subtle && rate !== 'full';
    return {enabled,rate,tick,particles,key:[mode,...planes,particles].join('/'), apply(screen, moving) {
      const style = screen.style;
      const run = moving && enabled;
      style.setProperty('--cc-tempo',tempo);
      style.setProperty('--cc-sparks',run && particles ? '""' : 'none');
      planes.forEach((active,i) => {
        const content = i >= 2 && rate === 'auto' ? 'var(--cc-auto-detail,"")' : '""';
        // Explicitly stop the CSS animation too. WebKit can keep a suppressed
        // pseudo-element's animation alive after content changes to none.
        let track = 'var(--cc-track'+i+')';
        if (i >= 2 && rate === 'auto') track = 'var(--cc-auto-detail,' + track + ')';
        style.setProperty('--cc-play'+i,run && active ? track : 'none');
        style.setProperty('--cc-on'+i,run && active ? content : 'none');
      });
      if (!screen.querySelector('#login,.cc-planes')) {
        const slots = document.createElement('div');
        slots.className = 'cc-planes';
        for (const name of ['content','logo']) {
          const child = document.createElement('span');
          child.className = name;
          slots.append(child);
        }
        screen.append(slots);
      }
    }};
  };
})();

/* CC_END_COMBINED */
