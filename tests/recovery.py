"""Regression cases for settings and recovery in the disposable installer host."""
from contextlib import ExitStack
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


class RecoveryTests:
    def test_damaged_modules_do_not_print_into_hook(self):
        self.login_host()
        theme = self.live / 'lib/Recovery.php'
        theme.write_text(theme.read_text().replace('/boot/config/plugins/crimson-core', str(self.config)))
        code = r'''$docroot = $argv[1];
            $button = ['name'=>'CrimsonCoreHook'];
            $myPage = ['name'=>'AddContainer'];
            [, $body] = explode("\n---\n", file_get_contents("$docroot/plugins/crimson-core/CrimsonCoreHook.page"), 2);
            ob_start();
            echo "native-start";
            eval('?>' . $body);
            echo "native-end";
            echo ob_get_clean();'''
        def hook():
            return subprocess.check_output(['php', '-d', 'display_errors=1', '-r', code, self.plugins.parent], text=True)
        self.assertIn('ports.js', hook())
        for name in ('Conflicts','Locale','Profiles','Integrations','Theme','Ports'):
            with self.subTest(name=name):
                path = self.live / 'lib' / (name+'.php')
                original = path.read_bytes()
                path.write_bytes(b'unexpected-module-output')
                output = hook()
                self.assertNotIn('unexpected-module-output', output)
                self.assertTrue(output.startswith('native-start') and output.endswith('native-end'))
                self.assertNotIn('ports.js', output)
                self.assertEqual('theme.css' in output, name == 'Ports')
                path.write_bytes(original)
        self.assertIn('ports.js', hook())

    def test_nonempty_corrupt_runtime_files(self):
        self.login_host()
        code = r'''namespace CrimsonCore;
            require $argv[1];
            loadHealth();
            echo json_encode(healthReport([], $argv[2])['missingAssets']);'''
        def issues():
            return json.loads(subprocess.check_output(['php', '-r', code, self.live / 'lib/Theme.php', self.config]))
        self.assertEqual(issues(), [])
        for name in ('assets/login-holidays/countdown.svg','lib/Ports.php','login-sync.php'):
            with self.subTest(name=name):
                path = self.live / name
                original = path.read_bytes()
                path.write_bytes(original[:len(original)//2])
                self.assertIn(name, issues())
                path.write_bytes(b'x' * len(original))
                self.assertIn(name, issues())
                path.write_bytes(original)
                self.assertEqual(issues(), [])

    def test_recovery_requires_exact_referenced_artwork(self):
        self.login_host()
        code = r'''namespace CrimsonCore;
            require $argv[1];
            loadHealth();
            $dir = $argv[2];
            $report = healthReport([], $dir);
            echo json_encode([$report['artworkIssues'], recoveryPoint($dir,'applied')[0] !== null,
                              recoveryPoint($dir,'previous')[0] !== null]);'''
        def check():
            return json.loads(subprocess.check_output(['php','-r',code,self.live/'lib/Theme.php',self.config]))
        current = json.loads(self.settings.read_bytes())
        (self.config/'settings.applied.json').write_text(json.dumps(current))
        (self.config/'settings.previous.json').write_text(json.dumps(dict(current,art='orbit')))
        path = self.live/'assets/signal-tower.svg'
        original = path.read_bytes()
        self.assertEqual(check(), [[],True,True])
        path.write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>')
        self.assertEqual(check(), [['signal-tower.svg'],False,True])
        path.write_bytes(original)
        self.assertEqual(check(), [[],True,True])

    def test_failed_publish_preserves_both_recovery_points(self):
        self.login_host()
        code = r'''namespace CrimsonCore;
            function rename($from, $to) {
                return ($GLOBALS['fail'] ?? '') !== $to && \rename($from, $to);
            }
            require $argv[1];
            $dir = $argv[2];
            $base = readConfig($dir)[0];
            if (!storeConfig(['palette'=>'cobalt'] + $base, $dir)) exit(1);
            $GLOBALS['fail'] = "$dir/settings.json";
            if (storeConfig(['palette'=>'emerald'] + $base, $dir) || restoreNative($dir)) exit(2);
            if (readConfig($dir)[0]['palette'] !== 'cobalt' || readSnapshot($dir,'previous')['palette'] !== 'crimson') exit(3);
            unset($GLOBALS['fail']);
            if (!storeConfig(['palette'=>'emerald'] + $base, $dir) || readSnapshot($dir,'previous')['palette'] !== 'cobalt') exit(4);
            if (glob("$dir/.previous-*")) exit(5);
            // Failure after the active commit must leave both copies recoverable.
            $GLOBALS['fail'] = "$dir/settings.previous.json";
            if (!storeConfig(['palette'=>'frost'] + $base, $dir)) exit(6);'''
        result = subprocess.run(['php', '-r', code, self.live / 'lib/Theme.php', self.config],
                                capture_output=True, text=True, check=True)
        self.assertIn('.previous-', result.stderr)
        self.assertEqual(list(self.config.glob('.new-*')), [])
        self.assertEqual(json.loads(self.settings.read_text())['palette'], 'frost')
        self.assertEqual(json.loads((self.config / 'settings.previous.json').read_text())['palette'], 'cobalt')
        [fallback] = self.config.glob('.previous-*')
        self.assertEqual(json.loads(fallback.read_text())['palette'], 'emerald')

    def test_calendar_failure_cannot_promote_recovery(self):
        self.login_host()
        code = r'''namespace CrimsonCore;
            require $argv[1];
            syncLogin($argv[2], [], date: new \DateTimeImmutable('2026-12-31 12:00'));
            echo json_encode(healthReport([], $argv[2])['missingAssets']);'''
        def tick():
            return json.loads(subprocess.check_output(['php', '-r', code, self.live / 'lib/Login.php', self.config]))
        settings = dict(json.loads(self.settings.read_text()), holidays=True, region='us')
        self.settings.write_text(json.dumps(settings))
        self.assertEqual(tick(), [])
        applied = self.config / 'settings.applied.json'
        good = applied.read_bytes()
        self.assertEqual(json.loads(good)['palette'], 'crimson')
        calendar = self.live / 'calendars/us.json'
        original = calendar.read_bytes()
        calendar.write_text('{}')
        self.settings.write_text(json.dumps(dict(settings, palette='emerald')))
        self.assertIn('calendars/us.json', tick())
        self.assertEqual(applied.read_bytes(), good)
        calendar.write_bytes(original)
        self.assertEqual(tick(), [])
        self.assertEqual(json.loads(applied.read_bytes())['palette'], 'emerald')

    def test_historical_stable_round_trip(self):
        # Exercise the exact published package if history is available. Source
        # archives and shallow CI checkouts still run the schema fixtures.
        root = Path(__file__).resolve().parents[1]
        if not shutil.which('git') or not (root / '.git').exists():
            self.skipTest('Requires the local v2026.12.25.05 tag')
        tag = subprocess.run(['git', 'show', 'v2026.12.25.05:crimson-core.plg'], cwd=root, capture_output=True)
        if tag.returncode:
            self.skipTest('Historical release absent from shallow checkout')
        stable = tag.stdout
        self.assertEqual(hashlib.sha256(stable).hexdigest(),
                         'd20ed22a3a112ad94473937b0b023a3e975afd45fc79dce097a25b94fd51e02c')
        self.login_host(package=stable)
        original = self.settings.read_bytes()
        self.assertNotIn('profiles', json.loads(original))
        self.execute()
        self.assertEqual(self.settings.read_bytes(), original)
        self.assertNotEqual(self.style.read_bytes(), self.native)
        edit = r'''namespace CrimsonCore; require $argv[1];
            [$config, $invalid] = readConfig($argv[2]);
            if ($invalid || $config['loginArt'] !== 'dial' || $config['profiles'] !== '[]') exit(1);
            $config['art'] = 'storm'; $config['font'] = 'inter';
            exit(storeConfig($config, $argv[2]) ? 0 : 1);'''
        subprocess.run(['php', '-r', edit, self.live / 'lib/Theme.php', self.config], check=True)
        self.refresh_login()
        dev = self.settings.read_bytes()
        self.assertEqual(json.loads(dev)['art'], 'storm')
        self.execute(package=stable)
        # Older builds treat the extra fields as unsupported and leave them
        # untouched. The ordinary WebGUI and login must both stay accessible.
        self.assertEqual(self.style.read_bytes(), self.native)
        self.assertEqual(self.settings.read_bytes(), dev)
        check = r'''namespace CrimsonCore; require $argv[1];
            [$config, $invalid] = readConfig($argv[2]); exit($invalid && !$config["enabled"] ? 0 : 1);'''
        subprocess.run(['php', '-r', check, self.live / 'lib/Theme.php', self.config], check=True)
        self.execute()
        self.assertEqual(self.settings.read_bytes(), dev)
        self.assertNotEqual(self.style.read_bytes(), self.native)
        self.assertEqual(json.loads((self.config / 'settings.applied.json').read_text()), json.loads(dev))
        self.assertEqual(list(self.config.glob('settings.json.*.bak')), [])

    def test_simultaneous_settings_saves(self):
        self.login_host()
        old = json.loads(self.settings.read_text())
        worker = r'''namespace CrimsonCore; require $argv[1];
            [$settings, $invalid] = readConfig($argv[2]);
            $revision = configRevision($settings, $invalid, $argv[2]);
            $settings['loginDim'] = (int)$argv[3];
            echo "ready\n";
            try { exit(storeConfig($settings, $argv[2], revision: $revision) ? 0 : 1); }
            catch (StaleConfig $e) { exit(2); }'''
        with ExitStack() as stack:
            # Hold the real settings lock until all writers have captured
            # the same revision. No timing delays or sleeps are needed.
            writers = {}
            with (self.config / '.settings.lock').open('a') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                for dim in (15, 20, 25, 30):
                    args = ['php', '-r', worker, self.live / 'lib/Theme.php', self.config, str(dim)]
                    proc = stack.enter_context(subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE))
                    self.assertEqual(proc.stdout.readline(), b'ready\n')
                    writers[dim] = proc
            for proc in writers.values():
                self.assertEqual(proc.communicate(timeout=5), (b'', b''))
            self.assertEqual(sorted(p.returncode for p in writers.values()), [0, 2, 2, 2])
            winner = next(dim for dim, proc in writers.items() if proc.returncode == 0)
        self.assertEqual(json.loads(self.settings.read_text()), dict(old, loginDim=winner))
        self.assertEqual(json.loads((self.config / 'settings.previous.json').read_text()), old)
        self.assertEqual(list(self.config.glob('.new-*')), [])
        self.refresh_login()
        self.assertIn(f'--cc-dim:{winner}%'.encode(), self.style.read_bytes())

    def test_interrupted_settings_write(self):
        self.login_host()
        saved = self.settings.read_bytes()
        helper = self.live / 'lib/Theme.php'
        original = helper.read_text()
        checkpoint = 'if ($tmp === null) return false;'
        self.assertEqual(original.count(checkpoint), 1)
        helper.write_text(original.replace(checkpoint, r'echo "staged\n"; fgets(STDIN); ' + checkpoint))
        worker = r'''namespace CrimsonCore; require $argv[1]; restoreNative($argv[2]);'''
        command = ['php', '-r', worker, helper, self.config]
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            self.assertEqual(proc.stdout.readline(), b'staged\n')
            proc.kill()
            proc.wait(timeout=5)
        self.assertEqual(self.settings.read_bytes(), saved)
        self.assertEqual(len(list(self.config.glob('.new-*'))), 1)
        helper.write_text(original)
        subprocess.run(command, check=True, timeout=5)
        self.assertEqual(json.loads(self.settings.read_text()), dict(json.loads(saved), enabled=False))
        self.assertEqual(json.loads((self.config / 'settings.previous.json').read_text()), json.loads(saved))
