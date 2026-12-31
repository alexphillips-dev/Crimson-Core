"""Exercise scoped assets and opt-in timing using same-origin HTTP and real resource timing."""
import json
from pathlib import Path
import shutil
from playwright.sync_api import expect, sync_playwright
from browser import host, SETTINGS, open_section
from profiles_ui import seed


def check_assets(page, origin, tmp):
    (tmp/'workload.html').write_text("""
      <div id="pluginList"><table class="tablesorter"><thead><tr><th>Plugin</th></tr></thead>
        <tbody><tr><td><div class="autoUpdatePlugin"></div></td></tr></tbody></table></div>
      <div id="dockerApps"><table><tr><td><div class="autoUpdateDocker"></div></td></tr></table>
        <table><tr><td>Other</td></tr></table></div>
    """)
    for route, sheet in {
        '/Settings/AutoUpdateApps':'updates', '/Settings/AutoUpdate':'updates', '/Settings/dockerUpdateApps':'updates',
        '/Main':'tables', '/Tools/SystemProfiler':'tables', '/Settings/Tailscale':'tables',
        '/Dashboard':'dashboard', '/Settings/Scheduler':'utilities', '/Settings/AppdataCleanupPlus':'utilities',
        '/Docker':None, '/Compose':'compose', '/VMs':None, '/Plugins':None, '/Apps':None, SETTINGS:None
    }.items():
        page.goto(origin + route)
        assets = page.locator('link[href*="/crimson-core/integration-"]').evaluate_all(
            "nodes=>nodes.map(n=>new URL(n.href).pathname.split('/').pop())")
        assert assets == (['integration-' + sheet + '.css'] if sheet else []), (route, assets)
        assert not page.locator('script[src*="timing.js"]').count()
        assert not page.evaluate("!!document.getElementById('crimson-core-start')?.ccTimings")
        assert page.locator('script[src*="/apps.js"]').count() == int(route == '/Apps')
        assert page.locator('script[src*="/dashboard.js"]').count() == int(route == '/Dashboard')
        if sheet == 'updates':
            assert page.evaluate("""() => {
                const bg=s=>getComputedStyle(document.querySelector(s)).backgroundColor;
                const plain=bg('#dockerApps table:last-child');
                return bg('#pluginList table')===bg('#dockerApps table') &&
                  bg('#pluginList table')!==plain && bg('#pluginList th')!==plain;
            }""")
    (tmp/'compose-tab').touch()
    page.goto(origin + '/Docker')
    expect(page.locator('link[href*="integration-compose.css"]')).to_have_count(1)
    (tmp/'compose-tab').unlink()
    for url in ['/Dashboard?crimson-core-timing=1', '/VMs?crimson-core-timing=0',
                '/Docker?crimson-core=off&crimson-core-timing=1']:
        page.goto(origin + url)
        assert not page.locator('script[src*="timing.js"]').count()


def check_art_start(page, origin, tmp):
    page.emulate_media(reduced_motion='no-preference')
    for route, target, cell in [('Docker', 'docker_list', 'ct-name'), ('VMs', 'kvm_list', 'vm-name')]:
        (tmp/'workload.html').write_text(f'<table><tbody id="{target}"><tr><td colspan="10"></td></tr></tbody></table>')
        page.goto(origin + '/' + route)
        table = page.locator('#' + target)
        table.evaluate("""body => {
            body.innerHTML = '<tr class="fv-runtime-loading-row"><td>Loading</td></tr>';
            return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(done))));
        }""")
        assert not page.locator('script[src*="/scenes.js"]').count()
        assert 'signal-tower.svg' in page.locator('#header').evaluate("h=>getComputedStyle(h,'::before').backgroundImage")
        table.evaluate("""(body, cell) => { body.innerHTML = '<tr><td class="' + cell + '">Ready</td></tr>'; }""", cell)
        expect(page.locator('#header .crimson-core-live')).to_have_count(1)
        table.evaluate('body => body.insertRow()')
        expect(page.locator('script[src*="/scenes.js"]')).to_have_count(1)
    page.emulate_media(reduced_motion='reduce')


