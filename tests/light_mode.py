"""Verify installed first paint, scheduled transitions and the standalone editor."""
import argparse
import json
import os
from datetime import datetime
from playwright.sync_api import expect, sync_playwright
from browser import host, open_section, replace_server_clock, ROOT
from profiles_ui import seed
from visual_regressions import compare_screenshot


def luminance(hex_color):
    rgb = bytes.fromhex(hex_color[1:])
    assert len(rgb) == 3
    def linear(c):
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return sum(weight * linear(c/255) for c, weight in zip(rgb, [.2126, .7152, .0722]))


def contrast(page, high=False):
    colors = page.evaluate("""() => {
        const css = getComputedStyle(document.documentElement);
        const keys = 'bg panel raised hover text muted soft accent tab link selection success warning danger info border scroll'.split(' ');
        return Object.fromEntries(keys.map(k => [k,css.getPropertyValue('--crimson-core-'+k).trim()]));
    }""")
    floor = min(luminance(colors.pop(k)) for k in ['bg', 'panel', 'raised', 'hover'])
    assert floor > .7
    for key, hex_color in colors.items():
        ratio = (floor + .05)/(luminance(hex_color) + .05)
        minimum = 3 if key in ['border','scroll'] else 7 if high else 4.5
        assert ratio >= minimum, (key, hex_color, ratio, colors)
    return colors['accent']


def check(browser, origin, tmp, screenshots):
    config, defaults = seed(tmp)
    page = browser.new_page(color_scheme='light', timezone_id='Asia/Tokyo')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.set_default_timeout(5000)
    page.add_init_script("""
      // Record the state before any body content can be displayed.
      new MutationObserver((_,obs) => {
        if (!document.body) return;
        window.initialScheme = document.documentElement.dataset.crimsonCoreLight || 'dark';
        obs.disconnect();
      }).observe(document,{subtree:true,childList:true});
    """)
    root = page.locator('html')
    marker = 'data-crimson-core-light'
    def visit(**options):
        cfg = defaults | dict(holidays=False, animated=False) | options
        config.write_text(json.dumps(cfg))
        page.goto(origin + '/Dashboard')
        return page.evaluate('window.initialScheme')

    assert visit() == 'dark'
    assert not page.locator('script[src*="/light.js"]').count()
    for palette in 'crimson obsidian amber emerald teal cobalt violet rose frost custom'.split():
        assert visit(scheme='light', palette=palette) == 'on'
        contrast(page)
    overrides = dict(bg='#000000', panel='#707070', raised='#004411',
                     text='#ffffff', muted='#fdfdfd', border='#eeeeee', tab='#f0f0f0',
                     link='#fcfcfc', selection='#ffff99', scroll='#ffffff')
    for high in [False, True]:
        for custom in ['#ffffff', '#000000', '#ffff00']:
            assert visit(scheme='light', palette='custom', custom=custom, contrast=high,
                         ambient='oled', colors=json.dumps(overrides)) == 'on'
            contrast(page, high)
    assert visit(scheme='system', palette='violet') == 'on'
    accent = contrast(page)
    page.emulate_media(color_scheme='dark')
    expect(root).not_to_have_attribute(marker,'on')
    page.emulate_media(color_scheme='light')
    expect(root).to_have_attribute(marker,'on')
    assert contrast(page) == accent
    page.goto(origin + '/Dashboard?crimson-core=off')
    expect(root).not_to_have_attribute(marker,'on')
    assert not page.locator('script[src*="/light.js"]').count()

    def server_clock(route):
        reply = route.fetch()
        stamp = int(datetime.fromisoformat(date).timestamp() * 1000)
        route.fulfill(response=reply, body=replace_server_clock(reply.text(), stamp, 'America/New_York'))
    page.route('**/Dashboard', server_clock)
    page.clock.install()
    date = '2026-10-30T18:59:55-04:00'
    profile = dict(id='123456789abcdef0', name='Work', values=dict(palette='teal'))
    assert visit(scheme='time', lightStart='19:00', darkStart='06:00', schedule='time',
                 profiles=json.dumps([profile]), nightProfile=profile['id']) == 'dark'
    page.clock.fast_forward(7100)
    expect(root).to_have_attribute(marker, 'on')
    expect(root).to_have_attribute('data-crimson-core','teal')
    contrast(page)
    page.evaluate("""() => {
        window.changes=0;
        document.addEventListener('crimson-core:appearance',()=>window.changes++);
    }""")
    page.clock.fast_forward(61000)
    assert page.evaluate('window.changes') == 0
    page.clock.fast_forward(11*3600000)
    expect(root).not_to_have_attribute(marker,'on')
    expect(root).to_have_attribute('data-crimson-core','teal')
    date = '2026-12-25T12:01:00-05:00'
    page.set_extra_http_headers({'X-Fixture-Date':date})
    assert visit(scheme='time', holidays=True, palette='cobalt') == 'on'
    expect(root).to_have_attribute('data-crimson-core','holiday-christmas')
    contrast(page)
    assert json.loads(config.read_text())['palette'] == 'cobalt'
    page.clock.resume()
    page.close()

    page = browser.new_page(viewport=dict(width=1440, height=950), reduced_motion="reduce")
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto((ROOT/'Crimson-Core-Preview.html').as_uri() + '#settings')
    open_section(page,'colors')
    page.locator('select[name=scheme]').select_option('light')
    expect(page.locator('#crimson-core-sample')).to_have_attribute(marker,'on')
    page.locator('#demo-palette').select_option('cobalt')
    page.locator('.nav-item a[href="#dashboard"]').click()
    expect(page.locator('#dashboard')).to_be_visible()
    page.mouse.move(0,0)
    page.evaluate('document.fonts.ready')
    for chart in page.locator('.demo-chart').all():
        assert chart.evaluate('el => getComputedStyle(el).backgroundColor === getComputedStyle(document.body).backgroundColor')
    compare_screenshot(page, 'light', page.screenshot(full_page=True), screenshots)
    page.locator('.nav-item a[href="#settings"]').click()
    open_section(page,'colors')
    page.locator('select[name=scheme]').select_option('dark')
    expect(page.locator('#crimson-core-sample')).not_to_have_attribute(marker,'on')
    page.close()
    assert not errors, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--screenshots', action='store_true', help='Refresh the light Dashboard baseline')
    args = parser.parse_args()
    with sync_playwright() as pw, host() as (origin, tmp):
        browser = pw.chromium.launch(executable_path=os.getenv('CRIMSON_CORE_CHROMIUM'))
        check(browser, origin, tmp, args.screenshots)
        browser.close()
    print('PASS first paint, palettes, contrast, profile and holiday schedules, bypass and offline preview')
