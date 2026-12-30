// This browser's overrides are optional, including when storage is blocked.
const localKey = 'crimson-core-device-1';
function readDevice() {
  try { return JSON.parse(localStorage.getItem(localKey)) || {}; }
  catch { return {}; }
}
