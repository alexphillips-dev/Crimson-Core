"""Exercise holiday preferences in both the installed and offline panels."""
import json
import re
from datetime import datetime
from playwright.sync_api import expect, sync_playwright
from browser import ROOT, SETTINGS, host, open_section, submit
from profiles_ui import seed


def check_dropdown_alignment(page, widths):
    original = page.viewport_size
    for width in widths:
        page.set_viewport_size(dict(width=width, height=900))
        boxes = page.evaluate("""() => ['[name=region]', '[name=holidayMotion]', '#cc-holiday-area'].map(s => {
            const {left, right, height} = document.querySelector(s).getBoundingClientRect();
            return [left, right, height];
        })""")
        assert all(min(axis) > 0 and max(axis) - min(axis) <= 1 for axis in zip(*boxes)), (width, boxes)
    page.set_viewport_size(original)


def check(browser, url, path=None):
    p = browser.new_page(viewport=dict(width=1440, height=900))
    p.set_default_timeout(4500)
    errors, urls = [], []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('request', lambda r: urls.append(r.url))
    p.goto(url)
    assert not any('holiday-manager' in u or '/calendars/' in u for u in urls)
    open_section(p, 'holidays')
    region = p.locator('[name=region]')
    expect(region.locator('option')).to_have_count(32)
    area = p.locator('#cc-holiday-area')
    newyear = p.locator('[data-cc-event="newyear"] input[role=switch]')
    expect(newyear).to_be_checked()
    expect(area.locator('option')).to_have_count(52)
    check_dropdown_alignment(p, [320, 600, 830, 1100, 1440, 1920, 2560, 3840])
    old = p.locator('[name=holidaySkip]')
    if path:
        expect(old).to_have_value('christmas')
        expect(p.locator('[data-cc-event="christmas"] input[role=switch]')).not_to_be_checked()
    p.locator('.cc-hm-calendar summary').click()
    p.locator('#cc-holiday-year').select_option('2033')
    expect(p.locator('.cc-hm-grid button').first).to_be_visible()
    assert p.locator('[name=holidaySkip]').input_value()==('christmas' if path else '')
    p.locator('[name=holidays]').check()
    p.locator('#crimson-core-settings [type=reset]').click()
    expect(p.locator('#cc-holiday-year')).to_have_value('2033')
    expect(p.locator('.cc-hm-overview')).to_contain_text('2033')
    expect(p.locator('[data-cc-event=newyear] time')).to_have_attribute('datetime','2033-01-01')
    p.locator('.cc-hm-calendar [data-cc-holiday-action=today]').click()
    p.locator('.cc-hm-calendar summary').click()
    area.select_option('CA')
    newyear.uncheck()
    p.locator('[data-cc-holiday-filter="skipped"]').click()
    expect(newyear).not_to_be_checked()
    expect(p.locator('[data-cc-event="king"]')).not_to_be_visible()
    p.locator('[data-cc-holiday-filter="all"]').click()
    region.select_option('ca')
    expect(area.locator('option')).to_have_count(14)
    check_dropdown_alignment(p, [320, 600, 1440])
    expect(newyear).to_be_checked()
    area.select_option('ON')
    region.select_option('us')
    expect(area).to_have_value('CA')
    expect(newyear).not_to_be_checked()
    if path:
        submit(p, 'save')
        open_section(p, 'holidays')
        expect(newyear).not_to_be_checked()
        expect(area).to_have_value('CA')
        prefs = json.loads(json.loads(path.read_text())['holidaySkip'])
        assert prefs['ca']['area']=='ON' and 'christmas' in prefs['ca']['off']
        assert 'newyear' in prefs['us']['off']
    region.select_option('international')
    expect(area).not_to_be_visible()
    p.set_viewport_size(dict(width=320, height=790))
    manager = p.locator('#cc-holiday-manager')
    expect(manager).to_be_visible()
    assert manager.evaluate("el=>el.scrollWidth <= el.clientWidth + 1")
    if not path:
        assert not any(u.startswith('http') for u in urls), urls[:4]
    assert not errors, errors
    p.close()


