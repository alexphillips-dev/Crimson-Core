'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const test = require('node:test');

const read = name => fs.readFileSync(path.join(__dirname, '../src', name), 'utf8');
const script = new vm.Script(read('integration.js'));
const css = ['integration', 'integration-dashboard', 'integration-tables', 'integration-compose',
  'integration-utilities', 'integration-updates'].map(name => read(name + '.css')).join('\n');
const label = 'data-fvplus-theme-name';
const eventName = 'folderviewplus:docker-host-compatibility';
const asset = '/plugins/folderview.plus/scripts/docker.js?v=17';

function fixture({ loading = false, active = true, assets = [], bodyName, rootName } = {}) {
  const window = new EventTarget();
  const document = new EventTarget();
  const attrs = new Map();
  const observers = new Set();
  const changes = [];
  if (active) attrs.set('data-crimson-core', '');
  if (rootName) attrs.set(label, rootName);

  const root = {
    getAttribute: key => attrs.get(key) ?? null,
    hasAttribute: key => attrs.has(key),
    setAttribute: (key, value) => attrs.set(key, value),
    removeAttribute(key) {
      const oldValue = root.getAttribute(key);
      if (!attrs.delete(key)) return;
      for (const observer of observers) if (observer.keys.includes(key)) observer.callback([{attributeName:key, oldValue}]);
    }
  };

  class Observer {
    constructor(callback) { this.callback = callback; }
    observe(target, options) {
      assert.equal(target, root);
      this.keys = options.attributeFilter;
      observers.add(this);
    }
    disconnect() { observers.delete(this); }
  }

  Object.assign(document, {
    documentElement: root,
    baseURI: 'https://tower.local/Docker',
    body: { hasAttribute: key => key === label && !!bodyName },
    getElementById: () => null,
    readyState: loading ? 'loading' : 'complete',
    querySelector: () => null,
    querySelectorAll: () => assets
  });
  const hooks = { listview() {}, loadlist() {}, listview_original() {}, loadlist_original() {} };
  Object.assign(window, hooks);
  window.addEventListener('folderviewplus:theme-change', () => changes.push(root.getAttribute(label)));
  const run = () => script.runInNewContext({
    window, document, location: new URL(document.baseURI), MutationObserver: Observer, URL, Event
  });
  return { window, document, root, hooks, run, changes, observers };
}

test('FolderView Plus presence works in either script order and preserves lifecycle handlers', () => {
  for (const loading of [false, true]) {
    const assets = [];
    const f = fixture({ loading, assets });
    if (loading) f.run();
    assets.push({ src: asset });
    if (loading) f.document.dispatchEvent(new Event('DOMContentLoaded'));
    else f.run();
    assert.deepEqual(f.changes, ['Crimson Core']);
    for (const [key, fn] of Object.entries(f.hooks)) assert.equal(f.window[key], fn);
    f.root.removeAttribute('data-crimson-core');
    assert.deepEqual(f.changes, ['Crimson Core', null]);
    assert.equal(f.observers.size, 0);
  }
});

test('native comparison releases the Plus identity and restores it on return', () => {
  const f = fixture({assets:[{src:asset}]});
  f.run();
  f.document.querySelector = selector => selector.includes('data-cc-comparing') ? {} : null;
  f.root.removeAttribute('data-crimson-core');
  assert.equal(f.root.hasAttribute(label), false);
  assert.equal(f.observers.size, 0);
  f.document.querySelector = () => null;
  f.root.setAttribute('data-crimson-core','teal');
  f.document.dispatchEvent(new Event('crimson-core:appearance'));
  assert.equal(f.observers.size, 1);
  assert.deepEqual(f.changes, ['Crimson Core', null, 'Crimson Core']);
});

