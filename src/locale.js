// The offline preview has no server catalog. Keep the same named substitutions.
(() => {
  const strings = JSON.parse(document.currentScript?.dataset.strings || '{}');
  const previous = window.crimsonCoreText;
  window.crimsonCoreText = (text, values) => {
    const line = Object.hasOwn(strings, text) ? strings[text] : previous ? previous(text) : text;
    return values ? line.replace(/\{(\w+)\}/g, (token, key) => Object.hasOwn(values, key) ? values[key] : token) : line;
  };
})();