def migrate(browser, origin, path, defaults):
    # The legacy exclusions are shared across all countries that list the
    # event, including the Netherlands' two optional family observances.
    legacy = {event['id'] for event in json.loads((ROOT/'calendars/core.json').read_text())}
    path.write_text(json.dumps(defaults | dict(holidaySkip=','.join(sorted(legacy)))))
    p = browser.new_page()
    p.goto(origin + SETTINGS)
    open_section(p, 'holidays')
    p.locator('[name=region]').select_option('fr')
    christmas = p.locator('[data-cc-event=christmas] input')
    expect(christmas).not_to_be_checked()
    p.locator('[data-cc-event=bastille] input').uncheck()
    expect(christmas).not_to_be_checked()
    submit(p,'save')
    prefs = json.loads(json.loads(path.read_text())['holidaySkip'])
    for file in (ROOT/'src/calendars').glob('*.json'):
        expected = {e['id'] for e in json.loads(file.read_text())['events']} & legacy
        if file.stem == 'fr':
            expected.add('bastille')
        assert set(prefs[file.stem]['off'].split(',')) == expected, file.stem
    p.close()


def midnight(browser, origin, path, defaults):
    for enabled in (False, True):
        path.write_text(json.dumps(defaults | dict(holidays=enabled)))
        p = browser.new_page(timezone_id='America/New_York')
        stamp = '2026-12-29T23:59:50+00:00'
        p.clock.install(time=datetime.fromisoformat(stamp))
        p.set_extra_http_headers({'X-Fixture-Date':stamp})
        p.goto(origin + SETTINGS)
        open_section(p, 'holidays')
        p.locator('.cc-hm-calendar summary').click()
        today = p.locator('.cc-hm-grid [aria-current=date]')
        expect(today).to_have_text('29')
        p.clock.fast_forward(11000)
        expect(today).to_have_text('30')
        if enabled:
            expect(p.locator('.cc-hm-overview')).to_contain_text('tomorrow')
        p.clock.fast_forward(2*86400000)
        expect(p.locator('#cc-holiday-year')).to_have_value('2027')
        expect(today).to_have_text('1')
        p.close()


def damaged_event(browser, origin, path, defaults):
    path.write_text(json.dumps(defaults | dict(holidays=True, palette='violet')))
    calendar = path.parents[1] / 'plugins/crimson-core/calendars/us.json'
    original = calendar.read_bytes()
    data = json.loads(original)
    del data['events'][0]['date']
    p = browser.new_page()
    # Loopback is a secure context. Route a plain HTTP hostname to the
    # fixture so the browser actually runs without the Web Crypto API.
    plain = 'http://crimson-core.test'
    p.route(plain + '/**', lambda r:r.fulfill(response=r.fetch(url=r.request.url.replace(plain, origin))))
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_extra_http_headers({'X-Fixture-Date':'2026-12-25T12:00:00+00:00'})
    try:
        calendar.write_text(json.dumps(data))
        p.goto(plain+'/Dashboard')
        assert p.evaluate('!window.isSecureContext && !crypto.subtle')
        expect(p.locator('html')).to_have_attribute('data-crimson-core','violet')
        p.goto(plain+SETTINGS)
        missing = json.loads(p.locator('#crimson-core-health').get_attribute('data-report'))['missingAssets']
        assert 'calendars/us.json' in missing and 'lib/Login.php' not in missing, missing
        open_section(p,'holidays')
        retry = p.locator('[data-cc-holiday-action=retry]')
        expect(retry).to_be_visible()
        expect(p.locator('html')).to_have_attribute('data-crimson-core','violet')
        # A syntactically valid subset still contains Christmas. It must not
        # activate the holiday in Settings when PHP rejected the file.
        subset = json.loads(original)
        subset['events'].pop()
        assert any(e['id']=='christmas' for e in subset['events'])
        calendar.write_text(json.dumps(subset))
        # Fetch rejects *after* the HTTP 200 transfer on a digest mismatch.
        with p.expect_response(lambda r:'/calendars/us.json' in r.url and r.ok):
            retry.click()
        expect(retry).to_be_visible()
        expect(p.locator('html')).to_have_attribute('data-crimson-core','violet')
        calendar.write_bytes(original.rstrip(b'\r\n') + b'\r\n')
        retry.click()
        expect(p.locator('html')).to_have_attribute('data-crimson-core','holiday-christmas')
        p.goto(plain + SETTINGS)
        expect(p.locator('html')).to_have_attribute('data-crimson-core','holiday-christmas')
        open_section(p,'holidays')
        # Exercise every generated row against the editor's validator.
        for code in p.locator('[name=region] option').evaluate_all('options=>options.map(o=>o.value)'):
            p.locator('[name=region]').select_option(code)
            p.wait_for_function('code=>ccCalendars[code]?.events?.length && !ccCalendars[code].partial',arg=code)
        assert not errors, errors
    finally:
        calendar.write_bytes(original)
        p.close()