def report(page):
    with page.expect_download() as output:
        page.locator('[data-report-action=download]').click()
    return json.loads(output.value.path().read_text())


def check_placeholders(page, origin, tmp):
    # Actual 7.2 / 7.4 empty response shapes. Do not depend on the locale.
    for task, table, endpoint, cell, spans in (
            ('Docker', 'docker_list', 'dynamix.docker.manager/include/DockerContainers.php', 'ct-name', (7, 10)),
            ('VMs', 'kvm_list', 'dynamix.vm.manager/include/VMMachines.php', 'vm-name', (8,))):
        path = tmp/'plugins'/endpoint
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'<tr><td class="{cell}">private-host</td></tr>')
        (tmp/'workload.html').write_text(f"""<table><tbody id="{table}"></tbody></table>
        <script>
        window.addEventListener('crimson-core:list-ready', () => {{ window.listReady = true; }});
        document.addEventListener('DOMContentLoaded', async () => {{
          const body = document.getElementById('{table}');
          const rows = await (await fetch('/plugins/{endpoint}')).text();
          body.innerHTML = '<tr><td colspan="{spans[-1]}">Loading</td></tr>' +
            '<tr><td colspan="8" style="padding:0">Details</td></tr>' +
            '<tr class="folder"><td class="{cell} folder-name"></td></tr>' +
            '<tr class="fv-runtime-loading-row"><td class="{cell}"></td></tr>';
          window.finishList = () => {{ body.innerHTML = rows; }};
        }});
        </script>""")
        def measure(count, orphans=0):
            page.goto(origin + '/' + task + '?crimson-core-timing=1')
            page.wait_for_function('!!window.finishList')
            page.evaluate('new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(done))))')
            assert not page.locator('#cc-list-result').count()
            assert not page.evaluate('!!window.listReady')
            page.evaluate('finishList()')
            # A real result should beat the 3-second fallback, even when empty.
            page.wait_for_function('window.listReady', timeout=2000)
            expect(page.locator('#cc-list-result')).to_contain_text('List frame')
            sample = page.evaluate("JSON.parse(sessionStorage.getItem('cc-timing-%s'))" % task)
            assert sample['rowCount'] == count and sample['folderCount'] == 0, sample
            if task == 'Docker':
                assert sample['orphanCount'] == orphans, sample
        measure(1)
        for span in spans:
            path.write_text(f'<tr><td colspan="{span}" style="text-align:center;padding-top:12px">Sin elementos</td></tr>')
            measure(0)
        if task == 'Docker':
            orphan = '<tr class="advanced"><td><span class="outer apps">Image</span></td><td colspan="8"></td></tr>'
            path.write_text(orphan)
            measure(0, 1)
            path.write_text(orphan * 2 + '<tr class="advanced"><td class="ct-name">Member</td></tr>')
            measure(1, 2)
    page.evaluate("sessionStorage.clear()")


