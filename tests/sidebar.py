"""Installed per-browser navigation against both Unraid menu structures."""
import json
import os
import re
import sys

from playwright.sync_api import expect, sync_playwright
from browser import SETTINGS, host, open_section
from profiles_ui import seed


# Dynamix DefaultPageLayout/Navigation/Main.php emits the tasks and utility
# groups as siblings. Only sidebar base themes wrap both groups in #nav-block.
TASKS = ('Dashboard', 'Main', 'Favorites', 'Shares', 'Users', 'Settings', 'Plugins',
         'Docker', 'VMs', 'Apps', 'ImpactGuard', 'Extra', 'Tools')
MENU_PAGE = re.compile(r'/(Settings/CrimsonCore|Dashboard)(?:\?|$)')
STYLESHEET = re.compile(r'/sidebar\.css(?:\?|$)')


def install_menu(route):
    response = route.fetch()
    html = response.text()
    side = 'Theme--sidebar' in html.partition('<head>')[0]
    current = 'Settings' if SETTINGS in route.request.url else 'Dashboard'
    names = {'Settings': 'Configuración', 'Extra': 'Extra Plugin'}
    links = ''.join(
        f'<div class="nav-item{" active" if name == current else ""}">'
        f'<a href="/{name}" onclick="initab(this.pathname)">{names.get(name, name)}</a></div>'
        for name in TASKS)
    tiles = f"""<div class="nav-tile">{links}</div>
      <div class="nav-tile right"><div class="nav-item LockButton util">
        <a href="#" title="Unlock sortable items" onclick="window.unlocked++;return false">
          <b class="icon-u-lock system">L</b><span>Unlock sortable items</span>
        </a>
      </div><div class="nav-item FixtureButton util"><a href="#" title="Image action">
        <img class="system" src="/plugins/crimson-core/crimson-core.png" width="16" height="16" alt="">
        <span>Image action</span>
      </a></div><div class="crimson-core-head"></div></div>"""
    if side:
        tiles = f'<div id="nav-block">{tiles}</div>'
    menu = f"""<div id="menu">{tiles}</div>
      <script>
        window.unlocked = 0;
        window.initab = path => sessionStorage.setItem('task-click', path);
        window.originalTasks = Array.from(document.querySelectorAll('#menu .nav-tile:not(.right) a'));
        window.originalUtility = document.querySelector('#menu .right a');
      </script>"""
    start = html.index('<div id="menu">')
    html = html[:start] + menu + html[html.index('<div id="displaybox">', start):]
    # Drop only the simplified host layout when running with the real sheets.
    if os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
        html, count = re.subn(r'<style>html\{font-size:62\.5%\}.*?</style>', '', html, count=1)
        assert count == 1
    if side:
        # PageBuilder generates native icon glyphs in addition to the inline
        # utility icons in Main.php. Only one of the pair should be shown.
        html = html.replace('</head>', r"""<style>
          .nav-item.LockButton a:before { content:'\e955' }
          .nav-item.FixtureButton a:before { content:'\e900' }
        </style></head>""")
    html = html.replace('</head>', """<style>
      .nav-item a[href="/ImpactGuard"]::before { content:"IG" }
    </style></head>""")
    route.fulfill(response=response, body=html)


