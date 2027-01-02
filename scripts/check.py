#!/usr/bin/env python3
"""Run the PHP, JS, asset, offline preview and browser checks on a development machine."""
from pathlib import Path
import re
import os
import subprocess
import sys
from xml.etree import ElementTree
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def run(*args, **kwargs):
    subprocess.run(args, cwd=ROOT, check=True, **kwargs)


def main():
    src = ROOT / 'src'
    login = ROOT / 'companion'
    from build import detect_branch, sync_template, release_notes
    sync_template(ROOT, detect_branch(ROOT), release_notes(ROOT)[0], True)
    ca = ElementTree.parse(ROOT / "ca/crimson-core.xml").getroot()
    project = 'https://github.com/alexphillips-dev/Crimson-Core'
    assert ca.findtext('Name') == 'Crimson Core'
    assert ca.findtext('Date') == release_notes(ROOT)[0][:10].replace('.', '-')
    assert ca.findtext("MinVer") == "7.2.0"
    assert ca.findtext('Project') == project and ca.findtext('Support') == project + '/issues'
    assert ca.findtext('ReadMe') == project + '/wiki/Installation'
    icon = (src / 'crimson-core.png').read_bytes()
    assert icon.startswith(b'\x89PNG\r\n\x1a\n') and icon[16:24] == (128).to_bytes(4, 'big') * 2
    assert (src / 'LICENSE.txt').read_bytes() == (ROOT / "LICENSE").read_bytes()
    for php in sorted([*src.rglob("*.php"), *login.rglob("*.php"), *ROOT.glob('tests/*.php')]):
        run("php", "-l", php)
    assert not list(login.glob('*.page')), 'Login must not register a separate Settings tile'
    for page in sorted(src.glob('*.page')):
        header, body = page.read_text(encoding="utf-8").split('\n---\n')
        if not header.startswith('Menu=') or '<?php' not in body:
            raise SystemExit(f"Invalid page {page}")
        run("php", "-l", input=body, text=True)
    for js in [*src.glob('*.js'), *login.glob('*.js'), *ROOT.glob('scripts/*.js'), ROOT / 'preview/demo.js']:
        run("node", "--check", js)
    for asset in (src / "assets").rglob("*.svg"):
        svg = ElementTree.parse(asset)
        assert svg.findtext('{http://www.w3.org/2000/svg}title', '').startswith('Crimson Core'), asset
        for el in svg.iter():
            assert not el.tag.endswith(('script', 'foreignObject')), asset
            for key, value in el.attrib.items():
                assert not key.startswith("on"), asset
                if key.endswith("href"):
                    assert value.startswith("#"), asset
    for sheet in src.glob("*.css"):
        css = sheet.read_text(encoding="utf-8")
        assert css.count('{') == css.count('}') and '@import' not in css, sheet
        for url in re.findall(r'url\([\'"]?([^\'")]+)', css):
            if sheet.name == 'login.css' and url.startswith('data:image/svg+xml,'):
                sprite = ElementTree.fromstring(unquote(url.split(',', 1)[1]))
                assert sprite.tag == '{http://www.w3.org/2000/svg}svg'
                for node in sprite.iter():
                    assert node.tag.split('}')[-1] in {'svg','path','circle','ellipse','g'}
                    for name, value in node.attrib.items():
                        assert not name.lower().startswith('on') and not name.endswith(('href','style'))
                        assert 'url(' not in value.lower()
                continue
            url = re.sub(r'\?v=\d+$', '', url.removeprefix('/plugins/crimson-core/'))
            assert url.startswith('assets/') and (src / url).is_file(), (sheet, url)
    run('php', '-d', 'error_reporting=-1', 'tests/runtime.php')
    run('php', '-d', 'error_reporting=-1', 'tests/temperature_limits.php')
    run('php', '-d', 'error_reporting=-1', 'tests/finish.php')
    run(sys.executable, 'tests/control_finish.py')
    run(sys.executable, 'tests/finish_ui.py')
    run(sys.executable, 'tests/review.py')
    run('php', '-d', 'error_reporting=-1', 'tests/widget_config.php')
    run(sys.executable, 'tests/widget_finish.py')
    run(sys.executable, 'tests/device_finish.py')
    run('php', '-d', 'error_reporting=-1', 'tests/workload_config.php')
    run(sys.executable, 'tests/workload_finish.py')
    run('php', '-d', 'error_reporting=-1', 'tests/capacity_limits.php')
    run('php', '-d', 'error_reporting=-1', 'tests/companions.php')
    run('php', '-d', 'error_reporting=-1', 'tests/health.php')
    run('php', '-d', 'error_reporting=-1', 'tests/upload_assets.php')
    run('php', '-d', 'error_reporting=-1', 'tests/conflicts.php')
    run('node', '--test', 'tests/integration.test.cjs', 'tests/holidays.test.cjs', 'tests/design.test.cjs',
        'tests/login_calendar.test.cjs', 'tests/regional_calendars.test.cjs')
    run(sys.executable, 'scripts/calendars.py', '--check')
    run('node', 'scripts/login-holidays.cjs', '--check')
    run(sys.executable, 'scripts/scenes.py', '--check')
    run(sys.executable, 'scripts/preview.py', '--check')
    run(sys.executable, 'tests/references.py')
    run(sys.executable, 'tests/companions.py')
    run(sys.executable, 'tests/browser.py')
    run(sys.executable, 'tests/split_ui.py')
    run(sys.executable, 'tests/split_health.py')
    run(sys.executable, 'tests/split_login.py')
    run(sys.executable, 'tests/split_installer.py')
    run(sys.executable, 'tests/temperatures.py')
    run(sys.executable, 'tests/capacity.py')
    run(sys.executable, 'tests/ports.py')
    run(sys.executable, 'tests/navigation_feedback.py')
    run(sys.executable, 'tests/sidebar.py')
    run(sys.executable, 'tests/sidebar_preview.py')
    run(sys.executable, 'tests/panels.py')
    run(sys.executable, 'tests/fonts.py')
    run(sys.executable, 'tests/local_surfaces.py')
    run(sys.executable, 'tests/locales.py')
    run(sys.executable, 'tests/session_release.py')
    run(sys.executable, 'tests/docker_performance.py')
    run(sys.executable, 'tests/list_benchmark.py')
    run(sys.executable, 'tests/folderview_matrix.py')
    run(sys.executable, 'tests/page_timing.py')
    run(sys.executable, 'tests/comparison.py')
    run(sys.executable, 'tests/holiday_manager.py')
    run(sys.executable, 'tests/artwork_gallery.py')
    run(sys.executable, 'tests/login_motion.py')
    run(sys.executable, 'tests/artwork_review.py')
    run(sys.executable, 'tests/holiday_preview.py')
    run(sys.executable, 'tests/profiles_ui.py')
    for case in ('mode','editor','login','art','surfaces'):
        run(sys.executable, f'tests/light_{case}.py')
    run(sys.executable, 'tests/interactions.py')
    run(sys.executable, 'tests/custom_assets.py')
    run(sys.executable, 'tests/upload_transport.py')
    run(sys.executable, 'tests/workloads.py')
    run(sys.executable, 'tests/idle_workloads.py')
    run(sys.executable, 'tests/list_feedback.py')
    run(sys.executable, 'tests/appearance_controls.py')
    if host := os.getenv('CRIMSON_CORE_WEBGUI_PLUGINS'):
        run(sys.executable, 'tests/host_persistence.py', '--plugins', host)


if __name__ == '__main__':
    main()
