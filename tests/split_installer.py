#!/usr/bin/env python3
"""Run both generated Plugin Manager installers against isolated RAM/flash trees."""
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build  # noqa: E402

CORE, LOGIN = build.CORE, build.LOGIN
NATIVE = b"/* native WebGUI */\r\n.case { color: gray }"
START = b"/* crimson-core:login:start */"
END = b"/* crimson-core:login:end */"
OLD_RULES = b"\r\n" + START + b"\r\n.old{}\n" + END + b"\n"
OLD_JOB = b"* * * * * /usr/bin/php /usr/local/emhttp/plugins/crimson-core/login-sync.php\n"
LOGIN_JOB = OLD_JOB.replace(b'crimson-core/', b'crimson-core-login/')


class SplitInstaller(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packages = {p: build.payload(ROOT, 'dev', p) for p in (CORE, LOGIN)}
        cls.manifests = {p: build.manifest(ROOT, cls.packages[p], 'dev', p) for p in (CORE, LOGIN)}
        cls.version = build.release_notes(ROOT)[0]

    def setUp(self):
        temp = TemporaryDirectory(prefix='cc-split-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plugins = self.root / 'plugins'
        self.flash = self.root / 'boot/config'
        self.queue = self.flash / 'plugins-nextboot'
        self.run = self.root / 'run'
        self.hooks = self.plugins / 'dynamix.plugin.manager/post-hooks'
        self.hook = self.hooks / 'crimson-core-login-sync'
        self.legacy = self.hooks / 'crimson-core-login'
        self.style = self.plugins / 'dynamix/styles/default-cases.css'
        self.template = self.plugins / 'dynamix/include/.login.php'
        for folder in (self.hooks, self.run, self.style.parent, self.template.parent, self.queue, self.flash / 'plugins'):
            folder.mkdir(parents=True)
        self.template.write_text(
            '<link rel="stylesheet" href="/webGui/styles/default-cases.css">'
            '<section id="login"><div class="content"><div class="form">'
            '<form method="post" action="/login"></form></div></div></section>')
        self.style.write_bytes(NATIVE)
        self.style.chmod(0o640)

    def config(self, plugin):
        return self.flash / 'plugins' / plugin

    def package(self, plugin):
        return self.config(plugin) / build.package_name(plugin, self.version)

    def action(self, plugin, method='install', *, success=True, refresh='true', stage=True):
        xml = ET.fromstring(self.manifests[plugin])
        if method == 'install' and stage:
            # Match Plugin Manager, which caches the package *before* invoking
            # the installer. A pre-existing config directory is normal.
            file = xml.find('./FILE')
            archive = self.package(plugin)
            self.assertEqual(file.get('Name'), f'/boot/config/plugins/{plugin}/{archive.name}')
            self.assertEqual(file.findtext('SHA256'), hashlib.sha256(self.packages[plugin]).hexdigest())
            archive.parent.mkdir(exist_ok=True)
            archive.write_bytes(self.packages[plugin])
        script = xml.findtext(f'./FILE[@Method="{method}"]/INLINE')
        for key, value, dest in [('flash', '/boot/config', self.flash), ('plugins', '/usr/local/emhttp/plugins', self.plugins),
                                 ('runtime', '/var/run', self.run)]:
            script = script.replace(key + '=' + value + '\n', key + '=' + shlex.quote(str(dest)) + '\n')
        script = script.replace('[[ "$flash" == /boot/config ]] || scheduler=', 'scheduler=/bin/' + refresh)
        script = script.replace('/usr/local/sbin/update_cron', '/bin/true')
        self.assertNotIn('flash=/boot', script)
        self.assertNotIn('plugins=/usr/local', script)
        self.assertNotIn('runtime=/var/run', script)
        result = subprocess.run(['bash', '-c', script], cwd=self.root, capture_output=True, text=True, timeout=25)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        self.assertFalse([p for p in self.plugins.glob(f'.{plugin}.*') if p.is_dir()], result.stderr)
        return result

    def job(self, plugin):
        return self.config(plugin) / 'login.cron'

    def legacy_install(self):
        live = self.plugins / CORE
        live.mkdir()
        (live / '.crimson-core').write_text('Crimson Core\n')
        (live / 'login-sync.php').write_text('<?php exit(1);')
        self.config(CORE).mkdir()
        self.job(CORE).write_bytes(OLD_JOB)
        self.style.write_bytes(NATIVE + OLD_RULES + b'.other{}')
        self.legacy.write_text('#!/bin/bash\n# Crimson Core login schedule\n')

    def test_upgrade_then_opt_in_then_uninstall(self):
        self.legacy_install()
        original = subprocess.check_output(
            ['php', '-r', r'require $argv[1]; echo json_encode(["loginArt"=>"orbit"] + \CrimsonCore\DEFAULTS);',
             ROOT / 'src/lib/Theme.php'])
        prefs = self.config(CORE) / 'settings.json'
        prefs.write_bytes(original)
        before = self.style.read_bytes()
        self.action(LOGIN, success=False)
        self.assertEqual(self.style.read_bytes(), before)
        self.action(CORE)
        self.assertEqual(self.style.read_bytes(), NATIVE + b'.other{}')
        self.assertEqual(self.style.stat().st_mode & 0o777, 0o640)
        self.assertFalse(self.job(CORE).exists())
        self.assertFalse(self.legacy.exists())
        self.assertFalse(self.hook.exists())
        self.assertFalse((self.plugins / CORE / 'login-sync.php').exists())
        saved = self.config(CORE) / 'settings.combined.json'
        self.assertEqual(saved.read_bytes(), original)
        self.assertEqual(prefs.read_bytes(), original)
        # A Core save between the upgrade and opt-in cannot lose login choices.
        prefs.write_bytes(subprocess.check_output(
            ['php', '-r', r'require $argv[1]; echo json_encode(\CrimsonCore\DEFAULTS);',
             self.plugins / CORE / 'lib/Theme.php']))
        self.action(LOGIN)
        self.assertEqual(json.loads((self.config(LOGIN) / 'settings.json').read_bytes())['loginArt'], 'orbit')
        self.assertIn(b'/* crimson-core-login:login:start */', self.style.read_bytes())
        self.assertEqual(self.job(LOGIN).read_bytes(), LOGIN_JOB)
        self.action(LOGIN, 'remove')
        self.assertEqual(self.style.read_bytes(), NATIVE + b'.other{}')
        self.assertFalse(self.job(LOGIN).exists())
        self.assertTrue((self.plugins / CORE / 'CrimsonCore.page').exists())
        self.assertEqual(saved.read_bytes(), original)

    def test_standalone_install_add_remove_core_reboot(self):
        def event(method, plugin, error=''):
            subprocess.run([self.hook, 'plugin', method, plugin + '.plg', error], check=True)
        self.action(LOGIN)
        self.assertTrue(self.hook.exists())
        self.assertFalse(list((self.plugins / LOGIN).glob('*.page')))
        self.assertEqual(ET.fromstring(self.manifests[LOGIN]).get('launch'), 'plugins/crimson-core-login/panel.php')
        event('install', LOGIN)
        self.assertEqual(self.style.read_bytes(), NATIVE)
        self.assertFalse(self.job(LOGIN).exists())
        settings = (self.config(LOGIN) / 'settings.json').read_bytes()
        self.action(CORE)
        event('install', CORE, 'failed')
        self.assertFalse(self.job(LOGIN).exists())
        event('install', CORE)
        self.assertEqual(self.job(LOGIN).read_bytes(), LOGIN_JOB)
        host = self.style.read_bytes()
        self.assertIn(b'/* crimson-core-login:login:start */', host)
        self.action(CORE)
        event('update', CORE)
        self.assertEqual(self.style.read_bytes(), host)
        self.action(CORE, 'remove')
        event('remove', CORE)
        self.assertEqual(self.style.read_bytes(), NATIVE)
        self.assertFalse(self.job(LOGIN).exists())
        self.assertTrue(self.hook.exists())
        # Boot order on 7.4.1 can bring up Login before Core.
        shutil.rmtree(self.plugins / LOGIN)
        self.action(LOGIN, stage=False)
        event('install', LOGIN)
        self.assertEqual(self.style.read_bytes(), NATIVE)
        self.assertFalse(self.job(LOGIN).exists())
        self.action(CORE)
        event('install', CORE)
        self.assertEqual((self.config(LOGIN) / 'settings.json').read_bytes(), settings)
        self.assertEqual(self.style.read_bytes().count(b'/* crimson-core-login:login:start */'), 1)
        self.action(LOGIN, 'remove')
        self.assertFalse(self.hook.exists())
        self.assertEqual(self.style.read_bytes(), NATIVE)
        self.assertTrue(self.package(CORE).is_file())
        self.assertFalse(self.package(LOGIN).exists())

    def test_core_removal_does_not_depend_on_a_healthy_login_runtime(self):
        for damaged in ('login-sync.php', 'lib/Login.php', 'lib/LoginRecovery.php'):
            with self.subTest(damaged=damaged):
                self.action(CORE)
                self.action(LOGIN)
                settings = (self.config(LOGIN) / 'settings.json').read_bytes()
                themed = self.style.read_bytes()
                self.assertNotEqual(themed, NATIVE)
                self.assertEqual(self.job(LOGIN).read_bytes(), LOGIN_JOB)
                (self.plugins / LOGIN / damaged).unlink()
                # A delayed event must not undo a newer Core installation.
                event = [self.hook, 'plugin', 'remove', CORE + '.plg', '']
                subprocess.run(event, check=True)
                self.assertEqual(self.style.read_bytes(), themed)
                self.action(CORE, 'remove')
                subprocess.run(event, check=True)
                self.assertEqual(self.style.read_bytes(), NATIVE)
                self.assertFalse(self.job(LOGIN).exists())
                self.assertEqual((self.config(LOGIN) / 'settings.json').read_bytes(), settings)
                self.assertEqual(json.loads((self.plugins / LOGIN / '.login-status').read_bytes())['state'], 'paused')

    def test_mixed_schedule_cannot_keep_styling_active_after_core_removal(self):
        self.action(CORE)
        self.action(LOGIN)
        self.assertNotEqual(self.style.read_bytes(), NATIVE)
        mixed = LOGIN_JOB + b'* * * * * /other/command\n'
        self.job(LOGIN).write_bytes(mixed)
        self.action(CORE, 'remove')
        result = subprocess.run([self.hook, 'plugin', 'remove', CORE + '.plg', ''], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'schedule', result.stderr)
        self.assertEqual(self.job(LOGIN).read_bytes(), mixed)
        self.assertEqual(self.style.read_bytes(), NATIVE)

    def test_cleanup_with_no_previous_runtime_and_foreign_job(self):
        self.legacy_install()
        shutil.rmtree(self.plugins / CORE)
        self.job(CORE).write_bytes(b'# maintained elsewhere\n')
        self.legacy.write_text('unrelated hook\n')
        self.action(CORE)
        self.assertEqual(self.style.read_bytes(), NATIVE + b'.other{}')
        self.assertEqual(self.job(CORE).read_bytes(), b'# maintained elsewhere\n')
        self.assertEqual(self.legacy.read_text(), 'unrelated hook\n')

    def test_rollback_damaged_markers_mixed_job_and_scheduler_failure(self):
        self.legacy_install()
        inode = (self.plugins / CORE).stat().st_ino
        for style, job, refresh in [(NATIVE + OLD_RULES + START, OLD_JOB, 'true'),
                                    (NATIVE + OLD_RULES, OLD_JOB + b'* * * * * /elsewhere\n', 'true'),
                                    (NATIVE + OLD_RULES, OLD_JOB, 'false')]:
            with self.subTest(style=style, job=job, refresh=refresh):
                self.style.write_bytes(style)
                self.job(CORE).write_bytes(job)
                self.action(CORE, success=False, refresh=refresh)
                self.assertEqual(self.style.read_bytes(), style)
                self.assertEqual(self.job(CORE).read_bytes(), job)
                self.assertTrue(self.legacy.exists())
                self.assertEqual((self.plugins / CORE).stat().st_ino, inode)

    def test_cached_package_and_confirmation(self):
        self.action(CORE)
        self.assertTrue(json.loads((self.config(CORE) / 'settings.json').read_bytes())['enabled'])
        before = (self.plugins / CORE).stat().st_ino
        self.package(CORE).write_bytes(b'corrupt')
        self.assertIn('Damaged payload', self.action(CORE, stage=False, success=False).stderr)
        self.assertEqual(before, (self.plugins / CORE).stat().st_ino)
        self.assertEqual(self.style.read_bytes(), NATIVE)
        stale = self.config(CORE) / 'crimson-core-2026.11.11.04.tar.xz'
        other = self.config(CORE) / 'other.tar.xz'
        stale.touch()
        other.touch()
        self.action(CORE)
        self.assertFalse(stale.exists())
        self.assertTrue(other.exists())
        self.assertTrue(self.package(CORE).exists())

    def test_queue_cache_and_manifest_must_match_and_are_owned_separately(self):
        for plugin in (CORE, LOGIN):
            folder = self.queue / plugin
            folder.mkdir()
            candidate = self.queue / (plugin + '.plg')
            future = self.manifests[plugin].replace(self.version.encode(), b'2099.01.02.01')
            asset = folder / build.package_name(plugin, '2099.01.02.01')
            asset.write_bytes(self.packages[plugin])
            candidate.write_bytes(future)
            self.action(plugin)
            self.assertEqual(candidate.read_bytes(), future)
            self.assertTrue(asset.exists())
            other = self.queue / 'foreign.plg'
            other.write_bytes(b'foreign')
            candidate.write_bytes(future.replace(b'https://github.com/', b'https://elsewhere.invalid/'))
            self.action(plugin, success=False)
            self.assertTrue(candidate.exists())
            self.assertTrue(asset.exists())
            candidate.write_bytes(future)
            asset.write_bytes(b'incomplete')
            self.action(plugin)
            self.assertFalse(candidate.exists())
            self.assertFalse(asset.exists())
            backup, = self.config(plugin).glob('.queued.*')
            self.assertEqual((backup / 'installer.bak').read_bytes(), future)
            self.assertEqual((backup / 'package.bak').read_bytes(), b'incomplete')
            self.assertEqual(other.read_bytes(), b'foreign')

    def test_interrupted_cache_download_cannot_overwrite_valid_package_at_boot(self):
        for plugin in (CORE, LOGIN):
            with self.subTest(plugin=plugin):
                orphan = self.queue / plugin / self.package(plugin).name
                orphan.parent.mkdir()
                orphan.write_bytes(b'partial download')
                unrelated = orphan.with_name('unrelated.tar.xz')
                unrelated.write_bytes(b'unrelated')
                self.action(plugin)
                self.assertFalse(orphan.exists())
                self.assertEqual(unrelated.read_bytes(), b'unrelated')
                self.assertEqual(self.package(plugin).read_bytes(), self.packages[plugin])
                backup, = self.config(plugin).glob('.queued.*/package.bak')
                self.assertEqual(backup.read_bytes(), b'partial download')

    def test_queued_cache_cannot_substitute_the_other_plugin(self):
        for plugin, other in ((CORE, LOGIN), (LOGIN, CORE)):
            with self.subTest(plugin=plugin):
                candidate = self.queue / (plugin + '.plg')
                wrong = build.manifest(ROOT, self.packages[other], 'dev', plugin)
                candidate.write_bytes(wrong.replace(self.version.encode(), b'2099.01.02.01'))
                asset = self.queue / plugin / build.package_name(plugin, '2099.01.02.01')
                asset.parent.mkdir()
                asset.write_bytes(self.packages[other])
                self.action(plugin)
                self.assertFalse(candidate.exists())
                self.assertFalse(asset.exists())
                backup, = self.config(plugin).glob('.queued.*/package.bak')
                self.assertEqual(backup.read_bytes(), self.packages[other])

    def test_queue_restore_on_late_cleanup_failure(self):
        self.legacy_install()
        candidate = self.queue / (CORE + '.plg')
        candidate.write_bytes(self.manifests[CORE])
        asset = self.queue / CORE / self.package(CORE).name
        asset.parent.mkdir()
        asset.write_bytes(self.packages[CORE])
        self.style.write_bytes(NATIVE + START)
        self.action(CORE, success=False)
        self.assertEqual(candidate.read_bytes(), self.manifests[CORE])
        self.assertEqual(asset.read_bytes(), self.packages[CORE])
        self.assertFalse(list(self.config(CORE).glob('.queued.*')))

    def test_partial_manifest_cannot_replace_live_package_on_reboot(self):
        # Unraid merges plugins-nextboot directories independently from .plg files.
        candidate = self.queue / (CORE + '.plg')
        candidate.write_bytes(self.manifests[CORE][:len(self.manifests[CORE]) // 2])
        asset = self.queue / CORE / self.package(CORE).name
        asset.parent.mkdir()
        asset.write_bytes(b'incomplete')
        other = asset.with_name('unrelated.tar.xz')
        other.write_bytes(b'foreign')
        self.action(CORE)
        self.assertFalse(candidate.exists())
        self.assertFalse(asset.exists())
        self.assertEqual(self.package(CORE).read_bytes(), self.packages[CORE])
        self.assertEqual(other.read_bytes(), b'foreign')
        backup, = self.config(CORE).glob('.queued.*')
        self.assertEqual((backup / 'package.bak').read_bytes(), b'incomplete')


if __name__ == '__main__':
    unittest.main()
