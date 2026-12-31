#!/usr/bin/env python3
"""Build the WebGUI scripts, artwork and content versions for installed and offline use."""
import argparse
from base64 import b64encode
import hashlib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from landscapes import CREATIONS, originals

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
SCRIPTS = ROOT / 'scripts'


# The offline preview embeds all illustrations. The installed script carries
# just the allowlist and integrity hashes, then requests the selected layers.
def manifest():
    scenes = {'tower': ['signal-tower']}
    for name in ['dial', 'relay', 'reactor', 'orbit', 'horizon']:
        scenes[name] = [name + '-wide', name]
    for name in CREATIONS:
        scenes[name] = [name + '-wide']
    return scenes


def layers():
    def layer(name, role):
        svg = (SRC / 'assets' / (name + '.svg')).read_text(encoding='utf-8')
        return svg.strip().replace('<svg ', f'<svg class="{role}" ', 1)

    return {key: ''.join(layer(asset, 'subject' if i else 'wide') for i, asset in enumerate(assets))
            for key, assets in manifest().items()}


def module_source(name):
    return trim_module((SCRIPTS / name).read_text(encoding='utf-8'))


def trim_module(text):
    # Preserve statement boundaries (including automatic semicolon insertion).
    # Leave multiline literals and artwork templates untouched.
    if '`' in text or '\\\n' in text:
        return text
    return ''.join(line.lstrip() for line in text.splitlines(keepends=True)
                   if line.strip() and not line.lstrip().startswith('//'))


def compact_startup(source):
    # Only compact plain JS modules before data injection. Keep newlines for ASI,
    # quoted strings intact, and leave comments, regex and division lines alone.
    if chr(96) in source or '\\\n' in source:
        return source
    spaces = re.compile(r"""('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")|(?<=[(){}\[\]=;,:?!<>|&]) +| +(?=[(){}\[\]=;,:?!<>|&])""")
    def compact_line(line):
        if '/' in line:
            return line
        line = spaces.sub(lambda m: m[1] or '', line)
        # These boundaries are explicit, independent of automatic semicolon insertion.
        return line[:-1] if line.endswith((';\n', ',\n', '{\n')) else line
    return ''.join(map(compact_line,source.splitlines(keepends=True)))


def compact_css(name):
    css = (SCRIPTS / name).read_text(encoding='utf-8')
    # Compact the internal stylesheets without removing descendant spaces.
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s*([{};,])\s*', r'\1', css).strip()
    # Compact declaration boundaries only. Keep selector and calc() spacing intact.
    css = re.sub(r'([;{][a-zA-Z-]+:) +', r'\1', css).replace(';}','}')
    return css


def render():
    def digest(name):
        data = (SRC / 'assets' / (name + '.svg')).read_bytes()
        return b64encode(hashlib.sha256(data).digest()).decode('ascii')

    scenes = {key: [[asset, digest(asset)] for asset in assets] for key, assets in manifest().items()}
    css = compact_css('scenes.css')
    js = compact_startup(module_source('scenes.js'))
    calendar = compact_startup(module_source('holidays.js') + module_source('calendar-control.js'))
    title = (SRC / 'assets/wordmark.svg').read_text(encoding='utf-8')
    calendar = calendar.replace("'' /*WORDMARK*/", json.dumps(title))
    design = module_source('design.js')
    # Presets remain authored once in tokens.css. The first paint must never
    # depend on measuring the cascading styles of a partially rendered page.
    presets = {}
    for block in (SCRIPTS / 'tokens.css').read_text(encoding='utf-8').split('}'):
        if '--crimson-core-accent:' not in block:
            continue
        match = re.search(r'data-crimson-core="([a-z]+)"', block)
        name = match[1] if match else 'crimson'
        presets[name] = dict(re.findall(r'--crimson-core-([a-z]+): (#[a-f0-9]{6});', block))
    if len(presets) != 9 or len(presets['crimson']) != 14:
        raise ValueError('Check palette definitions in tokens.css')
    # Store token names once on the parser-blocking path. Keep the complete
    # named dictionaries for PHP and only expand the selected palette in JS.
    keys = list(presets['crimson'])
    packed = {}
    for name, colors in presets.items():
        fields = keys[:len(colors)]
        if set(fields) != colors.keys():
            raise ValueError(f'Unexpected palette fields in {name}')
        packed[name] = [colors[key] for key in fields]
    design = design.replace('[] /*TOKENS*/', json.dumps(keys, separators=(',', ':')))
    design = design.replace('{} /*PRESETS*/', json.dumps(packed, separators=(',', ':')))
    design = compact_startup(module_source('device-profile.js') + '\n' + module_source('experience.js') + '\n' + design)
    controller = compact_startup(module_source('appearance.js'))
    def appearance(seasons):
        helpers = 'calendarController' if seasons else 'null'
        # Settings always receives the full controller. Other pages do not
        # need its swatch styles or its isolated preview palette binding.
        before, editor = design.split('/*EDITOR*/')
        editor, after = editor.split('/*END_EDITOR*/')
        palette = before + (editor if seasons else '') + after
        return "\n".join(["(() => {", "'use strict';", palette, calendar if seasons else '',
                          "if (document.currentScript?.ccCalendar) return document.currentScript.ccCalendar(calendarController);" if seasons else '',
                          controller, "const start = document.getElementById('crimson-core-start');",
                          f"setupAppearance(start, {helpers});", "})();", ""])
    start = appearance(True)
    js = js.replace('{} /*SCENES*/', json.dumps(scenes, separators=(',', ':'))).replace("'' /*CSS*/", json.dumps(css))
    if '</script' in (start + js).lower():
        raise ValueError('Unsafe script terminator in offline preview')
    header = '// Generated by scripts/scenes.py. Edit the source files in scripts/.\n'
    return (header + start).encode(), (header + js).encode(), (json.dumps(presets, indent=2) + '\n').encode(), (header + appearance(False)).encode()


