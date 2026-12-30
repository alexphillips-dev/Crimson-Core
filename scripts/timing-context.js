// The native visit has no theme scripts. Resolve the same performance flags
// there, on themed pages and in Health, without retaining either profile.
function timingIdentity(element) {
  const {system, ...base} = JSON.parse(element.dataset.context);
  const dark = system && matchMedia('(prefers-color-scheme: dark)');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  function read() {
    const options = {...base.options, ...system?.[dark?.matches ? 'nightProfile' : 'dayProfile']};
    const device = readDevice();
    if (device.still) options.reduce = true;
    if (device.compact) options.compact = true;
    const current = {...base, options};
    if (dark) current.system = dark.matches ? 'dark' : 'light';
    if (motion.matches) current.reducedMotion = true;
    return JSON.stringify(current);
  }
  function watch(change) {
    const storage = event => { if (!event.key || event.key === localKey) change(); };
    dark?.addEventListener('change', change);
    motion.addEventListener('change', change);
    window.addEventListener('storage', storage);
    window.addEventListener('crimson-core:device', change);
    return () => {
      dark?.removeEventListener('change', change);
      motion.removeEventListener('change', change);
      window.removeEventListener('storage', storage);
      window.removeEventListener('crimson-core:device', change);
    };
  }
  return {read, watch};
}
