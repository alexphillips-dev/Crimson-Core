"""Exercise holiday preferences in both the installed and offline panels."""
import json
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
        advanced(browser,origin,path,defaults)
        browser.close()
    print('PASS installed and offline regional calendar editor')
