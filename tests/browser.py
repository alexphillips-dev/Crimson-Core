#!/usr/bin/env python3
"""Run the installed pages in an isolated PHP WebGUI stand-in and the offline demo in Chromium."""
import argparse
from base64 import b64encode
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = '/Settings/CrimsonCore'
SAVE = '/plugins/crimson-core/save.php'
TOKEN = 'fixture-only'
BASIC = {'csrf_token': TOKEN, 'crimson_core_csrf': TOKEN, 'action': 'save'}
ART = ('tower', 'dial', 'relay', 'reactor', 'orbit', 'horizon', 'none')
FONTS = ('mono', 'native', 'oxanium', 'space-grotesk', 'jetbrains-mono', 'system', 'serif')


@contextmanager
def host():
    with tempfile.TemporaryDirectory(prefix='crimson-core-browser-') as temp:
        tmp = Path(temp)
        live = tmp / 'plugins' / 'crimson-core'
        shutil.copytree(ROOT / 'src', live)
        shutil.copyfile(ROOT / 'tests' / 'webgui.php', tmp / 'router.php')
        (tmp / '.test-fixture').touch()
        (tmp / 'var.ini').write_text(f'csrf_token="{TOKEN}"\nsafeMode="no"\n')
        # Change paths in the test copy only. Never expose path overrides in a plugin.
        for rel, old, new in [('lib/Theme.php', '/boot/config/plugins/crimson-core', tmp / 'config'),
                              ('save.php', '/var/local/emhttp/var.ini', tmp / 'var.ini')]:
            filename = live / rel
            contents = filename.read_text()
            assert contents.count(old) == 1 and "'" not in str(new)
            filename.write_text(contents.replace(old, str(new)))
        if os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
            css = Path(os.environ['CRIMSON_CORE_NATIVE_CSS'])
            for sheet in ['default-color-palette', 'default-base', 'default-dynamix', 'black', 'gray', 'white', 'azure']:
                shutil.copyfile(css / (sheet + '.css'), tmp / (sheet + '.css'))
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        with tempfile.TemporaryFile() as log:
            proc = subprocess.Popen(['php', '-d', 'display_errors=1', '-d', 'error_reporting=-1',
                                     '-d', f'session.save_path={tmp}', '-S', f'127.0.0.1:{port}', 'router.php'],
                                    cwd=tmp, stderr=log, stdout=log)
            try:
                for _ in range(120):
                    try:
                        with socket.create_connection(('127.0.0.1', port), .1):
                            break
                    except OSError:
                        time.sleep(.025)
                else:
                    raise RuntimeError('Local PHP test server did not start')
                yield f'http://127.0.0.1:{port}', tmp
            finally:
                proc.terminate()
                proc.wait(timeout=5)
                log.seek(0)
                errors = [line for line in log.read().decode().splitlines() if ' PHP ' in line and 'started' not in line]
                if errors:
                    raise AssertionError(errors)


def no_overflow(page):
    widths = page.evaluate('[document.documentElement.scrollWidth,innerWidth]')
    assert widths[0] <= widths[1] + 1, widths


def render_icon(browser):
    page = browser.new_page(viewport={'width': 128, 'height': 128})
    page.goto((ROOT / 'src/assets/icon.svg').as_uri())
    expect(page.locator('svg title')).to_have_text('Crimson Core')
    page.screenshot(path=ROOT / 'src/crimson-core.png', omit_background=True)
    page.close()


def check_header_fit(p):
    # Paint the tower's full bounding box so even a clipped dark edge is measurable.
    header = p.locator('#header')
    box = '<svg xmlns="http://www.w3.org/2000/svg" width="560" height="330"><rect width="560" height="330" fill="lime"/></svg>'
    marker = 'url("data:image/svg+xml;base64,' + b64encode(box.encode()).decode() + '")'
    header.evaluate("(h,src)=>h.style.setProperty('--crimson-core-art',src)", marker)
    for width, height in [(1920, 88), (1280, 112), (980, 64)]:
        p.set_viewport_size({'width': width, 'height': 920})
        header.evaluate("(h,n)=>{h.style.minHeight='0'; h.style.height=n+'px'}", height)
        assert header.evaluate("h=>getComputedStyle(h,'::before').pointerEvents") == 'none'
        png = b64encode(header.screenshot()).decode()
        top, bottom = p.evaluate("""async png=>{
            const img=new Image();
            img.src='data:image/png;base64,'+png;
            await img.decode();
            const canvas=document.createElement('canvas');
            canvas.width=img.width; canvas.height=img.height;
            const ctx=canvas.getContext('2d');
            ctx.drawImage(img,0,0);
            const rows=[];
            for(let y=0;y<img.height;y++){
                const row=ctx.getImageData(0,y,img.width,1).data;
                if(row.some((v,i)=>i%4===1 && v>240 && row[i-1]<10)) rows.push(y);
            }
            return [rows[0],rows.at(-1)];
        }""", png)
        assert 0 < top < bottom < height - 1 and bottom - top > height * .65, (width, top, bottom)
    header.evaluate("h=>h.removeAttribute('style')")
    p.set_viewport_size({'width': 850, 'height': 820})
    assert header.evaluate("h=>getComputedStyle(h,'::before').content") == 'none'
    p.set_viewport_size({'width': 1440, 'height': 950})


