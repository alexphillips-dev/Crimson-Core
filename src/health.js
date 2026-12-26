(() => {
  'use strict';
  const panel = document.getElementById('crimson-core-health');
  if (!panel) return;
  const message = panel.querySelector('#crimson-core-health-message');
  const form = panel.closest('form');
  panel.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button || button.disabled) return;
    if (button.dataset.snapshot) {
      const editor = form?.crimsonCoreEditor;
      if (!editor) {
        message.textContent = 'Reload settings to restore the appearance editor.';
        return;
      }
      editor.apply(JSON.parse(button.dataset.snapshot));
      message.textContent = 'Preview loaded. Save changes to apply or Discard to cancel.';
      return;
    }
    const report = JSON.parse(panel.dataset.report);
    const ua = navigator.userAgent;
    const match = ua.match(/(?:Edg|Firefox|FxiOS|CriOS)\/\d+/) ||
      ua.match(/Chrome\/\d+/) || ua.match(/Version\/\d+(?=.*Safari)/);
    report.browser = match ? match[0].replace('Version', 'Safari') : 'unknown';
    report.viewport = [window.innerWidth, window.innerHeight];
    report.reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const text = JSON.stringify(report, null, 2);
    if (button.dataset.reportAction === 'copy') {
      try {
        await navigator.clipboard.writeText(text);
        message.textContent = 'Diagnostics copied.';
      } catch {
        message.textContent = 'Clipboard access is unavailable. Download the report instead.';
      }
    } else if (button.dataset.reportAction === 'download') {
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([text], {type: 'application/json'}));
      link.download = 'crimson-core-diagnostics.json';
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 1000);
      message.textContent = 'Diagnostic report prepared.';
    }
  });
})();
