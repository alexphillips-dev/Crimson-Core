"""Exercise the packaged native Login tab, with and without the companion."""
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
import os
import re
import sys
import tarfile

from playwright.sync_api import expect, sync_playwright

from artwork_gallery import gallery
from browser import ROOT, SAVE, SETTINGS, host, open_section, no_overflow, submit, fresh_defaults

sys.path.insert(0, str(ROOT / 'scripts'))
from build import CORE, LOGIN, source_tar

LOGIN_SAVE = '/plugins/crimson-core-login/save.php'


def deploy(tmp, plugin, channel):
    """Install the actual payload and redirect host paths in this fixture only."""
    live = tmp / 'plugins' / plugin
    with tarfile.open(fileobj=BytesIO(source_tar(ROOT, channel, plugin))) as package:
        package.extractall(live, filter='data')
    config = tmp / 'flash' / plugin
    config.mkdir(parents=True, exist_ok=True)
    inventory = live / 'lib/runtime-files.json'
    index = live / 'lib/AssetVersions.php'
    entries = json.loads(inventory.read_bytes())
    old_hash = sha256(inventory.read_bytes()).hexdigest()
    for name in ['lib/Recovery.php', 'lib/Conflicts.php', 'lib/Companions.php', 'lib/Uploads.php',
                 'lib/Theme.php', 'lib/Profiles.php', 'lib/Login.php', 'panel.php', 'save.php']:
        file = live / name
        if not file.exists():
            continue
        data = file.read_text()
        for old, new in [('/boot/config/plugins/' + plugin, config),
                         ('/var/log/plugins', tmp / 'registry'),
                         ('/var/local/emhttp/var.ini', tmp / 'var.ini')]:
            data = data.replace(old, new.as_posix())
        # Keep the WebGUI's server clock and the actual login worker on
        # the same holiday regardless of today's date on the test machine.
        data = data.replace(r'new \DateTimeImmutable()', r"new \DateTimeImmutable('2027-01-01 12:00:00')")
        file.write_bytes(data.encode())
        entries[name] = sha256(file.read_bytes()).hexdigest()
    inventory.write_bytes(json.dumps(entries, separators=(',', ':')).encode())
    index.write_bytes(index.read_bytes().replace(old_hash.encode(), sha256(inventory.read_bytes()).hexdigest().encode()))
    (live / ('.' + plugin)).write_text('Crimson Core Login\n' if plugin == LOGIN else 'Crimson Core\n')
    return live


def save_login(page):
    with page.expect_response(lambda r: r.url.endswith(LOGIN_SAVE)) as response, page.expect_navigation(wait_until='load'):
        page.locator('button[value=save]').click()
    assert response.value.status == 200


def assert_webgui_only(values):
    assert 'rotateLogin' not in values and not any(k.startswith('login') for k in values)


def check_core_previews(page):
    dialog = gallery(page, 'header', 'art')
    dialog.locator('[data-choice=relay]+a').click()
    expect(dialog.locator('.cc-art-landscape')).to_be_visible()
    expect(dialog.locator('.cc-art-screen')).to_have_count(0)
    dialog.locator('#cc-gallery-close').click()
    open_section(page, 'holidays')
    page.locator('[data-cc-event=christmas] [data-cc-holiday-action=preview]').click()
    expect(page.locator('.cc-hp-dashboard')).to_be_visible()
    expect(page.locator('[data-cc-hp=login]')).to_have_count(0)


