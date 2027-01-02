"""Disposable packaged companion. Never contacts a server or submits a login."""
from contextlib import contextmanager
from pathlib import Path
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import expect, sync_playwright

from login_ui import SAMPLE

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build import REQUIRED, release_info
from distribution import LOGIN, assemble

URL = '/plugins/crimson-core-login/'
STYLE = '/* other styles */\n'
MARK = '/* crimson-core-login:login:start */'


def php(folder, code):
    return subprocess.check_output(['php', '-d', 'display_errors=1', '-r',
        r'namespace CrimsonCore; require "lib/Theme.php"; require "lib/Companion.php"; ' + code],
        cwd=folder, text=True)


def migrate(folder, core, cfg):
    subprocess.run(['php', folder/'migrate.php', core, cfg], check=True)


def fixture(tmp):
    login = tmp / 'plugins' / LOGIN
    cfg = tmp / 'flash' / LOGIN
    cfg.parent.mkdir()
    # Use the same file selection, transforms and inventory as the installer.
    package = assemble(ROOT, REQUIRED, LOGIN)
    for name, data in package.items():
        target = login / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (login / 'release.json').write_bytes(release_info(ROOT, 'dev'))
    assert php(login, "echo loadHealth() && !inventoryIssues() ? 'ok' : 'error';") == 'ok'
    assert (login / 'CrimsonCoreLogin.page').read_text().count(URL+'panel.php') == 1
    assert not (login / 'CrimsonCoreHook.page').exists()
    for rel, old, new in (
            ('lib/Recovery.php', '/boot/config/plugins/crimson-core-login', cfg),
            ('lib/Conflicts.php', '/var/log/plugins', tmp/'registry'),
            ('lib/Login.php', '/var/log/plugins', tmp/'registry'),
            ('panel.php', '/var/local/emhttp/var.ini', tmp/'var.ini'),
            ('save.php', '/var/local/emhttp/var.ini', tmp/'var.ini'),
            ('lib/Uploads.php', '/var/local/emhttp/var.ini', tmp/'var.ini')):
        path = login / rel
        text = path.read_text()
        assert old in text, rel
        path.write_text(text.replace(old, str(new)))
    (tmp / 'var.ini').write_text('csrf_token="fixture-only"\nsafeMode="no"\n')
    host = tmp / 'plugins/dynamix'
    (host/'include').mkdir(parents=True)
    (host/'styles').mkdir()
    (host/'include/.login.php').write_text('/webGui/styles/default-cases.css\n' + SAMPLE)
    (host/'styles/default-cases.css').write_text(STYLE)
    (tmp/'sess_fixture').write_text('unraid_user|s:7:"fixture";unraid_login|i:1800000000;')
    (tmp/'settings.html').write_text((login/'CrimsonCoreLogin.page').read_text().split('\n---\n', 1)[1])
    return login, cfg, host


@contextmanager
def server(tmp):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    prepend = tmp / 'prepend.php'
    if plugins := os.getenv('CRIMSON_CORE_WEBGUI_PLUGINS'):
        # Exercise Unraid's actual setup, strict cookie naming, token check
        # and field removal. Redirect paths and avoid writing to syslog.
        native = (Path(plugins)/'dynamix/include/local_prepend.php').read_text()
        assert "unset($_POST['csrf_token'])" in native
        native = native.replace("chdir('/usr/local/emhttp');", "chdir(__DIR__);")
        native = native.replace("exec('logger", "// exec('logger")
        native = native.replace("parse_ini_file('state/var.ini')", "parse_ini_file('var.ini')")
        prepend.write_text(native)
    else:
        prepend.write_text("""<?php
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (($_POST['csrf_token'] ?? '') !== 'fixture-only') { http_response_code(403); exit; }
    unset($_POST['csrf_token']);
}
""")
    with (tmp/'logs').open('w') as log:
        proc = subprocess.Popen(['php', '-d', 'display_errors=0', '-d', 'log_errors=1',
            '-d', 'short_open_tag=1', '-d', 'auto_prepend_file='+str(prepend),
            '-d', 'session.save_path='+str(tmp), '-S', f'127.0.0.1:{port}'], cwd=tmp, stdout=log, stderr=log)
        try:
            for _ in range(100):
                with socket.socket() as sock:
                    if sock.connect_ex(('127.0.0.1', port)) == 0:
                        break
                    time.sleep(.05)
            assert proc.poll() is None
            yield f'http://127.0.0.1:{port}'
        finally:
            proc.terminate()
            proc.wait(timeout=5)


