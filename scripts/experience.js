// Browser preferences and scheduled appearances.
(() => {
  const start = document.getElementById('crimson-core-start');
  if (!start?.dataset.config) return;
  const source = JSON.parse(start.dataset.config);
  const options = JSON.parse(document.getElementById('cc-schedule')?.textContent || '{}');
  const localKey = 'crimson-core-device-1';
  const dark = matchMedia('(prefers-color-scheme: dark)');
  const flags = ['animated','compact','glow','motion','wordmark','particles','scan'];
  const offset = Number(start.dataset.clock) - Date.now();
  const dispatch = () => document.dispatchEvent(new Event('crimson-core:appearance'));
  let timer, format, session, last;
  function sessionScene(order) {
    if (session) return session;
    try {
      const key = 'cc-rotation-' + order.join('-');
      session = sessionStorage.getItem(key);
      if (!order.includes(session)) {
        const last = localStorage.getItem('cc-last-art');
        const choices = order.filter(id => id !== last || order.length < 2);
        session = choices[Math.floor(Math.random()*choices.length)];
        sessionStorage.setItem(key,session);
        localStorage.setItem('cc-last-art',session);
      }
    } catch { session = order[0]; }
    return session;
  }
  window.CrimsonProfile = {resolve(saved, panel) {
    if (panel || !saved || source.crimsonCoreEditor) return null;
    const root = document.documentElement;
    const d = {...source};
    const rotation = d.crimsonCoreRotation, schedule = d.crimsonCoreSchedule;
    const now = Date.now()+offset;
    let date, time;
    if (schedule==='time' || rotation==='daily') {
      try {
        format ??= new Intl.DateTimeFormat('en-US', {timeZone:start.dataset.zone, hourCycle:'h23',
          year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'});
        const parts = Object.fromEntries(format.formatToParts(now).map(p=>[p.type,p.value]));
        date = Date.UTC(+parts.year,parts.month-1,+parts.day);
        time = parts.hour+':'+parts.minute;
      } catch { /* Retain server values when its time zone isn't supported. */ }
    }
    const a=d.crimsonCoreClockDay, b=d.crimsonCoreClockNight;
    const day = schedule==='system' ? !dark.matches : a<b ? time>=a && time<b : time>=a || time<b;
    const profile = options[day?'dayProfile':'nightProfile'];
    if (profile && (schedule==='system' || time)) {
      for (const [k,v] of Object.entries(profile)) {
        if (k.startsWith('login')) continue;
        const name = k==='palette'?'crimsonCore':'crimsonCore'+k[0].toUpperCase()+k.slice(1);
        if (!flags.includes(k)) d[name]=v;
        else if (v) d[name]='on';
        else delete d[name];
      }
    }
    if (rotation!=='off' && options.order?.length) {
      const order=options.order;
      const slot = rotation==='daily' ? date/86400000 : Math.floor(now/(rotation==='hour'?3600000:900000));
      if (rotation==='session') d.crimsonCoreArt=sessionScene(order);
      else if (Number.isFinite(slot)) d.crimsonCoreArt=order[slot%order.length];
    }
    if (schedule==='time' || ['hour','quarter','daily'].includes(rotation)) {
      clearTimeout(timer);
      timer=setTimeout(dispatch,60010-now%60000);
    }
    try {
      const device=JSON.parse(localStorage.getItem(localKey)||'{}');
      if (['crimson','obsidian','amber','teal','cobalt','frost','violet','rose','emerald'].includes(device.palette)) {
        d.crimsonCore=device.palette;
        d.crimsonCoreColors='{}';
      }
      if (device.still) d.crimsonCoreReduce=true;
      if (device.compact) d.crimsonCoreCompact='on';
    } catch { /* Device storage is optional. */ }
    // Set flags before the first paint, then apply only changes at a schedule boundary.
    for (const key of Object.keys(saved)) if (!(key in d)) delete saved[key];
    Object.assign(saved,d);
    if (last && root.hasAttribute('data-crimson-core')) {
      for (const key of Object.keys(last)) if (!(key in d)) delete root.dataset[key];
      for (const [key,value] of Object.entries(d)) {
        if (key!=='crimsonCore' && key!=='crimsonCoreArt' && last[key]!==value) root.dataset[key]=value;
      }
    }
    last=d;
    return d;
  }};
  if (source.crimsonCoreSchedule==='system') dark.addEventListener('change',dispatch);
  window.addEventListener('storage',e=>{if (e.key===localKey) dispatch();});
  if (source.crimsonCoreSchedule==='time' || source.crimsonCoreRotation!=='off')
    document.addEventListener('visibilitychange',()=>{if(!document.hidden) dispatch();});
})();