def check_native(page, tmp, config, login_config, requests):
    before = config.read_bytes()
    login = page.locator('[name=login]')
    pick = page.locator('[name=loginArt]')
    screen = page.locator('#crimson-core-login-preview')
    caption = page.locator('#crimson-core-login-caption')
    save = page.locator('button[value=save]')
    discard = page.locator('#crimson-core-settings button[type=reset]')
    style = tmp / 'plugins/dynamix/styles/default-cases.css'
    expect(page.locator('#crimson-core-settings iframe')).to_have_count(0)
    expect(page.locator('.cc-monitor')).to_be_visible()
    expect(page.locator('.crimson-core-actions')).to_be_visible()
    expect(save).to_be_disabled()
    expect(login).to_be_checked()
    expect(pick).to_have_value('relay')
    expect(page.locator('#cc-view')).to_have_value('Login')
    expect(screen).to_have_attribute('data-scene', 'relay')
    expect(screen.locator('.cc-screen #login')).to_be_visible()
    assert screen.locator('.cc-screen').evaluate(
        "s=>getComputedStyle(s,'::before').backgroundImage.includes('data:image/svg+xml')")
    expect(screen.locator('form,input')).to_have_count(0)
    expect(caption).to_have_text('Sample login screen')
    page.locator('#crimson-core-login-expand').click()
    expect(page.locator('#crimson-core-login-dialog')).to_be_visible()
    page.keyboard.press('Escape')
    dialog = gallery(page, 'login', 'loginArt')
    dialog.locator('[data-choice=orbit]+a').click()
    expect(dialog.locator('.cc-screen')).to_have_attribute('data-art-key', 'orbit')
    dialog.get_by_label('Use on login screen').click()
    expect(screen).to_have_attribute('data-scene', 'orbit')
    open_section(page, 'overview')
    open_section(page, 'login')
    expect(pick).to_have_value('orbit')
    discard.click()
    expect(pick).to_have_value('relay')
    expect(save).to_be_disabled()
    pick.select_option('orbit')
    expect(page.locator('[name=loginSchedule]')).to_be_checked()
    page.locator('[name=loginSchedule]').uncheck()
    page.set_viewport_size(dict(width=360, height=810))
    no_overflow(page)
    start = len(requests)
    save_login(page)
    assert not any(r.endswith(SAVE) for r in requests[start:])
    assert config.read_bytes() == before
    assert json.loads(login_config.read_text())['loginArt'] == 'orbit'
    assert json.loads(login_config.read_text())['schedule'] == 'off'
    assert '/* crimson-core-login:login:start */' in style.read_text()
    assert not (tmp / 'flash' / CORE / 'login.cron').exists()
    page.set_viewport_size(dict(width=1500, height=925))
    open_section(page, 'login')
    expect(screen).to_have_attribute('data-scene', 'orbit')

    # Neither WebGUI imports nor saved looks may take over Login.
    open_section(page, 'profiles')
    with page.expect_download() as download:
        page.locator('#cc-export').click()
    item = json.loads(download.value.path().read_text())
    assert_webgui_only(item['values'])
    item['values'].update(palette='emerald', loginArt='dial', loginLayout='center')
    page.locator('#cc-file').set_input_files(dict(name='prior.json', mimeType='application/json',
                                                buffer=json.dumps(item).encode()))
    expect(page.locator('[name=palette][value=emerald]')).to_be_checked()
    expect(pick).to_have_value('orbit')
    expect(page.locator('[name=rotateLogin]')).not_to_be_checked()
    discard.click()

    # The active holiday comes from Core, even if Login's local defaults
    # say otherwise. Both unsaved changes and the saved CSS must agree.
    open_section(page, 'login')
    page.locator('[name=loginLayout]').select_option('right')
    open_section(page, 'holidays')
    page.locator('[name=holidays]').check()
    page.locator('[data-cc-event=christmas] [data-cc-holiday-action=preview]').click()
    page.locator('[data-cc-hp=login]').click()
    expect(page.locator('.cc-hp-card')).to_be_visible()
    open_section(page, 'login')
    expect(screen).to_have_attribute('data-scene', 'holiday-newyear')
    expect(caption).to_contain_text('Holiday artwork is active today')
    expect(pick).to_be_disabled()
    expect(pick).to_have_value('orbit')
    with page.expect_response(lambda r: r.url.endswith(SAVE)) as core_response:
        save_login(page)
    assert core_response.value.status == 200
    saved = json.loads(config.read_text())
    assert_webgui_only(saved)
    assert saved['holidays']
    prefs = json.loads(login_config.read_text())
    assert prefs['loginArt'] == 'orbit' and prefs['loginLayout'] == 'right'
    assert not prefs['holidays']
    images = re.findall(r'data:image/svg\+xml;base64,([a-zA-Z0-9+/=]+)', style.read_text())
    assert any(b'New Year' in b64decode(data) for data in images)
    open_section(page, 'login')
    expect(screen).to_have_attribute('data-scene', 'holiday-newyear')

    before = login_config.read_bytes()
    open_section(page, 'holidays')
    page.locator('[name=holidays]').uncheck()
    with page.expect_response(lambda r: r.url.endswith(LOGIN_SAVE)) as sync:
        submit(page, 'save')
    assert sync.value.status == 200
    assert login_config.read_bytes() == before
    assert '/* crimson-core-login:login:start */' in style.read_text()
    images = re.findall(r'data:image/svg\+xml;base64,([a-zA-Z0-9+/=]+)', style.read_text())
    assert images and all(b'New Year' not in b64decode(data) for data in images)
    open_section(page, 'login')
    expect(screen).to_have_attribute('data-scene', 'orbit')
    expect(pick).to_be_enabled()
    upload = page.locator('.cc-upload[data-slot=login]')
    if not upload.evaluate('el=>el.open'):
        upload.locator('summary').click()
    upload.locator('input[type=file]').set_input_files(ROOT / 'src/crimson-core.png')
    with page.expect_response(lambda r: r.url.endswith(LOGIN_SAVE)) as response:
        upload.locator('[data-upload]').click()
    assert response.value.status == 200
    expect(screen).to_have_attribute('data-scene', 'upload')
    save_login(page)
    open_section(page, 'login')
    expect(screen).to_have_attribute('data-scene', 'upload')
    assert (login_config.parent / 'login.image').is_file()
    assert not (config.parent / 'login.image').exists()
    assert not any('/crimson-core-login/panel.php' in r for r in requests)

    # The first write can succeed even when the second request never arrives.
    # Preserve the Login draft and retry without clobbering Core's new revision.
    before = login_config.read_bytes()
    page.locator('[name=loginStyle]').select_option('terminal')
    open_section(page, 'holidays')
    page.locator('[name=holidays]').check()
    page.route('**' + LOGIN_SAVE, lambda route: route.abort(), times=1)
    with page.expect_response(lambda r: r.url.endswith(SAVE)) as response:
        save.click()
    assert response.value.status == 200
    expect(page.locator('#crimson-core-feedback[data-error=true]')).to_contain_text('Crimson Core Login')
    expect(save).to_be_enabled()
    assert json.loads(config.read_text())['holidays']
    assert login_config.read_bytes() == before
    start = len(requests)
    save_login(page)
    assert not any(r.endswith(SAVE) for r in requests[start:])
    assert json.loads(login_config.read_text())['loginStyle'] == 'terminal'

    # Discard after a partial commit must restore the newly saved swatch and
    # its unnamed hex field together, and keep Login's last committed layout.
    open_section(page, 'login')
    page.locator('[name=loginLayout]').select_option('center')
    page.evaluate("document.querySelector('#crimson-core-settings').crimsonCoreEditor.apply({custom:'#001122'})")
    page.route('**' + LOGIN_SAVE, lambda route: route.abort(), times=1)
    save.click()
    expect(page.locator('#crimson-core-feedback[data-error=true]')).to_contain_text('Crimson Core Login')
    assert json.loads(config.read_text())['custom'] == '#001122'
    discard.click()
    expect(save).to_be_disabled()
    expect(page.locator('[name=custom]')).to_have_value('#001122')
    expect(page.locator('[name=custom]+input')).to_have_value('#001122')
    expect(page.locator('[name=loginLayout]')).to_have_value('right')

    # Installed and enabled are different conditions. Turning off styling
    # after sign-in must not erase the companion's independent holiday.
    open_section(page, 'overview')
    page.locator('[name=enabled]').uncheck()
    submit(page, 'save')
    open_section(page, 'login')
    assert page.locator('html').get_attribute('data-crimson-core') is None
    expect(login).to_be_checked()
    expect(screen).to_have_attribute('data-scene', 'holiday-newyear')

    # Restore affects the companion only. A stale checked switch would
    # silently enable it again on a later update.
    before = config.read_bytes()
    with page.expect_navigation(wait_until='load'):
        page.locator('[data-cc-login-action=restore]').click()
    expect(login).not_to_be_checked()
    assert config.read_bytes() == before
    assert style.read_text() == '/* case styles */\n'


