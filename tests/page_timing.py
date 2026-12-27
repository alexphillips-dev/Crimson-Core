"""Exercise scoped assets and opt-in timing using same-origin HTTP and real resource timing."""
import json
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
    for task, table, endpoint in (
            ('Docker','docker_list','dynamix.docker.manager/include/DockerContainers.php'),
            ('VMs','kvm_list','dynamix.vm.manager/include/VMMachines.php')):
        path = tmp/'plugins'/endpoint
        path.parent.mkdir(parents=True, exist_ok=True)
        cell = 'ct-name' if task == 'Docker' else 'vm-name'
        path.write_text(f'<?php usleep(80000); ?><tr class="sortable"><td class="{cell}">private-host</td></tr>'
                        '<tr><td>private-detail</td></tr>')
        (tmp/'workload.html').write_text("""<table><tbody id="%s"><tr><td></td></tr></tbody></table>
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
        if browser.browser_type.name == 'chromium':
            assert sample['longTaskCount'] and sample['longestTaskMs'] >= 60 and sample['blockingMs'] >= 10, sample
            assert sample['longTasks'] and all(task['phase'] in (0, 1, 2) for task in sample['longTasks'])
    page.evaluate("sessionStorage.setItem('cc-timing-VMs','{}')")
    assert set(report(page)['timings']) == {'Docker'}
    legacy = dict(pageWaitMs=794, listStartMs=2405, listWaitMs=268, downloadMs=150, processingMs=883, frameMs=111)
    page.evaluate("data=>sessionStorage.setItem('cc-timing-Docker',JSON.stringify(data))", legacy)
    assert report(page)['timings'] == {'Docker': legacy}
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
        try:
            for _ in range(2):
                page.goto(origin + '/VMs?crimson-core-timing=1&resize=1')
                expect(page.locator('#cc-list-result')).to_contain_text('List wait unavailable')
            page.get_by_text('Return to Crimson Core', exact=True).click()
            sample = report(page)['timings']['VMs']
            assert sample['listingFixed'] == 1 and sample['cachedCount'] >= 1, sample
            assert sample['folderCount'] == 0 and 'folderReadyMs' not in sample
            assert 'listWaitMs' not in sample and 'listQueueMs' not in sample and sample['listFirstByteMs']
        finally:
            cache.unlink()
    assert not errors, errors
    print('PASS', browser.browser_type.name, 'opt-in list timing and private data filtering')
    page.close()


if __name__ == '__main__':
    with host() as (origin, tmp), sync_playwright() as pw:
        for engine in (pw.chromium, pw.firefox, pw.webkit):
            browser = engine.launch()
            try:
                run(browser, origin, tmp)
            finally:
                browser.close()
