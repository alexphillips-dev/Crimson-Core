"""Test the installed hook, authenticated session controls and build identity."""
import json
import sys

from playwright.sync_api import expect, sync_playwright
from browser import ROOT, SETTINGS, SAVE, BASIC, host, open_section, submit
from panels import USERS
from profiles_ui import seed

sys.path.insert(0, str(ROOT / 'scripts'))
import build


def check(browser, origin, tmp):
    folder = tmp / 'plugins/crimson-core'
    release = folder / 'release.json'
    release.write_bytes(build.release_info(ROOT, 'dev'))
    data = json.loads(release.read_bytes())
    version = (ROOT / 'VERSION').read_text().strip()
    assert data == {'version': version, 'channel': 'dev'}
    config, _ = seed(tmp)
    login = tmp / 'plugins/dynamix/include/.login.php'
    original = config.read_bytes(), login.read_bytes()
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    remote = []
    page.on('request', lambda request: remote.append(request.url) if request.url.startswith('http')
            and not request.url.startswith(origin + '/') else None)
    endpoint = origin + SAVE
    post = BASIC | {'action': 'pause-session'}
    assert page.request.post(endpoint, form=post).status == 403
    page.goto(origin + SETTINGS)
    for token in ('csrf_token', 'crimson_core_csrf'):
        assert page.request.post(endpoint, form=post | {token: 'no'}).status == 403
    expect(page.locator('.cc-dev')).to_have_text('Dev')
    news = page.locator('#cc-news, [data-release]')
    shortcuts = page.locator('#cc-section-overview [data-cc-link]')
    expect(news).to_have_count(0)
    expect(shortcuts).to_have_count(12)
    expect(page.get_by_text(version + ' · dev', exact=True)).to_have_count(1)
    # An upgraded browser and a legacy metadata file must not revive the panel.
    key = 'crimson-core:last-release'
    page.evaluate('key => localStorage.setItem(key, "2026.12.27.10")', key)
    release.write_text(json.dumps(data | {'changes': {version: ['Legacy release entry']}}))
    page.reload()
    expect(news).to_have_count(0)
    assert 'Legacy release entry' not in page.content()
    assert page.evaluate('key => localStorage.getItem(key)', key) == '2026.12.27.10'
    assert not remote, remote
    release.write_bytes(build.release_info(ROOT, 'main'))
    page.reload()
    expect(page.locator('.cc-dev')).to_have_count(0)
    expect(page.get_by_text(version + ' · main', exact=True)).to_have_count(1)
    expect(news).to_have_count(0)
    expect(shortcuts).to_have_count(12)
    release.write_text('{"version":"<invalid>","channel":"dev"}')
    page.reload()
    expect(page.locator('.cc-dev')).to_have_count(0)
    expect(news).to_have_count(0)
    release.unlink()

    button = page.locator('[form="cc-session-form"]')
    root = page.locator('html[data-crimson-core]')
    page.goto(origin + SETTINGS + '?crimson-core=off')
    expect(root).to_have_count(0)
    page.goto(origin + SETTINGS)
    expect(root).to_have_count(1)
    page.locator('input[name=enabled]').click()
    expect(button).to_be_disabled()
    page.locator('button[type=reset]').click()
    expect(button).to_be_enabled()
    with page.expect_navigation():
        button.click()
    expect(button).to_have_text('Resume Crimson Core')
    expect(root).to_have_count(0)
    expect(page.locator('input[name=enabled]')).to_be_checked()
    expect(page.locator('a[href*="crimson-core-timing"]')).to_have_count(0)
    second = browser.new_page()
    second.goto(origin + '/Dashboard')
    expect(second.locator('html[data-crimson-core]')).to_have_count(1)
    second.close()
    tab = page.context.new_page()
    tab.goto(origin + '/Dashboard')
    expect(tab.locator('html[data-crimson-core]')).to_have_count(0)
    tab.close()
    page.reload()
    expect(button).to_have_text('Resume Crimson Core')
    disabled = config.parent / 'DISABLE'
    disabled.touch()
    with page.expect_navigation():
        button.click()
    expect(root).to_have_count(0)
    assert disabled.exists()
    disabled.unlink()
    page.reload()
    expect(root).to_have_count(1)
    with page.expect_navigation():
        button.click()
    expect(button).to_have_text('Resume Crimson Core')
    page.context.clear_cookies()
    page.reload()
    expect(button).to_have_text('Pause in this browser')
    expect(root).to_have_count(1)
    assert (config.read_bytes(), login.read_bytes()) == original
    # The session form also works from the native repair screen without settings.js.
    (folder / 'settings.js').rename(folder / 'missing.js')
    page.reload()
    with page.expect_navigation():
        button.click()
    expect(button).to_have_text('Resume Crimson Core')
    with page.expect_navigation():
        button.click()
    (folder / 'missing.js').rename(folder / 'settings.js')
    page.reload()
    for enabled in (False, True):
        open_section(page, 'layout')
        page.locator('input[name="panelSearch"]').set_checked(enabled)
        submit(page, 'save')
        assert json.loads(config.read_text())['panelSearch'] is enabled
        for route in ('Settings', 'Tools', 'Favorites', 'Docker', 'VMs', 'Users', 'Settings/CrimsonCore'):
            (tmp / 'workload.html').write_text(USERS if route == 'Users' else '')
            page.goto(origin + '/' + route)
            index = enabled and route in ('Tools', 'Users')
            if route == 'Users':
                expect(page.locator('.cc-initials')).to_have_count(2)
            expect(page.locator('script[src*="/panels.js"]')).to_have_count(int(index or route == 'Users'))
            expect(page.locator('.cc-panel-search')).to_have_count(int(index))
            expect(page.locator('script[src*="/disclosures.js"]')).to_have_count(int(route == 'VMs'))
    assert not errors, errors
    context.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for engine in ('chromium', 'firefox', 'webkit'):
            with host() as (origin, tmp):
                browser = getattr(pw, engine).launch()
                try:
                    check(browser, origin, tmp)
                    print('PASS', engine, 'session isolation, Overview, build identity and page routing')
                finally:
                    browser.close()
