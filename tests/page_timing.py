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


def report(page):
    with page.expect_download() as output:
        page.locator('[data-report-action=download]').click()
    return json.loads(output.value.path().read_text())


def run(browser, origin, tmp):
    file, defaults = seed(tmp)
    page = browser.new_page(reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    if browser.browser_type.name == 'chromium':
        check_assets(page, origin, tmp)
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
        path.write_text('<?php usleep(80000); ?><tr><td>private-host</td></tr>')
        (tmp/'workload.html').write_text("""<table><tbody id="%s"><tr><td></td></tr></tbody></table>
        <script>document.addEventListener('DOMContentLoaded', () => {
          const xhr = new XMLHttpRequest();
          xhr.open('GET', '/plugins/%s?show=private-query');
          xhr.onload = () => {
            document.getElementById('%s').innerHTML = xhr.responseText;
            const stop=performance.now()+22;
            while(performance.now()<stop) {}
          };
          xhr.send();
        })</script>""" % (table,endpoint,table))
        page.get_by_text('Measure ' + task, exact=True).click()
        expect(page.locator('#cc-list-result')).to_contain_text('List wait')
        assert not page.locator('[href*="integration.css"]').count()
        page.get_by_text('Return to Crimson Core', exact=True).click()
        expect(page.locator('#cc-timings')).to_contain_text(task)
    page.evaluate("""() => {
        const data=JSON.parse(sessionStorage.getItem('cc-timing-Docker'));
        data.name='private-injection';
        sessionStorage.setItem('cc-timing-Docker',JSON.stringify(data));
    }""")
    saved = report(page)
    assert 'private-' not in json.dumps(saved)
    assert set(saved['timings']) == {'Docker','VMs'}
    for sample in saved['timings'].values():
        assert set(sample) == {'pageWaitMs','listStartMs','listWaitMs','downloadMs','processingMs','frameMs'}
        assert sample['listWaitMs'] >= 60 and sample['processingMs'] >= 15, sample
    page.evaluate("sessionStorage.setItem('cc-timing-VMs','{}')")
    assert set(report(page)['timings']) == {'Docker'}
    page.get_by_text('Clear timings', exact=True).click()
    expect(page.locator('#cc-timings')).to_be_hidden()
    assert 'timings' not in report(page)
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
