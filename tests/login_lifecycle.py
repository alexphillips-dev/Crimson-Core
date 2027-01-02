"""Login lifecycle regressions for the disposable installer in packaging.py."""
import json
import os
import shlex
import shutil
import subprocess

from runtime_fixture import repin_fixture


class LoginLifecycle:
    def test_core_corrupt_startup_cannot_replace_last_good(self):
        self.execute()
        code = r'''namespace CrimsonCore;
            require $argv[1].'/Theme.php';
            if (!loadHealth()) exit(1);
            [$config] = readConfig($argv[2]);
            echo json_encode([rememberApplied($argv[2], $config), healthReport([], $argv[2])['missingAssets']]);'''

        def snapshot():
            return json.loads(subprocess.check_output(['php', '-r', code, self.live / 'lib', self.config]))

        self.assertEqual(snapshot(), [True, []])
        applied = self.config / 'settings.applied.json'
        original = applied.read_bytes()
        self.settings.write_text(json.dumps(json.loads(original) | {'palette': 'emerald'}))
        for name in ('appearance-base.js', 'appearance.js', 'theme.css'):
            asset = self.live / name
            saved = asset.read_bytes()
            asset.write_bytes(b' ' * len(saved))
            self.assertEqual(snapshot(), [False, [name]])
            self.assertEqual(applied.read_bytes(), original)
            asset.write_bytes(saved)
        self.assertEqual(snapshot(), [True, []])
        self.assertEqual(json.loads(applied.read_bytes())['palette'], 'emerald')

    def test_corrupt_startup_cannot_replace_last_good(self):
        self.login_host()
        self.refresh_login()
        applied = self.config / 'settings.applied.json'
        original = applied.read_bytes()
        self.settings.write_text(json.dumps(json.loads(original) | {'palette': 'emerald'}))
        for name in ('login-motion.js', 'login-preview.js', 'assets/login-relay.svg'):
            asset = self.live / name
            saved = asset.read_bytes()
            # A presence check, including an exact size check, cannot detect this.
            asset.write_bytes(b' ' * len(saved))
            self.refresh_login()
            self.assertEqual(applied.read_bytes(), original)
            code = r'''namespace CrimsonCoreLogin;
                require $argv[1].'/Theme.php';
                if (!loadHealth()) exit(1);
                echo json_encode(inventoryIssues());'''
            self.assertEqual(json.loads(subprocess.check_output(
                ['php', '-r', code, self.live / 'lib', self.config])), [name])
            asset.write_bytes(saved)
        self.refresh_login()
        self.assertEqual(json.loads(applied.read_bytes())['palette'], 'emerald')

    def test_login_layout_requires_the_actual_ancestor_chain(self):
        self.login_host()
        valid = self.template.read_text()
        for layout in (valid.replace('class="form"', 'class="signin"'),
                       valid.replace('class="content"', 'class="other"'),
                       valid.replace('<form ', '<div><form '),
                       '<body><main>' + valid + '</main></body>'):
            self.template.write_text(layout)
            self.refresh_login(success=False)
            self.assertEqual(self.style.read_bytes(), self.native)
            self.assertEqual(json.loads((self.live / '.login-status').read_text())['state'], 'failed-layout')
            self.assertTrue(self.job.exists())
        self.template.write_text('<body>' + valid.replace('class="form"', 'class="wide form"') + '</body>')
        self.refresh_login()
        self.assertIn(b'crimson-core-login:login:start', self.style.read_bytes())

    def test_login_corruption_and_reinstallation(self):
        self.login_host()
        self.refresh_login()
        applied = self.config / 'settings.applied.json'
        good = applied.read_bytes()
        current = json.loads(good)
        self.settings.write_text(json.dumps(dict(current, loginDim=21)))
        for name in ('login.css', 'assets/login-dial.svg', 'login-palettes.json'):
            path = self.live / name
            data = path.read_bytes()
            path.write_bytes(data[:len(data)//2])
            self.refresh_login(success=False)
            self.assertEqual(self.style.read_bytes(), self.native)
            self.assertEqual(applied.read_bytes(), good)
            self.assertTrue(self.job.exists())
            self.assertEqual(json.loads((self.live / '.login-status').read_text())['state'], 'failed-render')
            path.write_bytes(data)
        self.refresh_login()
        self.assertIn(b'--cc-dim:21%', self.style.read_bytes())
        self.assertEqual(json.loads(applied.read_text())['loginDim'], 21)
        # A truncated recovery file must not be treated as intact by the RAM cache.
        applied.write_bytes(b'{')
        self.refresh_login()
        self.assertEqual(json.loads(applied.read_text()), json.loads(self.settings.read_text()))
        # A valid but different appearance can have the exact same byte count.
        original = applied.read_bytes()
        altered = original.replace(b'"loginDim":21', b'"loginDim":12')
        self.assertNotEqual(original, altered)
        applied.write_bytes(altered)
        self.refresh_login()
        self.assertEqual(applied.read_bytes(), original)
        # A broken inactive login scene is independent of a valid login design, but neither
        # a missing nor a truncated asset qualifies as a good overall look.
        self.settings.write_text(json.dumps(dict(current, art='relay', loginDim=33)))
        path = self.live / 'assets/login-relay.svg'
        path.unlink()
        self.refresh_login()
        self.assertIn(b'--cc-dim:33%', self.style.read_bytes())
        self.assertEqual(json.loads(applied.read_text())['loginDim'], 21)
        path.write_bytes(b'<svg xmlns="http://www.w3.org/2000/svg">')
        self.refresh_login()
        self.assertEqual(json.loads(applied.read_text())['loginDim'], 21)
        self.execute()
        self.assertEqual(json.loads(applied.read_text()), json.loads(self.settings.read_text()))

    def test_interrupted_login_render_then_reboot(self):
        self.login_host()
        initial = self.style.read_bytes()
        saved = self.settings.read_bytes()
        applied = self.config / 'settings.applied.json'
        history = applied.read_bytes()
        # Terminate a renderer after it has staged the new CSS but before
        # publication. Only the temporary RAM installation is instrumented.
        helper = self.live / 'lib/LoginRecovery.php'
        code = helper.read_text()
        checkpoint = '!rename($tmp, $path)'
        self.assertEqual(code.count(checkpoint), 1)
        helper.write_text(code.replace(checkpoint,
            r'(function () { echo "staged\n"; fgets(STDIN); return true; })()'))
        args = ['php', self.live / 'login-sync.php', self.config]
        with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            self.assertEqual(proc.stdout.readline(), b'staged\n')
            proc.kill()
            proc.wait(timeout=5)
        self.assertEqual(self.style.read_bytes(), initial)
        self.assertEqual(applied.read_bytes(), history)
        self.assertTrue(list(self.style.parent.glob('default-cases.css.cc-*')))
        # Simulate a cold boot. Only the flash tree survives.
        primary = self.plugins / 'crimson-core'
        shutil.copytree(primary, self.base / 'primary')
        shutil.rmtree(self.plugins)
        shutil.copytree(self.base / 'primary', primary)
        self.template.parent.mkdir(parents=True)
        self.style.parent.mkdir()
        self.style.write_bytes(self.native)
        self.template.write_text('/webGui/styles/default-cases.css <section id="login"><div class="content">'
                                 '<div class="form"><form action="/login"></form></div></div></section>')
        self.execute()
        self.assertEqual(self.settings.read_bytes(), saved)
        self.assertEqual(json.loads(applied.read_text()), json.loads(saved))
        self.assertEqual(self.style.read_bytes().count(b'/* crimson-core-login:login:start */'), 1)
        self.assertTrue(self.job.is_file())
        self.execute('remove')
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertFalse(self.job.exists())
        self.assertEqual(self.settings.read_bytes(), saved)

    def test_scheduled_appearance_and_uploaded_login_recovery(self):
        self.login_host()
        base = json.loads(self.settings.read_text())
        profile = dict(id='0abc123456789def', name='Test profile', values=dict(loginDim=31, palette='cobalt'))
        cfg = dict(base, schedule='time', dayProfile=profile['id'], profiles=json.dumps([profile]),
                   clockDay='08:00', clockNight='20:00', loginDim=19)
        self.settings.write_text(json.dumps(cfg))

        def tick(time):
            worker = r'''require $argv[1];
                \CrimsonCoreLogin\syncLogin($argv[2], [], date: new DateTimeImmutable($argv[3]));'''
            subprocess.run(['php', '-r', worker, self.live / 'lib/Login.php', self.config, time], check=True)
            return self.style.read_bytes()

        self.assertIn(b'--cc-dim:31%', tick('2026-01-02 08:00'))
        self.assertIn(b'--cc-dim:19%', tick('2026-01-02 20:00'))
        self.settings.write_text(json.dumps(dict(cfg, login=False)))
        self.assertEqual(tick('2026-01-02 10:00'), self.native)
        self.assertFalse(self.job.exists())

        uploaded = dict(base, loginArt='upload', loginLayout='right', imageX=24, imageY=80, mobileX=40,
                        zoom=120, imageMove=True, imageTint=True, holidays=True)
        self.settings.write_text(json.dumps(uploaded))
        self.core_settings.write_text(json.dumps(uploaded))
        image = self.config / 'login.image'
        image.write_bytes((self.live / 'crimson-core-login.png').read_bytes())
        css = tick('2026-01-02 08:00')
        self.assertIn(b'data:image/png;base64,', css)
        self.assertIn(b'--cc-upload-x:24%', css)
        self.assertIn(b'--cc-flip:1;', css)
        self.assertIn(b'--cc-shade-angle:270deg;', css)
        self.assertIn(b'--cc-mobile-x:40%', css)
        self.assertIn(b'--cc-upload-size:120%', css)
        self.assertIn(b'--cc-upload-move:cc-upload-pan', css)
        self.assertNotIn(b'data:image/png;base64,', tick('2026-12-25 10:00'))
        self.assertEqual(tick('2026-12-26 10:00'), css)
        self.core_settings.write_text(json.dumps(dict(uploaded, reduce=True, holidays=False)))
        self.assertIn(b'--cc-upload-move:none', tick('2026-12-26 11:00'))
        image.unlink()
        self.refresh_login(success=False)
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertTrue(self.job.exists())

    def test_login_cache_and_scheduled_failures(self):
        self.login_host()
        status = self.live / '.login-status'
        applied = self.config / 'settings.applied.json'
        helper = self.live / 'lib/Login.php'
        # Count actual renders in the isolated runtime, not merely file writes.
        marker = self.base / 'renders'
        source = helper.read_text()
        line = '$config = validate($config);'
        self.assertEqual(source.count(line), 1)
        helper.write_text(source.replace(line, f"file_put_contents('{marker}', '.', FILE_APPEND); {line}"))
        repin_fixture(self.live, 'lib/Login.php')
        self.refresh_login()
        self.assertEqual(marker.read_text(), '.')
        self.assertEqual(json.loads(status.read_text())['state'], 'active')
        stamp = self.style.stat().st_mtime_ns
        snapshot = applied.stat().st_mtime_ns
        self.refresh_login()
        self.assertEqual(applied.stat().st_mtime_ns, snapshot)
        before = json.loads(self.settings.read_text())
        changed = dict(before, compact=True)
        self.settings.write_text(json.dumps(changed))
        self.refresh_login()
        self.assertEqual(marker.read_text(), '.')
        self.assertEqual(self.style.stat().st_mtime_ns, stamp)
        self.assertEqual(json.loads(applied.read_text()), changed)
        self.style.write_bytes(self.native)
        self.refresh_login()
        self.assertEqual(marker.read_text(), '..')
        self.assertIn(b'/* crimson-core-login:login:start */', self.style.read_bytes())
        self.settings.write_text(json.dumps(dict(changed, loginDim=30)))
        self.refresh_login()
        self.assertEqual(marker.read_text(), '...')
        self.assertIn(b'--cc-dim:30%', self.style.read_bytes())
        template = self.template.read_bytes()
        self.template.write_text('unsupported')
        self.settings.write_text(json.dumps(dict(changed, loginDim=20)))
        self.refresh_login(success=False)
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertEqual(json.loads(status.read_text())['state'], 'failed-layout')
        self.assertEqual(json.loads(applied.read_text())['loginDim'], 30)
        self.template.write_bytes(template)
        self.refresh_login()
        self.assertEqual(json.loads(status.read_text())['state'], 'active')
        self.assertEqual(json.loads(applied.read_text())['loginDim'], 20)
        self.assertIn(b'--cc-dim:20%', self.style.read_bytes())

    def test_login_first_render_retries_when_upload_returns(self):
        self.login_host()
        base = json.loads(self.settings.read_text())
        self.settings.write_text(json.dumps(dict(base, login=False)))
        self.refresh_login()
        self.assertFalse(self.job.exists())
        self.settings.write_text(json.dumps(dict(base, loginArt='upload', holidays=False)))
        self.refresh_login(success=False)
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertTrue(self.job.exists())
        self.assertEqual(json.loads((self.live / '.login-status').read_text())['state'], 'failed-render')
        (self.config / 'login.image').write_bytes((self.live / 'crimson-core-login.png').read_bytes())
        self.refresh_login()
        self.assertIn(b'data:image/png;base64,', self.style.read_bytes())

    def test_cli_conflict_preserves_last_good_when_login_disabled(self):
        self.login_host()
        registry = self.base / 'registry'
        registry.mkdir()
        helper = self.live / 'lib/Login.php'
        helper.write_text(helper.read_text().replace("'/var/log/plugins'", repr(str(registry))))
        repin_fixture(self.live, 'lib/Login.php')
        conflict = registry / 'aurora-theme.plg'
        conflict.symlink_to(self.settings)
        applied = self.config / 'settings.applied.json'
        previous = applied.read_bytes()
        changed = dict(json.loads(self.settings.read_text()), login=False, loginDim=38)
        self.settings.write_text(json.dumps(changed))
        self.refresh_login()
        self.assertEqual(applied.read_bytes(), previous)
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertFalse(self.job.exists())
        conflict.unlink()
        self.refresh_login()
        self.assertEqual(json.loads(applied.read_text()), changed)

    def test_login_schedule_normalization_and_foreign_jobs(self):
        self.login_host()
        command = self.job.read_bytes()
        check = r'require $argv[1]; echo (int)\CrimsonCoreLogin\loginSchedulePresent($argv[2]);'

        def recognized():
            return subprocess.check_output(['php', '-r', check, self.live / 'lib/Login.php', self.config]) == b'1'

        for job in (command + b'\n', command.rstrip(), command.rstrip() + b'\r\n'):
            self.job.write_bytes(job)
            self.assertTrue(recognized())
            self.refresh_login()
            self.assertEqual(self.job.read_bytes(), command)
            self.assertNotEqual(self.style.read_bytes(), self.native)
        foreign = command + b'\n' * 512 + b'# another owner\n'
        self.job.write_bytes(foreign)
        self.assertFalse(recognized())
        self.refresh_login(success=False)
        self.assertEqual(self.job.read_bytes(), foreign)
        self.job.write_bytes(command + b'\n')
        self.execute('remove')
        self.assertFalse(self.job.exists())

    def test_login_after_registration(self):
        hooks = self.plugins / 'dynamix.plugin.manager/post-hooks'
        hooks.mkdir(parents=True)
        hook = hooks / 'crimson-core-login-sync'
        registry = self.base / 'registry'
        registry.mkdir()
        (registry / 'community.applications.plg').touch()
        active = self.base / 'active'
        # Like update_cron, only collect entries from registered plugins.
        collector = self.base / 'collect'
        collector.write_text('''#!/bin/bash
cd "$(dirname "$0")"
for plugin in registry/*.plg; do
    name=$(basename "$plugin" .plg)
    cat "boot/config/plugins/$name/"*.cron 2>/dev/null || :
done >active
''')
        collector.chmod(0o755)
        self.login_host()
        subprocess.run([collector], check=True)
        self.assertEqual(active.read_bytes(), b'')
        self.assertTrue(os.access(hook, os.X_OK))
        self.assertIn('/usr/local/sbin/update_cron', hook.read_text())
        hook.write_text(hook.read_text().replace('/usr/local/sbin/update_cron', shlex.quote(str(collector))))
        subprocess.run([hook, 'plugin', 'install', 'other.plg', ''], check=True)
        self.assertTrue(hook.is_file())
        (registry / 'crimson-core-login.plg').touch()
        subprocess.run([hook, 'plugin', 'install', 'crimson-core-login.plg', ''], check=True)
        self.assertTrue(hook.exists())
        self.assertEqual(active.read_bytes(), self.job.read_bytes())
        # Re-registration repairs the job even if the file is unchanged.
        original = self.job.stat().st_mtime_ns
        self.execute()
        active.write_bytes(b'')
        hook.write_text(hook.read_text().replace('/usr/local/sbin/update_cron', shlex.quote(str(collector))))
        subprocess.run([hook, 'plugin', 'update', 'crimson-core-login.plg', ''], check=True)
        self.assertEqual(active.read_bytes(), self.job.read_bytes())
        self.assertEqual(original, self.job.stat().st_mtime_ns)
        self.execute()
        self.execute('remove')
        self.assertFalse(hook.exists())

    def test_failed_post_hook_retries_without_rewriting_flash(self):
        hooks = self.plugins / 'dynamix.plugin.manager/post-hooks'
        hooks.mkdir(parents=True)
        hook = hooks / 'crimson-core-login-sync'
        self.login_host()
        stamp = self.job.stat().st_mtime_ns
        status = self.live / '.login-status'
        hook.write_text(hook.read_text().replace('/usr/local/sbin/update_cron', '/bin/false'))
        failed = subprocess.run([hook, 'plugin', 'install', 'crimson-core-login.plg', ''],
                                check=True, capture_output=True, text=True)
        self.assertIn('schedule refresh failed', failed.stderr)
        self.assertTrue(hook.exists())
        self.assertEqual(json.loads(status.read_text()), {'state': 'failed-schedule'})
        update = self.base / 'update_cron'
        marker = self.base / 'refreshed'
        update.write_text('#!/bin/bash\necho retry >>' + shlex.quote(str(marker)) + '\n')
        update.chmod(0o755)
        helper = self.live / 'lib/LoginRecovery.php'
        helper.write_text(helper.read_text().replace('/usr/local/sbin/update_cron', str(update))
                          .replace("'/boot/config/plugins/crimson-core-login'", repr(str(self.config))))
        self.refresh_login()
        self.assertEqual(json.loads(status.read_text())['state'], 'active')
        self.refresh_login()
        self.assertEqual(marker.read_text(), 'retry\n')
        self.assertEqual(self.job.stat().st_mtime_ns, stamp)
        # Registration also has to drop an old job if the installer has
        # already removed the file while login theming is disabled.
        self.settings.write_text(json.dumps(dict(json.loads(self.settings.read_text()), login=False)))
        self.job.unlink()
        status.write_text('{"state":"failed-schedule"}')
        self.refresh_login()
        self.refresh_login()
        self.assertEqual(marker.read_text(), 'retry\nretry\n')
        self.assertFalse(self.job.exists())

    def test_login_repair_without_rewriting_flash(self):
        self.login_host()
        marker = self.base / 'refreshed'
        update = self.base / 'update_cron'
        update.write_text('#!/bin/bash\ntouch ' + shlex.quote(str(marker)) + '\n')
        update.chmod(0o755)
        helper = self.live / 'lib/LoginRecovery.php'
        # Substitute the system helper only in this disposable copy.
        helper.write_text(helper.read_text().replace('/usr/local/sbin/update_cron', str(update))
                          .replace("'/boot/config/plugins/crimson-core-login'", repr(str(self.config))))
        stamp = self.job.stat().st_mtime_ns
        self.refresh_login()
        self.assertFalse(marker.exists())
        save = ['php', '-r', r'require $argv[1]; \CrimsonCoreLogin\syncLogin($argv[2], [], refreshSchedule: true);',
                self.live / 'lib/Login.php', self.config]
        subprocess.run(save, check=True)
        self.assertTrue(marker.exists())
        self.assertEqual(self.job.stat().st_mtime_ns, stamp)
        update.write_text('#!/bin/bash\nexit 1\n')
        self.assertNotEqual(subprocess.run(save, capture_output=True).returncode, 0)
        self.assertEqual(self.job.stat().st_mtime_ns, stamp)
        self.assertEqual(self.style.read_bytes(), self.native)

    def test_repair_requires_an_executable_scheduler(self):
        self.login_host()
        update = self.base / 'update_cron'
        helper = self.live / 'lib/LoginRecovery.php'
        helper.write_text(helper.read_text().replace('/usr/local/sbin/update_cron', str(update))
                          .replace("'/boot/config/plugins/crimson-core-login'", repr(str(self.config))))
        status = self.live / '.login-status'
        stamp = self.job.stat().st_mtime_ns
        repair = ['php', '-r', r'require $argv[1]; \CrimsonCoreLogin\refreshLogin($argv[2], [], repair:true);',
                  helper, self.config]
        for exists in (False, True):
            if exists:
                update.write_text('#!/bin/sh\nexit 0\n')
                update.chmod(0o644)
            self.assertNotEqual(subprocess.run(repair, capture_output=True).returncode, 0)
            self.assertEqual(json.loads(status.read_text())['state'], 'failed-schedule')
            self.assertEqual(self.job.stat().st_mtime_ns, stamp)
            self.assertEqual(self.style.read_bytes(), self.native)
        update.chmod(0o755)
        subprocess.run(repair, check=True)
        self.assertEqual(json.loads(status.read_text())['state'], 'active')
        self.assertNotEqual(self.style.read_bytes(), self.native)

    def test_recovery_survives_damaged_optional_health_module(self):
        self.login_host()
        helper = self.live / 'lib/Health.php'
        saved = self.settings.read_bytes()
        status = self.live / '.login-status'
        restore = r'''namespace CrimsonCoreLogin;
            require $argv[1].'/Theme.php';
            require $argv[1].'/LoginRecovery.php';
            if (loadHealth() || !restoreNative($argv[2])) exit(1);
            refreshLogin($argv[2], []);'''
        for broken in (b'', b'<?php', b'<?php function broken(', b'unexpected non-PHP data'):
            with self.subTest(content=broken):
                helper.write_bytes(broken)
                self.settings.write_bytes(saved)
                self.refresh_login()
                self.assertEqual(json.loads(status.read_text())['state'], 'active')
                result = subprocess.run(['php', '-r', restore, self.live / 'lib', self.config],
                                        check=True, capture_output=True)
                self.assertEqual(result.stdout + result.stderr, b'')
                self.assertEqual(json.loads(self.settings.read_text()), json.loads(saved) | {'enabled': False})
                self.assertEqual(self.style.read_bytes(), self.native)
                self.assertFalse(self.job.exists())
                self.assertEqual(json.loads(status.read_text())['state'], 'native')

    def test_renderer_output_is_isolated_during_scheduled_refresh(self):
        self.login_host()
        for name, marker in (('Recovery.php', None), ('Theme.php', None), ('Login.php', None),
                             ('Login.php', b'const LOGIN_READY'), ('Companion.php', None),
                             ('Companion.php', b'const COMPANION_READY')):
            with self.subTest(module=name, truncated=bool(marker)):
                helper = self.live / 'lib' / name
                source = helper.read_bytes()
                helper.write_bytes(source.split(marker)[0] if marker else b'unexpected renderer output')
                tick = subprocess.run(['php', self.live / 'login-sync.php', self.config],
                                      capture_output=True, timeout=10)
                self.assertNotEqual(tick.returncode, 0)
                self.assertEqual(tick.stdout, b'')
                self.assertEqual(self.style.read_bytes(), self.native)
                self.assertTrue(self.job.exists())
                helper.write_bytes(source)
                self.refresh_login()
                self.assertNotEqual(self.style.read_bytes(), self.native)

    def test_missing_companion_dependency_cannot_fall_back_to_combined_renderer(self):
        self.login_host()
        helper = self.live / 'lib/Companion.php'
        applied = self.config / 'settings.applied.json'
        good = applied.read_bytes()
        code = helper.read_bytes()
        helper.unlink()
        self.refresh_login(success=False)
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertTrue(self.job.is_file())
        self.assertEqual(applied.read_bytes(), good)
        self.assertEqual(json.loads((self.live / '.login-status').read_text())['state'], 'failed-settings')
        helper.write_bytes(code)
        self.refresh_login()
        self.assertNotEqual(self.style.read_bytes(), self.native)

    def test_damaged_renderer_cannot_block_emergency_cleanup(self):
        self.login_host()
        disable = self.config / 'DISABLE'
        status = self.live / '.login-status'
        schedule = self.job.read_bytes()
        saved = self.settings.read_bytes()
        for name in ('Calendar.php', 'CalendarIndex.php', 'Profiles.php', 'Theme.php', 'Login.php'):
            with self.subTest(dependency=name):
                helper = self.live / 'lib' / name
                source = helper.read_bytes()
                helper.unlink()
                disable.touch()
                self.refresh_login(success=False)
                self.assertEqual(self.style.read_bytes(), self.native)
                self.assertEqual(self.settings.read_bytes(), saved)
                self.assertEqual(self.job.read_bytes(), schedule)
                self.assertEqual(json.loads(status.read_text())['state'], 'paused')
                helper.write_bytes(source)
                disable.unlink()
                self.refresh_login()
                self.assertNotEqual(self.style.read_bytes(), self.native)
        (self.live / 'lib/Calendar.php').unlink()
        self.execute('remove')
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertFalse(self.job.exists())
        self.assertEqual(self.settings.read_bytes(), saved)

    def test_explicit_recovery_recreates_missing_settings(self):
        self.login_host()
        self.settings.unlink()
        self.refresh_login()
        self.assertFalse(self.settings.exists())
        self.assertTrue(self.job.exists())
        worker = r'''namespace CrimsonCoreLogin;
            require $argv[1];
            if (!restoreNative($argv[2]) || readConfig($argv[2]) !== [NATIVE_DEFAULTS, false]) exit(1);
            syncLogin($argv[2], []);'''
        subprocess.run(['php', '-r', worker, self.live / 'lib/Login.php', self.config], check=True)
        self.assertFalse(json.loads(self.settings.read_text())['enabled'])
        self.assertFalse(self.job.exists())
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertEqual(json.loads((self.live / '.login-status').read_text())['state'], 'native')

    def test_health_detects_unloaded_features_and_calendar(self):
        self.execute()
        self.settings.write_text(json.dumps(json.loads(self.settings.read_text()) |
                                 dict(holidays=True, region='fr', integration=False, font='inter')))
        code = r'''namespace CrimsonCore;
            require $argv[1].'/Theme.php';
            require $argv[1].'/Health.php';
            echo json_encode(healthReport([], $argv[2])['missingAssets']);'''

        def missing():
            return set(json.loads(subprocess.check_output(
                ['php', '-r', code, self.live / 'lib', self.config])))

        self.assertFalse(missing())
        inventory = self.live / 'lib/runtime-files.json'
        original = inventory.read_bytes()
        inventory.write_text('["not-a-runtime-asset"]')
        self.assertEqual(missing(), {'lib/runtime-files.json'})
        inventory.write_bytes(original)
        assets = {'holiday-manager.js', 'holiday-manager.css', 'holiday-preview.js',
                  'holiday-preview.css', 'festivals.js', 'locale.js', 'ports.js', 'ports.css',
                  'lib/Ports.php', 'calendars/fr.json', 'apps.css',
                  'assets/navigation.svg', 'assets/badges.svg', 'assets/fonts/inter.woff2'}
        for name in assets:
            (self.live / name).unlink()
        self.assertEqual(missing(), assets)
        (self.live / 'calendars/fr.json').write_text('{"damaged":')
        self.assertEqual(missing(), assets)

    def test_login_health_detects_unloaded_features_and_calendar(self):
        self.login_host()
        code = r'''namespace CrimsonCoreLogin;
            require $argv[1].'/Theme.php';
            require $argv[1].'/Health.php';
            echo json_encode(inventoryIssues());'''

        def missing():
            return set(json.loads(subprocess.check_output(['php', '-r', code, self.live / 'lib'])))

        self.assertFalse(missing())
        assets = {'login-motion.js', 'login-preview.js', 'lib/LoginRecovery.php', 'calendars/fr.json',
                  'assets/login-holidays/king.svg', 'assets/login-relay.svg'}
        for name in assets:
            (self.live / name).unlink()
        self.assertEqual(missing(), assets)
        (self.live / 'calendars/fr.json').write_text('{"damaged":')
        self.assertEqual(missing(), assets)

    def test_login_recovers_after_flash_interruption(self):
        self.login_host()
        saved = self.settings.read_bytes()
        stamp = self.job.stat().st_mtime_ns
        for data in (None, b'{"enabled":'):
            if data is None:
                self.settings.unlink()
            else:
                self.settings.write_bytes(data)
            self.refresh_login()
            self.assertEqual(self.style.read_bytes(), self.native)
            self.assertEqual(self.job.stat().st_mtime_ns, stamp)
            self.settings.write_bytes(saved)
            self.refresh_login()
            self.assertNotEqual(self.style.read_bytes(), self.native)
            self.assertEqual(self.job.stat().st_mtime_ns, stamp)
        self.settings.write_text(json.dumps(json.loads(saved) | {'login': False}))
        self.refresh_login()
        self.assertFalse(self.job.exists())

    def test_incomplete_cleanup_cannot_commit_removal(self):
        self.login_host()
        helper = self.live / 'lib/LoginRecovery.php'
        sync = self.live / 'login-sync.php'
        themed, job = self.style.read_bytes(), self.job.read_bytes()
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        helper.unlink()
        sync.write_bytes(b'not PHP')
        # Cleanup is in the manifest. It must fail closed on damaged CSS or
        # mixed jobs, even when the deployed renderer is unavailable.
        damaged = themed.replace(b'crimson-core-login:login:end', b'unknown:login:end')
        self.style.write_bytes(damaged)
        failure = self.execute('remove', success=False)
        self.assertIn('Could not remove login styling', failure.stderr)
        self.assertEqual(self.style.read_bytes(), damaged)
        self.assertEqual(self.job.read_bytes(), job)
        self.assertEqual(self.pending.read_bytes(), self.dev)
        self.assertTrue(self.live.is_dir())
        # A stub deployed helper returning success must never bypass cleanup.
        helper.write_text(r'<?php exit(0);')
        for style, schedule in ((damaged, None), (self.native, job + b'# other\n'),
                                (themed, job.rstrip() + b'\r\n# unknown\r\n')):
            with self.subTest(schedule=schedule):
                self.style.write_bytes(style)
                self.job.unlink(missing_ok=True)
                if schedule:
                    self.job.write_bytes(schedule)
                failure = self.execute('remove', success=False)
                self.assertIn('Could not remove login styling', failure.stderr)
                self.assertTrue(self.live.is_dir())
                self.assertEqual(self.pending.read_bytes(), self.dev)
                self.assertEqual(self.style.read_bytes(), style)
                self.assertEqual(self.job.read_bytes() if self.job.exists() else None, schedule)
        self.style.write_bytes(themed)
        self.job.write_bytes(job)
        self.execute('remove')
        self.assertFalse(self.live.exists())
        self.assertFalse(self.job.exists())
        self.assertEqual(self.style.read_bytes(), self.native)

    def test_failed_removal_restores_login_and_schedule(self):
        self.login_host()
        update = self.base / 'update_cron'
        env = dict(os.environ, CC_CRON_SHIM=str(update))
        status = self.live / '.login-status'
        initial = status.read_bytes()
        stamp = self.style.stat().st_mtime_ns
        job = self.job.read_bytes()
        themed = self.style.read_bytes()
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)

        # An unavailable scheduler must fail before touching the stylesheet.
        self.execute('remove', success=False, env=env)
        self.assertEqual(self.style.stat().st_mtime_ns, stamp)
        self.assertEqual(self.style.read_bytes(), themed)
        self.assertEqual(status.read_bytes(), initial)
        self.assertEqual(self.job.read_bytes(), job)
        self.assertEqual(self.pending.read_bytes(), self.dev)

        # The helper can fail after removal. Keep the job, restore the exact
        # theme bytes and let the next successful tick retry registration.
        update.write_text('#!/bin/sh\nexit 1\n')
        update.chmod(0o755)
        self.execute('remove', success=False, env=env)
        self.assertEqual(self.style.read_bytes(), themed)
        self.assertEqual(self.style.stat().st_mode & 0o777, 0o640)
        self.assertEqual(self.job.read_bytes(), job)
        self.assertEqual(self.pending.read_bytes(), self.dev)
        self.assertEqual(json.loads(status.read_text())['state'], 'failed-schedule')
        update.write_text('#!/bin/sh\nexit 0\n')
        self.refresh_login()
        self.assertEqual(json.loads(status.read_text())['state'], 'active')

        # Never overwrite a concurrent change to Unraid's shared stylesheet.
        update.write_text('#!/bin/sh\necho foreign >> ' + shlex.quote(str(self.style)) + '\nexit 1\n')
        self.execute('remove', success=False, env=env)
        self.assertEqual(self.style.read_bytes(), self.native + b'foreign\n')
        self.assertEqual(json.loads(status.read_text())['state'], 'failed-style')
        self.assertEqual(self.job.read_bytes(), job)
        update.write_text('#!/bin/sh\nexit 0\n')
        self.execute('remove', env=env)
        self.assertFalse(self.live.exists())
        self.assertFalse(self.job.exists())
        self.assertFalse(self.pending.exists())
        self.assertEqual(self.style.read_bytes(), self.native + b'foreign\n')

    def test_login_removal_fences_scheduled_refresh(self):
        self.login_host()
        # A running PHP worker can retain the old code even after removal.
        # Pause one after require, before it takes the shared lock.
        worker = r'''require $argv[1]; echo "ready\n"; fgets(STDIN);
            \CrimsonCoreLogin\syncLogin($argv[2], []);'''
        with subprocess.Popen(['php', '-r', worker, self.live / 'lib/Login.php', self.config],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            self.assertEqual(proc.stdout.readline(), b'ready\n')
            # Verify that the installer still owns the very same lock when
            # the final deletion starts, after the cleanup helper has exited.
            shim = self.base / 'rm'
            shim.write_text('''#!/bin/bash
if [[ "$1" == -rf && "$3" == */plugins/.crimson-core-login.*.old ]]; then
    if flock -n "$(dirname "$3")/.crimson-core-login.lock" true; then exit 1; fi
    touch locked
fi
exec /bin/rm "$@"
''')
            shim.chmod(0o755)
            self.execute('remove', env=dict(os.environ, PATH=str(self.base) + ':' + os.environ['PATH']))
            self.assertTrue((self.base / 'locked').exists())
            _, err = proc.communicate(b'continue\n', timeout=5)
            self.assertEqual(proc.returncode, 0, err)
        self.assertFalse(self.live.exists())
        self.assertFalse(self.job.exists())
        self.assertEqual(self.style.read_bytes(), self.native)

    def test_login_upgrade_fences_old_worker(self):
        self.login_host()
        helper = self.live / 'lib/Login.php'
        # A worker already loaded the old renderer, with its old CSS variable.
        helper.write_text(helper.read_text().replace('--cc-accent:', '--old-accent:'))
        worker = r'''require $argv[1]; echo "ready\n"; fgets(STDIN);
            \CrimsonCoreLogin\syncLogin($argv[2], []);'''
        with subprocess.Popen(['php', '-r', worker, helper, self.config],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            self.assertEqual(proc.stdout.readline(), b'ready\n')
            self.execute(package=self.main)
            current = self.style.read_bytes()
            self.assertIn(b'--cc-accent:', current)
            _, err = proc.communicate(b'continue\n', timeout=5)
            self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(self.style.read_bytes(), current)
