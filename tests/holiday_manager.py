"""Exercise holiday preferences in both the installed and offline panels."""
import json
from datetime import datetime
from playwright.sync_api import expect, sync_playwright
from browser import ROOT, SETTINGS, host, open_section, submit
from profiles_ui import seed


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
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_extra_http_headers({'X-Fixture-Date':'2026-12-25T12:00:00+00:00'})
    try:
        calendar.write_text(json.dumps(data))
        p.goto(origin+'/Dashboard')
        expect(p.locator('html')).to_have_attribute('data-crimson-core','violet')
        p.goto(origin+SETTINGS)
        missing = json.loads(p.locator('#crimson-core-health').get_attribute('data-report'))['missingAssets']
        assert 'calendars/us.json' in missing and 'lib/Login.php' not in missing, missing
        open_section(p,'holidays')
        retry = p.locator('[data-cc-holiday-action=retry]')
        expect(retry).to_be_visible()
        expect(p.locator('html')).to_have_attribute('data-crimson-core','violet')
        calendar.write_bytes(original)
        retry.click()
        expect(p.locator('html')).to_have_attribute('data-crimson-core','holiday-christmas')
        # Exercise every generated row against the editor's validator.
        for code in p.locator('[name=region] option').evaluate_all('options=>options.map(o=>o.value)'):
            p.locator('[name=region]').select_option(code)
            p.wait_for_function('code=>ccCalendars[code]?.events?.length && !ccCalendars[code].partial',arg=code)
        assert not errors, errors
    finally:
        calendar.write_bytes(original)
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
    expect(root).to_have_attribute('data-crimson-core','holiday-spring')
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
        browser.close()
    print('PASS installed and offline regional calendar editor')
