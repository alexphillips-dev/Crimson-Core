"""Test the installed hook, authenticated session controls and bundled changes."""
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
    versions = list(data['changes'])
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
    summary = page.locator('#cc-news summary')
    notes = page.locator('#cc-news [data-release]:visible')
    key = 'crimson-core:last-release'
    assert page.evaluate('key => localStorage.getItem(key)', key) is None
    summary.click()
    expect(notes).to_have_count(1)
    expect(notes.locator('li')).to_have_text(data['changes'][versions[0]])
    page.wait_for_function('key => !!localStorage.getItem(key)', arg=key)
    for old, count, label in [(versions[3], 3, 'Since ' + versions[3]), ('2000.01.01', 12, 'Recent updates'),
                              ('9999.01.01', 1, 'Earlier version')]:
        page.evaluate('pair => localStorage.setItem(...pair)', [key, old])
        page.reload()
        expect(summary).to_contain_text(label)
        summary.click()
        expect(notes).to_have_count(count)
        page.wait_for_function('pair => localStorage.getItem(pair[0]) === pair[1]', arg=[key, versions[0]])
    page.reload()
    expect(summary.locator('span')).to_be_empty()
    assert not remote, remote
    release.write_bytes(build.release_info(ROOT, 'main'))
    page.reload()
    expect(page.locator('.cc-dev')).to_have_count(0)
    expect(summary).to_be_visible()
    data['changes'][versions[0]] = ['<img onerror="throw 1">']
    release.write_text(json.dumps(data))
    page.reload()
    summary.click()
    expect(notes).to_contain_text('<img')
    expect(notes.locator('img')).to_have_count(0)
    release.write_text('{"changes":{"x":[]}}')
    page.reload()
    expect(summary).to_have_count(0)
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
            index = enabled and route in ('Settings', 'Tools', 'Users')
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
                    print('PASS', engine, 'session isolation, update history and page routing')
                finally:
                    browser.close()