def check(browser, channel):
    with host() as (origin, tmp):
        (tmp / 'plugins' / CORE).rename(tmp / 'fixture-original')
        live = deploy(tmp, CORE, channel)
        # Test the distributed bytes, including deferred modules. The offline
        # demo still includes both preview systems in its source fixtures.
        for script in live.glob('*.js'):
            code = script.read_bytes()
            for old in (b'login-preview.js', b'assets/login-', b'login.css', b'login-sync.php', b'repair-login'):
                assert old not in code, (script.name, old)
        config = tmp / 'flash' / CORE / 'settings.json'
        config.write_text(json.dumps(fresh_defaults() | dict(holidays=False,loginArt='orbit')))
        page = browser.new_page(viewport=dict(width=1500, height=925))
        page.set_default_timeout(6000)
        errors, requests = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda request: requests.append(request.url))
        page.on('response', lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)
        page.goto(origin + SETTINGS)
        open_section(page, 'login')
        no_overflow(page)
        expect(page.locator('.cc-companion-title')).to_contain_text('Not installed')
        expect(page.locator('.cc-companion')).to_contain_text('Community Applications requires')
        info = page.locator('.cc-companion')
        features = info.locator('.cc-login-features strong')
        expect(features).to_have_text([
            f"{len(list((ROOT / 'src/assets').glob('login-*.svg')))} animated scenes",
            f"{len(list((ROOT / 'src/assets/login-holidays').glob('*.svg')))} holiday scenes"])
        expect(info.locator('ol li')).to_have_count(2)
        expect(info.locator('details small').first).not_to_be_visible()
        requirement = page.get_by_role('link', name='Read the CA requirement')
        expect(requirement).to_be_visible()
        expect(requirement).to_have_attribute('href', 'https://github.com/alexphillips-dev/Crimson-Core/issues/11#issuecomment-8273817030')
        expect(requirement).to_have_attribute('target', '_blank')
        expect(requirement).to_have_attribute('rel', 'noopener noreferrer')
        expect(page.locator('[name^=login], [name=rotateLogin], [data-slot=login], [data-repair-login], '
                            '#cc-view option[value=Login], #cc-companion-panel')).to_have_count(0)
        address = page.locator('#cc-companion-url')
        url = 'https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/' + channel + '/crimson-core-login.plg'
        expect(address).to_have_value(url)
        assert address.evaluate('e=>e.readOnly')
        expect(page.locator('.cc-companion-actions a')).to_have_attribute('href', '/Plugins/PluginInstall')
        page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:undefined})")
        page.locator('#cc-copy-companion').click()
        expect(page.locator('#cc-copy-result')).to_contain_text('selected')
        assert address.evaluate('e=>e.value.slice(e.selectionStart,e.selectionEnd)') == url
        page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async v=>{window.ccCopied=v}}})")
        page.locator('#cc-copy-companion').click()
        expect(page.locator('#cc-copy-result')).to_contain_text('copied')
        assert page.evaluate('window.ccCopied') == url
        page.set_viewport_size(dict(width=360, height=810))
        info.locator('summary').press('Enter')
        expect(info.locator('details small').first).to_be_visible()
        expect(info.locator('details')).to_contain_text('private window')
        expect(info.locator('details')).to_contain_text('Restore native login')
        no_overflow(page)
        expect(page.locator('button[value=save]')).to_be_disabled()
        page.set_viewport_size(dict(width=1500, height=925))
        open_section(page, 'profiles')
        # Simulate a slow filesystem read that finishes after a newer import.
        page.evaluate("""() => {
          const read = File.prototype.text;
          File.prototype.text = function () {
            if (this.name !== 'slow.json') return read.call(this);
            return new Promise(resolve => window.finishImport = async () => resolve(await read.call(this)));
          };
        }""")
        slow = dict(format='crimson-core', version=1, values=dict(palette='violet'))
        page.locator('#cc-file').set_input_files(dict(name='slow.json', mimeType='application/json',
                                                    buffer=json.dumps(slow).encode()))
        old = dict(format='crimson-core', version=1, values=dict(loginArt='upload', loginRate='15', palette='rose'))
        page.locator('#cc-file').set_input_files(dict(name='old.json', mimeType='application/json',
                                                    buffer=json.dumps(old).encode()))
        expect(page.locator('[name=palette][value=rose]')).to_be_checked()
        page.evaluate('window.finishImport()')
        expect(page.locator('[name=palette][value=rose]')).to_be_checked()
        page.locator('#cc-name').fill('WebGUI')
        page.locator('#cc-capture').click()
        expect(page.locator('#cc-saved')).to_contain_text('WebGUI')
        submit(page, 'save')
        assert json.loads(config.read_text())['palette'] == 'rose'
        check_core_previews(page)
        open_section(page, 'advanced')
        expect(page.locator('#cc-section-advanced')).not_to_contain_text('Login schedule file')
        assert not [r for r in requests if 'login' in r or not r.startswith(origin)], requests
        assert not errors, errors
        # A damaged or incomplete companion must never activate the editor.
        # Cover matching and mixed channels without changing the WebGUI link.
        companion_channel = 'dev' if channel == 'main' else channel
        live_login = deploy(tmp, LOGIN, companion_channel)
        assert not list(live_login.glob('*.page'))
        login_config = tmp / 'flash' / LOGIN / 'settings.json'
        imported = dict(id='0abc123456789def', name='Prior design', values=dict(loginArt='tower'))
        login_config.write_text(json.dumps(fresh_defaults() | dict(loginArt='relay', holidays=False,
            profiles=json.dumps([imported]), schedule='time', dayProfile=imported['id'])))
        for missing in (live_login / '.crimson-core-login', login_config):
            missing.rename(tmp / 'pending')
            page.reload()
            open_section(page, 'login')
            expect(page.locator('.cc-companion-title')).to_contain_text('Repair needed')
            expect(info.locator('.cc-login-features, details')).to_have_count(0)
            expect(page.locator('[name=login], #cc-companion-panel')).to_have_count(0)
            (tmp / 'pending').rename(missing)
        open_section(page, 'overview')
        page.reload()
        expect(page.locator('#cc-companion-panel')).to_have_count(0)
        assert not [r for r in requests if 'login-preview.js' in r or 'assets/login-' in r]
        page.goto(origin + SETTINGS + '?section=login')
        expect(page.locator('[data-cc-section=login]')).to_be_visible()
        assert 'section=' not in page.url
        expect(requirement).to_have_count(0)
        warning = page.get_by_text('Your companion and WebGUI theme use different update channels.')
        expect(warning).to_have_count(int(companion_channel != channel))
        check_native(page, tmp, config, login_config, requests)
        # An interrupted extension must leave the independent WebGUI tools
        # usable, including their deferred gallery and holiday preview.
        if channel == 'dev':
            for script in ('native.js', 'login-motion.js'):
                # Firefox and WebKit retry failed speculative script fetches.
                # Keep this dependency unavailable for the entire navigation.
                pattern = '**/crimson-core-login/' + script + '*'
                page.route(pattern, lambda route: route.abort())
                page.goto(origin + SETTINGS + '?section=login')
                page.unroute(pattern)
                expect(page.locator('[name=login], #cc-login-monitor')).to_have_count(0)
                open_section(page, 'holidays')
                page.locator('[name=holidays]').uncheck()
                check_core_previews(page)
        # Only Core changed. A failed sync must refresh the WebGUI with its
        # saved state and either show the warning or detect a removed Login.
        page.goto(origin + SETTINGS + '?section=overview')
        for removed in (False, True):
            open_section(page, 'overview')
            enabled = page.locator('[name=enabled]')
            enabled.set_checked(not removed)
            if removed:
                live_login.rename(tmp / 'removed-companion')
            page.route('**' + LOGIN_SAVE, lambda route: route.abort(), times=1)
            with page.expect_navigation(wait_until='load'):
                page.locator('button[value=save]').click()
            assert json.loads(config.read_text())['enabled'] == (not removed)
            expect(page.get_by_text('The last login theme sync failed.')).to_have_count(int(not removed))
        open_section(page, 'login')
        expect(address).to_have_value(url)
        expect(page.locator('[name=login], #cc-login-monitor')).to_have_count(0)
        assert not errors, errors
        page.close()
        print('PASS  Packaged Core, native Login controls, holiday sync and separate storage', channel)


if __name__ == '__main__':
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv('CRIMSON_CORE_CHROMIUM'))
        for channel in ('dev', 'main'):
            check(browser, channel)
        browser.close()
        for engine in (playwright.firefox, playwright.webkit):
            with engine.launch() as browser:
                check(browser, 'dev')