def check_choices(p, installed=False):
    sample = p.locator('#crimson-core-sample')
    art = p.locator('select[name=art]')
    font = p.locator('select[name=font]')
    for control, expected in [(art, ART), (font, FONTS)]:
        assert control.evaluate('el=>Array.from(el.options, o=>o.value)') == list(expected)
    for scene, face in zip(ART, FONTS):
        art.select_option(scene)
        font.select_option(face)
        expect(sample).to_have_attribute('data-crimson-core-art', scene)
        expect(sample).to_have_attribute('data-crimson-core-font', face)
        image, size = p.locator('.crimson-core-brand').evaluate("""el=>{
            const s=getComputedStyle(el,'::before'); return [s.backgroundImage,s.backgroundSize];
        }""")
        assert size == 'contain'
        if scene == 'none':
            assert image == 'none'
        elif installed:
            assert f'/assets/{scene}.svg' in image
        else:
            assert b64encode((ROOT / 'src/assets' / (scene+'.svg')).read_bytes()).decode() in image
        family = sample.evaluate("el=>getComputedStyle(el).fontFamily")
        if face in ('oxanium', 'space-grotesk', 'jetbrains-mono'):
            label = font.locator('option:checked').text_content()
            assert label in family
            assert p.evaluate("""async label=>{
                const faces=await document.fonts.load('14px "Crimson Core '+label+'"');
                return faces.length>0 && faces.every(f=>f.status==='loaded');
            }""", label)
        if installed:
            submit(p, 'save')
            expect(art).to_have_value(scene)
            expect(font).to_have_value(face)
            assert p.locator('body').evaluate("el=>getComputedStyle(el).fontFamily") == family
            assert p.locator('html').get_attribute('data-crimson-core-art') == scene
            applied = p.locator('#header').evaluate("el=>getComputedStyle(el,'::before').backgroundImage")
            if scene != 'none':
                assert f'/assets/{scene}.svg' in applied
            else:
                assert applied == 'none'
        no_overflow(p)


def capture_artwork(browser):
    """Show six examples using the offline settings panel's actual styles and labels."""
    p = browser.new_page(viewport={'width': 1000, 'height': 600})
    p.goto((ROOT / 'Crimson-Core-Preview.html').as_uri() + '#settings')
    p.evaluate("""async () => {
        const sample = document.querySelector('#crimson-core-sample');
        const form = document.querySelector('#crimson-core-settings');
        const gallery = document.createElement('div');
        gallery.style.cssText = 'display:grid; grid-template-columns:1fr 1fr; gap:14px; padding:18px; background:#100b0e';
        for (const option of form.elements.art.options) {
            if (option.value === 'none') continue;
            form.elements.art.value = option.value;
            form.elements.font.selectedIndex = option.index;
            form.dispatchEvent(new Event('change'));
            const card = document.createElement('div');
            card.style.cssText = 'border:1px solid #58252e; background:#1c0307';
            const brand = sample.querySelector('.crimson-core-brand').cloneNode();
            brand.style.setProperty('--crimson-core-art', getComputedStyle(sample).getPropertyValue('--crimson-core-art'));
            const label = document.createElement('div');
            label.style.cssText = 'display:flex; justify-content:space-between; padding:10px 16px; font-size:16px';
            label.style.fontFamily = getComputedStyle(sample).fontFamily;
            const face = document.createElement('span');
            face.style.color = '#ff9395';
            face.textContent = form.elements.font.selectedOptions[0].textContent;
            label.append(option.textContent, face);
            card.append(brand, label);
            gallery.append(card);
        }
        sample.replaceChildren(gallery);
        sample.removeAttribute('data-crimson-core-art');
        document.body.replaceChildren(sample);
        sample.style.cssText = 'margin:0; border:0';
        await document.fonts.ready;
    }""")
    p.locator('#crimson-core-sample').screenshot(path=ROOT / 'screenshots/artwork.png')
    p.close()


