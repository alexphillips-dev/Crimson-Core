"""Check the compiled native sign-in theme, minute sync and lazy Settings preview."""
import json
import os
import subprocess
import sys

from playwright.sync_api import expect, sync_playwright

from browser import SETTINGS, SAMPLE, fresh_defaults, host, no_overflow, open_section, replace_server_clock, submit


def check_login_rotation(browser, origin, tmp):
    # Saved order works on plain-HTTP LANs as well as HTTPS. Match the native
    # resolver through server midnight in a browser with a different timezone.
    page = browser.new_page(timezone_id='Asia/Tokyo')
    config = tmp / 'config/settings.json'
    config.write_text(json.dumps(fresh_defaults() | dict(rotation='daily', rotationList='orbit,relay', rotateLogin=True)))
    stamp, first, next_day, draft = json.loads(subprocess.check_output(['php', '-r', r'''
        namespace CrimsonCore;
        require 'plugins/crimson-core/lib/Login.php';
        $date = new \DateTimeImmutable('2033-12-24 23:59:55', new \DateTimeZone('America/New_York'));
        [$cfg] = readConfig(DIRECTORY);
        echo json_encode([$date->getTimestamp()*1000, effectiveTheme($cfg,DIRECTORY,$date)['loginArt'],
            effectiveTheme($cfg,DIRECTORY,$date->modify('+10 seconds'))['loginArt'],
            effectiveTheme(['rotationList'=>'storm,ghost,orbit']+$cfg,DIRECTORY,$date->modify('+10 seconds'))['loginArt']]);
    '''], cwd=tmp))
    assert first != next_day
    def server_clock(route):
        reply = route.fetch()
        route.fulfill(response=reply, body=replace_server_clock(reply.text(),stamp,'America/New_York'))
    page.route('**/Settings/CrimsonCore', server_clock)
    page.add_init_script("Object.defineProperty(crypto,'subtle',{value:undefined,configurable:true})")
    page.clock.install()
    page.goto(origin + SETTINGS)
    open_section(page, 'login')
    frame = page.locator('#crimson-core-login-preview')
    expect(frame).to_have_attribute('data-scene', first)
    page.clock.fast_forward(7100)
    expect(frame).to_have_attribute('data-scene', next_day)
    page.locator('#crimson-core-settings').evaluate("f=>f.crimsonCoreEditor.apply({rotationList:'storm,ghost'})")
    expect(page.locator('#crimson-core-login-caption')).to_contain_text('Sample scene')
    page.evaluate("delete crypto.subtle")
    page.locator('#crimson-core-settings').evaluate("f=>f.crimsonCoreEditor.apply({rotationList:'storm,ghost,orbit'})")
    expect(page.locator('#crimson-core-login-caption')).to_contain_text('Daily')
    expect(frame).to_have_attribute('data-scene', draft)
    page.close()


