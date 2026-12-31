// This browser's overrides are optional, including when storage is blocked.
const localKey = 'crimson-core-device-1';
function readDevice() {
  try { return JSON.parse(localStorage.getItem(localKey)) || {}; }
  catch { return {}; }
}

// All three consumers choose once per tab, including a native comparison leg
// that runs before the first themed visit. Ignore unrecognized storage values.
function sessionScene(order) {
  const key = 'cc-rotation-' + order.join('-');
  try {
    const current = sessionStorage.getItem(key);
    if (order.includes(current)) return current;
    const last = localStorage.getItem('cc-last-art');
    const choices = order.filter(id => id !== last || order.length < 2);
    const selected = choices[Math.floor(Math.random()*choices.length)];
    sessionStorage.setItem(key,selected);
    try { localStorage.setItem('cc-last-art',selected); } catch { /* Tab selection still applies. */ }
    return selected;
  } catch { return order[0]; }
}