def check_sidebar(browser, origin, tmp, base):
    config, defaults = seed(tmp)
    config.write_text(json.dumps(defaults | dict(holidays=False, scheme='system')))
    original = config.read_bytes()
    page = browser.new_page(viewport=dict(width=1440, height=900), has_touch=True,
                            color_scheme='dark', reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.route(MENU_PAGE, install_menu)
    editor = origin + SETTINGS + '?base=' + base
    root = page.locator('html')
    field = page.locator('#cc-navigation')
    drawer = page.locator('#cc-nav-drawer')
    toggle = page.locator('#cc-nav-toggle')
    utility = page.locator('#menu .right .LockButton a')
    dashboard = drawer.locator('a[href="/Dashboard"]')
    plugin = drawer.locator('a[href="/ImpactGuard"]')
    parent = '#menu > #nav-block' if base in ('gray', 'azure') else '#menu'

    def preference():
        return next((c['value'] for c in page.context.cookies(origin) if c['name'] == 'cc_nav'), None)

    def restored():
        expect(toggle).to_have_count(0)
        expect(drawer).to_have_count(0)
        assert root.get_attribute('data-cc-nav') is None
        expect(page.locator(parent + ' > .nav-tile:not(.right) a')).to_have_count(len(TASKS))
        expect(page.locator(parent + ' > .nav-tile.right')).to_have_count(1)
        assert page.evaluate("""() => originalTasks.every((a,i) =>
          document.querySelectorAll('#menu .nav-tile:not(.right) a')[i] === a)""")

    def no_sidebar_requests():
        assert page.evaluate(r"""() => !performance.getEntriesByType('resource').some(e =>
          /\/sidebar\.(css|js)$/.test(new URL(e.name).pathname))""")

    try:
        page.goto(editor)
        open_section(page, 'layout')
        expect(field).to_have_value('native')
        restored()
        no_sidebar_requests()
        field.select_option('sidebar')
        expect(root).to_have_attribute('data-cc-nav', 'sidebar')
        expect(toggle).to_have_attribute('aria-controls', 'cc-nav-drawer')
        expect(toggle).to_have_attribute('aria-expanded', 'true')
        expect(toggle).to_have_accessible_name(re.compile('.+'))
        expect(drawer.locator('a')).to_have_count(len(TASKS))
        if base == 'black':
            page.emulate_media(reduced_motion='no-preference')
            assert page.evaluate("""() => {
                const d = document.documentElement.dataset;
                const before = [d.crimsonCoreReduce,d.crimsonCoreEffects];
                d.crimsonCoreReduce='false';
                d.crimsonCoreEffects='false';
                const links=document.querySelectorAll('#menu .nav-item a');
                const still = [...links].every(el => !parseFloat(getComputedStyle(el).transitionDuration) &&
                    !parseFloat(getComputedStyle(el.closest('.nav-item'),'::after').transitionDuration));
                [d.crimsonCoreReduce,d.crimsonCoreEffects] = before;
                return still;
            }""")
            page.emulate_media(reduced_motion='reduce')
        expect(drawer.locator('.active a')).to_contain_text('Configuración')
        expect(drawer.locator('.active a')).to_have_attribute('aria-current', 'page')
        assert drawer.evaluate('e => originalTasks.every(a => e.contains(a))')
        assert utility.evaluate('e => e === originalUtility')
        for item in (utility, page.locator('#menu .right .FixtureButton a')):
            expect(item.locator('b,img')).to_be_visible()
            assert item.evaluate("e => ['none','normal'].includes(getComputedStyle(e,'::before').content)")
        assert 'IG' in plugin.evaluate("e => getComputedStyle(e,'::before').content")
        assert preference() == 'sidebar'
        expect(page.locator('button[value=save]')).to_be_disabled()
        utility.click()
        assert page.evaluate('unlocked') == 1
        page.locator('#cc-compare').click()
        restored()
        assert preference() == 'sidebar'
        page.locator('#cc-compare').click()
        expect(toggle).to_have_attribute('aria-expanded', 'true')
        width = drawer.bounding_box()['width']
        assert page.locator('#crimson-core-settings').bounding_box()['x'] >= width - 1
        toggle.click()
        expect(toggle).to_have_attribute('aria-expanded', 'false')
        expect(root).to_have_attribute('data-cc-nav', 'compact')
        expect(field).to_have_value('compact')
        expect(dashboard).to_have_accessible_name(re.compile('Dashboard'))
        expect(drawer.locator('a[href="/Extra"]')).to_have_accessible_name(re.compile('Extra Plugin'))
        assert drawer.bounding_box()['width'] < width and preference() == 'compact'
        if base == 'black' and browser.browser_type.name == 'chromium':
            # The SVG masks are disabled in forced colors. Task labels are
            # visually hidden in compact mode, so glyphs must update in place.
            page.emulate_media(forced_colors='active')
            expect(dashboard).to_have_attribute('data-cc-initial', 'D')
            assert 'D' in dashboard.evaluate("e => getComputedStyle(e,'::before').content")
            page.emulate_media(forced_colors='none')
            expect(dashboard).not_to_have_attribute('data-cc-initial', 'D')
            assert 'navigation.svg' in dashboard.evaluate("e => getComputedStyle(e,'::before').maskImage")
        plugin.hover()
        assert 'IG' in plugin.evaluate("e => getComputedStyle(e,'::before').content")
        expect(page.locator('#cc-nav-hint')).to_have_text('ImpactGuard')
        # Simulate a text-only plugin tab registering after the native menu.
        drawer.evaluate("""el => el.insertAdjacentHTML('beforeend',
            '<div class="nav-item"><a href="/Late">Late tab</a></div>')""")
        late = drawer.locator('a[href="/Late"]')
        expect(late).to_have_attribute('data-cc-initial', 'L')
        late.evaluate('a => a.firstChild.data = "Translated task"')
        expect(late).to_have_attribute('data-cc-initial', 'T')
        late.evaluate('''a => a.insertAdjacentHTML('afterbegin','<svg aria-hidden="true"></svg>')''')
        expect(late).not_to_have_attribute('data-cc-initial', 'T')
        late.evaluate('a => a.firstChild.remove()')
        expect(late).to_have_attribute('data-cc-initial', 'T')
        dashboard.focus()
        page.keyboard.press('ArrowUp')
        expect(late).to_be_focused()
        page.keyboard.press('Home')
        expect(dashboard).to_be_focused()
        page.keyboard.press('ArrowDown')
        expect(drawer.locator('a[href="/Main"]')).to_be_focused()
        page.keyboard.press('End')
        expect(late).to_be_focused()
        toggle.focus()
        page.keyboard.press('Enter')
        expect(toggle).to_have_attribute('aria-expanded', 'true')
        dashboard.focus()
        page.keyboard.press('Escape')
        expect(toggle).to_be_focused()
        expect(root).to_have_attribute('data-cc-nav', 'compact')
        page.emulate_media(color_scheme='light')
        expect(root).to_have_attribute('data-crimson-core-light', 'on')
        expect(toggle).to_be_visible()
        assert drawer.evaluate('e => !e.getAnimations().length')

        # Activate a real link through the native onclick, then restore the
        # same mode on a fresh page with no settings editor.
        dashboard.click()
        page.wait_for_url(origin + '/Dashboard')
        assert page.evaluate("sessionStorage.getItem('task-click')") == '/Dashboard'
        expect(root).to_have_attribute('data-cc-nav', 'compact')
        page.goto(editor)
        open_section(page, 'layout')
        expect(field).to_have_value('compact')
        field.select_option('sidebar')
        page.set_viewport_size(dict(width=390, height=700))
        expect(toggle).to_have_attribute('aria-expanded', 'false')
        toggle.tap()
        expect(toggle).to_have_attribute('aria-expanded', 'true')
        expect(dashboard).to_be_in_viewport()
        assert drawer.bounding_box()['width'] <= 390
        dashboard.focus()
        page.keyboard.press('Escape')
        expect(toggle).to_have_attribute('aria-expanded', 'false')
        expect(toggle).to_be_focused()
        toggle.tap()
        expect(toggle).to_have_attribute('aria-expanded', 'true')
        page.touchscreen.tap(386, 400)
        expect(toggle).to_have_attribute('aria-expanded', 'false')
        assert preference() == 'sidebar'
        page.set_viewport_size(dict(width=1440, height=900))
        expect(toggle).to_have_attribute('aria-expanded', 'true')
        page.goto(editor + '&crimson-core=off')
        restored()
        no_sidebar_requests()
        assert preference() == 'sidebar'
        page.goto(editor)
        expect(root).to_have_attribute('data-cc-nav', 'sidebar')
        open_section(page, 'layout')
        field.select_option('native')
        restored()
        assert preference() is None
        assert config.read_bytes() == original
        assert not errors, errors
    finally:
        page.context.close()


def check_action_bar(browser, origin, tmp):
    config, defaults = seed(tmp)
    config.write_text(json.dumps(defaults | dict(holidays=False)))
    for base, mode in [('black', 'native'), ('gray', 'sidebar'), ('black', 'compact')]:
        page = browser.new_page(viewport=dict(width=1500, height=800), reduced_motion='reduce')
        page.set_default_timeout(4000)
        page.route(MENU_PAGE, install_menu)
        if mode != 'native':
            page.context.add_cookies([dict(name='cc_nav', value=mode, url=origin)])
        url = origin + '/Dashboard?base=' + base
        strip = page.locator('#menu .nav-tile.right')
        try:
            page.goto(url)
            if mode != 'native':
                expect(page.locator('html')).to_have_attribute('data-cc-nav', mode)
            if not os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
                # The lightweight host lacks Unraid's two-row mobile grid.
                page.add_style_tag(content="""html:not([data-cc-nav]) #menu {display:grid;gap:0}
                  .nav-tile {display:flex;overflow:auto;scrollbar-width:thin}
                  @media(min-width:768px) { .nav-tile.right {justify-content:flex-end} }
                  .nav-item a span {display:none}""")
            expect(strip.locator('.LockButton')).to_have_css('margin-inline-end', '4px')
            main = page.locator('#menu a[href="/Main"]')
            active = page.locator('#menu a[href="/Dashboard"]')
            if mode == 'native':
                main.hover()
                assert main.evaluate('e => getComputedStyle(e).boxShadow.includes("-2px")')
                assert active.evaluate('e => getComputedStyle(e).boxShadow.includes("-3px")')
                assert main.evaluate("""e => {
                    const icon = getComputedStyle(e,'::before');
                    return icon.width === icon.height && parseFloat(icon.width) >= 16;
                }""")
            else:
                assert active.evaluate('e => getComputedStyle(e).boxShadow.includes("3px 0px")')
                if mode == 'compact':
                    box = active.bounding_box()
                    assert 43 <= box['width'] <= 44 and box['height'] >= 44, box
            expect(strip).to_have_css('scrollbar-width', 'none')
            expect(strip).to_have_css('overflow-x', 'auto')
            expect(strip.locator('a').first).to_have_css('padding-left', '10px')
            strip.evaluate("""bar => {
              for (let i=0; i<36; i++) {
                const item = bar.querySelector('.FixtureButton').cloneNode(true);
                item.querySelector('a').onclick = () => { window.clicked = i; return false; };
                bar.append(item);
              }
            }""")
            for width in (1024, 360):
                page.set_viewport_size(dict(width=width, height=760))
                padding = strip.locator('a').first.evaluate('a => parseFloat(getComputedStyle(a).paddingLeft)')
                assert 6 <= padding < 7, (mode, width, padding)
                assert strip.evaluate("""e => e.scrollWidth > e.clientWidth && e.clientWidth > 100 &&
                    e.getBoundingClientRect().right <= innerWidth + 1"""), (mode, width)
                if width == 360:
                    assert strip.locator('a').first.bounding_box()['width'] >= 44
                strip.locator('a').first.focus()
                expect(strip.locator('a').first).to_be_in_viewport()
                strip.locator('a').nth(-2).focus()
                page.keyboard.press('Tab')
                expect(strip.locator('a').last).to_be_focused()
                expect(strip.locator('a').last).to_have_css('outline-offset', '-3px')
                expect(strip.locator('a').last).to_be_in_viewport()
                assert strip.evaluate('e => e.scrollLeft > 0')
                page.keyboard.press('Enter')
                assert page.evaluate('clicked') == 35
            page.goto(url + '&crimson-core=off')
            assert page.locator('html').get_attribute('data-crimson-core') is None
            # Headless Firefox can suppress scrollbars globally. Both native
            # tiles should have the same browser/host default on bypass.
            assert strip.evaluate("""e => getComputedStyle(e).scrollbarWidth ===
                getComputedStyle(e.parentElement.querySelector('.nav-tile:not(.right)')).scrollbarWidth""")
        finally:
            page.context.close()


def check_recovery(browser, origin, tmp):
    config, defaults = seed(tmp)
    config.write_text(json.dumps(defaults | dict(holidays=False)))
    page = browser.new_page()
    page.route(MENU_PAGE, install_menu)
    page.context.add_cookies([dict(name='cc_nav', value='unknown', url=origin)])
    try:
        page.goto(origin + SETTINGS)
        open_section(page, 'layout')
        field = page.locator('#cc-navigation')
        expect(field).to_have_value('native')
        # A failed download must leave the native links usable and support retry.
        page.route(STYLESHEET, lambda route: route.abort())
        field.select_option('sidebar')
        expect(page.locator('#cc-nav-status')).to_contain_text('Could not load')
        expect(field).to_have_value('native')
        expect(page.locator('#menu a[href="/Settings"]')).to_be_visible()
        page.unroute(STYLESHEET)
        field.select_option('compact')
        expect(page.locator('html')).to_have_attribute('data-cc-nav', 'compact')
        expect(page.locator('#cc-nav-toggle')).to_have_count(1)
        expect(page.locator('#cc-nav-status')).not_to_contain_text('Could not load')
        # A saved preference uses head assets. Network failures here must not
        # leave a nonfunctional menu or silently erase the stored preference.
        for asset in (STYLESHEET, re.compile(r'/sidebar\.js(?:\?|$)')):
            # Firefox can reuse an already parsed sheet even after the new
            # request is aborted. Carry over the preference, not cached assets.
            cookies = page.context.cookies(origin)
            page.context.close()
            page = browser.new_page()
            page.context.add_cookies(cookies)
            page.route(MENU_PAGE, install_menu)
            page.route(asset, lambda route: route.abort())
            page.goto(origin + SETTINGS)
            field = page.locator('#cc-navigation')
            open_section(page, 'layout')
            expect(page.locator('#cc-nav-toggle')).to_have_count(0)
            expect(page.locator('#cc-nav-status')).to_contain_text('Could not load')
            expect(page.locator('#menu a[href="/Settings"]')).to_be_visible()
            expect(field).to_have_value('compact')
            page.unroute(asset)
        page.reload()
        expect(page.locator('#cc-nav-toggle')).to_have_count(1)
    finally:
        page.context.close()


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin, tmp):
        for name in sys.argv[1:] or ['chromium', 'firefox', 'webkit']:
            browser = getattr(pw, name).launch()
            try:
                check_action_bar(browser, origin, tmp)
                check_recovery(browser, origin, tmp)
                for theme in ('black', 'white', 'gray', 'azure'):
                    check_sidebar(browser, origin, tmp, theme)
                    print('PASS', name, theme, 'sidebar, native actions, keyboard, touch and recovery')
            finally:
                browser.close()