def check_login_schemes(browser, origin, tmp):
    defaults = fresh_defaults()
    config = tmp / 'config/settings.json'
    config.parent.mkdir(exist_ok=True)
    job = tmp / 'config/login.cron'
    sheet = tmp / 'plugins/dynamix/styles/default-cases.css'
    native = sheet.read_bytes()
    page = browser.new_page(viewport=dict(width=1440, height=900), color_scheme='dark')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def sync(clock, **changes):
        config.write_text(json.dumps(defaults | changes))
        key = subprocess.check_output(['php', '-r', r'''
            namespace CrimsonCore;
            require 'plugins/crimson-core/lib/Login.php';
            $date = new \DateTimeImmutable('2033-12-25 '.$argv[1], new \DateTimeZone('America/New_York'));
            syncLogin(DIRECTORY, [], false, $date);
            echo loginStatus()['input'] ?? '';
        ''', clock], cwd=tmp).decode()
        css = sheet.read_text()
        assert css.startswith(native.decode())
        if changes.get('login', True):
            assert key and css.count('crimson-core:login:start') == 1
            assert len(css.encode()) <= 160 * 1024
            assert '.cc-screen' not in css and '[data-light]' not in css
            page.set_content('<!doctype html><style>' + css + '</style>' + SAMPLE)
        return key

    body = page.locator('body')
    assert defaults['scheme'] == 'dark' and not defaults['holidays']
    morning = sync('06:59', scheme='time')
    schedule = job.read_text()
    assert schedule == '* * * * * /usr/bin/php /usr/local/emhttp/plugins/crimson-core/login-sync.php\n'
    expect(body).to_have_css('color-scheme', 'dark')
    light = sync('07:00', scheme='time')
    expect(body).to_have_css('color-scheme', 'light')
    version = sheet.stat().st_mtime_ns
    assert light != morning and sync('18:59', scheme='time') == light
    assert sheet.stat().st_mtime_ns == version
    assert sync('19:00', scheme='time') == morning
    expect(body).to_have_css('color-scheme', 'dark')
    reversed_hours = dict(scheme='time', lightStart='21:00', darkStart='05:00')
    for clock, expected in [('21:00', 'light'), ('04:59', 'light'), ('05:00', 'dark')]:
        sync(clock, **reversed_hours)
        expect(body).to_have_css('color-scheme', expected)

    sync('12:00', scheme='system', holidays=True, motionRate='full')
    expect(body).to_have_css('color-scheme', 'dark')
    holiday = json.loads((tmp / 'plugins/crimson-core/login-holidays.json').read_text())['christmas']
    assert '--cc-accent:' + holiday['colors']['accent'] + ';' in sheet.read_text()
    assert sheet.read_text().count('data:image/svg+xml;base64,') == 2
    page.emulate_media(color_scheme='light')
    expect(body).to_have_css('color-scheme', 'light')
    if browser.browser_type.name == 'chromium':
        page.emulate_media(forced_colors='active')
        expect(body).not_to_have_css('color-scheme', 'light')
        page.emulate_media(forced_colors='none')
    sync('12:00', scheme='dark')
    expect(body).to_have_css('color-scheme', 'dark')
    page.emulate_media(color_scheme='dark')
    for style, seed in [('glass', '#ffffff'), ('terminal', '#000000'), ('solid', '#2980ff')]:
        sync('12:00', scheme='light', palette='custom', custom=seed, loginStyle=style)
        expect(body).to_have_css('color-scheme', 'light')
        button = page.locator('#login .button')
        expect(button).to_have_css('color', 'rgb(255, 255, 255)')
        contrast = button.evaluate(r"""el => {
            const stops = getComputedStyle(el).backgroundImage.match(/(?:rgba?|color)\([^()]+\)/g);
            if (stops.length !== 2) throw Error(stops);
            const ctx = document.createElement('canvas').getContext('2d');
            return Math.min(...stops.map(stop => {
                ctx.fillStyle = stop;
                ctx.fillRect(0, 0, 1, 1);
                const rgb = ctx.getImageData(0, 0, 1, 1).data;
                const lum = [.2126, .7152, .0722].reduce((sum, w, i) => {
                    const c = rgb[i] / 255;
                    return sum + w * (c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4);
                }, 0);
                return 1.05 / (.05 + lum);
            }));
        }""")
        assert contrast >= 4.5, (style, seed, contrast)
        page.locator('[name=username]').focus()
        expect(page.locator('[name=username]')).to_have_css('outline-style', 'solid')
        page.set_viewport_size(dict(width=360, height=740))
        no_overflow(page)
        page.set_viewport_size(dict(width=1440, height=900))
    sync('12:00', scheme='light', login=False)
    assert sheet.read_bytes() == native and not job.exists()

    # A palette rename is private editor metadata. Only the new accent
    # should invalidate the cached sign-in scene and recolor its controls.
    named = dict(palette='named', paletteName='Lagoon', paletteAccent='#55e195')
    initial = sync('12:00', **named)
    assert '--cc-accent:#55e195;' in sheet.read_text() and 'Lagoon' not in sheet.read_text()
    assert sync('12:00', **(named | dict(paletteName='Seaside'))) == initial
    assert sync('12:00', **(named | dict(paletteAccent='#92dcff'))) != initial
    assert '--cc-accent:#92dcff;' in sheet.read_text()

    # Compare the actual RAM stylesheet with the installed editor, including
    # changes to only one input at a time so stale render keys cannot pass.
    frame = page.locator('#crimson-core-login-preview')
    sample = frame.locator('.cc-screen')
    page.set_extra_http_headers({'X-Fixture-Date':'2033-12-25T17:00:00+00:00'})
    previous = None
    for changes, expected in [
        ({}, '#ff343e'), (dict(chroma=0), '#787878'),
        (dict(palette='emerald', chroma=50), '#6cc194'),
        (dict(custom='#002240', palette='custom', surface='industrial'), None),
        (dict(custom='#002240', palette='custom', surface='industrial', tint=0), None),
        (dict(custom='#002240', palette='custom', surface='midnight', tint=0), None),
        (named | dict(chroma=140, tint=150, colors='{"bg":"#606060"}'), None),
        (dict(holidays=True, chroma=0, colors='{"bg":"#606060"}'), None),
    ]:
        key = sync('12:00', **changes)
        assert key != previous, changes
        previous = key
        compiled = body.evaluate("e => getComputedStyle(e).getPropertyValue('--cc-accent').trim()")
        assert compiled and (expected is None or compiled == expected), (changes, compiled)
        page.goto(origin + SETTINGS)
        open_section(page, 'login')
        expect(frame).to_have_attribute('data-scene', 'holiday-christmas' if changes.get('holidays') else 'tower')
        assert sample.evaluate("e => e.style.getPropertyValue('--cc-accent')") == compiled, changes

    # An hourly single-scene rotation overrides the saved tower. Editor
    # changes must update the artwork and sky without changing the base field.
    rotation = dict(rotateLogin=True, rotation='hour', rotationList='orbit')
    sync('12:00', **rotation)
    assert 'var(--cc-sky-orbit,' in sheet.read_text()
    page.goto(origin + SETTINGS)
    open_section(page, 'login')
    expect(frame).to_have_attribute('data-scene', 'orbit')
    expect(page.locator('#crimson-core-login-caption')).to_contain_text('Deep orbit')
    expect(page.locator('[name=loginArt]')).to_have_value('tower')
    def apply(**patch):
        page.locator('#crimson-core-settings').evaluate('(form,p) => form.crimsonCoreEditor.apply(p)', patch)
    for patch, art in [(dict(rotateLogin=False), 'tower'), (dict(rotateLogin=True,rotation='session'), 'tower'),
                       (dict(rotation='quarter'), 'orbit'), (dict(rotation='daily',rotationList='storm'), 'storm'),
                       (dict(holidays=True), 'holiday-christmas'), (dict(holidays=False), 'storm')]:
        apply(**patch)
        expect(frame).to_have_attribute('data-scene', art)
    expect(page.locator('[name=loginArt]')).to_have_value('tower')
    page.set_extra_http_headers({})

    sync('12:00', scheme='system', palette='custom', custom='#2980ff')
    native_accent = body.evaluate("e => getComputedStyle(e).getPropertyValue('--cc-accent').trim()")
    page.goto(origin + SETTINGS)
    open_section(page, 'login')
    sample = page.locator('#crimson-core-login-preview .cc-screen')
    expect(page.locator('#crimson-core-login-expand')).to_be_enabled()
    for mode in ('dark', 'light', 'dark'):
        page.emulate_media(color_scheme=mode)
        expect(sample).to_have_css('color-scheme', mode)
        assert sample.evaluate("e => e.style.getPropertyValue('--cc-accent')") == native_accent
    # Use the same login sheet for each simulated viewport. Device and art
    # controls must leave the real settings, scene and form state untouched.
    frame = page.locator('#crimson-core-login-preview')
    device = frame.locator('.cc-device')
    buttons = page.get_by_role('group', name='Login preview size')
    image = sample.evaluate("e=>e.style.getPropertyValue('--cc-image')")
    for size, width, height in [('Phone',390,844),('Ultrawide',2560,1080),('Desktop',1440,810)]:
        choose = buttons.get_by_role('button', name=size, exact=True)
        choose.click()
        expect(choose).to_have_attribute('aria-pressed','true')
        expect(device).to_have_css('width',str(width)+'px')
        expect(sample).to_have_css('min-height',str(height)+'px')
        # Inspect physical alignment. Engines serialize flex-start differently.
        offset = sample.evaluate('''e=>{
            const panel=e.querySelector('#login');
            return e.clientWidth - panel.offsetWidth - 2*panel.offsetLeft;
        }''')
        assert abs(offset) <= 1 if size == 'Phone' else offset > 0, (size,offset)
        assert sample.evaluate("e=>e.style.getPropertyValue('--cc-image')") == image
        assert sample.evaluate("e=>e.scrollWidth<=e.clientWidth && e.offsetHeight<=e.parentElement.offsetHeight")
        if size == 'Phone':
            art = buttons.get_by_role('button', name='Artwork only')
            art.press('Enter')
            expect(sample.locator('#login')).to_be_hidden()
            page.locator('#crimson-core-login-expand').click()
            dialog = page.locator('#crimson-core-login-dialog')
            expect(dialog).to_be_visible()
            expect(dialog.locator('.cc-device')).to_have_css('width','390px')
            expect(dialog.locator('#login')).to_be_hidden()
            page.keyboard.press('Escape')
            expect(dialog).to_be_hidden()
            art.click()
            expect(sample.locator('#login')).to_be_visible()
    expect(frame.locator('input,form')).to_have_count(0)
    expect(page.locator('[value=save]')).to_be_disabled()
    # A settings save should repair a missing job even without holiday artwork.
    job.unlink()
    open_section(page, 'colors')
    page.locator('[name=scheme]').select_option('time')
    submit(page, 'save')
    assert job.read_text() == schedule and json.loads(config.read_text())['scheme'] == 'time'

    # The quick switch applies to this browser's WebGUI, never native sign-in.
    page.context.add_cookies([dict(url=origin, name='cc_scheme', value='light')])
    sync('12:00', scheme='dark')
    expect(body).to_have_css('color-scheme', 'dark')
    page.goto(origin + SETTINGS)
    open_section(page, 'login')
    expect(page.locator('html')).to_have_attribute('data-crimson-core-light', 'on')
    expect(sample).to_have_css('color-scheme', 'dark')
    page.set_viewport_size(dict(width=390,height=800))
    page.evaluate('window.scrollTo(0,0)')
    frame = page.locator('#crimson-core-login-preview')
    expect(frame).not_to_be_in_viewport()
    paused = """() => document.querySelector('#crimson-core-login-preview').shadowRoot
        .querySelector('.cc-screen').style.getPropertyValue('--cc-sparks') === 'none'"""
    page.wait_for_function(paused)
    frame.scroll_into_view_if_needed()
    page.wait_for_function('() => !(' + paused + ')()')
    page.evaluate('window.scrollTo(0,0)')
    page.wait_for_function(paused)

    page.set_extra_http_headers({'X-Fixture-Date':'2026-12-25T12:00:00+00:00'})
    config.write_text(json.dumps(defaults | dict(holidays=True,login=False)))
    page.goto(origin + SETTINGS)
    open_section(page,'login')
    expect(frame).to_have_attribute('data-scene','holiday-christmas')
    expect(page.locator('#crimson-core-login-caption')).to_contain_text('Preview only')
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for engine in sys.argv[1:] or ['chromium']:
            options = dict(executable_path=os.environ.get('CRIMSON_CORE_CHROMIUM')) if engine == 'chromium' else {}
            with host() as fixture, getattr(pw, engine).launch(**options) as browser:
                check_login_schemes(browser, *fixture)
                if engine == 'chromium':
                    check_login_rotation(browser, *fixture)
                print('PASS', engine, 'login schemes, clock sync, holiday, cleanup and preview')