def check_legacy(page, origin, tmp, sources=None):
    # Upstream 1–2 use a global lexical binding, 3 uses a window property.
    # Reproduce jQuery's row moves in the DOM. Parsing tr inside a div as
    # HTML would cause the browser to discard or relocate it.
    for version in ('1', '2', '3'):
        suffix = '' if version == '1' else version
        plugin = 'folder.view' + suffix
        events = tmp/'plugins'/plugin/'scripts/include/customEvents.js'
        events.parent.mkdir(parents=True, exist_ok=True)
        if sources:
            base = sources/plugin/'src'/plugin/'usr/local/emhttp/plugins'/plugin
            shutil.copyfile(base/'scripts/include/customEvents.js', events)
            styles = tmp/'plugins'/plugin/'styles'
            styles.mkdir(exist_ok=True)
            sheets = ['folder-common.css'] if version == '3' else []
            for sheet in sheets + ['docker.css','vm.css']:
                shutil.copyfile(base/'styles'/sheet, styles/sheet)
        else:
            events.write_text(('window.' if version == '3' else 'const ') + 'folderEvents = new EventTarget();')
        for task, table, endpoint, cell in (
                ('Docker', 'docker_list', 'dynamix.docker.manager/include/DockerContainers.php', 'ct-name'),
                ('VMs', 'kvm_list', 'dynamix.vm.manager/include/VMMachines.php', 'vm-name')):
            path = tmp/'plugins'/endpoint
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f'<tr class="sortable"><td class="{cell}">private-member</td></tr>' * 2)
            kind = 'docker' if task == 'Docker' else 'vm'
            css = ''.join(f'<link rel="stylesheet" href="/plugins/{plugin}/styles/{name}">'
                          for name in sheets + [kind + '.css']) if sources else '<style>.folder-storage{display:none}</style>'
            (tmp/'workload.html').write_text(f"""{css}
            <table id="{'docker_containers' if task == 'Docker' else 'kvm_table'}"><tbody id="{table}"></tbody></table>
            <script src="/plugins/{plugin}/scripts/include/customEvents.js?v=1"></script>
            <script>
            document.addEventListener('DOMContentLoaded', async () => {{
              const body = document.getElementById('{table}');
              const signal = when => folderEvents.dispatchEvent(new CustomEvent(
                '{kind}-'+when+'-folders-creation', {{detail:'private-detail'}}));
              body.innerHTML = await (await fetch('/plugins/{endpoint}')).text();
              signal('pre');
              const [collapsed, opened] = body.rows;
              const header = body.insertRow(0);
              header.className = 'sortable folder-id-7 folder';
              header.insertCell().className = '{cell} folder-name';
              const td = header.insertCell();
              td.innerHTML = '<div class="folder-preview"></div><div class="folder-storage"></div>';
              for (const row of [collapsed, opened]) row.className = 'folder-7-element folder-element';
              td.lastChild.append(collapsed);
              td.firstChild.append(collapsed.cloneNode(true));
              const detail = document.createElement('tr');
              detail.className = 'folder-7-element folder-element';
              detail.insertCell().innerHTML = '<table><tr><td class="{cell}">Detail</td></tr></table>';
              td.lastChild.append(detail);
              signal('post');
            }});
            </script>""")
            page.goto(origin + '/' + task + '?crimson-core-timing=1')
            expect(page.locator('#cc-list-result')).to_contain_text('List frame')
            sample = page.evaluate("JSON.parse(sessionStorage.getItem('cc-timing-%s'))" % task)
            assert [sample[k] for k in ('rowCount','visibleRowCount','collapsedRowCount','folderCount',
                                        'nestedFolderCount')] == [2,1,1,1,0], sample
            assert sample['folderReadyMs'] >= sample['folderStartMs'] >= sample['listFirstByteMs']
            assert 'folderView' not in sample['resources'] and 'private-' not in json.dumps(sample)
            assert sample['resources']['folderView' + version]['types']['script']['count'] == 1
            expect(page.locator('html')).to_have_attribute('data-cc-folderview', version)
            assert not page.locator('[data-fvplus-theme-name]').count()
            assert page.evaluate("""suffix => {
              const root = document.documentElement;
              const read = name => getComputedStyle(root).getPropertyValue(name).trim();
              const key = '--folder-view' + suffix + '-graph-';
              if (!read(key+'cpu') || read(key+'cpu') !== read('--crimson-core-soft') ||
                  read(key+'mem') !== read('--crimson-core-info')) return false;
              const storage = document.querySelector('.folder-storage');
              const member = storage.firstChild;
              if (member.getBoundingClientRect().height) return false;
              document.querySelector('#kvm_list,#docker_list').append(member);
              if (!member.getBoundingClientRect().height) return false;
              storage.append(member);
              if (member.getBoundingClientRect().height) return false;
              root.dataset.crimsonCoreLinkfv = 'false';
              return read(key+'cpu') !== read('--crimson-core-soft') && read(key+'mem') !== read('--crimson-core-info');
            }""", suffix)
    page.evaluate("sessionStorage.clear()")
    print('PASS  FolderView 1–3 graph colors, Docker and VM events, stored members and expanded rows')


