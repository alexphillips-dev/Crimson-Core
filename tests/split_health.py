"""A damaged optional package must leave the independent Core editor intact."""
import json
from urllib.request import urlopen

from split_ui import CORE, LOGIN, SETTINGS, deploy, fresh_defaults, host


def check():
    with host() as (origin, tmp):
        (tmp / 'plugins' / CORE).rename(tmp / 'fixture-original')
        for plugin in (CORE, LOGIN):
            live = deploy(tmp, plugin, 'dev')
            (tmp / 'flash' / plugin / 'settings.json').write_text(json.dumps(fresh_defaults()))
        cfg = tmp / 'flash' / LOGIN / 'settings.json'
        job = cfg.with_name('login.cron')

        def page(ready=True):
            with urlopen(origin + SETTINGS, timeout=8) as response:
                data = response.read()
            assert b'name="enabled"' in data and b'value="save"' in data
            assert (b'name="login"' in data) == ready
            assert (b'Repair needed' in data) != ready
            if not ready:
                assert b'/plugins/crimson-core-login/panel.php?recovery=1' in data
            return data

        notice = b'The login schedule is missing or invalid'
        assert notice in page()
        job.write_text('unrelated job\n')
        assert notice in page() and job.read_text() == 'unrelated job\n'
        job.write_text('* * * * * /usr/bin/php /usr/local/emhttp/plugins/crimson-core-login/login-sync.php\n')
        assert notice not in page()
        for name in ['lib/Theme.php', 'lib/AssetVersions.php', 'lib/runtime-files.json',
                     'login-sync.php', 'lib/LoginRecovery.php', 'lib/Calendar.php', 'login.css',
                     'native.js', 'login-preview.js', 'save.php']:
            path = live / name
            original = path.read_bytes()
            if name in ('lib/Theme.php', 'lib/AssetVersions.php'):
                path.write_bytes(original.replace(b'namespace CrimsonCoreLogin;', b'namespace CrimsonCore;'))
            elif name == 'login-sync.php':
                path.unlink()
            else:
                path.write_bytes(original[:7])
            page(False)
            path.write_bytes(original)
        assert notice not in page()
        job.unlink()
        cfg.write_text(json.dumps(fresh_defaults() | {'login': False}))
        assert notice not in page()
        print('PASS  Damaged companion isolation, restored editor and login schedule diagnostics')


if __name__ == '__main__':
    check()
