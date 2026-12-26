"""Regression cases for settings and recovery in the disposable installer host."""
from contextlib import ExitStack
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


class RecoveryTests:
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
        checkpoint = 'if (!$ok || !$closed || @file_get_contents($tmp) !== $data)'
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