def check_members(page, origin, tmp):
    # Match the native name cells, sibling detail rows, FolderView storage
    # and nested folder metadata. Preview copies must never count as members.
    static = tmp/'plugins/folderview.plus'
    static.mkdir(exist_ok=True)
    for ext in ('css', 'js', 'woff2', 'svg'):
        (static/f'private-file.{ext}').write_text('/* sample */')
    for task, table, endpoint, cell in (
            ('Docker', 'docker_list', 'dynamix.docker.manager/include/DockerContainers.php', 'ct-name'),
            ('VMs', 'kvm_list', 'dynamix.vm.manager/include/VMMachines.php', 'vm-name')):
        path = tmp/'plugins'/endpoint
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text((f'<tr class="sortable"><td class="{cell}">private-host</td></tr>'
                         '<tr><td>Details</td></tr>') * 100)
        (tmp/'workload.html').write_text(f'<table><tbody id="{table}"></tbody></table>'
            '<script src="/plugins/folderview.plus/private-file.js"></script>')
        (static/'private-file.js').write_text("""const folderEvents = new EventTarget();
        document.addEventListener('DOMContentLoaded', async () => {
          const body = document.getElementById('%s');
          const signal = when => folderEvents.dispatchEvent(new CustomEvent('%s-'+when+'-folders-creation',
            {detail:'private-folder'}));
          const busy = () => { const end = performance.now()+70; while(performance.now()<end) {} };
          const opened = new URLSearchParams(location.search).has('expanded');
          if (!opened) busy();
          await Promise.all(['css','woff2','svg'].map(ext =>
            fetch('/plugins/folderview.plus/private-file.' + ext).then(r => r.text())));
          body.innerHTML = await (await fetch('/plugins/%s')).text();
          if (!opened) busy();
          setTimeout(() => {
            signal('pre');
            const members = [...body.querySelectorAll('tr.sortable')];
            const storage = Array.from({length:24}, (_, index) => {
              const folder = body.insertRow();
              folder.className = 'folder sortable';
              folder.dataset.folderDepth = index < 6 ? '1' : '0';
              folder.insertCell().className = '%s';
              const cell = folder.insertCell();
              cell.innerHTML='<div class="folder-storage"></div><div class="folder-preview"></div>';
              cell.lastChild.append(members[0].cloneNode(true));
              return cell.firstChild;
            });
            members.forEach((row,i) => {
              if (!opened || i >= 5) storage[i %% 24].append(row);
            });
            if (!opened) busy();
            signal('post');
          }, 30);
        });""" % (table, 'docker' if task == 'Docker' else 'vm', endpoint, cell))
        for visible in (0, 5):
            page.emulate_media(reduced_motion='no-preference' if visible else 'reduce')
            page.goto(origin + '/' + task + '?crimson-core-timing=1' + ('&expanded' if visible else ''))
            expect(page.locator('#cc-list-result')).to_contain_text('List frame')
            sample = page.evaluate("JSON.parse(sessionStorage.getItem('cc-timing-%s'))" % task)
            assert sample['integrationUs'] >= 0
            assert abs(sample['responseToFrameMs'] - sample['processingMs'] - sample['frameMs']) <= 1
            stages = ('beforeResponseLayoutMs', 'processingLayoutMs', 'afterInsertionLayoutMs')
            if page.evaluate("PerformanceObserver.supportedEntryTypes.includes('long-animation-frame')"):
                assert abs(sample['forcedLayoutMs'] - sum(sample[key] for key in stages)) <= 1
                for phase,key in enumerate(stages):
                    entries = [e['forcedLayoutMs'] for e in sample['longFrameScripts'] if e['phase'] == phase]
                    assert abs(sample[key] - sum(entries)) <= len(entries) // 2, sample
            else:
                assert all(key not in sample for key in stages)
            assert not page.locator('[data-cc-timing]').count()
            assert 'private-' not in json.dumps(sample)
            assert sample['rowCount'] == 100 and sample['visibleRowCount'] == visible, sample
            assert sample['collapsedRowCount'] == 100-visible, sample
            assert sample['folderCount'] == 24 and sample['nestedFolderCount'] == 6, sample
            assert sample['folderStartMs'] >= sample['listFirstByteMs'] and sample['folderFrameMs'] >= 0
            assert abs(sample['folderReadyMs'] - sample['folderStartMs'] - sample['folderBuildMs']) <= 1
            types = sample['resources']['folderView']['types']
            assert all(types[key]['count'] == 1 for key in ('script', 'font', 'style', 'image')), types
            if visible:
                assert sample['artReadyMs'] >= sample['folderReadyMs'], sample
            else:
                assert 'artReadyMs' not in sample
                assert {entry['phase'] for entry in sample['longTasks']} == {0, 1, 2}, sample
                assert sample['folderBuildMs'] >= 60
                if page.evaluate("PerformanceObserver.supportedEntryTypes.includes('long-animation-frame')"):
                    assert any(item['group']=='folderView' and item['durationMs'] >= 50
                               for item in sample['longFrameScripts']), sample
            assert sample['firstPaintMs'] > 0 and sample['firstContentfulPaintMs'] > 0
            assert sample['htmlTransferBytes'] and sample['htmlEncodedBytes'] and sample['htmlDecodedBytes']
    page.emulate_media(reduced_motion='reduce')
    page.evaluate("sessionStorage.clear()")