def check_demo(browser, shots):
    p = browser.new_page(viewport={'width': 1440, 'height': 950})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('request', lambda req: errors.append(req.url) if req.url.startswith(('http:', 'https:')) else None)
    p.goto((ROOT / 'Crimson-Core-Preview.html').as_uri())
    expect(p).to_have_title('Crimson Core • Offline WebGUI preview')
    expect(p.locator('#crimson-core-settings')).to_have_attribute('action', '#settings')
    expect(p.locator('.crimson-core-brand')).to_have_attribute('aria-label', 'Crimson Core')
    expect(p.locator('#footer')).to_contain_text('CRIMSON CORE')
    for name in ['dashboard', 'main', 'docker', 'vms', 'settings']:
        p.locator(f'.nav-item a[href="#{name}"]').click()
        expect(p.locator('#' + name)).to_be_visible()
        no_overflow(p)
        if shots and name in ['dashboard', 'main', 'settings']:
            p.screenshot(path=ROOT / 'screenshots' / f'{name}.png', full_page=True)
    check_header_fit(p)
    check_choices(p)
    p.locator('[name=art]').select_option('dial')
    p.locator('[value=amber][name=palette]').check()
    p.locator('[value=save]').click()
    expect(p.locator('#dashboard')).to_be_visible()
    expect(p.locator('html')).to_have_attribute('data-crimson-core', 'amber')
    expect(p.locator('html')).to_have_attribute('data-crimson-core-art', 'dial')
    p.locator('#demo-palette').select_option('obsidian')
    expect(p.locator('html')).to_have_attribute('data-crimson-core', 'obsidian')
    p.set_viewport_size({'width': 375, 'height': 812})
    for name in ['dashboard', 'settings', 'main', 'docker', 'vms']:
        p.locator(f'.nav-item a[href="#{name}"]').click()
        expect(p.locator('#' + name)).to_be_visible()
        no_overflow(p)
    assert not errors, errors
    p.close()
    print('PASS  Offline preview, navigation, palettes, desktop and mobile')


def submit(p, action):
    with p.expect_response(lambda r: r.url.endswith(SAVE)) as response, p.expect_navigation(wait_until='load'):
        p.locator('button[value=' + action + ']').click()
    assert response.value.status == 200


