"""Offline paired interaction checks, optionally against upstream FolderView source contracts.

Only Crimson Core and the local fixture run scripts. Read upstream files directly
from Git objects so a repository cannot supply executable helpers or symlinks.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from browser import host
from profiles_ui import seed


PINS = {
    'folder.view': '1959f72b3ed1b9ecd16325dcc93dc6a7d2338029',
    'folder.view2': 'a8893f2ddaf7e16a50bd4ec29dfe68c1817c932a',
    'folder.view3': 'e89cac60503c60ee51bf08985081667fba24cca7',
    'folderview.plus': '1ee178d7c7a96e4f95a0ca72ef2793e44a356484',
}
SURFACES = {
    'Docker': ('docker_containers', 'docker_list', 'ct-name', 'docker'),
    'VMs': ('kvm_table', 'kvm_list', 'vm-name', 'vm'),
}
PLUS = 'folderview.plus'


def upstream(repo, edition, revision):
    """Check each side of the dependency before exercising the installed host hook."""
    commit = subprocess.check_output(['git', '-C', repo, 'rev-parse', '--verify',
                                      revision + '^{commit}'], text=True).strip()
    assert re.fullmatch('[0-9a-f]{40}', commit)
    print(f'{edition} {commit}', flush=True)
    prefix = f'{commit}:src/{edition}/usr/local/emhttp/plugins/{edition}/'

    def read(file, *expected):
        source = subprocess.check_output(['git', '-C', repo, 'cat-file', 'blob',
                                          prefix + file]).decode('utf-8')
        for token in expected:
            assert token in source, (edition, file, 'missing', token)
        return source

    read('scripts/include/customEvents.js', 'window.folderEvents' if edition == 'folder.view3'
         else 'const folderEvents', 'new EventTarget(')
    css = {}
    for surface in ('docker', 'vm'):
        read(f'scripts/{surface}.js', 'folder-storage', 'folder-element',
             surface + '-pre-folders-creation', surface + '-post-folders-creation')
        css[surface] = read(f'styles/{surface}.css')
    if edition == PLUS:
        read('scripts/folderviewplus.theme-integration.js', 'data-fvplus-theme-name', 'folderviewplus:theme-change')
        read('scripts/folderviewplus.theme-host.js', '--input-text-color')
    else:
        graph = '--' + edition.replace('.', '-') + '-graph-'
        read('scripts/csstool.js' if edition == 'folder.view3' else 'scripts/docker.js',
             graph + 'cpu', graph + 'mem')
        if edition == 'folder.view3':
            css['folder-common'] = read('styles/folder-common.css', '--fv3-hover-bg',
                                        '--fv3-accent-color', '--fv3-popup-link')
    return css


# A simulated list arrives after DOMContentLoaded. Each member is moved in
# place, as in FolderView, and preferences survive a reload of the fixture.
WORKLOAD = """
<script>
const folderEvents = new EventTarget();
const metrics = {longTasks:0, longFrames:0, forcedLayoutMs:0, signals:0};
addEventListener('folderviewplus:theme-change', () => metrics.signals++);
for (const type of ['longtask','long-animation-frame']) {
  if (!PerformanceObserver.supportedEntryTypes.includes(type)) continue;
  new PerformanceObserver(list => {
    for (const e of list.getEntries()) {
      if (type === 'longtask') metrics.longTasks++;
      else {
        metrics.longFrames++;
        for (const script of e.scripts) metrics.forcedLayoutMs += script.forcedStyleAndLayoutDuration || 0;
      }
    }
  }).observe({type, buffered:true});
}
document.addEventListener('DOMContentLoaded', async () => {
  const body = document.querySelector('tbody');
  const emit = edge => folderEvents.dispatchEvent(new CustomEvent(body.dataset.surface + '-' + edge + '-folders-creation'));
  await new Promise(done => setTimeout(done, 40));
  const markup = await (await fetch('/fixture-list')).text();
  const start = performance.now();
  body.innerHTML = markup;
  emit('pre');
  const member = body.rows[1];
  const button = document.getElementById('folder-toggle');
  const storage = document.querySelector('.folder-storage');
  const input = member.querySelector('input');
  input.checked = localStorage.autostart === 'true';
  input.onchange = () => localStorage.autostart = input.checked;
  let updates = 0;
  const render = () => {
    const expanded = localStorage.open === 'true';
    button.setAttribute('aria-expanded', expanded);
    (expanded ? body : storage).append(member);
    metrics.updates = ++updates;
  };
  render();
  button.onclick = () => {
    localStorage.open = localStorage.open !== 'true';
    render();
  };
  emit('post');
  metrics.insertMs = performance.now() - start;
  await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
  metrics.frameMs = performance.now() - start;
  body.dataset.ready = '1';
});
</script>
"""


def visit(page, url, expanded, checked, signals):
    page.goto(url)
    page.wait_for_selector('tbody[data-ready="1"]')
    assert page.evaluate('metrics.signals') == signals
    assert page.locator('#folder-toggle').get_attribute('aria-expanded') == str(expanded).lower()
    assert page.locator('#autostart').is_visible() == expanded
    assert page.locator('#autostart').is_checked() == checked


def verify_members(page, edition):
    # Keep membership, checked state and provider markup intact through an
    # entire collapsed list, repeated moves and an immediate expansion.
    assert page.evaluate("""async plus => {
      const list = document.querySelector('tbody');
      const member = document.querySelector('#autostart').closest('tr');
      const folder = list.rows[0];
      const storage = folder.querySelector('.folder-storage');
      const decorated = row => getComputedStyle(row.cells[0]).boxShadow.includes('inset');
      const clean = row => !decorated(row) && !getComputedStyle(row.cells[1]).boxShadow.includes('inset');
      if (!clean(member)) return false;
      const original = member.outerHTML;
      const before = metrics.signals;
      const clones = [];
      const stores = [storage];
      for (let i=1; i<24; ++i) {
        const group = folder.cloneNode(false);
        const cell = group.insertCell();
        const holder = document.createElement('div');
        holder.className = 'folder-storage';
        cell.append(holder);
        (plus && i<=7 ? storage : list).append(group);
        clones.push(group);
        stores.push(holder);
      }
      for (let i=1; i<53; ++i) {
        const copy = member.cloneNode(true);
        copy.querySelector('input').removeAttribute('id');
        stores[i % stores.length].append(copy);
        clones.push(copy);
      }
      if (list.querySelectorAll('.folder-element').length !== 53 ||
          list.querySelectorAll('tr.folder').length !== 24) return false;
      for (const holder of stores) holder.append(member);
      folder.after(member);
      if (!decorated(member)) return false;
      for (const marker of plus ? ['hidden','.fv-nested-hidden','.fv-folder-focus-hidden',
                                     'data-fv-unassigned-collapsed'] : ['hidden']) {
        const toggle = () => marker.startsWith('.') ? member.classList.toggle(marker.slice(1)) :
          member.toggleAttribute(marker);
        toggle();
        if (!clean(member)) return false;
        toggle();
        if (!decorated(member)) return false;
      }
      storage.append(member);
      for (const node of clones) node.remove();
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
      return clean(member) && member.outerHTML === original && metrics.signals === before;
    }""", edition == PLUS), edition


def click(target):
    # A focusable but clipped or covered control should fail even before click.
    target.scroll_into_view_if_needed()
    assert target.evaluate("""el => {
      const r = el.getBoundingClientRect();
      return r.width && r.height && el.contains(document.elementFromPoint(
          r.left + r.width / 2, r.top + r.height / 2)) &&
          el.scrollWidth <= el.clientWidth + 1 && el.scrollHeight <= el.clientHeight + 1;
    }"""), target
    target.click()


def idle_pair(browser, page, seconds, themed):
    """Probe the visibility handler in the same isolated context, without OS tab throttling."""
    from idle import measure
    if themed:
        page.locator('#header .crimson-core-live').wait_for(state='attached')
    session = browser.new_browser_cdp_session()
    client = page.context.new_cdp_session(page)
    client.send('Performance.enable')
    try:
        page.wait_for_timeout(500)
        active = measure(page, session, client, seconds)
        page.evaluate("""() => {
          Object.defineProperty(document, 'hidden', {configurable:true, value:true});
          document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page.wait_for_timeout(250)
        hidden = measure(page, session, client, seconds)
        page.evaluate("delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))")
        assert page.evaluate('!document.hidden')
        return dict(foreground=active, simulatedHidden=hidden)
    finally:
        client.detach()
        session.detach()


def sample(browser, origin, tmp, edition, surface, css, themed, seconds):
    table, listing, cell, kind = SURFACES[surface]
    sheets = ['folder-common', kind] if 'folder-common' in css else [kind]
    links = {f'/plugins/{edition}/styles/{key}.css': css[key] for key in sheets}
    styles = ''.join(f'<link rel="stylesheet" href="{url}">' for url in links)
    workload = WORKLOAD.replace('const folderEvents', 'window.folderEvents') if edition == 'folder.view3' else WORKLOAD
    (tmp/'workload.html').write_text(styles + f"""
        <table id="{table}" class="tablesorter"><tbody id="{listing}" data-surface="{kind}">
        <tr class="fv-runtime-loading-row"><td>Loading</td></tr></tbody></table>""" + workload)
    rows = f"""<tr class="sortable folder"><td class="{cell} folder-name">
          <button id="folder-toggle" class="folder-appname" type="button">Services</button></td>
        <td><div class="folder-storage"></div></td></tr>
        <tr class="folder-element"><td class="{cell}">Example</td><td>
          <input type="checkbox" class="autostart" id="autostart"></td></tr>"""
    page = browser.new_page(reduced_motion='no-preference' if seconds else 'reduce', service_workers='block')
    page.set_default_timeout(4000)
    errors = []
    requests = Counter()

    def route(r):
        path = urlsplit(r.request.url).path
        if not r.request.url.startswith(origin + '/') or r.request.method != 'GET':
            errors.append('Unexpected external or write request')
            return r.abort()
        # The static CSS image and its deferred animated SVG fetch can share a
        # URL. Playwright routing disables the browser cache for both.
        requests[path, r.request.resource_type] += 1
        if path in links and r.request.resource_type == 'stylesheet':
            return r.fulfill(body=links[path], content_type='text/css')
        if path == '/fixture-list':
            return r.fulfill(body=rows, content_type='text/html')
        if path == '/' + surface or path.startswith('/plugins/crimson-core/'):
            return r.continue_()
        errors.append('Unexpected resource')
        return r.abort()

    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda response: None if response.ok else errors.append(response.status))
    page.route('**/*', route)
    url = f'{origin}/{surface}' + ('' if themed else '?crimson-core=off')
    signals = int(themed and edition == PLUS)
    try:
        visit(page, url, False, False, signals)
        root = page.locator('html')
        assert bool(root.get_attribute('data-crimson-core')) == themed
        if themed:
            verify_members(page, edition)
            if edition == PLUS:
                assert root.get_attribute('data-fvplus-theme-name') == 'Crimson Core'
                assert page.locator('.folder-appname').evaluate(
                    "el=>getComputedStyle(el).fontVariantNumeric") == 'normal'
            else:
                assert root.get_attribute('data-cc-folderview') == (edition.removeprefix('folder.view') or '1')
                assert root.evaluate("""(root, key) => {
                  const read = k => getComputedStyle(root).getPropertyValue(k).trim();
                  return read(key+'cpu') && read(key+'cpu') === read('--crimson-core-soft') &&
                         read(key+'mem') === read('--crimson-core-info');
                }""", '--' + edition.replace('.', '-') + '-graph-')
        toggle = page.locator('#folder-toggle')
        control = page.locator('#autostart')
        click(toggle)
        click(control)
        assert control.is_checked()
        click(toggle)
        assert not control.is_visible()
        toggle.focus()
        page.keyboard.press('Enter')
        assert control.is_visible() and control.is_checked() and toggle.evaluate('el=>el===document.activeElement')
        assert page.locator('tbody > tr.folder-element').count() == 1
        stats = page.evaluate('metrics')
        assert stats['updates'] == 4 and stats['signals'] == signals
        if seconds:
            stats.update(idle_pair(browser, page, seconds, themed))
        assert requests['/fixture-list', 'fetch'] == 1
        assert all(count == 1 for count in requests.values()), requests
        visit(page, url, True, True, signals)
        click(toggle)
        assert not control.is_visible() and control.is_checked()
        assert page.evaluate("localStorage.open === 'false' && localStorage.autostart === 'true'")
        assert requests['/fixture-list', 'fetch'] == 2 and max(requests.values()) == 2
        if signals:
            # Real MutationObserver batching, including a change and reversal
            # in the same task. A distinct edit must still notify Plus once.
            assert root.evaluate("""async root => {
              const initial = metrics.signals;
              const key = 'data-crimson-core';
              const palette = root.getAttribute(key);
              root.setAttribute(key, palette);
              await Promise.resolve();
              root.setAttribute(key, 'amber');
              root.setAttribute(key, palette);
              await Promise.resolve();
              if (metrics.signals !== initial) return false;
              root.setAttribute(key, palette);
              root.setAttribute(key, palette === 'teal' ? 'amber' : 'teal');
              await Promise.resolve();
              return metrics.signals === initial + 1;
            }""")
        assert not errors, errors
        return stats
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, help='Upstream local Git object store or checkout')
    parser.add_argument('--edition', choices=PINS)
    parser.add_argument('--revision', default='HEAD', help='HEAD or a full upstream commit SHA')
    parser.add_argument('--idle-seconds', type=int, default=0,
                        help='Optional CPU and layout samples with animation and simulated tab hiding')
    args = parser.parse_args()
    if args.idle_seconds < 0:
        parser.error('--idle-seconds must be zero or a positive integer')
    if (args.repo and not args.edition) or (args.revision != 'HEAD' and
            (not args.repo or not re.fullmatch('[0-9a-f]{40}', args.revision))):
        parser.error('Source checks require --repo and --edition, optionally with a full SHA')
    with host() as (origin, tmp), sync_playwright() as pw:
        config, settings = seed(tmp)
        config.write_text(json.dumps(settings | dict(holidays=False, animated=bool(args.idle_seconds))))
        browser = pw.chromium.launch()
        try:
            for edition in [args.edition] if args.edition else PINS:
                css = upstream(args.repo, edition, args.revision) if args.repo else dict.fromkeys(
                    ('docker', 'vm'), '.folder-storage { display:none }')
                for surface in SURFACES:
                    pair = [sample(browser, origin, tmp, edition, surface, css, mode, args.idle_seconds)
                            for mode in (False, True)]
                    print('PASS', edition, surface, json.dumps(dict(native=pair[0], themed=pair[1])))
        finally:
            browser.close()


if __name__ == '__main__':
    main()
