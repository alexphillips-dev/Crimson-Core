#!/usr/bin/env python3
"""Build a portable, offline demonstration using the plugin's real CSS and settings panel."""
import argparse
import json
import scenes
from base64 import b64encode
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PREVIEW = ROOT / "preview"


def data(name):
    raw = (SRC / "assets" / name).read_bytes()
    mime = {'.svg': 'image/svg+xml', '.woff2': 'font/woff2'}[Path(name).suffix]
    return f"data:{mime};base64," + b64encode(raw).decode("ascii")


def render():
    panel = subprocess.check_output(
        ["php", "-r", r"""
        require 'src/lib/Theme.php';
        require 'src/lib/Panel.php';
        $dir = sys_get_temp_dir().'/crimson-core-demo-'.bin2hex(random_bytes(10));
        if (!mkdir($dir, 0700)) exit(1);
        try {
            file_put_contents($dir.'/settings.json', json_encode(\CrimsonCore\DEFAULTS));
            \CrimsonCore\panel([], [], $dir);
        } finally {
            unlink($dir.'/settings.json');
            rmdir($dir);
        }
        """], cwd=ROOT, text=True, encoding="utf-8")
    panel = re.sub(r'<link [^>]+>|<script [^>]+></script>', '', panel)
    panel = re.sub(r' data-(?:review|thermal(?:-css)?)="[^"]+"', '', panel)
    panel = re.sub(r' data-(?:preview|gallery)-src="[^"]+"', '', panel)
    panel = re.sub(r' data-(?:script|style|preview|css|festivals)="[^"]+/(?:apps-preview|sidebar|holiday-manager|holiday-preview|festivals)\.(?:js|css)[^"]*"', '', panel)
    panel = panel.replace('/plugins/crimson-core/save.php', '#settings')
    panel = panel.replace('/Settings/CrimsonCore?crimson-core=off', '#settings')
    panel = "\n".join(line.rstrip() for line in panel.strip().splitlines())
    files = [PREVIEW / 'demo.css'] + [SRC / name for name in (
        'tokens.css', 'theme.css', 'views.css', 'views-dashboard.css', 'views-lists.css',
        'views-devices.css', 'temperatures.css', 'views-plugins.css', 'views-tools.css', 'views-editors.css', 'stripes.css', 'artwork.css', 'extras.css', 'apps.css', 'apps-preview.css', 'settings.css', 'sidebar.css', 'holiday-manager.css', 'holiday-preview.css')]
    css = '\n'.join(item.read_text('utf-8') for item in files)
    css = re.sub(r'url\("(?:/plugins/crimson-core/)?assets/((?:fonts/)?[\w.-]+)(?:\?v=\d+)?"\)', lambda m: 'url("' + data(m[1]) + '")', css)
    license_text = (SRC / 'assets/fonts/OFL.txt').read_text('utf-8')
    license_text += '\n' + (SRC / 'assets/fonts/Additional-OFL.txt').read_text('utf-8')
    css = '/*\n' + license_text + '*/\n' + css
    scripts = (PREVIEW / 'demo.js').read_text('utf-8').replace('@@DIAL@@', data('dial.svg'))
    # Use the settings preview behavior. Keep the real network handler out of the demo.
    settings = (SRC / 'settings.js').read_text('utf-8')
    submit = "form.addEventListener('submit',"
    before = settings.partition(submit)[0]
    if settings.count(submit) != 1:
        raise RuntimeError("Check the settings preview adapter after editing settings.js")
    calendars = {p.stem:json.loads(p.read_text('utf8')) for p in sorted((SRC/'calendars').glob('*.json'))}
    scripts += '\n' + (SRC / 'festivals.js').read_text('utf8')
    scripts += '\nwindow.ccCalendars=' + json.dumps(calendars, separators=(',',':')).replace('<',r'\u003c') + ';\n'
    scripts += '\n' + (SRC / 'light.js').read_text('utf8') + '\n' + (SRC / 'locale.js').read_text('utf8') + '\n' + before + '  update();\n})();\n' + (SRC / 'appearance.js').read_text('utf-8') + (SRC / 'scenes.js').read_text('utf-8')
    scripts = scripts.replace('null /*OFFLINE_SCENES*/', json.dumps(scenes.layers()).replace('<', r'\u003c'))
    scripts += '\n' + (SRC / 'review.js').read_text('utf8')
    scripts += '\n' + (SRC / 'gallery.js').read_text('utf8')
    scripts += '\n' + (SRC / 'profiles.js').read_text('utf8')
    assets = [SRC / 'login.css', *(SRC / 'assets').glob('login-*.svg'), *(SRC / 'assets/login-holidays').glob('*.svg')]
    embedded = {asset.relative_to(SRC).as_posix(): asset.read_text('utf8') for asset in sorted(assets)}
    adapter = (SRC / 'login-preview.js').read_text('utf8')
    adapter = adapter.replace('null /*OFFLINE_LOGIN*/', json.dumps(embedded).replace('<', r'\u003c'))
    scripts += '\n' + adapter + '\n' + (SRC / 'sidebar.js').read_text('utf8')
    scripts += '\n' + (SRC / 'apps.js').read_text('utf8')
    scripts += '\n' + (SRC / 'holiday-preview.js').read_text('utf8') + '\n' + (SRC / 'holiday-manager.js').read_text('utf8')
    scripts += '\n' + (SRC / 'temperatures.js').read_text('utf8')
    html = (PREVIEW / "template.html").read_text('utf-8')
    return html.replace('/*STYLES*/', css).replace('<!--PANEL-->', panel).replace('/*DEMO*/', scripts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = ROOT / "Crimson-Core-Preview.html"
    output = render().encode("utf-8")
    if args.check:
        if path.read_bytes() != output:
            raise SystemExit("Stale preview. Run python3 scripts/preview.py")
    else:
        path.write_bytes(output)
    print("Offline preview:", path.name, len(output), "bytes")
