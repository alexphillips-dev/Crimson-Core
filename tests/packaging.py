#!/usr/bin/env python3
"""Exercise the exact installer scripts against stand-in Unraid paths on Linux."""
import base64
import fcntl
from io import BytesIO
import json
import lzma
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402
from login_lifecycle import LoginLifecycle
from recovery import RecoveryTests


class PackageTests(LoginLifecycle, RecoveryTests, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packages = {}
        cls.manifests = {}
        for plugin in build.PLUGINS:
            for branch in build.CHANNELS:
                data = build.payload(ROOT, branch, plugin)
                cls.packages[build.sha256(data)] = data
                cls.manifests[plugin, branch] = build.manifest(ROOT, data, branch, plugin)
        cls.dev, cls.main = (cls.manifests[build.CORE, b] for b in ("dev", "main"))

    def setUp(self):
        tmp = TemporaryDirectory(prefix="crimson-core-pkg-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.plugins = self.base / "emhttp/plugins"
        self.flash = self.base / "boot/config"
        self.runtime = self.base / "run"
        for folder in (self.plugins, self.flash / "plugins", self.runtime):
            folder.mkdir(parents=True)
        self.live = self.plugins / "crimson-core"
        self.config = self.flash / "plugins/crimson-core"
        self.settings = self.config / "settings.json"
        self.pending = self.flash / "plugins-nextboot/crimson-core.plg"

    def execute(self, method="install", *, package=None, success=True, env=None):
        xml = ET.fromstring(package or self.dev)
        # Model Plugin Manager's first FILE step, including the flash cache.
        if method == 'install' and xml.find('./FILE/URL') is not None and not self.config.is_symlink():
            self.config.mkdir(exist_ok=True)
            info = xml.find('./FILE[@Name]')
            archive = self.config / Path(info.get('Name')).name
            archive.write_bytes(self.packages[info.findtext('SHA256')])
        entry = xml.find(f"./FILE[@Method='{method}']")
        self.assertEqual(entry.get("Run"), "/bin/bash")
        script = entry.findtext("INLINE")
        # No environment-variable override in the shipped script. Substitute the
        # three path assignments here before handing any command to the shell.
        for key, old, new in (("plugins", "/usr/local/emhttp/plugins", self.plugins),
                              ("flash", "/boot/config", self.flash),
                              ("runtime", "/var/run", self.runtime)):
            self.assertEqual(script.count(key + "=" + old + "\n"), 1)
            script = script.replace(key + "=" + old + "\n", key + "=" + shlex.quote(str(new)) + "\n")
        script = script.replace('[[ "$flash" == /boot/config ]] || scheduler=', 'scheduler="${CC_CRON_SHIM:-}"')
        script = script.replace('"$flash" != /boot/config', '-z "${CC_CRON_SHIM:-}"')
        self.assertNotRegex(script, r"(/usr/local/emhttp/|/boot/config/|/var/run/)")
        shell = self.base / "inline.sh"
        shell.write_text(script, encoding="utf8")
        proc = subprocess.run(["/bin/bash", str(shell)], cwd=self.base, capture_output=True,
                              env=env, text=True, timeout=20)
        self.assertEqual(proc.returncode == 0, success, proc.stdout + proc.stderr)
        self.assertEqual(list(self.plugins.glob(".crimson-core.*")), [])
        self.assertEqual(list((self.flash / "plugins").glob(".crimson-core.*")), [])
        return proc

    def test_metadata_reproducibility_and_channels(self):
        self.assertEqual(build.build(ROOT, "dev"), self.dev)
        for branch, data in (("dev", self.dev), ("main", self.main)):
            build.check(ROOT, data, branch)
            xml = ET.fromstring(data)
            self.assertEqual(xml.get("name"), "crimson-core")
            self.assertEqual(xml.get("launch"), "Settings/CrimsonCore")
            self.assertEqual(xml.get("icon"), "crimson-core.png")
            self.assertEqual(xml.get("min"), "7.2.0")
            self.assertEqual(xml.get("version"), (ROOT / "VERSION").read_text().strip())
            self.assertEqual(xml.get("pluginURL"),
                             f"https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/{branch}/crimson-core.plg")
            title = "Crimson Core - Dev" if branch == "dev" else "Crimson Core"
            self.assertEqual(xml.findtext("CHANGES").strip().splitlines()[0], f"### {xml.get('version')} · {title}")
            with self.assertRaises(ValueError):
                build.check(ROOT, data, "dev" if branch == "main" else "main")
            self.assertNotIn(b"base64 --decode", data)
            self.assertEqual([x.text for x in xml.findall(".//URL")],
                             [build.package_url(build.CORE, xml.get("version"), branch)])
        with self.assertRaises(ValueError):
            build.check(ROOT, self.dev.replace(b"min=", b"minimum="), "dev")

    def test_first_install_only(self):
        expected = dict(enabled=True, palette='crimson', art='tower', wordmark=False, font='mono',
                        compact=False, glow=True, scan=True, motion=True, integration=True,
                        animated=True, intensity='subtle', speed='normal', particles=True, holidays=False,
                        edge=100, tint=100, chroma=100, shadow='auto', density='standard',
                        graph='gradient', widgetLine='left', widgetAlerts=True,
                        workloadIcons=True, networkLabels=True,
                        cpuWarm=70, cpuHot=90, ramWarm=75, ramHot=90,
                        custom='#29b3fa', surface='classic', apps='enhanced',
                        paletteName='My palette', paletteBorder='#28526b', paletteAccent='#38bdf8', paletteSoft='#92dcff',
                        deviceFont='', heading='inherit', numbers='inherit', code='mono', size='regular', weight='regular',
                        ambient='off', brightness=100, saturation=100, opacity=100, strength=100,
                        vignette=False, halo=False, effects=True, reduce=False, login=True,
                        loginArt='tower', loginLayout='left', loginStyle='glass', loginMotion=True, loginDim=10,
                        loginRate='auto', loginIntensity='cinematic', loginIdle='300', loginHoliday='follow',
                        loginEnvironment=True, loginParticles=True, loginLighting=True, loginReflections=True, loginEvents=True,
                        contrast=False, stripes=False, widgeticons=True, widgetgap='auto', corners='auto',
                        performance='balanced', motionRate='auto', idleMotion='60', presentation='panorama',
                        ambientOpacity=100, ambientScale=100,
                        ambientMotion=True, region='us', holidaySkip='', holidayMotion='normal',
                        profiles='[]', colors='{}', schedule='off', clockDay='07:00', clockNight='19:00',
                        dayProfile='', nightProfile='', rotation='off', rotationList='', rotateLogin=False,
                        imageX=50, imageY=50, mobileX=50, mobileY=50, zoom=100, imageTint=False, imageMove=False)
        expected['linkdisklocation'] = False
        expected['panelSearch'] = True
        expected.update(tempEnabled=True, tempStyle='spectrum', tempLimits='auto',
                        tempBlend=True, tempGlow=True, tempBold=True, tempMute=True,
                        hddWarn=45, hddCrit=55, ssdWarn=60, ssdCrit=70,
                        cpuWarn=75, cpuCrit=90, boardWarn=55, boardCrit=70, gpuWarn=75, gpuCrit=90)
        expected.update(capEnabled=True, capStyle='slim', capColor='spectrum', capLimits='auto',
                        capWarn=80, capCrit=90, capAbsolute=False, capGB=100,
                        capBlend=True, capUsed=True, capFree=True, capTint=True, capMute=True,
                        capBold=True, capGlow=True, capTips=True, capPercent=False)
        expected.update(scheme='dark', lightStart='07:00', darkStart='19:00')
        expected.update({'link' + plugin: True for plugin in (
            'fv', 'ca', 'modern', 'acp', 'ig', 'pct', 'dvm', 'ud', 'fcp', 'scripts', 'updates', 'temps',
            'info', 'streams', 'files', 'gpu', 'nvidia', 'compose', 'ts', 'connect', 'zfs',
            'ab', 'mover', 'preclear', 'smb', 'recycle', 'vmbackup', 'easy', 'diskactivity', 'moverdash', 'integrity',
            'sv', 'usb', 'ipmi', 'fan', 'nut', 'dockerstats', 'netstats', 'plex', 'kuma', 'clients', 'ports',
            'networks', 'fvpro', 'folders', 'tips', 'cache', 'parity', 'viewer')})
        expected = {k:v for k,v in expected.items() if not k.startswith('login') and k != 'rotateLogin'}
        for package in (self.dev, self.main):
            self.execute(package=package)
            self.assertEqual(json.loads(self.settings.read_text()), expected)
            disabled = json.dumps(dict(expected, enabled=False, palette='violet', scan=False, motion=False))
            self.settings.write_text(disabled)
            self.execute(package=package)
            self.execute('remove', package=package)
            self.execute(package=package)
            self.assertEqual(self.settings.read_text(), disabled)
            self.execute('remove', package=package)
            shutil.rmtree(self.config)

    def test_legacy_empty_config_stays_native(self):
        self.config.mkdir()
        (self.flash / "plugins/crimson-core.plg").write_bytes(self.dev)
        self.execute()
        self.assertFalse(self.settings.exists())
        (self.config / 'DISABLE').touch()
        self.execute()
        self.assertFalse(self.settings.exists())
        self.assertTrue((self.config / 'DISABLE').is_file())

    def test_partial_runtime_does_not_block_native_pages(self):
        self.execute()
        # Run the installed page bodies in the same order as the WebGUI.
        # A damaged install must leave even the dashboard and recovery URL usable.
        render = r'''
            $docroot = $argv[1];
            $button = ['name' => 'CrimsonCoreHook'];
            $myPage = ['name' => 'CrimsonCore'];
            if ($argv[2] === 'off') $_GET['crimson-core'] = 'off';
            foreach (['CrimsonCoreHook', 'CrimsonCore'] as $name) {
                [, $body] = explode("\n---\n", file_get_contents("$docroot/plugins/crimson-core/$name.page"), 2);
                eval('?>' . $body);
                echo "native-page-continues\n";
            }'''
        for name in ('Theme.php', 'Conflicts.php', 'Panel.php'):
            helper = self.live / 'lib' / name
            source = helper.read_bytes()
            helper.unlink()
            for mode in ('normal', 'off'):
                with self.subTest(helper=name, mode=mode):
                    result = subprocess.run(['php', '-d', 'display_errors=1', '-r', render,
                                             self.plugins.parent, mode], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(result.stderr, '')
                    self.assertNotIn('Warning:', result.stdout)
                    self.assertEqual(result.stdout.count('native-page-continues'), 2)
                    self.assertIn('DISABLE', result.stdout)
                    self.assertIn('Reinstall', result.stdout)
            helper.write_bytes(source)

    def login_host(self, package=None):
        if package is None:
            self.execute()  # Login depends on the installed split Core.
            self.core_settings = self.settings
            self.dev, self.main = (self.manifests[build.LOGIN, b] for b in ("dev", "main"))
            self.live = self.plugins / build.LOGIN
            self.config = self.flash / "plugins" / build.LOGIN
            self.settings = self.config / "settings.json"
            self.pending = self.pending.with_name("crimson-core-login.plg")
        dynamix = self.plugins / "dynamix"
        self.template = dynamix / "include/.login.php"
        self.style = dynamix / "styles/default-cases.css"
        self.job = self.config / "login.cron"
        self.template.parent.mkdir(parents=True)
        self.style.parent.mkdir(parents=True)
        self.template.write_text(
            '<link rel="stylesheet" href="/webGui/styles/default-cases.css">'
            '<section id="login"><div class="content"><div class="form">'
            '<form method="post" action="/login"></form></div></div></section>')
        self.native = b"/* original */\r\n.case { color: gray }"
        self.style.write_bytes(self.native)
        self.style.chmod(0o640)
        self.assertNotIn('Login styling is unavailable', self.execute(package=package).stdout)
        self.assertTrue(self.style.read_bytes().startswith(self.native))
        self.assertIn(b'/* crimson-core:login:start */' if package else b'/* crimson-core-login:login:start */', self.style.read_bytes())
        self.assertTrue(self.job.is_file())
        settings = json.loads(self.settings.read_text())
        self.assertTrue(settings["login"])
        settings.update(loginArt="dial", loginLayout="right")
        self.settings.write_text(json.dumps(settings))

    def refresh_login(self, success=True):
        sync = subprocess.run(["php", self.live / "login-sync.php", self.config],
                              capture_output=True, text=True, timeout=10)
        self.assertEqual(sync.returncode == 0, success, sync.stderr)
        self.assertEqual(list(self.style.parent.glob("default-cases.css.cc-*")), [])

    def test_login_lifecycle(self):
        self.login_host()
        settings = self.settings.read_bytes()
        template = self.template.read_bytes()
        other = self.config / "other.cron"
        other.write_bytes(b"# Unrelated schedule\n")
        self.refresh_login()
        themed = self.style.read_bytes()
        self.assertTrue(themed.startswith(self.native))
        self.assertEqual(themed.count(b"/* crimson-core-login:login:start */"), 1)
        self.assertEqual(themed.count(b"/* crimson-core-login:login:end */"), 1)
        self.assertIn(b'form[action="/login"]', themed)
        image = re.search(rb'data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)', themed)
        self.assertIsNotNone(image)
        svg = ET.fromstring(base64.b64decode(image[1], validate=True))
        self.assertEqual(svg.get("class"), "mirrored")
        self.assertIn("Socket 318", svg.findtext("{http://www.w3.org/2000/svg}title"))
        self.assertEqual(self.style.stat().st_mode & 0o777, 0o640)
        self.assertIn("/usr/local/emhttp/plugins/crimson-core-login/login-sync.php", self.job.read_text())
        version = self.style.stat().st_mtime
        job_time = self.job.stat().st_mtime_ns
        self.refresh_login()
        self.assertEqual(self.style.stat().st_mtime, version)
        self.assertEqual(self.job.stat().st_mtime_ns, job_time)

        disable = self.config / "DISABLE"
        disable.touch()
        self.refresh_login()
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertGreater(self.style.stat().st_mtime, version)
        self.assertTrue(self.job.exists())  # Must be able to notice recovery ending.
        disable.unlink()
        self.refresh_login()
        self.assertEqual(self.style.read_bytes(), themed)

        self.assertNotIn('Login styling is unavailable', self.execute(package=self.main).stdout)
        self.assertEqual(self.style.read_bytes(), themed)
        shutil.rmtree(self.live)
        self.style.write_bytes(self.native)  # Reboot recreates RAM files.
        self.assertNotIn('Login styling is unavailable', self.execute(package=self.main).stdout)
        self.assertEqual(self.style.read_bytes(), themed)
        added = b"\n.other { border: none }\n"
        self.style.write_bytes(themed + added)
        self.execute("remove", package=self.main)
        self.assertEqual(self.style.read_bytes(), self.native + added)
        self.assertEqual(self.template.read_bytes(), template)
        self.assertFalse(self.job.exists())
        self.assertEqual(other.read_bytes(), b"# Unrelated schedule\n")
        self.assertEqual(self.settings.read_bytes(), settings)

    def test_login_incompatible_host_and_opt_out(self):
        self.login_host()
        self.refresh_login()
        template = self.template.read_bytes()
        self.template.write_text('<section id="other"></section>')
        self.refresh_login(success=False)
        self.assertEqual(self.style.read_bytes(), self.native)
        self.template.write_bytes(template)
        self.refresh_login()
        self.assertNotEqual(self.style.read_bytes(), self.native)
        self.settings.write_text(json.dumps(dict(json.loads(self.settings.read_text()), login=False)))
        self.refresh_login()
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertFalse(self.job.exists())
        disabled = self.settings.read_bytes()
        timestamp = self.style.stat().st_mtime_ns
        self.execute("remove")
        self.execute(package=self.main)
        self.assertEqual(self.settings.read_bytes(), disabled)
        self.assertEqual(self.style.stat().st_mtime_ns, timestamp)
        self.assertFalse(self.job.exists())

    def test_upgrade_without_login_preferences(self):
        self.login_host()
        settings = json.loads(self.settings.read_text())
        legacy = json.dumps({k: v for k, v in settings.items() if not k.startswith("login")})
        self.settings.write_text(legacy)
        self.execute()
        self.assertEqual(self.settings.read_text(), legacy)
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertFalse(self.job.exists())

    def test_login_crlf_markers_preserve_adjacent_rules(self):
        self.login_host()
        suffix = b"\r\n.other { color: navy }\r\n"

        def convert():
            css = self.style.read_bytes()
            self.assertTrue(css.startswith(self.native))
            self.style.write_bytes(self.native + css[len(self.native):].replace(b"\n", b"\r\n") + suffix)

        convert()
        self.refresh_login()
        self.assertEqual(self.style.read_bytes().count(b"/* crimson-core-login:login:start */"), 1)
        self.assertTrue(self.style.read_bytes().startswith(self.native + suffix))
        self.style.write_bytes(self.style.read_bytes().replace(b"\n/* crimson-core-login:login:", b"\r\n/* crimson-core-login:login:"))
        self.execute("remove")
        self.assertEqual(self.style.read_bytes(), self.native + suffix)

    def test_login_refuses_damaged_or_redirected_styles(self):
        self.login_host()
        other = self.base / "unrelated.css"
        other.write_bytes(self.native)
        self.style.unlink()
        self.style.symlink_to(other)
        self.refresh_login(success=False)
        self.assertTrue(self.style.is_symlink())
        self.assertEqual(other.read_bytes(), self.native)
        self.style.unlink()
        damaged = self.native + b"\n/* crimson-core-login:login:start */\n.keep { color: red }"
        self.style.write_bytes(damaged)
        self.refresh_login(success=False)
        self.assertEqual(self.style.read_bytes(), damaged)
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        self.execute("remove", success=False)
        self.assertEqual(self.pending.read_bytes(), self.dev)
        self.assertEqual(self.style.read_bytes(), damaged)
        self.assertTrue(self.live.exists())

    def test_login_sync_failure_restores_native_styles(self):
        self.login_host()
        # A different owner of login.cron must never lose its job.
        self.job.write_bytes(b"# existing schedule\n")
        self.refresh_login(success=False)
        self.assertEqual(self.job.read_bytes(), b"# existing schedule\n")
        self.assertEqual(self.style.read_bytes(), self.native)

        self.job.unlink()
        self.refresh_login()
        self.assertNotEqual(self.style.read_bytes(), self.native)
        (self.live / "assets/login-dial.svg").unlink()
        self.refresh_login(success=False)
        self.assertEqual(self.style.read_bytes(), self.native)
        # Reinstallation repairs missing artwork using the retained settings.
        self.assertNotIn('Login styling is unavailable', self.execute().stdout)
        self.assertNotEqual(self.style.read_bytes(), self.native)
        self.assertTrue(self.job.is_file())

        (self.live / "login-sync.php").unlink()
        self.execute("remove")
        self.assertFalse(self.live.exists())
        self.assertFalse(self.job.exists())
        self.assertEqual(self.style.read_bytes(), self.native)
        self.execute()
        (self.live / "login-sync.php").unlink()
        (self.live / "lib/LoginRecovery.php").unlink()
        self.execute("remove")
        self.assertFalse(self.live.exists())
        self.assertFalse(self.job.exists())
        self.assertEqual(self.style.read_bytes(), self.native)
        self.execute()
        self.job.write_bytes(b"# replacement schedule\n")
        self.execute("remove")
        self.assertEqual(self.job.read_bytes(), b"# replacement schedule\n")
        self.assertEqual(self.style.read_bytes(), self.native)

    def test_first_install_write_failure_is_retryable(self):
        # Allow PHP to create directories and the lock, then fail its first write.
        php = self.base / "php"
        php.write_text('#!/bin/bash\nulimit -c 0\nulimit -f 0\nexec ' +
                       shlex.quote(shutil.which("php")) + ' "$@"\n')
        php.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"])
        failure = self.execute(success=False, env=env)
        self.assertIn("Could not save first-install preferences", failure.stderr)
        self.assertFalse(self.settings.exists())
        self.assertFalse(self.live.exists())
        self.execute()
        self.assertTrue(json.loads(self.settings.read_text())["enabled"])

    def test_first_install_preserves_preferences_created_during_setup(self):
        # Simulate recovery files restored from backup before preferences are published.
        shim = self.base / "mv"
        shim.write_text('''#!/bin/bash
set -e
if [[ "${!#}" == "$CONFIG_PATH/settings.json" ]]; then
    echo '{"enabled":false}' > "$CONFIG_PATH/settings.json"
    touch "$CONFIG_PATH/DISABLE"
fi
exec /bin/mv "$@"
''')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"], CONFIG_PATH=str(self.config))
        self.execute(success=False, env=env)
        self.assertFalse(self.live.exists())
        self.execute()
        self.assertEqual(self.settings.read_text(), '{"enabled":false}\n')
        self.assertTrue((self.config / "DISABLE").is_file())

    def test_install_upgrade_reboot_and_remove(self):
        self.execute()
        self.assertTrue(self.settings.is_file())
        source = ROOT / "src"
        contents = build.assemble(ROOT, build.REQUIRED, build.CORE)
        expected = set(map(Path, contents))
        actual = {p.relative_to(self.live) for p in self.live.rglob("*") if p.is_file()}
        self.assertEqual(actual, expected | {Path(".crimson-core"), Path("release.json")})
        self.assertEqual((self.live / "release.json").read_bytes(), build.release_info(ROOT, "dev"))
        self.assertFalse((self.live / ".login-status").exists())
        self.assertEqual((self.live / ".crimson-core").read_text(), "Crimson Core\n")
        page = (self.live / "CrimsonCore.page").read_text()
        self.assertEqual(re.findall(r'^Menu=(.*)$', page, re.MULTILINE), ['"Utilities"'])
        self.assertEqual(re.findall(r'^Title=(.*)$', page, re.MULTILINE), ['"Crimson Core (Theme)"'])
        for rel in expected:
            content = contents[rel.as_posix()]
            if rel == Path("README.md"):
                self.assertEqual(content, b"<div>Style Unraid with light or dark colors, animated headers, "
                                          b"scheduled profiles, 15 fonts and matching App Store cards.</div>\n")
                content = b"#### Crimson Core - Dev\n\n" + content
            self.assertEqual((self.live / rel).read_bytes(), content)
            self.assertEqual((self.live / rel).stat().st_mode & 0o777, 0o644)
        saved = b'{"enabled":true}'
        self.settings.write_bytes(saved)
        (self.config / "DISABLE").touch()
        other = self.plugins / "other-plugin"
        other.mkdir()
        (self.live / "holiday-start.js").touch()
        self.execute(package=self.main)
        self.assertFalse((self.live / "holiday-start.js").exists())
        self.assertTrue((self.live / "appearance.js").is_file())
        description = (self.live / "README.md").read_text()
        self.assertEqual(description, "#### Crimson Core\n\n" + (source / "README.md").read_text())
        self.assertEqual(self.settings.read_bytes(), saved)
        shutil.rmtree(self.live)  # RAM filesystem is empty after reboot.
        self.execute(package=self.main)
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.main)
        self.execute("remove", package=self.main)
        self.assertFalse(self.live.exists())
        self.assertFalse(self.pending.exists())
        self.assertTrue(other.is_dir())
        self.assertTrue((self.config / "DISABLE").is_file())
        self.assertEqual(self.settings.read_bytes(), saved)
        self.execute("remove")  # idempotent when runtime has disappeared

    def test_damaged_upgrade_preserves_old_runtime(self):
        self.execute()
        marker = self.live / "still-installed"
        marker.touch()
        wrong_hash = re.sub(rb"'[0-9a-f]{64}'", b"'" + b"0" * 64 + b"'", self.main, count=1)
        failure = self.execute(package=wrong_hash, success=False)
        self.assertIn("Damaged payload", failure.stderr)
        self.assertTrue(marker.exists())

    def test_next_boot_update_follows_channel_and_version(self):
        self.pending.parent.mkdir()
        other = self.pending.with_name("unrelated.plg")
        other.write_bytes(b"another plugin")
        for branch, current, opposite in (("dev", self.dev, self.main), ("main", self.main, self.dev)):
            self.execute(package=current)
            version = ET.fromstring(current).get("version").encode()
            for candidate, queued_version, keep in (
                    (current, b"2020.01.01.01", False), (current, version, False),
                    (current, b"2099.01.01.01", True), (opposite, b"2099.01.01.01", False)):
                with self.subTest(branch=branch, version=queued_version, keep=keep):
                    queued = candidate.replace(version, queued_version)
                    self.pending.write_bytes(queued)
                    self.execute(package=current)
                    self.assertEqual(self.pending.exists(), keep)
                    if keep:
                        self.assertEqual(self.pending.read_bytes(), queued)
                    self.assertEqual(other.read_bytes(), b"another plugin")

    def test_invalid_or_redirected_queue_preserves_installed_copy(self):
        self.execute()
        marker = self.live / "still-installed"
        marker.touch()
        self.pending.parent.mkdir()
        for raw in (b"unrecognized data", self.dev[:72],
                    self.dev.replace(b'name="crimson-core"', b'name="another-plugin"'),
                    self.dev.replace(b"/dev/crimson-core.plg", b"/other/crimson-core.plg"),
                    self.dev.replace(b"<CHANGES>", b"<FILE><URL>other</URL></FILE><CHANGES>")):
            self.pending.write_bytes(raw)
            self.execute(package=self.main, success=False)
            self.execute("remove", success=False)
            self.assertTrue(marker.exists())
            self.assertEqual(self.pending.read_bytes(), raw)
            self.assertEqual(list(self.config.glob(".queued.*")), [])
        self.pending.unlink()
        target = self.base / "unrelated.plg"
        target.write_bytes(self.dev)
        self.pending.symlink_to(target)
        self.execute(package=self.main, success=False)
        self.execute("remove", success=False)
        self.assertTrue(marker.exists())
        self.assertTrue(self.pending.is_symlink())
        self.assertEqual(target.read_bytes(), self.dev)

    def test_previous_dev_and_main_queue_layouts(self):
        if not shutil.which("git") or not (ROOT / ".git").exists():
            self.skipTest("Requires local installer history")
        self.pending.parent.mkdir()
        # Both ends of the two pre-list.js generations, then the first
        # installer with list.js. Each is the real committed payload.
        for ref in ("a0756ebb02747dc99bc98d9da91a280f91e1ce2b", "f14c8aeb435bbb7a54fa544c9db847697f4123ea",
                    "3c70772e6e76b4c6c0852c0e2d22187c813c5ed3", "14fef06d5dff2777db58a22463706823067fa876",
                    "9cbe765503b09cb0d95befbf56788003cf0e3785",
                    "2a1b28ff22dcce11be2c694f64bf0863cf47aab0", "9b05c9f17a4cde47b0442780d7c2c7aecba04d54",
                    "0ac0784355e7a78572b4f18dbdbc60352197b443",  # Last build before the separate gallery.
                    "837eb8d9f2509d53888af6f29ed7b3e9f54ba969",  # Last build before saved settings comparison.
                    "bc3c4de9d64ee9d0ae906a045f49e89972a38a7e",  # Last 41-scene login inventory.
                    "v2026.12.25.05", "v2026.12.26.01", "v2026.12.27.09", "v2026.12.30.16"):
            with self.subTest(ref=ref):
                previous = subprocess.run(["git", "show", ref + ":crimson-core.plg"], cwd=ROOT, capture_output=True)
                if previous.returncode:
                    self.skipTest("Historical installer absent from shallow checkout")
                self.pending.write_bytes(previous.stdout)
                self.execute()
                self.assertFalse(self.pending.exists())
                self.assertEqual(list(self.config.glob(".queued.*")), [])

    def test_incomplete_payload_never_promoted_or_left_in_queue(self):
        self.execute()
        marker = self.live / "still-installed"
        self.pending.parent.mkdir()
        version = ET.fromstring(self.dev).get("version").encode()
        for problem in ("only pages", "lib/Theme.php", "release.json", "empty css", "assets/fonts/inter.woff2",
                        "assets/signal-tower.svg", "apps-preview.css", "list.js", "review.js", "gallery.js", "temperatures.js", "temperatures.css", "lib/Temperatures.php"):
            with self.subTest(problem=problem):
                # Preserve a valid XZ stream, checksum and both page entries.
                # These cases exercise the runtime inventory itself.
                out = BytesIO()
                with tarfile.open(fileobj=out, mode="w") as tar:
                    for path in (*build.runtime_names(build.REQUIRED,build.CORE), "release.json"):
                        if path == problem or (problem == "only pages" and not path.endswith(".page")):
                            continue
                        info = tarfile.TarInfo(path)
                        info.size = int(not (problem == "empty css" and path == "theme.css"))
                        tar.addfile(info, BytesIO(b"x"))
                compressed = lzma.compress(out.getvalue())
                self.packages[build.sha256(compressed)] = compressed
                broken = build.manifest(ROOT, compressed, "dev")
                cache = self.pending.parent / build.CORE
                cache.mkdir(exist_ok=True)
                (cache / "crimson-core-2099.01.01.01.tar.xz").write_bytes(compressed)
                broken = broken.replace(version, b"2099.01.01.01")
                marker.touch()
                failure = self.execute(package=broken, success=False)
                self.assertIn("Missing WebGUI assets", failure.stderr)
                self.assertTrue(marker.exists())
                self.pending.write_bytes(broken)
                before = set(self.config.glob(".queued.*"))
                self.execute()
                self.assertFalse(marker.exists())
                self.assertFalse(self.pending.exists())
                backup, = set(self.config.glob(".queued.*")) - before
                self.assertEqual((backup / "installer.bak").read_bytes(), broken)

    def test_removal_preserves_damaged_and_concurrent_queue_entries(self):
        self.login_host()
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        previous = self.style.read_bytes()
        job = self.job.read_bytes()
        shim = self.base / "cmp"
        shim.write_text('#!/bin/bash\nprintf replacement > "$4"\nexec /usr/bin/cmp "$@"\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"])
        self.execute("remove", env=env, success=False)
        self.assertEqual(self.pending.read_bytes(), b"replacement")
        self.assertEqual(self.style.read_bytes(), previous)
        self.assertEqual(self.job.read_bytes(), job)
        self.assertTrue(self.live.is_dir())
        self.assertEqual(list(self.config.glob(".queued.*")), [])
        # A second download arriving after the comparison must also survive.
        replacement = self.base / "download"
        replacement.write_bytes(self.main)
        shim.write_text('#!/bin/bash\n/usr/bin/cmp "$@" || exit 1\n'
                        '[[ ! -e "$DOWNLOAD" ]] || exec /bin/mv -T -- "$DOWNLOAD" "$QUEUE"\n')
        damaged = self.dev[:len(self.dev)//2]
        self.pending.write_bytes(damaged)
        self.execute("remove", env=dict(env, QUEUE=str(self.pending), DOWNLOAD=str(replacement)))
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertFalse(self.live.exists())
        self.assertEqual(self.pending.read_bytes(), self.main)
        backup, = self.config.glob(".queued.*/installer.bak")
        self.assertEqual(backup.read_bytes(), damaged)

    def test_invalid_next_boot_dates_and_payloads_are_preserved(self):
        self.execute()
        marker = self.live / "still-installed"
        self.pending.parent.mkdir()
        version = ET.fromstring(self.dev).get("version").encode()
        newer = self.dev.replace(version, b"2096.02.29.01")
        # A leap day is valid when the year is a leap year.
        self.pending.write_bytes(newer)
        self.execute()
        self.assertEqual(self.pending.read_bytes(), newer)
        header = newer.split(b"<CHANGES>")[0] + b"</PLUGIN>"
        payload = ET.fromstring(newer).findtext("FILE/SHA256").encode()
        broken = payload[:20] + (b"a" if payload[20] != 97 else b"b") + payload[21:]
        for problem, queued in {
            "non-leap date": newer.replace(b"2096.02.29.01", b"2100.02.29.01"),
            "impossible month": newer.replace(b"2096.02.29.01", b"2024.13.01.01"),
            "zero revision": newer.replace(b"2096.02.29.01", b"2024.12.01.00"),
            "header only": header,
            "truncated installer": newer[:len(newer) // 2],
            "no install action": newer.replace(b'Method="install"', b'Method="other"'),
            "checksum mismatch": newer.replace(payload, broken, 1),
            "invalid sha256": newer.replace(payload, b"!"),
            "invalid archive": build.manifest(ROOT, lzma.compress(b"not a tar"), "main"),
            "empty archive": build.manifest(ROOT, lzma.compress(bytes(1024)), "dev"),
        }.items():
            with self.subTest(problem=problem):
                if problem in ("invalid archive", "empty archive"):
                    cache = self.pending.parent / build.CORE
                    cache.mkdir(exist_ok=True)
                    (cache / Path(ET.fromstring(queued).find("FILE").get("Name")).name).write_bytes(
                        lzma.compress(b"not a tar" if problem == "invalid archive" else bytes(1024)))
                marker.touch()
                self.pending.write_bytes(queued)
                before = set(self.config.glob(".queued.*"))
                repaired = self.execute()
                self.assertIn("damaged next-boot installer preserved", repaired.stderr)
                self.assertFalse(self.pending.exists())
                self.assertFalse(marker.exists())
                backup, = set(self.config.glob(".queued.*")) - before
                self.assertEqual((backup / "installer.bak").read_bytes(), queued)
                self.assertEqual(list(backup.rglob("*.plg")), [])
        backups = set(self.config.glob(".queued.*"))
        self.execute()
        self.assertEqual(set(self.config.glob(".queued.*")), backups)
        self.assertFalse(self.pending.exists())

    def test_failed_promotion_rolls_back(self):
        self.execute()
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        marker = self.live / "still-installed"
        marker.touch()
        # Fail only the final rename, allowing the cleanup trap to restore old/.
        shim = self.base / "mv"
        shim.write_text('#!/bin/bash\n[[ "$3" == */new ]] && exit 1\nexec /bin/mv "$@"\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"])
        self.execute(package=self.main, success=False, env=env)
        self.assertTrue(marker.exists())
        self.assertEqual(self.pending.read_bytes(), self.dev)

    def test_interrupted_promotion_restores_old_runtime_and_registration(self):
        hooks = self.plugins / "dynamix.plugin.manager/post-hooks"
        hooks.mkdir(parents=True)
        hook = hooks / "crimson-core-login-sync"
        self.login_host()
        hook.write_bytes(hook.read_bytes() + b"# previous hook\n")
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        previous = {path: path.read_bytes() for path in
                    (self.live / "release.json", hook, self.style, self.job, self.settings, self.pending)}
        inode = self.live.stat().st_ino
        # Signal the parent after the kernel has promoted the directory.
        # The shell hasn't yet executed the statement following mv.
        shim = self.base / "mv"
        shim.write_text('#!/bin/bash\n/bin/mv "$@" || exit 1\n'
                        'if [[ "$3" == */new && "$4" == "$LIVE" ]]; then kill -TERM "$PPID"; fi\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"], LIVE=str(self.live))
        self.execute(package=self.main, success=False, env=env)
        self.assertEqual(self.live.stat().st_ino, inode)
        for path, content in previous.items():
            self.assertEqual(path.read_bytes(), content)
        self.assertEqual(list(self.config.glob(".queued.*")), [])
        self.execute(package=self.main)
        self.assertEqual(json.loads((self.live / "release.json").read_text())["channel"], "main")
        self.assertNotIn(b"# previous hook", hook.read_bytes())
        self.assertFalse(self.pending.exists())

    def test_queue_delete_failure_aborts_install_and_remove(self):
        hooks = self.plugins / "dynamix.plugin.manager/post-hooks"
        hooks.mkdir(parents=True)
        self.login_host()
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        previous = {path: path.read_bytes() for path in
                    (self.live / "release.json", hooks / "crimson-core-login-sync",
                     self.style, self.job, self.settings, self.pending)}
        inode = self.live.stat().st_ino
        shim = self.base / "rm"
        shim.write_text('#!/bin/bash\n[[ "$2" == */installer.bak ]] && exit 1\nexec /bin/rm "$@"\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"])
        for action in ("install", "remove"):
            with self.subTest(action=action):
                result = self.execute(action, package=self.main, success=False, env=env)
                self.assertIn("Could not clear the queued update", result.stderr)
                self.assertEqual(self.live.stat().st_ino, inode)
                for path, content in previous.items():
                    self.assertEqual(path.read_bytes(), content)
                self.assertEqual(list(self.config.glob(".queued.*")), [])
        self.execute("remove")
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertFalse(self.live.exists())
        self.assertFalse(self.job.exists())
        self.assertFalse(self.pending.exists())

    def test_late_removal_failure_preserves_concurrent_download(self):
        self.login_host()
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        other = self.base / "replacement"
        other.write_bytes(self.main)
        shim = self.base / "php"
        shim.write_text('#!/bin/bash\nif [[ "$3" == */default-cases.css ]]; then\n'
                        '  mv -T -- "$DOWNLOAD" "$QUEUE"\n  exit 1\nfi\n'
                        'exec ' + shlex.quote(shutil.which("php")) + ' "$@"\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"],
                   DOWNLOAD=str(other), QUEUE=str(self.pending))
        result = self.execute("remove", success=False, env=env)
        self.assertIn("preserved queue entry", result.stderr)
        self.assertEqual(self.pending.read_bytes(), self.main)
        backup, = self.config.glob(".queued.*/installer.bak")
        self.assertEqual(backup.read_bytes(), self.dev)
        self.assertTrue(self.live.exists())
        self.assertTrue(self.job.is_file())
        self.assertNotEqual(self.style.read_bytes(), self.native)

    def test_concurrent_queue_replacement_rolls_back(self):
        self.execute()
        marker = self.live / "still-installed"
        marker.touch()
        self.pending.parent.mkdir()
        self.pending.write_bytes(self.dev)
        # Simulate a new download between checking the queue and committing the install.
        shim = self.base / "cmp"
        shim.write_text('#!/bin/bash\nprintf replacement > "$4"\nexec /usr/bin/cmp "$@"\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"])
        self.execute(package=self.main, success=False, env=env)
        self.assertEqual(self.pending.read_bytes(), b"replacement")
        self.assertTrue(marker.exists())
        self.assertEqual(list(self.config.glob(".queued.*")), [])

    def test_new_download_after_queue_comparison_survives(self):
        self.execute()
        self.pending.parent.mkdir()
        replacement = self.base / "new-download"
        shim = self.base / "cmp"
        # Complete another download after the final comparison has succeeded.
        shim.write_text('#!/bin/bash\n/usr/bin/cmp "$@" || exit 1\n'
                        '[[ ! -e "$DOWNLOAD" ]] || exec /bin/mv -T -- "$DOWNLOAD" "$QUEUE"\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"],
                   QUEUE=str(self.pending), DOWNLOAD=str(replacement))
        for queued in (self.dev, self.dev[:len(self.dev)//2]):
            with self.subTest(damaged=queued != self.dev):
                self.pending.write_bytes(queued)
                replacement.write_bytes(self.main)
                self.execute(package=self.main, env=env)
                self.assertFalse(replacement.exists())
                self.assertEqual(self.pending.read_bytes(), self.main)
                backups = list(self.config.glob(".queued.*/installer.bak"))
                self.assertEqual([f.read_bytes() for f in backups], [] if queued == self.dev else [queued])

    def test_queue_storage_failure_keeps_prior_installation(self):
        self.execute()
        marker = self.live / "still-installed"
        marker.touch()
        self.pending.parent.mkdir()
        damaged = self.main[:len(self.main)//2]
        self.pending.write_bytes(damaged)
        shim = self.base / "mktemp"
        shim.write_text('#!/bin/bash\n[[ "$2" == */.queued.* ]] && exit 1\nexec /usr/bin/mktemp "$@"\n')
        shim.chmod(0o755)
        env = dict(os.environ, PATH=str(self.base) + ":" + os.environ["PATH"])
        self.execute(success=False, env=env)
        self.assertTrue(marker.exists())
        self.assertEqual(self.pending.read_bytes(), damaged)
        self.assertEqual(list(self.config.glob(".queued.*")), [])

    def test_refuse_busy_and_unknown_destinations(self):
        with (self.runtime / "crimson-core.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.execute(success=False)
        elsewhere = self.base / "other"
        elsewhere.mkdir()
        self.live.symlink_to(elsewhere)
        self.execute(success=False)
        self.execute("remove", success=False)
        self.live.unlink()
        self.live.mkdir()
        self.execute(success=False)
        self.execute("remove", success=False)
        self.assertTrue(self.live.is_dir())
        self.live.rmdir()
        shutil.rmtree(self.config)
        self.config.symlink_to(elsewhere)
        self.execute(success=False)
        self.assertFalse(self.live.exists())

    def test_locks_preserve_existing_contents_and_refuse_redirection(self):
        for lock in (self.runtime / 'crimson-core.lock', self.plugins / '.crimson-core-login.lock'):
            with self.subTest(lock=lock.name):
                lock.write_bytes(b'existing lock')
                self.execute()
                self.assertEqual(lock.read_bytes(), b'existing lock')
                lock.unlink()
                lock.symlink_to(self.settings)
                before = self.settings.read_bytes()
                self.execute(success=False)
                self.execute('remove', success=False)
                self.assertEqual(self.settings.read_bytes(), before)
                self.assertTrue(self.live.is_dir())
                lock.unlink()

    def test_source_symlinks_are_rejected(self):
        src = self.base / "src"
        src.mkdir()
        for name in build.REQUIRED:
            (src / name).parent.mkdir(exist_ok=True, parents=True)
            (src / name).write_bytes(b"fixture")
        (src / "lib/runtime-files.json").write_text(json.dumps(build.runtime_inventory(src)))
        (src / "linked.css").symlink_to(src / "README.md")
        with self.assertRaises(ValueError):
            build.source_tar(self.base)

    def test_only_declared_runtime_paths_can_ship(self):
        # Source archives lack a Git index. The same manifest applies there.
        src = self.base / "src"
        shutil.copytree(ROOT / "src", src)
        for name in ("VERSION", "CHANGELOG.md"):
            shutil.copyfile(ROOT / name, self.base / name)
        self.assertEqual(build.source_tar(self.base), build.source_tar(ROOT))
        inventory = src / "lib/runtime-files.json"
        stale = build.runtime_inventory(src)
        del stale["theme.css"]
        inventory.write_text(json.dumps(stale))
        with self.assertRaisesRegex(ValueError, "Stale runtime file list"):
            build.source_tar(self.base)
        shutil.copyfile(ROOT / "src/lib/runtime-files.json", inventory)
        for extra in ("lib/local.php", "assets/private.json", "node_modules/acme/package.json"):
            with self.subTest(path=extra):
                path = src / extra
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("local development data")
                with self.assertRaisesRegex(ValueError, "outside the runtime manifest"):
                    build.source_tar(self.base)
                path.unlink()


if __name__ == "__main__":
    unittest.main(verbosity=2)