def check_plugin(browser, origin, tmp):
    p = browser.new_page(viewport={'width': 1440, 'height': 960})
    p.set_default_timeout(5000)
    failures = []
    p.on('pageerror', lambda e: failures.append(str(e)))
    p.on('request', lambda req: failures.append(req.url) if not req.url.startswith(origin + '/') else None)
    p.on('response', lambda r: failures.append((r.url, r.status)) if r.status >= 400 and r.url != origin + SAVE else None)
    file = tmp / 'config' / 'settings.json'
    disable = tmp / 'config' / 'DISABLE'
    get = lambda key: p.locator('html').get_attribute('data-crimson-core' + key)
    p.goto(origin + '/Dashboard')
    assert get('') is None and not file.exists()
    assert p.locator('link[href*="crimson-core"]').count() == 0
    target = origin + SAVE
    assert p.request.get(target).status == 405
    guest = browser.new_context()
    assert guest.request.post(target, form=BASIC).status == 403
    guest.close()
    for payload, status in [({'csrf_token': 'wrong'}, 403), ({'crimson_core_csrf': 'wrong'}, 403),
                            ({'action': 'invalid'}, 400), ({'settings': '{"enabled":true}'}, 422),
                            ({'settings': ' ' * 4097}, 422)]:
        assert p.request.post(target, form=BASIC | payload).status == status
    assert not file.exists()
    print('PASS  First load, authentication, request token checks and rejected input')
    p.goto(origin + SETTINGS)
    expect(p.locator('#crimson-core-settings')).to_have_attribute('action', SAVE)
    expect(p.locator('.crimson-core-help a')).to_have_attribute('href', SETTINGS + '?crimson-core=off')
    assert p.evaluate("typeof document.getElementById('crimson-core-settings').action") == 'string'
    expect(p.locator('[value=save]')).to_be_disabled()
    p.locator('[name=compact]').check()
    p.locator('[type=reset]').click()
    expect(p.locator('[name=compact]')).not_to_be_checked()
    expect(p.locator('[value=save]')).to_be_disabled()
    for key in ['enabled', 'compact', 'motion', 'scan']:
        p.locator('[name=' + key + ']').check()
    p.locator('[name=palette][value=amber]').check()
    p.locator('[name=art]').select_option('dial')
    p.locator('[name=font]').select_option('native')
    expect(p.locator('#crimson-core-sample')).to_have_attribute('data-crimson-core', 'amber')
    assert get('') is None and not file.exists()
    submit(p, 'save')
    active = json.loads(file.read_text())
    assert active['enabled'] and active['compact'] and active['art'] == 'dial'
    assert get('') == 'amber' and get('-art') == 'dial' and get('-font') == 'native'
    p.goto(origin + '/Dashboard')
    expect(p.locator('html')).to_have_attribute('data-fvplus-theme-name', 'Crimson Core')
    animation = "() => getComputedStyle(document.querySelector('#header'), '::before').animationName"
    p.emulate_media(reduced_motion='no-preference')
    assert p.evaluate(animation) == 'crimson-core-carrier'
    p.emulate_media(reduced_motion='reduce')
    assert p.evaluate(animation) == 'none'
    print('PASS  Save, page reload, FolderView Plus identity and reduced motion')
    p.goto(origin + SETTINGS)
    check_choices(p, installed=True)
    print('PASS  Header bounds, offline artwork, font loading and saved appearance choices')
    for palette in ['obsidian', 'amber', 'crimson']:
        cfg = active | {'palette': palette, 'integration': False}
        result = p.request.post(target, form=BASIC | {'settings': json.dumps(cfg)})
        assert result.status == 200 and result.json()['ok']
        for base in ['black', 'gray', 'white', 'azure']:
            p.goto(origin + '/Dashboard?base=' + base)
            assert get('') == palette and p.locator('html').get_attribute('data-fvplus-theme-name') is None
            assert not p.locator('[src*="integration.js"],[href*="integration.css"]').count()
            assert len(set(p.locator('td span').evaluate_all('nodes=>nodes.map(n=>getComputedStyle(n).color)'))) == 3
            assert p.locator('.usage-disk span').first.evaluate('n=>n.style.width') == '45%'
            assert p.locator('body').evaluate('n=>getComputedStyle(n).backgroundColor') == {
                'crimson':'rgb(5, 3, 4)', 'obsidian':'rgb(5, 5, 6)', 'amber':'rgb(9, 6, 4)'}[palette]
            p.goto(origin + SETTINGS + '?base=' + base)
            expect(p.locator('[name=enabled]')).to_be_checked()
            no_overflow(p)
    print('PASS  12 base theme and palette combinations, semantic colors and meter widths')
    p.set_viewport_size({'width': 375, 'height': 812})
    p.goto(origin + SETTINGS + '?crimson-core=off')
    assert get('') is None
    expect(p.locator('#crimson-core-state')).to_have_text('Bypassed')
    no_overflow(p)
    submit(p, 'restore')
    assert 'crimson-core=off' not in p.url and get('') is None
    assert json.loads(file.read_text()) == cfg | {'enabled': False}
    p.locator('[name=enabled]').check()
    submit(p, 'save')
    assert get('') == 'crimson'
    disable.touch()
    p.reload()
    assert get('') is None
    expect(p.locator('[name=enabled]')).to_be_disabled()
    assert p.request.post(target, form=BASIC | {'settings': json.dumps(active)}).status == 409
    disable.unlink()
    (tmp / 'var.ini').write_text(f'csrf_token="{TOKEN}"\nsafeMode="yes"\n')
    p.reload()
    assert get('') is None
    assert p.request.post(target, form=BASIC | {'settings': json.dumps(active)}).status == 409
    (tmp / 'var.ini').write_text(f'csrf_token="{TOKEN}"\nsafeMode="no"\n')
    file.write_text('malformed')
    p.reload()
    assert get('') is None
    expect(p.locator('[role=alert]')).to_be_visible()
    submit(p, 'restore')
    assert json.loads(file.read_text())['enabled'] is False
    assert not failures, failures
    p.close()
    print('PASS  Mobile controls, restore, persistent and per-page bypass, Safe Mode and malformed data')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--screenshots', action='store_true', help='Refresh README images using sample data')
    parser.add_argument('--icon-only', action='store_true', help='Render the plugin PNG from assets/icon.svg')
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get('CRIMSON_CORE_CHROMIUM'), args=['--disable-gpu'])
        try:
            if args.icon_only:
                render_icon(browser)
                return
            check_demo(browser, args.screenshots)
            if args.screenshots:
                capture_artwork(browser)
            with host() as (origin, tmp):
                check_plugin(browser, origin, tmp)
        finally:
            browser.close()


if __name__ == '__main__':
    main()