def migrations(tmp, login, cfg, old):
    legacy = tmp/'legacy'/'crimson-core'
    legacy.mkdir(parents=True)
    target = legacy.parent/LOGIN
    image = (ROOT/'src/crimson-core.png').read_bytes()
    (legacy/'login.image').write_bytes(image)
    # The original is retained after editing Core-only settings.
    current = {k: v for k, v in old.items() if not k.startswith('login') and k != 'rotateLogin'}
    (legacy/'settings.json').write_text(json.dumps(current))
    saved = dict(old, loginArt='upload', loginDim=49, loginStyle='terminal', art='upload',
                 ambient='upload', font='font1', clockDay='08:00', clockNight='20:00',
                 schedule='time', dayProfile='beefbeefbeefbeef',
                 profiles=json.dumps([dict(id='beefbeefbeefbeef', name='Day',
                     values=dict(loginArt='relay', font='font2', loginDim=22))]))
    backup = legacy/'settings.combined.json'
    backup.write_text(json.dumps(saved))
    migrate(login, legacy, target)
    imported = json.loads((target/'settings.json').read_text())
    assert imported['loginArt'] == 'upload' and imported['loginStyle'] == 'terminal'
    assert imported['loginDim'] == 49 and imported['enabled']
    assert imported['font'] != 'font1' and imported['art'] != 'upload'
    assert (target/'login.image').read_bytes() == image == (legacy/'login.image').read_bytes()
    assert json.loads(backup.read_text()) == saved
    assert php(login, f"echo companionTheme(readConfig('{target}')[0], '{target}', "
                      r"new \DateTimeImmutable('2030-01-02 12:00'))['loginArt'];") == 'relay'
    # Reinstallation never overrides a previously migrated custom login.
    backup.write_text(json.dumps(dict(old, login=False)))
    migrate(login, legacy, target)
    assert json.loads((target/'settings.json').read_text()) == imported
    disabled = target.parent/'disabled'
    migrate(login, legacy, disabled)
    assert json.loads((disabled/'settings.json').read_text())['login'] is False
    (legacy/'settings.json').write_text(json.dumps(saved))
    (legacy/'login.image').unlink()
    (legacy/'login.image').symlink_to(ROOT/'src/crimson-core.png')
    missing = target.parent/'missing'
    migrate(login, legacy, missing)
    assert json.loads((missing/'settings.json').read_text())['enabled'] is False
    assert not (missing/'login.image').exists()
    migrate(login, cfg.parent/'crimson-core', cfg)
    assert json.loads((cfg/'settings.json').read_text())['enabled']


