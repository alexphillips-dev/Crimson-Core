"""Exercise both packaged settings pages together and WebGUI without Login."""
from hashlib import sha256
from io import BytesIO
import json
import os
import sys
import tarfile

from playwright.sync_api import expect, sync_playwright

from artwork_gallery import gallery
from browser import ROOT, SETTINGS, host, open_section, no_overflow, submit, fresh_defaults

sys.path.insert(0, str(ROOT / 'scripts'))
from build import CORE, LOGIN, source_tar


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
    for name in ['lib/Recovery.php', 'lib/Conflicts.php', 'lib/Companions.php', 'lib/Uploads.php', 'lib/Login.php', 'panel.php', 'save.php']:
        file = live / name
        if not file.exists():
            continue
        data = file.read_text()
        for old, new in [('/boot/config/plugins/' + plugin, config),
                         ('/var/log/plugins', tmp / 'registry'),
                         ('/var/local/emhttp/var.ini', tmp / 'var.ini')]:
            data = data.replace(old, new.as_posix())
        file.write_bytes(data.encode())
        entries[name] = sha256(file.read_bytes()).hexdigest()
    inventory.write_bytes(json.dumps(entries, separators=(',', ':')).encode())
    index.write_bytes(index.read_bytes().replace(old_hash.encode(), sha256(inventory.read_bytes()).hexdigest().encode()))
    (live / ('.' + plugin)).write_text('Crimson Core Login\n' if plugin == LOGIN else 'Crimson Core\n')
    return live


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
        no_overflow(page)
        page.set_viewport_size(dict(width=1500, height=925))
        open_section(page, 'profiles')
        old = dict(format='crimson-core', version=1, values=dict(loginArt='upload', loginRate='15', palette='rose'))
        page.locator('#cc-file').set_input_files(dict(name='old.json', mimeType='application/json',
                                                    buffer=json.dumps(old).encode()))
        expect(page.locator('[name=palette][value=rose]')).to_be_checked()
        page.locator('#cc-name').fill('WebGUI')
        page.locator('#cc-capture').click()
        expect(page.locator('#cc-saved')).to_contain_text('WebGUI')
        submit(page, 'save')
        assert json.loads(config.read_text())['palette'] == 'rose'
        dialog = gallery(page, 'header', 'art')
        dialog.locator('[data-choice=relay]+a').click()
        expect(dialog.locator('.cc-art-landscape')).to_be_visible()
        expect(dialog.locator('.cc-art-screen')).to_have_count(0)
        dialog.locator('#cc-gallery-close').click()
        open_section(page, 'holidays')
        page.locator('[data-cc-event=christmas] [data-cc-holiday-action=preview]').click()
        expect(page.locator('.cc-hp-dashboard')).to_be_visible()
        expect(page.locator('[data-cc-hp=login]')).to_have_count(0)
        open_section(page, 'advanced')
        expect(page.locator('#cc-section-advanced')).not_to_contain_text('Login schedule file')
        assert not [r for r in requests if 'login' in r or not r.startswith(origin)], requests
        assert not errors, errors
        # A damaged or incomplete companion must never mount an iframe.
        # Cover matching and mixed channels without changing the WebGUI link.
        companion_channel = 'dev' if channel == 'main' else channel
        live_login = deploy(tmp, LOGIN, companion_channel)
        login_config = tmp / 'flash' / LOGIN / 'settings.json'
        login_config.write_text(json.dumps(fresh_defaults() | dict(loginArt='relay', holidays=False)))
        before = config.read_bytes()
        marker = live_login / '.crimson-core-login'
        marker.rename(live_login / 'pending')
        page.reload()
        open_section(page, 'login')
        expect(page.locator('.cc-companion-title')).to_contain_text('Repair needed')
        expect(page.locator('#cc-companion-panel')).to_have_count(0)
        open_section(page, 'overview')
        (live_login / 'pending').rename(marker)
        page.reload()
        expect(page.locator('#cc-companion-panel')).to_have_count(1)
        assert not [r for r in requests if '/crimson-core-login/' in r]
        open_section(page, 'login')
        expect(page.locator('.cc-companion-title')).to_contain_text('Installed')
        expect(requirement).to_have_count(0)
        warning = page.get_by_text('Your companion and WebGUI theme use different update channels.')
        expect(warning).to_have_count(int(companion_channel != channel))
        frame = page.frame_locator('#cc-companion-panel')
        expect(frame.locator('[name=login]')).to_be_visible()
        expect(page.locator('.cc-monitor')).to_be_hidden()
        expect(page.locator('.crimson-core-actions')).to_be_hidden()
        expect(frame.locator('[name=palette]')).to_have_count(0)
        expect(frame.locator('#caption')).to_have_text('Lunar relay')
        frame.locator('[name=loginArt]').select_option('orbit')
        expect(frame.locator('#caption')).to_have_text('Deep orbit')
        open_section(page, 'overview')
        expect(page.locator('.cc-monitor')).to_be_visible()
        expect(page.locator('.crimson-core-actions')).to_be_visible()
        open_section(page, 'login')
        expect(frame.locator('[name=loginArt]')).to_have_value('orbit')
        assert len([r for r in requests if r.endswith('/crimson-core-login/panel.php')]) == 1
        page.set_viewport_size(dict(width=360, height=810))
        no_overflow(page)
        with page.expect_response(lambda r: r.url.endswith('/crimson-core-login/panel.php')) as response:
            frame.locator('#save').click()
        assert response.value.status == 200
        expect(frame.locator('#caption')).to_have_text('Deep orbit')
        assert config.read_bytes() == before
        assert json.loads(login_config.read_text())['loginArt'] == 'orbit'
        assert '/* crimson-core-login:login:start */' in (tmp/'plugins/dynamix/styles/default-cases.css').read_text()
        assert not (tmp / 'flash' / CORE / 'login.cron').exists()
        live_login.rename(tmp / 'removed-companion')
        page.reload()
        open_section(page, 'login')
        expect(address).to_have_value(url)
        assert not errors, errors
        page.close()
        print('PASS  Core settings and independent Login panel', channel)


if __name__ == '__main__':
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv('CRIMSON_CORE_CHROMIUM'))
        for channel in ('dev', 'main'):
            check(browser, channel)
        browser.close()
