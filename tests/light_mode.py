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
    if len(hex_color) == 4:
        hex_color = '#' + ''.join(c * 2 for c in hex_color[1:])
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


def native_controls(page):
    pairs = page.evaluate("""() => {
        const css = getComputedStyle(document.documentElement);
        const read = k => css.getPropertyValue('--' + k).trim();
        return ['checkbox-color','input-border-color','textarea-border-color',
                'scrollbar-color','crimson-core-scroll'].flatMap(key =>
            ['bg','panel','raised','hover'].map(surface => [key, read(key), read('crimson-core-' + surface)]));
    }""")
    for key, ink, surface in pairs:
        ratio = (luminance(ink) + .05)/(luminance(surface) + .05)
        assert max(ratio, 1/ratio) >= 3, (key, ink, surface, ratio)


def pinning_focus(page):
    # CPUset.php applies opacity zero to the input and uses its sibling as the marker.
    page.evaluate("""() => {
        const box = document.createElement('div');
        box.innerHTML = '<button id="start">Start</button><label class="checkbox">' +
            '<input id="cpu" style="opacity:0" type="checkbox"><span class="checkmark"></span></label>';
        document.body.append(box);
    }""")
    marker = page.locator('#cpu + .checkmark')
    page.locator('#start').focus()
    page.keyboard.press('Tab')
    expect(page.locator('#cpu')).to_be_focused()
    expect(marker).to_have_css('outline-style', 'solid')
    expect(marker).to_have_css('border-top-width', '2px')
    page.emulate_media(forced_colors='active')
    page.keyboard.press('Space')
    expect(page.locator('#cpu')).to_be_checked()
    expect(marker).to_have_css('border-top-width', '7px')
    page.emulate_media(forced_colors='none')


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
    for scheme in ['dark','light']:
        for high in [False, True]:
            for palette in 'crimson obsidian amber emerald teal cobalt violet rose frost custom'.split():
                assert visit(scheme=scheme, palette=palette, contrast=high) == ('on' if scheme == 'light' else 'dark')
                native_controls(page)
                if scheme == 'light':
                    contrast(page, high)
            pinning_focus(page)
    assert visit(scheme='dark', palette='custom', custom='#000000',
                 colors=json.dumps(dict(bg='#706000', panel='#707070', scroll='#706000'))) == 'dark'
    native_controls(page)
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