def exercise(tmp, login, cfg, host, old):
    settings = cfg/'settings.json'
    style = host/'styles/default-cases.css'
    job = cfg/'login.cron'
    with server(tmp) as base, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv('CRIMSON_CORE_CHROMIUM'), args=['--disable-gpu'])
        ctx = browser.new_context(base_url=base)
        api = ctx.request
        assert api.get(URL+'panel.php').status == 403
        assert api.post(URL+'save.php').status == 403
        cookie = 'PHPSESSID'
        if os.getenv('CRIMSON_CORE_WEBGUI_PLUGINS'):
            cookie = 'unraid_' + hashlib.md5(b'127.0.0.1', usedforsecurity=False).hexdigest()
        ctx.add_cookies([dict(name=cookie,value='fixture',url=base,sameSite='Strict',httpOnly=True)])
        basic = {'csrf_token':'fixture-only', 'crimson_core_login_csrf':'fixture-only'}
        def post(action, **extra):
            return api.post(URL+'save.php', form=basic | dict(action=action) | extra)
        assert api.get(URL+'save.php').status == 405
        assert post('restore', csrf_token='incorrect').status == 403
        assert post('restore', crimson_core_login_csrf='incorrect').status == 403
        assert post('upload', slot='header', clear='yes').status == 422
        assert post('save', settings='{"login":true,"art":"upload"}').status == 422
        assert post('repair').status == 200
        assert MARK in style.read_text() and '/crimson-core-login/login-sync.php' in job.read_text()
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto('/settings.html')
        embedded = page.frame_locator('iframe')
        expect(embedded.locator('#caption')).to_have_text('Signal lake')
        embedded.locator('#repair').click()
        expect(embedded.locator('#status')).to_have_text('Login styling refreshed.')
        page.goto(URL+'panel.php')
        expect(page.locator('#caption')).to_have_text('Signal lake')
        initial = page.locator('#editor').get_attribute('data-revision')
        page.locator('[name=loginArt]').select_option('orbit')
        expect(page.locator('#editor')).to_have_attribute('data-dirty', 'true')
        expect(page.locator('#caption')).to_have_text('Deep orbit')
        for width in (280, 390, 760, 1250):
            page.set_viewport_size({'width':width, 'height':720})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        for label, width in [('Phone',390),('Ultrawide',2560),('Desktop',1440)]:
            page.get_by_role('button', name=label, exact=True).click()
            assert page.locator('#canvas iframe').evaluate('frame => frame.contentWindow.innerWidth') == width
        page.locator('#art-only').click()
        expect(page.frame_locator('#canvas iframe').locator('#login')).to_have_count(0)
        expect(page.frame_locator('#canvas iframe').locator('.cc-planes')).to_have_count(1)
        page.locator('#art-only').click()
        page.locator('#browse').click()
        expect(page.locator('#gallery .poster')).to_have_count(16)
        expect(page.locator('#gallery canvas').first).to_be_visible()
        page.locator('#group').select_option('Space')
        expect(page.locator('#gallery .poster:visible')).to_have_count(4)
        page.get_by_role('button', name='Favorite Deep orbit', exact=True).click()
        page.locator('#group').select_option('favorites')
        expect(page.locator('#gallery .poster:visible')).to_have_count(1)
        page.locator('#gallery .poster:visible').click()
        expect(page.locator('#gallery')).not_to_be_visible()
        page.locator('#expand').click()
        sample = page.frame_locator('dialog iframe')
        expect(sample.locator('#login')).to_be_visible()
        assert not sample.locator('input,form').count()
        assert 'data:image/svg+xml' in sample.locator('body').evaluate(
            "el=>getComputedStyle(el,'::before').backgroundImage")
        page.locator('#close').click()
        page.locator('[name=loginStyle]').select_option('terminal')
        page.locator('[name=loginLayout]').select_option('right')
        with page.expect_navigation():
            page.locator('#save').click()
        assert '--cc-dim:' in style.read_text() and '--cc-edge:5px' in style.read_text()
        assert json.loads(settings.read_text())['loginArt'] == 'orbit'
        assert post('save', settings='{"login":true}', revision=initial).status == 409
        page.locator('#file').set_input_files(ROOT/'src/crimson-core.png')
        page.locator('#upload').click()
        expect(page.locator('#caption')).to_have_text('Uploaded login background')
        with page.expect_navigation():
            page.locator('#save').click()
        assert 'data:image/png;base64' in style.read_text()
        page.locator('#remove').click()
        expect(page.locator('#status')).to_contain_text('in use')
        page.locator('[name=loginArt]').select_option('relay')
        with page.expect_navigation():
            page.locator('#save').click()
        page.locator('#remove').click()
        expect(page.locator('#status')).to_contain_text('removed')
        assert not (cfg/'login.image').exists()
        # Installing Core makes the saved calendar and rotation available. A
        # preview date never commits that date, changes the CSS or writes Core.
        core = cfg.parent/'crimson-core'
        core.mkdir()
        installed = login.parent / 'crimson-core'
        installed.mkdir()
        marker = installed/'.crimson-core'
        marker.write_text('Crimson Core\n')
        current = {k: v for k, v in old.items() if not k.startswith('login') and k != 'rotateLogin'}
        current.update(holidays=True, palette='violet', region='us', rotation='hour', rotationList='tower')
        coreFile = core/'settings.json'
        coreFile.write_text(json.dumps(current))
        old_css = style.read_bytes()
        page.reload()
        page.locator('#mode').select_option('date')
        page.locator('#date').fill('2030-12-25')
        expect(page.locator('#caption')).to_contain_text('Christmas')
        assert style.read_bytes() == old_css
        page.locator('#date').fill('2030-08-09')
        page.locator('[name=rotateLogin]').check()
        expect(page.locator('#caption')).to_have_text('Signal lake')
        with page.expect_navigation():
            page.locator('#save').click()
        assert json.loads(coreFile.read_text()) == current
        # A downgrade to the old combined build must pause this worker.
        legacy_worker = installed/'login-sync.php'
        legacy_worker.touch()
        assert post('repair').json()['state'] == 'paused'
        assert style.read_text() == STYLE and job.is_file()
        legacy_worker.unlink()
        assert post('repair').json()['state'] == 'active'
        # Missing companion logic cannot silently render stale local colors.
        helper = login/'lib/Companion.php'
        helper.rename(login/'lib/saved.php')
        tick = subprocess.run(['php', login/'login-sync.php', cfg], capture_output=True)
        assert tick.returncode != 0 and style.read_text() == STYLE and job.is_file()
        (login/'lib/saved.php').rename(helper)
        assert post('repair').json()['state'] == 'active'
        marker.unlink()
        assert php(login, r"echo companionTheme(readConfig()[0], DIRECTORY, new \DateTimeImmutable())['loginArt'];") == 'relay'
        # A malformed template removes our style and retains retry. Recovery
        # stays available even if the renderer is damaged.
        template = host/'include/.login.php'
        native = template.read_bytes()
        template.write_text('changed native layout')
        assert post('repair').status == 503 and style.read_text() == STYLE and job.is_file()
        template.write_bytes(native)
        assert post('repair').status == 200 and MARK in style.read_text()
        page.reload()
        with page.expect_navigation():
            page.locator('footer form button').click()
        assert not job.exists() and style.read_text() == STYLE
        assert not json.loads(settings.read_text())['enabled']
        page.locator('[name=login]').check()
        with page.expect_navigation():
            page.locator('#save').click()
        assert job.exists() and MARK in style.read_text()
        (login/'lib/Login.php').rename(login/'lib/damaged.php')
        assert post('restore').status == 200 and not job.exists() and style.read_text() == STYLE
        (login/'lib/damaged.php').rename(login/'lib/Login.php')
        page.reload()
        page.locator('[name=login]').check()
        with page.expect_navigation():
            page.locator('#save').click()
        assert job.exists() and MARK in style.read_text()
        (login/'lib/Theme.php').rename(login/'lib/broken.php')
        assert post('restore').status == 200 and not job.exists() and style.read_text() == STYLE
        assert not errors, errors
        browser.close()
    logs = (tmp/'logs').read_text()
    assert not [s for s in logs.splitlines() if 'PHP Warning' in s or 'PHP Fatal' in s], logs[-1500:]


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='cc-login-split-') as d:
        tmp = Path(d)
        login, cfg, host = fixture(tmp)
        old = json.loads(php(login, 'echo json_encode(DEFAULTS);'))
        migrations(tmp, login, cfg, old)
        exercise(tmp, login, cfg, host, old)
        print('PASS  standalone companion, legacy imports, Core follow, login preview, CSRF, upload and native recovery')
