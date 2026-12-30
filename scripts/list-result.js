// Used by both the parser-blocking list startup and opt-in diagnostics.
// 1 = member, 2 = orphan image, 3 = localized native empty result.
function listResult(r, d) {
  if (r.nodeName !== 'TR' || r.matches('.folder,.fv-runtime-loading-row')) return;
  if (r.querySelector(d ? ':scope>td.ct-name' : ':scope>td.vm-name')) return 1;
  if (d && r.matches('.advanced') && r.querySelector(':scope>td>.outer.apps')) return 2;
  // Unraid 7.2 and 7.4 use a single centered padded text cell.
  const c = r.firstElementChild;
  if (r.childElementCount === 1 && c.nodeName === 'TD' && !c.childElementCount &&
    (d ? [7,10].includes(c.colSpan) : c.colSpan === 8) &&
    c.style.textAlign === 'center' && c.style.paddingTop === '12px' && c.textContent.trim()) return 3;
}
