"""Exercise the offline navigation, including page changes and reset on reload."""
import argparse

from playwright.sync_api import expect, sync_playwright
from browser import ROOT, open_section
from visual_regressions import compare_screenshot


def check(browser, refresh):
    page = browser.new_page(viewport={'width': 1440, 'height': 950}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda req: errors.append(req.url) if req.url.startswith(('http:', 'https:')) else None)
    page.set_default_timeout(5000)
    page.goto((ROOT/'Crimson-Core-Preview.html').as_uri() + '#settings')
    open_section(page, 'layout')
    nav = page.locator('#cc-navigation')
    expect(nav).to_have_value('native')
    nav.select_option('sidebar')
    rail = page.locator('#cc-nav-drawer')
    toggle = page.locator('#cc-nav-toggle')
    rail.locator('[href="#dashboard"]').click()
    expect(rail.locator('a[aria-current=page]')).to_have_text('Dashboard')
    page.mouse.move(0,0)
    page.evaluate('document.fonts.ready')
    compare_screenshot(page, 'sidebar', page.screenshot(full_page=True), refresh)
    toggle.click()
    expect(nav).to_have_value('compact')
    for width in (1280, 901, 900, 390, 320):
        page.set_viewport_size(dict(width=width, height=740))
        expect(rail).to_be_visible(visible=width>900)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    toggle.click()
    rail.locator('[href="#settings"]').click()
    expect(rail).to_be_hidden()
    expect(page.locator('#settings')).to_be_visible()
    page.reload()
    expect(nav).to_have_value('native')
    expect(toggle).to_have_count(0)
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--screenshots', action='store_true', help='Refresh sidebar baseline')
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        check(browser, args.screenshots)
        browser.close()
    print('PASS offline sidebar, compact icons, responsive drawer, page links and reload')