test('list startup publishes identity immediately and batches pending repaints once', () => {
  for (const release of [false, true]) {
    const f = fixture({assets: [{src:asset}]});
    f.document.getElementById = id => id === 'crimson-core-start' && {ccListPending:true};
    const paints = [];
    f.window.addEventListener('crimson-core:theme-change', () => paints.push(f.root.getAttribute(label)));
    f.run();
    assert.deepEqual(f.changes, ['Crimson Core']);
    for (const type of ['calendar', 'appearance', 'calendar']) {
      f.root.setAttribute('data-crimson-core-light','on');
      f.root.removeAttribute('data-crimson-core-light');
      f.document.dispatchEvent(new Event('crimson-core:' + type));
    }
    assert.deepEqual(paints, []);
    assert.deepEqual(f.changes, ['Crimson Core']);
    if (release) f.root.removeAttribute('data-crimson-core');
    for (let i=0; i<2; ++i) f.window.dispatchEvent(new Event('crimson-core:list-ready'));
    assert.deepEqual(paints, release ? [] : ['Crimson Core']);
    assert.deepEqual(f.changes, ['Crimson Core', release ? null : 'Crimson Core']);
    if (!release) {
      f.document.dispatchEvent(new Event('crimson-core:appearance'));
      assert.equal(paints.length, 2);
    }
  }
});

test('reacquiring the Plus declaration never stacks appearance observers', () => {
  const f = fixture({assets:[{src:asset}]});
  f.run();
  for (let i=0; i<3; i++) {
    f.root.removeAttribute(label);
    f.document.dispatchEvent(new Event('crimson-core:appearance'));
    assert.equal(f.observers.size, 1);
  }
  f.root.setAttribute('data-crimson-core-light','on');
  const before = f.changes.length;
  f.root.removeAttribute('data-crimson-core-light');
  assert.equal(f.changes.length, before + 1);
});

test('the declared name is idempotent and separately owned names survive', () => {
  const f = fixture({ assets: [{ href: 'https://tower.local/plugins/folderview.plus/skin.css' }] });
  f.run();
  f.run();
  f.root.setAttribute(label, 'Different theme');
  f.root.removeAttribute('data-crimson-core');
  assert.equal(f.root.getAttribute(label), 'Different theme');
  assert.deepEqual(f.changes, ['Crimson Core']);
  for (const opts of [{ bodyName: 'Other' }, { rootName: 'Other' }, { active: false }]) {
    const g = fixture({ ...opts, assets: [{ src: asset }] });
    g.run();
    assert.deepEqual(g.changes, []);
  }
});

test('late compatibility announcement applies once on active documents only', () => {
  for (const disable of [true, false]) {
    const f = fixture();
    f.run();
    if (disable) f.root.removeAttribute('data-crimson-core');
    f.window.dispatchEvent(new Event(eventName));
    f.window.dispatchEvent(new Event(eventName));
    assert.deepEqual(f.changes, disable ? [] : ['Crimson Core']);
  }
});

test('the resolver, Settings root or Docker compatibility decision identifies FolderView Plus', () => {
  for (const source of ['FolderViewPlusThemeResolver', 'FolderViewPlusDockerHostCompatibilityDecision', 'settings']) {
    const f = fixture();
    if (source === 'settings') f.document.getElementById = id => id === 'fv-settings-root';
    else f.window[source] = {};
    f.run();
    assert.deepEqual(f.changes, ['Crimson Core']);
  }
});

test('legacy 1–3 use separate color inputs while preserving native events and hooks', () => {
  for (const version of ['1', '2', '3']) {
    const base = '/plugins/folder.view' + (version === '1' ? '' : version);
    for (const resource of [{ src: base + '/scripts/docker.js?v=17' }, { href: base + '/styles/vm.css' }]) {
      const f = fixture({ assets: [resource] });
      f.run();
      assert.equal(f.root.getAttribute('data-cc-folderview'), version);
      assert.equal(f.root.hasAttribute(label), false);
      assert.deepEqual(f.changes, []);
      assert.equal(f.observers.size, 0);
      for (const [key, fn] of Object.entries(f.hooks)) assert.equal(f.window[key], fn);
      f.root.setAttribute('data-crimson-core-linkfv', 'false');
      f.document.dispatchEvent(new Event('crimson-core:appearance'));
      assert.equal(f.root.hasAttribute('data-cc-folderview'), false);
      f.root.removeAttribute('data-crimson-core-linkfv');
      f.document.dispatchEvent(new Event('crimson-core:appearance'));
      assert.equal(f.root.getAttribute('data-cc-folderview'), version);
      f.window.dispatchEvent(new Event(eventName));
      assert.equal(f.root.hasAttribute('data-cc-folderview'), false);
      assert.deepEqual(f.changes, ['Crimson Core']);
    }
  }
});

