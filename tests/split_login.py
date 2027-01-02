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
from distribution import CORE, LOGIN, assemble

URL = '/plugins/crimson-core-login/'
STYLE = '/* other styles */\n'
MARK = '/* crimson-core-login:login:start */'


def php(folder, code):
    return subprocess.check_output(['php', '-d', 'display_errors=1', '-r',
        r'namespace CrimsonCoreLogin; require "lib/Theme.php"; require "lib/Companion.php"; ' + code],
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
    assert not list(login.glob('*.page'))
    scheduler = tmp/'update_cron'
    scheduler.write_text('#!/bin/sh\nexit 0\n')
    scheduler.chmod(0o700)
    for rel, old, new in (
            ('lib/Recovery.php', '/boot/config/plugins/crimson-core-login', cfg),
            ('lib/LoginRecovery.php', "'/boot/config/plugins/crimson-core-login'", f"'{cfg}'"),
            ('lib/LoginRecovery.php', '/usr/local/sbin/update_cron', scheduler),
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
    assert php(login, f"echo effectiveTheme(readConfig('{target}')[0], '{target}', "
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


def exercise(tmp, login, cfg, host):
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
        def revision():
            return php(login, 'echo configRevision(...readConfig());')
        def save(**values):
            return post('save', revision=revision(), settings=json.dumps(dict(login=True) | values))
        def tick():
            subprocess.run(['php', login/'login-sync.php', cfg], check=True)
        def render_on(stamp):
            php(login, r"loadModule('Login'); syncLogin(DIRECTORY, [], date: new \DateTimeImmutable('"
                + stamp + " 12:00'));")
            return style.read_text()

        # Installation order must never leave an active standalone theme.
        initial = revision()
        tick()
        assert not job.exists() and style.read_text() == STYLE
        assert save().status == 409 and post('repair').status == 409 and post('sync').status == 409
        assert post('upload', slot='login', clear='yes').status == 409
        assert revision() == initial
        page = ctx.new_page()
        page.goto(URL+'panel.php')
        expect(page.locator('body')).to_contain_text('inactive')
        expect(page.locator('form,iframe')).to_have_count(0)

        # Write the actual packaged Core schema, including a timed profile.
        core = cfg.parent/CORE
        installed = login.parent/CORE
        for name, data in assemble(ROOT, REQUIRED, CORE).items():
            target = installed/name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        marker = installed/'.crimson-core'
        marker.write_text('Crimson Core\n')
        core_file = core/'settings.json'
        subprocess.run(['php', '-r', r"""
            namespace CrimsonCore;
            require 'lib/Theme.php';
            $profile = ['id'=>'beefbeefbeefbeef', 'name'=>'Day',
                'values'=>['palette'=>'violet','zoom'=>124,'imageX'=>43]];
            $current = ['schedule'=>'time','dayProfile'=>$profile['id'], 'profiles'=>json_encode([$profile]),
                'holidays'=>true,'region'=>'us','rotation'=>'hour','rotationList'=>'tower'] + DEFAULTS;
            exit(storeConfig($current, $argv[1]) ? 0 : 1);
        """, str(core)], cwd=installed, check=True)
        original_core = core_file.read_bytes()
        redir = api.get(URL+'panel.php', max_redirects=0)
        assert redir.status == 303 and redir.headers['location'] == '/Settings/CrimsonCore?section=login'
        legacy = api.get(URL+'panel.php', headers={'Sec-Fetch-Dest':'iframe'}, max_redirects=0)
        assert legacy.status == 200 and 'Update Crimson Core' in legacy.text()
        assert post('upload', slot='header', clear='yes').status == 422
        assert save(art='upload').status == 422 and save(holidays=False).status == 422
        assert save(schedule='time').status == 422 and save(loginSchedule=True).status == 422
        assert revision() == initial
        assert post('sync').json()['state'] == 'active'
        assert MARK in style.read_text() and '/crimson-core-login/login-sync.php' in job.read_text()
        assert '--cc-sky-newyear' in render_on('2027-01-01')
        assert '--cc-sky-christmas' in render_on('2030-12-25')
        effective = json.loads(php(login, r"""echo json_encode(companionTheme(readConfig()[0], DIRECTORY,
            new \DateTimeImmutable('2030-08-09 12:00')));"""))
        assert effective['palette'] == 'violet' and effective['imageX'] == 43 and effective['zoom'] == 124
        changed = save(loginArt='orbit', loginLayout='right', loginStyle='terminal')
        assert changed.status == 200 and changed.json()['revision'] == revision() != initial
        assert '--cc-edge:5px' in style.read_text() and '--cc-sky-orbit' in render_on('2030-08-09')
        assert post('save', settings='{"login":true}', revision=initial).status == 409

        # Image selection is revision checked and readable only while attached.
        upload = api.post(URL+'save.php', multipart=basic | dict(action='upload', slot='login',
            imageRevision='', image=dict(name='sample.png', mimeType='image/png',
                                        buffer=(ROOT/'src/crimson-core.png').read_bytes())))
        assert upload.status == 200, upload.text()
        image_rev = upload.json()['imageRevision']
        picture = URL+'picture.php?slot=login'
        assert api.get(picture).body() == (cfg/'login.image').read_bytes()
        assert api.get(URL+'picture.php?slot=header').status == 404
        assert save(loginArt='upload').status == 409
        assert post('save', revision=revision(), settings='{"login":true,"loginArt":"upload"}',
                    imageRevision=image_rev).status == 200
        assert 'data:image/png;base64' in render_on('2030-08-09')
        assert '--cc-upload-size:124%' in style.read_text()
        assert post('upload', slot='login', clear='yes', imageRevision=image_rev).status == 409
        assert '--cc-sky-newyear' in render_on('2027-01-01')
        # A stale editor must not delete a selected image during a flash outage.
        settings.rename(cfg/'saved.json')
        assert post('upload', slot='login', clear='yes', imageRevision=image_rev).status == 409
        assert (cfg/'login.image').is_file() and save().status == 409
        # An editor opened on disabled defaults could have exactly the same
        # revision as the missing-file fallback. Check again inside the lock.
        assert php(login, """
            try { storeConfig(DEFAULTS, revision: configRevision(NATIVE_DEFAULTS, false)); }
            catch (StaleConfig) { echo 'blocked'; }
        """) == 'blocked'
        assert not settings.exists()
        # Also recheck inside the upload lock if settings disappear after
        # the endpoint's initial validation.
        assert php(login, f"""
            try {{ changeImage('login', null, DIRECTORY, '{image_rev}'); }}
            catch (UnavailableUpload) {{ echo 'blocked'; }}
        """) == 'blocked'
        assert (cfg/'login.image').is_file()
        tick()
        assert post('sync').status == 503 and style.read_text() == STYLE and job.exists()
        (cfg/'saved.json').rename(settings)
        tick()
        assert MARK in style.read_text()

        for path in [marker, installed/'CrimsonCore.page']:
            before = settings.read_bytes()
            backup = path.with_suffix('.absent')
            path.rename(backup)
            tick()
            assert style.read_text() == STYLE and not job.exists()
            assert api.get(picture).status == 404 and post('repair').status == 409 and save().status == 409
            assert settings.read_bytes() == before
            backup.rename(path)
            tick()
            assert MARK in style.read_text() and job.exists()
        page_file = installed/'CrimsonCore.page'
        page_content = page_file.read_bytes()
        page_file.write_bytes(b'')
        tick()
        assert not job.exists() and style.read_text() == STYLE and save().status == 409
        page_file.write_bytes(page_content)
        tick()
        assert MARK in style.read_text() and job.exists()
        assert save(loginArt='relay',rotateLogin=True).status == 200
        assert '--cc-sky-tower' in render_on('2030-08-09')
        assert post('upload', slot='login', clear='yes', imageRevision=image_rev).status == 200
        assert not (cfg/'login.image').exists() and core_file.read_bytes() == original_core

        # Core is present but broken. Never fall back to stale local colors.
        core_file.write_text('{}')
        assert post('repair').status == 503 and style.read_text() == STYLE and job.exists()
        core_file.write_bytes(original_core)
        tick()
        assert MARK in style.read_text()
        # A downgrade to the old combined build must pause this worker.
        legacy_worker = installed/'login-sync.php'
        legacy_worker.touch()
        tick()
        assert post('repair').status == 409 and style.read_text() == STYLE and not job.exists()
        legacy_worker.unlink()
        assert post('repair').json()['state'] == 'active'
        # Missing companion logic cannot silently render stale local colors.
        helper = login/'lib/Companion.php'
        helper.rename(login/'lib/saved.php')
        failed = subprocess.run(['php', login/'login-sync.php', cfg], capture_output=True)
        assert failed.returncode != 0 and style.read_text() == STYLE and job.is_file()
        # Even a damaged companion must retire its job after Core disappears.
        marker.rename(installed/'marker-backup')
        tick()
        assert not job.exists() and style.read_text() == STYLE
        (installed/'marker-backup').rename(marker)
        (login/'lib/saved.php').rename(helper)
        assert post('repair').json()['state'] == 'active'
        renderer = login/'lib/Login.php'
        renderer.rename(login/'lib/damaged.php')
        marker.rename(installed/'marker-backup')
        failed = subprocess.run(['php', login/'login-sync.php', cfg], capture_output=True)
        assert failed.returncode != 0 and not job.exists() and style.read_text() == STYLE
        (installed/'marker-backup').rename(marker)
        (login/'lib/damaged.php').rename(renderer)
        assert post('repair').json()['state'] == 'active'
        # A malformed template removes our style and retains retry. Recovery
        # stays available even if the renderer is damaged.
        template = host/'include/.login.php'
        native = template.read_bytes()
        template.write_text('changed native layout')
        assert post('repair').status == 503 and style.read_text() == STYLE and job.is_file()
        template.write_bytes(native)
        assert post('repair').status == 200 and MARK in style.read_text()
        page.goto(URL+'panel.php?recovery=1')
        with page.expect_response(lambda r: r.url.endswith(URL+'save.php')) as response:
            page.locator('form button').click()
        assert response.value.status == 303
        assert not job.exists() and style.read_text() == STYLE
        assert not json.loads(settings.read_text())['enabled']
        assert save().status == 200
        assert job.exists() and MARK in style.read_text()
        (login/'lib/Login.php').rename(login/'lib/damaged.php')
        # Emergency restore commits the opt-out even if cron reload fails.
        # Keep retries, but never put the disabled design back on the login page.
        (tmp/'update_cron').chmod(0o600)
        assert post('restore').status == 503 and style.read_text() == STYLE and job.exists()
        (tmp/'update_cron').chmod(0o700)
        (login/'lib/damaged.php').rename(login/'lib/Login.php')
        assert save().status == 200 and MARK in style.read_text()
        (login/'lib/Login.php').rename(login/'lib/damaged.php')
        (tmp/'update_cron').write_text('#!/bin/sh\nexit 1\n')
        assert post('restore').status == 503
        assert not json.loads(settings.read_text())['enabled']
        assert style.read_text() == STYLE and job.exists()
        assert json.loads((login/'.login-status').read_text())['state'] == 'failed-schedule'
        (tmp/'update_cron').write_text('#!/bin/sh\nexit 0\n')
        assert post('restore').status == 200 and not job.exists() and style.read_text() == STYLE
        (login/'lib/damaged.php').rename(login/'lib/Login.php')
        assert save().status == 200
        assert job.exists() and MARK in style.read_text()
        (login/'lib/Theme.php').rename(login/'lib/broken.php')
        assert post('restore').status == 200 and not job.exists() and style.read_text() == STYLE
        browser.close()
    logs = (tmp/'logs').read_text()
    assert not [s for s in logs.splitlines() if 'PHP Warning' in s or 'PHP Fatal' in s], logs[-1500:]


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='cc-login-split-') as d:
        tmp = Path(d)
        login, cfg, host = fixture(tmp)
        old = json.loads(php(login, 'echo json_encode(DEFAULTS);'))
        migrations(tmp, login, cfg, old)
        exercise(tmp, login, cfg, host)
        print('PASS  dormant companion, legacy imports, Core profiles, holidays, CSRF, uploads and native recovery')