def diagnostic_script(name):
    # The FolderView benchmark reads the formatted counter in timing.js.
    # Ship the settings report with the same whitespace handling as the editor.
    modules = {'TIMING_CONTEXT': ['device-profile.js', 'timing-context.js']}
    if name == 'timing.js':
        modules['LIST_RESULT'] = ['list-result.js']
    source = (SCRIPTS / name).read_text('utf-8')
    for marker, files in modules.items():
        token = f'  /*{marker}*/'
        if source.count(token) != 1:
            raise ValueError(f'Expected one {marker} in {name}')
        lines = [line for file in files for line in (SCRIPTS / file).read_text('utf-8').splitlines()]
        source = source.replace(token, '\n'.join('  ' + line if line else '' for line in lines))
    if name == 'health.js':
        source = trim_module(source)
    return (f'// Generated by scripts/scenes.py. Edit scripts/{name} and its modules.\n' + source).encode()


def versions():
    # Stable across repacks and reinstalls. No filesystem hashes on the PHP request path.
    files = sorted([*SRC.glob('*.css'), *SRC.glob('*.js')])
    inventory_hash = hashlib.sha256((SRC / 'lib/runtime-files.json').read_bytes()).hexdigest()
    rows = ["<?php", "// Generated by scripts/scenes.py.", "namespace CrimsonCore;",
            f"const RUNTIME_FILES_HASH = '{inventory_hash}';", "const ASSET_VERSIONS = ["]
    # Both previews reuse their script query string for login CSS and artwork.
    # An artwork-only update therefore also needs to refresh that cache key.
    login = hashlib.sha256((SRC / 'login.css').read_bytes())
    for path in sorted((SRC / 'assets/login-holidays').glob('*.svg')):
        login.update(path.name.encode())
        login.update(hashlib.sha256(path.read_bytes()).digest())
    full = login.copy()
    for path in sorted((SRC / 'assets').glob('login-*.svg')):
        full.update(path.name.encode())
        full.update(hashlib.sha256(path.read_bytes()).digest())
    dependencies = {'holiday-preview.js':login.digest(), 'login-preview.js':full.digest()}
    for file in files:
        digest = hashlib.sha256(file.read_bytes() + dependencies.get(file.name, b'')).hexdigest()[:16]
        rows.append(f"    '{file.name}' => '{digest}',")
    return ('\n'.join(rows + ['];', 'const ASSETVERSIONS_READY = true;', ''])).encode()