test('Pro has its own switch and yields to Plus in either asset order', () => {
  const pro = {href:'/plugins/folderview.pro/styles/folder-common.css'};
  const v3 = {src:'/plugins/folder.view3/scripts/docker.js'};
  for (const assets of [[pro, v3], [v3, pro]]) {
    const f = fixture({assets});
    f.root.setAttribute('data-crimson-core-linkfvpro', 'true');
    f.run();
    assert.equal(f.root.getAttribute('data-cc-folderview'), 'pro');
    assert.equal(f.observers.size, 0);
    f.root.setAttribute('data-crimson-core-linkfvpro', 'false');
    f.document.dispatchEvent(new Event('crimson-core:appearance'));
    assert.equal(f.root.hasAttribute('data-cc-folderview'), false);
    assert.deepEqual(f.changes, []);
  }
  for (const assets of [[pro, {src:asset}], [{src:asset}, pro]]) {
    const f = fixture({assets});
    f.run();
    assert.equal(f.root.hasAttribute('data-cc-folderview'), false);
    assert.deepEqual(f.changes, ['Crimson Core']);
  }
});

test('a broken optional resolver preserves the other adapters and the generic signal', () => {
  const assets = ['3', '', '2'].map(v => ({src:'/plugins/folder.view'+v+'/scripts/docker.js'}));
  const f = fixture({assets});
  let changes = 0;
  f.window.addEventListener('crimson-core:theme-change', () => changes++);
  Object.defineProperty(f.window, 'FolderViewPlusThemeResolver', {get() { throw Error('unavailable'); }});
  f.run();
  assert.equal(f.root.getAttribute('data-cc-folderview'), '3');
  assert.equal(changes, 1);
  f.document.dispatchEvent(new Event('crimson-core:appearance'));
  assert.equal(changes, 2);
});

test('Plus wins over legacy assets in either order without duplicate notifications', () => {
  const assets = [{src:'/plugins/folder.view2/scripts/docker.js'}, {src:asset}];
  for (const order of [assets, [...assets].reverse()]) {
    const f = fixture({assets:order});
    f.run();
    for (const event of ['crimson-core:appearance','crimson-core:calendar']) {
      f.document.dispatchEvent(new Event(event));
    }
    assert.deepEqual(f.changes, ['Crimson Core']);
    assert.equal(f.root.hasAttribute('data-cc-folderview'), false);
  }
});

test('ignore unrelated, malformed and foreign plugin URLs', () => {
  const f = fixture({ assets: [
    { src: 'https://elsewhere.example' + asset },
    { href: '/plugins/folder.view3/legacy.css' },
    { src: 'https://elsewhere.example/plugins/folder.view2/scripts/docker.js' },
    { src: '/plugins/folder.view30/scripts/docker.js' },
    { src: '/plugins/other/boot.js?load=/plugins/folder.view/scripts/docker.js' },
    { src: '/plugins/folderview.plus.bak/script.js' },
    { src: '/plugins/other/boot.js?url=' + asset },
    { src: 'http://[' }
  ] });
  f.run();
  assert.deepEqual(f.changes, []);
  assert.equal(f.root.hasAttribute('data-cc-folderview'), false);
  assert.equal(f.observers.size, 0);
});

test('styles expose paired host inputs and preserve plugin ownership', () => {
  const extra = css.split('}')[0];
  const host = read('theme.css') + read('views.css') + extra;
  for (const [key, token] of Object.entries({
    'background-color': 'bg', 'table-background-color': 'panel', 'text-color': 'text',
    'alt-text-color': 'muted', 'link-text-color': 'soft', 'table-border-color': 'border',
    'input-bg-color': 'bg', 'input-text-color': 'text', 'button-background': 'panel',
    'button-text-color': 'soft', 'hover-button-background': 'soft', 'hover-button-text-color': 'bg'
  })) assert.match(host, new RegExp('--' + key + ':\\s*var\\(--crimson-core-' + token + '\\)(?:;|}|$)'), key);
  assert.match(extra, /html\[data-crimson-core\]\[data-fvplus-theme-name="Crimson Core"\]/);
  assert.match(css, /@media \(forced-colors: none\)/);
  assert.doesNotMatch(css, /--fvplus-|\.folder-storage|!important|\b(?:display|position|order|visibility)\s*:/);
  for (const selector of ['#impactguard-app', '#acp-app', '#dvm-primary-thresholds', '.pct-plus']) {
    assert.ok(css.includes(selector), selector);
  }
});