def dependency_retry(browser, origin, path, defaults):
    path.write_text(json.dumps(defaults | dict(holidays=False)))
    page = browser.new_page()
    page.goto(origin + SETTINGS)
    failed = []
    def interrupt(route):
        failed.append(route.request.url)
        route.abort()
    page.route('**/holiday-manager.css*', interrupt, times=1)
    page.route('**/holiday-manager.js*', interrupt, times=2)
    for attempt in range(2):
        open_section(page, 'holidays')
        expect(page.locator('#cc-holiday-manager')).to_contain_text('Reload settings')
        expect(page.locator('script[src*="holiday-manager.js"]')).to_have_count(0)
        if not attempt:
            expect(page.locator('link[href*="holiday-manager.css"]')).to_have_count(0)
        open_section(page, 'overview')
    open_section(page, 'holidays')
    expect(page.locator('#cc-holiday-area')).to_be_visible()
    for feature in ['preview','manager']:
        expect(page.locator(f'link[href*="holiday-{feature}.css"]')).to_have_count(1)
        expect(page.locator(f'script[src*="holiday-{feature}.js"]')).to_have_count(1)
    assert len(failed)==3
    check_dropdown_alignment(page,[390,1440,2560])
    page.close()


def festival_recovery(browser, origin, path, defaults):
    path.write_text(json.dumps(defaults | dict(holidays=True, palette='violet', animated=False)))
    stamp = '2026-12-25T12:00:00+00:00'
    for case in ('dashboard', 'cancel', 'preview'):
        p = browser.new_page()
        p.clock.install(time=datetime.fromisoformat(stamp))
        p.set_extra_http_headers({'X-Fixture-Date':stamp})
        requests, errors = [], []
        p.on('pageerror', lambda e:errors.append(str(e)))
        p.on('request', lambda r: requests.append(r.url) if '/festivals.js' in r.url else None)
        if case == 'preview':
            # Force an appearance refresh between the form start and its controls.
            def stream_editor(route):
                response = route.fetch()
                refresh = """<script>document.dispatchEvent(new Event('crimson-core:appearance'))</script>"""
                body, count = re.subn(r'<form id="crimson-core-settings"[^>]*>',
                                      lambda m: m[0] + refresh, response.text())
                assert count == 1
                route.fulfill(response=response, body=body)
            p.route(origin + SETTINGS, stream_editor)
        p.route('**/festivals.js*', lambda r:r.abort(), times=3)
        p.goto(origin + ('/Dashboard' if case == 'dashboard' else SETTINGS))
        root = p.locator('html')
        expect(root).to_have_attribute('data-crimson-core','violet')
        expect(p.locator('#cc-festival-art')).to_have_count(0)
        assert len(requests) == 2, requests
        if case == 'cancel':
            p.evaluate("document.querySelector('#crimson-core-settings').crimsonCoreEditor.apply({holidays:false})")
            p.clock.fast_forward(300000)
            assert len(requests) == 2
        elif case == 'preview':
            # The editor can also request the script while waiting for the
            # first timed retry. Recover the same selected row without a click.
            open_section(p,'holidays')
            preview = p.locator('[data-cc-event=christmas] [data-cc-holiday-action=preview]')
            preview.click()
            panel = p.locator('#cc-holiday-preview')
            expect(panel).to_contain_text('Artwork unavailable')
            p.clock.fast_forward(61000)
            expect(root).to_have_attribute('data-crimson-core','holiday-christmas')
            expect(panel).to_contain_text('Preview only')
            expect(preview.locator('img')).to_be_visible()
            assert len(requests) == 4
        else:
            for _ in range(3):
                p.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
                p.clock.fast_forward(15000)
            assert len(requests) == 2
            with p.expect_event('requestfailed', predicate=lambda r:'/festivals.js' in r.url):
                p.clock.fast_forward(16000)
            expect(p.locator('#cc-festival-art')).to_have_count(0)
            p.clock.fast_forward(110000)
            assert len(requests) == 3
            p.clock.fast_forward(11000)
            expect(root).to_have_attribute('data-crimson-core','holiday-christmas')
            p.clock.fast_forward(300000)
            assert len(requests) == 4
        assert not errors, errors
        p.close()