if __name__ == '__main__':
    from build import runtime_inventory
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for name, svg in originals():
        dest = SRC / 'assets' / name
        if args.check:
            if dest.read_bytes() != svg.encode():
                raise SystemExit(f'Stale {name}. Run python3 scripts/scenes.py')
        else:
            dest.write_bytes(svg.encode())
    def browser_script(name):
        body = compact_startup(module_source(name))
        if name == 'settings.js':
            body = compact_startup(module_source('login-motion.js')) + '\n' + body
        if name == 'gallery.js':
            body = body.replace("'' /*GALLERY_STYLES*/", json.dumps(compact_css('gallery.css')))
        return (f'// Generated by scripts/scenes.py. Edit scripts/{name}.\n' + body).encode()
    style = '/* Generated by scripts/scenes.py. Edit scripts/settings.css. */\n' + compact_css('settings.css').replace('}', '}\n')
    store = '/* Generated by scripts/scenes.py. Edit scripts/apps.css. */\n' + compact_css('apps.css').replace('}', '}\n')
    lists = compact_startup(module_source('list-result.js') + '\n' + module_source('list-start.js'))
    listing = "// Generated by scripts/scenes.py.\n(() => {\n'use strict';\n" + lists + "\nafterList(document.getElementById('crimson-core-start'));\n})();\n"
    # Keep the authored view sheets readable while shipping only the selected compact rules.
    views = sorted(p.name for p in SCRIPTS.glob('views*.css'))
    sheets = [(f'/* Generated by scripts/scenes.py. Edit scripts/{name}. */\n' +
               (compact_css(name) + (compact_css('temperatures.css') + compact_css('meters.css') if name=='views-dashboard.css' else '')).replace('}', '}\n')).encode() for name in views]
    sensors = (compact_css('temperatures.css') + compact_css('capacity.css')).replace('}', '}\n')
    sheets.append(('/* Generated from scripts/temperatures.css and scripts/capacity.css. */\n'+sensors).encode())
    views.append('temperatures.css')
    for name in ('theme.css','tokens.css'):
        views.append(name)
        sheet = compact_css(name).replace('}', '}\n')
        sheets.append((f'/* Generated from scripts/{name}. */\n' + sheet).encode())
    from artwork.direction import login_styles, background_styles
    for name, generate in [('login.css',login_styles), ('artwork.css',background_styles)]:
        views.append(name)
        template = compact_css(name) if name == 'artwork.css' else (SCRIPTS / name).read_text('utf8')
        sheets.append((f'/* Generated from scripts/{name}. */\n' + generate(template)).encode())
    names = ('appearance.js', 'scenes.js', 'login-palettes.json', 'appearance-base.js', 'settings.js', 'settings.css', 'apps.css',
             'profiles.js', 'timing.js', 'health.js', 'list.js', 'light.js', 'integration.js', 'temperatures.js', 'dashboard.js', 'gallery.js', *views)
    # The device modules share a single observer and one deferred request.
    source = module_source('temperatures.js').replace('/*CAPACITY*/',module_source('capacity.js'))
    def sensors(devices):
        # Keep the native storage adapter out of Dashboard's initial request.
        if source.count('const devices = null /*DEVICES*/;') != 1:
            raise ValueError('Missing device reader entry point')
        entry = module_source('device-readings.js') + '\nconst devices = deviceReadings();' if devices else 'const devices = null;'
        code = source.replace('const devices = null /*DEVICES*/;',entry)
        return ('// Generated by scripts/scenes.py from the device modules.\n' + compact_startup(code)).encode()
    dashboard = browser_script('dashboard.js') + b'\n' + sensors(False)
    thermal = sensors(True)
    output = (*render(), browser_script('settings.js'), style.encode(), store.encode(), browser_script('profiles.js'),
              diagnostic_script('timing.js'), diagnostic_script('health.js'), listing.encode(),
              browser_script('light.js'), browser_script('integration.js'), thermal, dashboard, browser_script('gallery.js'), *sheets)
    for name, content in zip(names, output, strict=True):
        dest = SRC / name
        if args.check:
            if dest.read_bytes() != content:
                raise SystemExit(f'Stale {name}. Run python3 scripts/scenes.py')
        else:
            dest.write_bytes(content)
    # One versioned, local holiday library. Only the selected scene draws paths.
    library = '\n'.join((SCRIPTS / name).read_text('utf8') for name in (
        'festivals.js', 'holiday-art.js', 'holiday-landmarks.js', 'holiday-panorama.js'))
    cases = '\n'.join(path.read_text('utf8') for path in sorted((SCRIPTS/'artwork/holiday-header').glob('*.inc')))
    if cases:
        if library.count('/*HOLIDAY_HEADER_SCENES*/') != 1:
            raise ValueError('Missing seasonal scene entry point')
        library = library.replace('/*HOLIDAY_HEADER_SCENES*/', cases)
    motion = json.dumps(compact_css('holiday-motion.css'))
    payload = (f'// Generated by scripts/scenes.py.\n(() => {{\n{library}\nglobalThis.ccSeasonMotion={motion};\n}})();\n').encode()
    bundle = SRC / 'festivals.js'
    if args.check:
        if bundle.read_bytes() != payload:
            raise SystemExit('Stale seasonal illustrations. Run python3 scripts/scenes.py')
    else:
        bundle.write_bytes(payload)
    # Pin the final bytes after generating every browser bundle.
    inventory = SRC / 'lib/runtime-files.json'
    manifest_bytes = (json.dumps(runtime_inventory(SRC), indent=2) + '\n').encode()
    if args.check:
        if not inventory.is_file() or inventory.read_bytes() != manifest_bytes:
            raise SystemExit('Stale runtime manifest. Run python3 scripts/scenes.py')
    else:
        inventory.write_bytes(manifest_bytes)
    index = SRC / 'lib/AssetVersions.php'
    if args.check:
        if index.read_bytes() != versions():
            raise SystemExit('Stale CSS/JS versions. Run python3 scripts/scenes.py')
    else:
        index.write_bytes(versions())