def run(browser, origin, tmp):
    file, defaults = seed(tmp)
    page = browser.new_page(reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    check_placeholders(page, origin, tmp)
    check_legacy(page, origin, tmp)
    if browser.browser_type.name == 'chromium':
        check_assets(page, origin, tmp)
        check_art_start(page, origin, tmp)
        check_members(page, origin, tmp)
        file.write_text(json.dumps(defaults | {'linkupdates': False, 'linkcompose': False}))
        for path in ['/Settings/AutoUpdateApps', '/Compose']:
            page.goto(origin + path)
            assert not page.locator('link[href*="integration-"]').count()
    file.write_text(json.dumps(defaults | {'integration': False}))
    page.goto(origin + SETTINGS)
    open_section(page, 'advanced')
    expect(page.locator('#cc-timings')).to_be_hidden()
    for provider in ('folderview.pro', 'unraid-docker-folders-modern'):
        source = tmp/'plugins'/provider/'private-provider.js'
        source.parent.mkdir(exist_ok=True)
        source.write_text('/* test */')
    for task, table, endpoint in (
            ('Docker','docker_list','dynamix.docker.manager/include/DockerContainers.php'),
            ('VMs','kvm_list','dynamix.vm.manager/include/VMMachines.php')):
        path = tmp/'plugins'/endpoint
        path.parent.mkdir(parents=True, exist_ok=True)
        cell = 'ct-name' if task == 'Docker' else 'vm-name'
        path.write_text(f'<?php usleep(80000); ?><tr class="sortable"><td class="{cell}">private-host</td></tr>'
                        '<tr><td>private-detail</td></tr>')
        (tmp/'workload.html').write_text("""<table><tbody id="%s"><tr><td></td></tr></tbody></table>
        <script src="/plugins/folderview.pro/private-provider.js"></script>
        <script src="/plugins/unraid-docker-folders-modern/private-provider.js"></script>
        <script>const folderEvents = new EventTarget();
        document.addEventListener('DOMContentLoaded', () => {
          const body = document.querySelector('tbody');
          body.insertRow();
          const xhr = new XMLHttpRequest();
          xhr.open('GET', '/plugins/%s?show=private-query');
          xhr.onload = () => {
            body.innerHTML = xhr.responseText;
            const stop=performance.now()+75;
            while(performance.now()<stop) {}
            if (folderEvents) setTimeout(() => {
              folderEvents.dispatchEvent(new CustomEvent('%s-pre-folders-creation'));
              const folder = body.insertRow();
              folder.className='sortable folder';
              folder.insertCell().className='%s folder-name';
              folderEvents.dispatchEvent(new CustomEvent('%s-post-folders-creation', {detail:'private-folder'}));
            }, 100);
          };
          xhr.send();
        })</script>""" % (table,endpoint,'docker' if task == 'Docker' else 'vm',cell,'docker' if task == 'Docker' else 'vm'))
        page.get_by_text('Measure ' + task, exact=True).click()
        expect(page.locator('#cc-list-result')).to_contain_text('List wait')
        expect(page.locator('#cc-list-result')).to_contain_text('Download end to frame')
        assert not page.locator('script[src*="/scenes.js"]').count()
        page.emulate_media(reduced_motion='no-preference')
        expect(page.locator('#header .crimson-core-live')).to_have_count(1)
        page.emulate_media(reduced_motion='reduce')
        expect(page.locator('#header .crimson-core-live')).to_have_count(0)
        assert not page.locator('[href*="integration.css"]').count()
        assert 'private-' not in page.evaluate("sessionStorage.getItem('cc-timing-%s')" % task)
        page.get_by_text('Return to Crimson Core', exact=True).click()
        expect(page.locator('#cc-timings')).to_contain_text(task)
        page.locator('#cc-timings summary').filter(has_text=task).click()
        expect(page.locator('#cc-timings')).to_contain_text('Listing height · Automatic')
    page.evaluate("""() => {
        const data=JSON.parse(sessionStorage.getItem('cc-timing-Docker'));
        data.name='private-injection';
        data.responseToFrameMs='private-frame';
        data.processingLayoutMs='private-layout';
        data.integrationUs='private-setup';
        data.longFrameScripts=[{group:'private-host',count:1,durationMs:1,forcedLayoutMs:0,phase:1}];
        data.resources.theme.url='private-url';
        data.resources.theme.types['private-type']={count:1,bytes:3,slowestMs:0};
        data.resources.theme.types.script.url='private-script';
        if (data.longTasks) {
          data.longTasks[0].name='private-name';
          data.longTasks.push({startMs:1,durationMs:55,phase:'private-phase'});
        }
        data.resources['private-group']=data.resources.theme;
        data.resources.folderView={count:1, bytes:'private-string', slowestMs:5};
        sessionStorage.setItem('cc-timing-Docker',JSON.stringify(data));
    }""")
    saved = report(page)
    assert 'private-' not in json.dumps(saved)
    assert set(saved['timings']) == {'Docker','VMs'}
    for sample in saved['timings'].values():
        assert 'integrationUs' not in sample
        assert sample['appearanceUs'] >= 0
        assert sample['phpHookUs'] + 2 >= sum(sample[key] for key in ('phpConfigUs','phpConflictsUs','phpAssetsUs','phpAppearanceUs'))
        assert {'pageWaitMs','listStartMs','listWaitMs','downloadMs','processingMs','frameMs',
                'pageRequestMs','dnsMs','connectMs','htmlDownloadMs','domInteractiveMs','domContentLoadedMs',
                'listQueueMs','renderMs','networkCount','cachedCount','folderReadyMs','folderStartMs',
                'folderBuildMs','folderFrameMs','htmlToInteractiveMs'} <= sample.keys(), sample
        assert sample['listWaitMs'] >= 60 and sample['processingMs'] >= 55, sample
        assert abs(sample['responseToFrameMs'] - sample['processingMs'] - sample['frameMs']) <= 1
        assert sample['listingFixed'] == 0 and sample['rowCount'] == sample['folderCount'] == 1, sample
        assert sample['visibleRowCount'] == 1 and sample['collapsedRowCount'] == sample['nestedFolderCount'] == 0
        assert sample['resources']['theme']['types']['script']['count'] > 0
        assert 'artReadyMs' not in sample
        assert sample['domInteractiveMs'] <= sample['domContentLoadedMs'] <= sample['renderMs']
        assert sample['folderReadyMs'] > sample['listStartMs']
        delta = sum(sample[k] for k in ('listStartMs','listQueueMs','listWaitMs','downloadMs','processingMs','frameMs'))
        assert abs(delta - sample['renderMs']) <= 4, sample
        assert sample['resources']['theme']['count'] and sample['resources']['unraid']['slowestMs'] >= 60
        assert 'folderView' not in sample['resources']
        for provider in ('folderViewPro','dockerFolders'):
            assert sample['resources'][provider]['types']['script']['count'] == 1
        if browser.browser_type.name == 'chromium':
            assert sample['longTaskCount'] and sample['longestTaskMs'] >= 60 and sample['blockingMs'] >= 10, sample
            assert sample['longTasks'] and all(task['phase'] in (0, 1, 2) for task in sample['longTasks'])
    page.evaluate("sessionStorage.setItem('cc-timing-VMs','{}')")
    assert set(report(page)['timings']) == {'Docker'}
    legacy = dict(pageWaitMs=794, listStartMs=2405, listWaitMs=268, downloadMs=150, processingMs=883, frameMs=111)
    page.evaluate("data=>sessionStorage.setItem('cc-timing-Docker',JSON.stringify(data))", legacy)
    assert 'timings' not in report(page)
    expect(page.get_by_text('Historical timings',exact=False)).to_be_visible()
    page.get_by_text('Clear timings', exact=True).click()
    expect(page.locator('#cc-timings')).to_be_hidden()
    assert 'timings' not in report(page)
    if browser.browser_type.name == 'chromium':
        # Browsers may hide requestStart. No FolderView Plus or timer detail
        # should be required to store the remaining measurement.
        workload = tmp/'workload.html'
        workload.write_text(workload.read_text().replace('const folderEvents = new EventTarget();',
            "const folderEvents = null; Object.defineProperty(PerformanceResourceTiming.prototype, 'requestStart', {get:()=>0});"))
        cache = tmp/'cache-assets'
        cache.touch()
        display = tmp/'banner-colors.json'
        display.write_text(json.dumps(dict(resize='1')))
        try:
            for _ in range(2):
                page.goto(origin + '/VMs?crimson-core-timing=1')
                expect(page.locator('#cc-list-result')).to_contain_text('List wait unavailable')
            page.get_by_text('Return to Crimson Core', exact=True).click()
            sample = report(page)['timings']['VMs']
            assert sample['listingFixed'] == 1 and sample['cachedCount'] >= 1, sample
            assert sample['folderCount'] == 0 and 'folderReadyMs' not in sample
            assert 'listWaitMs' not in sample and 'listQueueMs' not in sample and sample['listFirstByteMs']
        finally:
            cache.unlink()
            display.unlink()
    assert not errors, errors
    print('PASS', browser.browser_type.name, 'opt-in list timing and private data filtering')
    page.close()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--legacy-sources', type=Path, help='Run only legacy checks against three trusted local checkouts')
    args = parser.parse_args()
    with host() as (origin, tmp), sync_playwright() as pw:
        for engine in (pw.chromium, pw.firefox, pw.webkit):
            browser = engine.launch()
            try:
                if args.legacy_sources:
                    seed(tmp)
                    page = browser.new_page(reduced_motion='reduce')
                    errors = []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    # FolderView 3 applies its stored toggle settings at the post event.
                    page.route('**/*', lambda r: r.abort() if not r.request.url.startswith(origin + '/') else
                               r.fulfill(json={}) if '/folder.view3/server/' in r.request.url else r.continue_())
                    check_legacy(page, origin, tmp, args.legacy_sources)
                    assert not errors, errors
                else:
                    run(browser, origin, tmp)
            finally:
                browser.close()
