// The native visit has no theme scripts. Resolve the same performance flags
// there, on themed pages and in Health, without retaining either profile.
function timingIdentity(element) {
  const {system, looks, ...base} = JSON.parse(element.dataset.context);
  const dark = matchMedia('(prefers-color-scheme: dark)');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const slot = () => dark.matches ? 'nightProfile' : 'dayProfile';
  const art = typeof base.options.workload === 'object' && sessionScene(Object.keys(base.options.workload));
  function resolve(values, overrides) {
    const options = {...values, ...overrides?.[slot()]};
    const device = readDevice();
    if (device.still) options.reduce = true;
    if (device.compact) options.compact = true;
    return options;
  }
  function settings(server) {
    const look = resolve(server, looks);
    if (art) look.art = art;
    const choice = readDevice().palette;
    const presets = document.getElementById('cc-device-palette')?.options || [];
    if (choice && Array.from(presets).some(option => option.value === choice)) look.palette = choice;
    return look;
  }
  function read() {
    const options = resolve(base.options, system);
    if (art) options.workload = options.workload[art];
    // Native visits deliberately have no Crimson Core UI. Read only the two
    // allowlisted browser preferences, never the raw cookie or a device name.
    let cookies = '';
    try { cookies = document.cookie; } catch { /* Browser storage disabled. */ }
    const override = cookies.match(/(?:^|;\s*)cc_scheme=(saved|light|dark|system)(?:;|$)/)?.[1] || '';
    const navigation = cookies.match(/(?:^|;\s*)cc_nav=(sidebar|compact)(?:;|$)/)?.[1] || 'native';
    const scheme = override && override !== 'saved' ? override : base.scheme;
    const os = dark.matches ? 'dark' : 'light';
    const current = {...base, options, viewport:[innerWidth, innerHeight], navigation, override,
      appearance:scheme === 'system' ? os : scheme};
    if (system) current.system = os;
    if (motion.matches) current.reducedMotion = true;
    return JSON.stringify(current);
  }
  function watch(change) {
    let last = read();
    function refresh(event) {
      // Ignore unrelated storage writes and editor input, especially slider drags.
      if (event.type === 'storage' && event.key && event.key !== localKey && event.key !== 'cc_scheme') return;
      if (event.type === 'change' && event.target instanceof Element &&
          !event.target.matches('#cc-quick, #cc-quick-mode select, #cc-navigation')) return;
      const next = read();
      if (last === next && !event.persisted) return;
      last = next;
      change();
    }
    const rail = new MutationObserver(refresh);
    rail.observe(document.documentElement, {attributes:true, attributeFilter:['data-cc-nav']});
    const events = [[dark,'change'], [motion,'change'], [window,'storage'], [window,'resize'],
      [window,'crimson-core:device'], [window,'focus'], [document,'visibilitychange'],
      [document,'change'], [window,'pageshow']];
    for (const [target,type] of events) target.addEventListener(type, refresh);
    return () => {
      rail.disconnect();
      for (const [target,type] of events) target.removeEventListener(type, refresh);
    };
  }
  return {read, watch, settings};
}