def advanced(browser, origin, path, defaults):
    p = browser.new_page()
    p.set_default_timeout(4500)
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    path.write_text(json.dumps(defaults | dict(holidays=True)))
    p.set_extra_http_headers({'X-Fixture-Date':'2027-07-05T12:00:00+00:00'})
    p.goto(origin + SETTINGS)
    open_section(p, 'holidays')
    details = p.locator('.cc-hm-advanced summary')
    details.click()
    mode = p.locator('#cc-holiday-mode')
    mode.select_option('observed')
    root = p.locator('html')
    expect(root).to_have_attribute('data-crimson-core','holiday-fourth')
    p.locator('[data-cc-category=national]').uncheck()
    expect(root).to_have_attribute('data-crimson-core',defaults['palette'])
    p.locator('[data-cc-event=fourth] input').check()
    expect(root).to_have_attribute('data-crimson-core','holiday-fourth')
    p.locator('[data-cc-category=international]').check()
    expect(p.locator('[data-cc-event=earthday] input')).to_be_checked()
    submit(p, 'save')
    expect(root).to_have_attribute('data-crimson-core','holiday-fourth')
    p.set_extra_http_headers({'X-Fixture-Date':'2027-04-22T12:00:00+00:00'})
    p.goto(origin+'/Dashboard')
    expect(root).to_have_attribute('data-crimson-core','holiday-earthday')
    p.set_extra_http_headers({'X-Fixture-Date':'2027-02-08T12:00:00+00:00'})
    p.goto(origin+SETTINGS)
    open_section(p,'holidays')
    p.locator('[name=region]').select_option('cn')
    expect(root).to_have_attribute('data-crimson-core','holiday-lunar')
    details.click()
    p.locator('#cc-holiday-span').select_option('first')
    expect(root).to_have_attribute('data-crimson-core',defaults['palette'])
    assert not errors,errors
    p.close()


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin, tmp):
        browser = pw.chromium.launch()
        path, defaults = seed(tmp)
        path.write_text(json.dumps(defaults | dict(holidaySkip='christmas')))
        check(browser, origin+SETTINGS, path)
        check(browser, (ROOT/'Crimson-Core-Preview.html').as_uri()+'#settings')
        migrate(browser,origin,path,defaults)
        midnight(browser,origin,path,defaults)
        advanced(browser,origin,path,defaults)
        damaged_event(browser,origin,path,defaults)
        dependency_retry(browser,origin,path,defaults)
        festival_recovery(browser,origin,path,defaults)
        browser.close()
    print('PASS installed and offline regional calendar editor')
