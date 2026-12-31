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

from runtime_fixture import repin_fixture
from landscapes_ui import check_landscapes
from ca_store import check_ca_store
from performance import check_performance, await_preview_batch
from visual_regressions import check_visual_regressions, compare_screenshot
from login_ui import SAMPLE, check_login

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = '/Settings/CrimsonCore'
SAVE = '/plugins/crimson-core/save.php'
TOKEN = 'fixture-only'
BASIC = {'csrf_token': TOKEN, 'crimson_core_csrf': TOKEN, 'action': 'save'}
ART = ('tower', 'dial', 'relay', 'reactor', 'orbit', 'horizon', 'none')
MORE_ART = ('storm','neon','singularity','ghost','divide','iron','grid','forest','station','stream')
MORE_FONTS = ('inter','ibm-plex-sans','ibm-plex-mono','fira-code','rajdhani','orbitron','source-sans-3','exo-2')
FONTS = ('mono', 'native', 'oxanium', 'space-grotesk', 'jetbrains-mono', 'system', 'serif')
PALETTES = ('crimson', 'obsidian', 'amber', 'emerald', 'teal', 'cobalt', 'violet', 'rose', 'frost')
PALETTE_OPTIONS = (*PALETTES, 'custom', 'named')


def fresh_defaults():
    return json.loads(subprocess.check_output(['php', '-r',
        r"require 'src/lib/Theme.php'; echo json_encode(\CrimsonCore\DEFAULTS);"], cwd=ROOT))


def replace_server_clock(html, stamp, zone='UTC'):
    """Never mix a simulated clock with today's actual PHP calendar boundaries."""
    from datetime import datetime, timezone
    import re
    fields = f'data-zone="{zone}" data-clock="{stamp}"'
    if zone == 'UTC':
        start = stamp - stamp % 86400000
        day = datetime.fromtimestamp(stamp / 1000, timezone.utc).date()
        fields += f' data-day="{day}" data-day-start="{start}" data-midnight="{start + 86400000}"'
    # Non-UTC mocks exercise the time-zone fallback used after server midnight.
    html, count = re.subn(r'data-zone="[^"]+" data-clock="\d+" data-day="[^"]+" '
                          r'data-day-start="\d+" data-midnight="\d+"', fields, html)
    assert count == 1
    return html


@contextmanager
def host():
    with tempfile.TemporaryDirectory(prefix='crimson-core-browser-') as temp:
        tmp = Path(temp)
        live = tmp / 'plugins' / 'crimson-core'
        shutil.copytree(ROOT / 'src', live)
        # First-install saves now style the native sign-in screen too.
        dynamix = tmp / 'plugins/dynamix'
        (dynamix / 'include').mkdir(parents=True)
        (dynamix / 'styles').mkdir()
        (dynamix / 'include/.login.php').write_text('/webGui/styles/default-cases.css\n' + SAMPLE)
        (dynamix / 'styles/default-cases.css').write_text('/* case styles */\n')
        shutil.copyfile(ROOT / 'tests' / 'webgui.php', tmp / 'router.php')
        (tmp / '.test-fixture').touch()
        (tmp / 'var.ini').write_text(f'csrf_token="{TOKEN}"\nsafeMode="no"\n')
        # Change paths in the test copy only. Never expose path overrides in a plugin.
        for rel, old, new in [('lib/Conflicts.php', '/var/log/plugins', tmp / 'registry'),
                              ('lib/Companions.php', '/var/log/plugins', tmp / 'registry'),
                              ('lib/Recovery.php', '/boot/config/plugins/crimson-core', tmp / 'config'),
                              ('save.php', '/var/local/emhttp/var.ini', tmp / 'var.ini')]:
            filename = live / rel
            contents = filename.read_text()
            assert contents.count(old) == 1 and "'" not in str(new)
            filename.write_text(contents.replace(old, str(new)))
        # PHP now selects the first-paint bundle by server date. Only the
        # disposable fixture accepts this simulated clock.
        theme = live / 'lib/Theme.php'
        marker = r'$now ??= new \DateTimeImmutable();'
        contents = theme.read_text()
        assert contents.count(marker) == 1
        theme.write_text(contents.replace(marker, r"""
            if (isset($_SERVER['HTTP_X_FIXTURE_DATE'])) {
                $now = new \DateTimeImmutable($_SERVER['HTTP_X_FIXTURE_DATE']);
            }
        """ + marker))
        repin_fixture(live, 'lib/Conflicts.php', 'lib/Companions.php', 'lib/Theme.php', 'lib/Recovery.php', 'save.php')
        if os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
            css = Path(os.environ['CRIMSON_CORE_NATIVE_CSS'])
            for sheet in ['default-color-palette', 'default-base', 'default-dynamix', 'black', 'gray', 'white', 'azure']:
                shutil.copyfile(css / (sheet + '.css'), tmp / (sheet + '.css'))
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        with tempfile.TemporaryFile() as log:
            # The same temporary PHP endpoints are rewritten between tests.
            # cli-server can serve a stale response even with enable_cli off.
            proc = subprocess.Popen(['php', '-d', 'opcache.enable=0', '-d', 'display_errors=1', '-d', 'error_reporting=-1',
                                     # Quote Windows short paths containing "~". Nested
                                     # endpoints need the same absolute session directory.
                                     '-d', f'session.save_path="{tmp.as_posix()}"',
                                     '-S', f'127.0.0.1:{port}', 'router.php'],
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


def open_section(page, key):
    """Use the visible category control without reselecting an already active tab."""
    expect(page.locator('#crimson-core-settings')).to_be_visible()
    panel = page.locator(f'[data-cc-section="{key}"]')
    if not panel.is_visible():
        button = page.locator(f'[data-cc-go="{key}"]')
        if button.is_visible():
            button.click()
        else:
            page.locator('#cc-jump').select_option(key)
    expect(panel).to_be_visible()


def render_icon(browser):
    page = browser.new_page(viewport={'width': 128, 'height': 128})
    page.goto((ROOT / 'src/assets/icon.svg').as_uri())
    expect(page.locator('svg title')).to_have_text('Crimson Core')
    page.screenshot(path=ROOT / 'src/crimson-core.png', omit_background=True)
    page.close()


def check_tower(p, shots):
    """Check both former joins for a dark sky seam or a step in the lake."""
    header = p.locator('#header')
    # Measure the shoreline beneath the dark scanlines, then capture the actual defaults.
    p.evaluate("document.documentElement.removeAttribute('data-crimson-core-scan')")
    for width, height in [(1914, 86), (1280, 112), (980, 64), (3440, 86)]:
        p.set_viewport_size({'width': width, 'height': 920})
        header.evaluate("(h,n)=>{h.style.minHeight='0'; h.style.height=n+'px'}", height)
        png = b64encode(header.screenshot()).decode()
        sky, shores = p.evaluate("""async png=>{
            const img = new Image();
            img.src = 'data:image/png;base64,' + png;
            await img.decode();
            const canvas = document.createElement('canvas');
            const h = canvas.height = img.height;
            canvas.width = img.width;
            const ctx = canvas.getContext('2d');
            ctx.drawImage(img,0,0);
            const pixels = ctx.getImageData(0,0,img.width,h).data;
            const red = (x,y) => pixels[4*(y*img.width+x)];
            let sky = 255;
            const shores = [];
            for (const side of [-1,1]) {
                for (let dx=Math.round(h*.48); dx<=h*1.2; dx++) {
                    const x = img.width/2 + side*dx;
                    sky = Math.min(sky,red(x,Math.round(h*.26)));
                    let y = Math.round(h*.62);
                    // Ignore the small lights on the far bank.
                    while (y<h-2 && Math.min(red(x,y),red(x,y+1),red(x,y+2))<60) y++;
                    shores.push(y/h);
                }
            }
            return [sky,shores];
        }""", png)
        assert sky > 100, (width, sky)
        assert .65 < min(shores) <= max(shores) < .75, (width, min(shores), max(shores))
        if width == 1914:
            p.evaluate("document.documentElement.setAttribute('data-crimson-core-scan','')")
            compare_screenshot(p, 'signal-tower', header.screenshot(), shots)
            p.evaluate("document.documentElement.removeAttribute('data-crimson-core-scan')")
    header.evaluate("h=>h.removeAttribute('style')")
    p.evaluate("document.documentElement.setAttribute('data-crimson-core-scan','')")
    p.evaluate("document.documentElement.setAttribute('data-crimson-core-wordmark','')")


def check_header_fit(p):
    # Paint the separate foreground layer to make even a clipped dark edge measurable.
    header = p.locator('#header')
    box = '<svg xmlns="http://www.w3.org/2000/svg" width="560" height="330"><rect width="560" height="330" fill="lime"/></svg>'
    marker = 'url("data:image/svg+xml;base64,' + b64encode(box.encode()).decode() + '")'
    header.evaluate("(h,src)=>h.style.setProperty('--crimson-core-art',src)", marker)
    for width, height in [(1920, 88), (1280, 112), (980, 64)]:
        p.set_viewport_size({'width': width, 'height': 920})
        header.evaluate("(h,n)=>{h.style.minHeight='0'; h.style.height=n+'px'}", height)
        assert header.evaluate("h=>getComputedStyle(h,'::before').pointerEvents") == 'none'
        title = header.evaluate("h=>getComputedStyle(h,'::before').getPropertyValue('--crimson-core-title')")
        assert (title.strip() != 'none') == (width > 1120)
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


def check_unraid_banner(browser, origin, tmp):
    """Existing 'none' selections must preserve the WebGUI image and its native geometry."""
    file = tmp / 'config/settings.json'
    saved = file.read_bytes()
    banner = tmp / 'banner.png'
    p = browser.new_page()
    header = p.locator('#header')
    sample = p.locator('.crimson-core-brand')
    art = p.locator('select[name=art]')
    scan = p.locator('input[name=scan]')
    image = f'url("{origin}/banner.png?v=42")'
    try:
        shutil.copyfile(ROOT / 'src/crimson-core.png', banner)
        cfg = json.loads(saved) | dict(enabled=True, art='none', holidays=False, animated=True,
                                      scan=True, wordmark=True, reduce=False)
        file.write_text(json.dumps(cfg))
        colors = tmp / 'banner-colors.json'
        colors.write_text(json.dumps(dict(header='aBc', headermetacolor='ffdd33', background='123456')))
        p.goto(origin + SETTINGS)
        for el in (header, sample):
            expect(el).to_have_css('background-color', 'rgb(18, 52, 86)')
        expect(header).to_have_css('color', 'rgb(170, 187, 204)')
        p.add_style_tag(content='.uh-version{--color-header-text-secondary:var(--color-header-text-primary);color:var(--color-header-text-secondary)}')
        header.evaluate('h=>h.append(Object.assign(document.createElement("span"),{className:"uh-version",textContent:"Version"}))')
        expect(header.locator('.uh-version')).to_have_css('color','rgb(255, 221, 51)')
        expect(sample.locator('.cc-banner-copy')).to_have_css('color','rgb(170, 187, 204)')
        expect(sample.locator('.cc-banner-copy span')).to_have_css('color', 'rgb(255, 221, 51)')
        open_section(p, 'header')
        art.select_option('tower')
        expect(sample.locator('.cc-banner-copy')).to_be_hidden()
        expect(header).not_to_have_css('color','rgb(170, 187, 204)')
        colors.write_text(json.dumps(dict(header=['abc'],background='fff;}body{display:none',headermetacolor='abc')))
        p.reload()
        assert header.evaluate("h=>getComputedStyle(h).getPropertyValue('--cc-banner-bg')") == ''
        assert header.evaluate("h=>getComputedStyle(h).getPropertyValue('--header-text-secondary').trim()") == '#abc'
        colors.unlink()
        for route, width in [('/Dashboard?base=gray', 1600), (SETTINGS, 1440), (SETTINGS, 375)]:
            p.set_viewport_size({'width': width, 'height': 920})
            p.goto(origin + route)
            expect(header).to_have_css('background-image', image)
            expect(header).to_have_css('background-size', '100% 100%')
            expect(header).to_have_css('background-repeat', 'no-repeat')
            assert header.evaluate("h=>getComputedStyle(h,'::before').content") == 'none'
            expect(p.locator('.crimson-core-live')).to_have_count(0)
            if route != SETTINGS:
                continue
            open_section(p, 'header')
            expect(art.locator('option:checked')).to_have_text('Use Custom banner')
            expect(sample).to_have_css('background-image', image)
            expect(scan).to_be_disabled()
            art.select_option('tower')
            expect(scan).to_be_enabled()
            expect(header).not_to_have_css('background-image', image)
            expect(sample).to_have_css('background-image', 'none')
            art.select_option('none')
            expect(header).to_have_css('background-image', image)
            expect(sample).to_have_css('background-image', image)
            expect(p.locator('.crimson-core-live')).to_have_count(0)
            expect(scan).to_be_checked()
            # Unraid changes the URL when an upload changes or the stock banner returns.
            p.evaluate("""document.documentElement.style.setProperty(
                '--customer-header-background-image', 'url(/banner.png?v=43)')""")
            for el in (header, sample):
                expect(el).to_have_css('background-image', f'url("{origin}/banner.png?v=43")')
            # Show banner = No leaves the URL defined but removes the image class.
            header.evaluate("h=>h.classList.remove('image')")
            for el in (header, sample):
                expect(el).to_have_css('background-image', 'none')
    finally:
        p.close()
        banner.unlink(missing_ok=True)
        (tmp/'banner-colors.json').unlink(missing_ok=True)
        file.write_bytes(saved)
    print('PASS  Custom banner, native sizing, scene switching and Show banner preference')


def check_header_controls(p):
    # Model the consolidated header's gradient and right-aligned native controls.
    header = p.locator('#header')
    header.evaluate("""h=>{
        h.classList.add('unraid-consolidated-header');
        const overlay = document.createElement('div');
        overlay.style.cssText='position:absolute; inset:0; pointer-events:none; background:linear-gradient(90deg,transparent 55%,var(--header-gradient-end,#111) 78%)';
        const button = document.createElement('button');
        button.style.cssText='position:absolute; right:12px; top:20px';
        button.textContent='Media server • unraid-server';
        button.onclick=()=>button.dataset.clicked='yes';
        h.append(overlay,button);
    }""")
    for width in (1910, 980):
        p.set_viewport_size({'width': width, 'height': 960})
        button = header.locator('button')
        button.evaluate("b=>delete b.dataset.clicked")
        button.click()
        expect(button).to_have_attribute('data-clicked', 'yes')
        assert header.evaluate("h=>getComputedStyle(h).getPropertyValue('--header-gradient-end')").strip()
        no_overflow(p)
    p.set_viewport_size({'width': 1440, 'height': 960})


def check_choices(p, installed=False):
    sample = p.locator('#crimson-core-sample')
    art = p.locator('select[name=art]')
    font = p.locator('select[name=font]')
    fonts = MORE_FONTS + FONTS + ('device',)
    for control, expected in [(art, ART[:-1] + MORE_ART + ('none','upload')), (font, fonts)]:
        assert control.evaluate('el=>Array.from(el.options, o=>o.value)') == list(expected)
    for role in ('heading', 'numbers', 'code'):
        assert p.locator(f'select[name={role}]').evaluate('el=>Array.from(el.options, o=>o.value)') == ['inherit', *fonts]
    title = p.locator('input[name=wordmark]')
    expect(title).not_to_be_checked()
    for index, (scene, face) in enumerate(zip(ART, FONTS)):
        open_section(p, 'typography')
        font.select_option(face)
        open_section(p, 'header')
        art.select_option(scene)
        expect(sample).to_have_attribute('data-crimson-core-art', scene)
        expect(sample).to_have_attribute('data-crimson-core-font', face)
        show_title = index % 2 == 0 and scene != 'none'
        if scene == 'none':
            expect(title).to_be_disabled()
        else:
            expect(title).to_be_enabled()
            title.set_checked(show_title)
        image, size = p.locator('.crimson-core-brand').evaluate("""el=>{
            const s=getComputedStyle(el,'::before'); return [s.backgroundImage,s.backgroundSize];
        }""")
        if scene == 'none':
            assert image == 'none'
        else:
            assert size.endswith('100% 100%')
            def asset(name):
                if installed:
                    return f'/assets/{name}.svg'
                return b64encode((ROOT / 'src/assets' / (name+'.svg')).read_bytes()).decode()
            # The pre-panorama tower.svg can still be in the browser cache.
            subject = 'signal-tower' if scene == 'tower' else scene
            assert asset(subject) in image
            if scene != 'tower':
                assert asset(scene+'-wide') in image
            assert (asset('wordmark') in image) == show_title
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
                assert f'/assets/{subject}.svg' in applied
                if scene != 'tower':
                    assert f'/assets/{scene}-wide.svg' in applied
                assert ('/assets/wordmark.svg' in applied) == show_title == title.is_checked()
            else:
                assert applied == 'none'
        no_overflow(p)


def check_panoramas(p, shots):
    """Compare rendered sides with an empty header, then capture the actual full-width scenes."""
    header = p.locator('#header')
    p.set_viewport_size({'width': 1440, 'height': 960})
    artwork = p.locator('[name=art]')
    title = p.locator('[name=wordmark]')
    menu = p.locator('#demo-palette')
    open_section(p, 'header')
    artwork.select_option('none')
    blank = b64encode(header.screenshot()).decode()
    gallery = []
    for index, scene in enumerate(ART[:-1]):
        show = index % 2 == 0
        artwork.select_option(scene)
        title.set_checked(show)
        png = b64encode(header.screenshot()).decode()
        changes = p.evaluate("""async parts=>{
            const [a,b]=await Promise.all(parts.map(async data=>{
                const img=new Image();
                img.src='data:image/png;base64,'+data;
                await img.decode();
                const c=document.createElement('canvas');
                c.width=img.width; c.height=img.height;
                const ctx=c.getContext('2d');
                ctx.drawImage(img,0,0);
                return [0,c.width-100].map(x=>ctx.getImageData(x,0,100,c.height).data);
            }));
            return a.map((side,i)=>side.reduce((count,v,j)=>count+(j%4===0 && Math.abs(v-b[i][j])>5),0));
        }""", [blank, png])
        assert min(changes) > 400, (scene, changes)
        label = p.locator(f'[name=art] option[value="{scene}"]').text_content()
        palette = ('violet', 'emerald', 'amber', 'teal', 'cobalt', 'rose')[index]
        menu.select_option(palette)
        check_banner_tint(p, header, palette)
        colors = p.evaluate("""()=>{
            const style = getComputedStyle(document.documentElement);
            return ['panel','text','soft'].map(name=>style.getPropertyValue('--crimson-core-'+name));
        }""")
        gallery.append([label, palette.title(), show, colors, b64encode(header.screenshot()).decode()])
        menu.select_option('crimson')
    artwork.select_option('tower')
    title.uncheck()
    p.evaluate("""async rows=>{
        const gallery=document.createElement('div');
        gallery.id='gallery';
        for(const [label,palette,show,[panel,text,soft],png] of rows) {
            const bar=document.createElement('div');
            bar.style.cssText='display:flex; justify-content:space-between; padding:8px 24px; font: bold 16px monospace';
            bar.style.background=panel;
            bar.style.color=text;
            const note=document.createElement('span');
            note.textContent=palette+(show?' · Title on':' · Title off');
            note.style.color=soft;
            bar.append(label,note);
            const image=new Image();
            image.src='data:image/png;base64,'+png;
            image.style.display='block';
            await image.decode();
            gallery.append(bar,image);
        }
        document.body.append(gallery);
    }""", gallery)
    compare_screenshot(p, 'artwork', p.locator('#gallery').screenshot(), shots)
    p.locator('#gallery').evaluate('el=>el.remove()')


def check_banner_tint(p, banner, palette):
    """Measure the painted illustration, excluding logos and native controls."""
    png = b64encode(banner.screenshot()).decode()
    matches = p.evaluate("""async png=>{
        const img = new Image();
        img.src='data:image/png;base64,'+png;
        await img.decode();
        const canvas=document.createElement('canvas');
        canvas.width=img.width; canvas.height=img.height;
        const ctx=canvas.getContext('2d');
        ctx.drawImage(img,0,0);
        const w=Math.min(img.height*2, img.width);
        const pixels=ctx.getImageData((img.width-w)/2,0,w,img.height).data;
        const accent=getComputedStyle(document.querySelector('#crimson-core-sample'))
            .getPropertyValue('--crimson-core-accent').trim().slice(1).match(/../g).map(v=>parseInt(v,16));
        const high=accent.indexOf(Math.max(...accent)), low=accent.indexOf(Math.min(...accent));
        let count=0;
        for(let i=0;i<pixels.length;i+=4) {
            if(pixels[i+high]-pixels[i+low]>35) count++;
        }
        return count;
    }""", png)
    assert matches > 40, (palette, banner, matches)


def check_panel_colors(p, palette):
    panel = p.locator('#crimson-core-settings')
    expect(panel).to_have_attribute('data-crimson-core', palette)
    sample = p.locator('#crimson-core-sample')
    expect(sample).to_have_attribute('data-crimson-core', palette)
    background = "el=>getComputedStyle(el).backgroundColor"
    accent = sample.locator('.crimson-core-track span').evaluate(background)
    assert panel.evaluate(background) == sample.evaluate(background)
    save = panel.locator('[value=save]')
    # The native sidebar themes use the palette's divider color on disabled buttons.
    allowed = {accent}
    if save.is_disabled():
        allowed.add(sample.locator('.crimson-core-track').evaluate(background))
    assert save.evaluate(background) in allowed
    assert panel.locator('input[type=checkbox]:checked').first.evaluate(background) == accent
    return accent


def check_palettes(p, shots):
    choices = p.locator('.crimson-core-choice')
    menu = p.locator('#demo-palette')
    assert choices.locator('[name=palette]').evaluate_all('els=>els.map(e=>e.value)') == list(PALETTE_OPTIONS)
    assert menu.evaluate('el=>Array.from(el.options, o=>o.value)') == list(PALETTE_OPTIONS)
    accents = set()
    swatches = choices.locator('.crimson-core-swatches')
    strips = 'els=>els.map(el=>getComputedStyle(el).backgroundImage)'
    original = swatches.evaluate_all(strips)
    for palette in PALETTES:
        radio = choices.locator(f'input[value="{palette}"]')
        radio.check()
        accent = check_panel_colors(p, palette)
        assert swatches.evaluate_all(strips) == original
        expect(p.locator('html')).to_have_attribute('data-crimson-core', palette)
        expect(menu).to_have_value(palette)
        check_banner_tint(p, p.locator('#header'), palette)
        check_banner_tint(p, p.locator('.crimson-core-brand'), palette)
        strip = radio.evaluate("el=>getComputedStyle(el.nextElementSibling).backgroundImage")
        assert accent in strip and accent not in accents, (palette, accent, strip)
        accents.add(accent)
        if palette == 'emerald':
            size = p.viewport_size
            p.set_viewport_size(dict(width=1920, height=918))
            open_section(p, 'overview')
            p.mouse.move(0, 0)
            compare_screenshot(p, 'overview', p.locator('.cc-editor').screenshot(), shots)
            p.set_viewport_size(size)
        if palette == 'violet':
            compare_screenshot(p, 'palettes', choices.screenshot(), shots)
            open_section(p, 'profiles')
            p.mouse.move(0, 0)
            expect(p.locator('[data-cc-section]:visible')).to_have_count(1)
            p.locator('.cc-monitor').evaluate('node=>node.scrollTop=0')
            # The live scene waits for a visible header. Let the observer
            # see the restored viewport before switching motion modes.
            p.evaluate("window.scrollTo(0,0)")
            expect(p.locator('#header')).to_be_in_viewport()
            p.emulate_media(reduced_motion='no-preference')
            expect(p.locator('#header .crimson-core-live')).to_have_count(1)
            p.evaluate("""()=>document.querySelectorAll('.crimson-core-live').forEach(el=>{
                for(const a of [...el.getAnimations(), ...el.shadowRoot.getAnimations()]) {
                    a.pause(); a.currentTime = 2500;
                }
            })""")
            compare_screenshot(p, 'settings', p.screenshot(full_page=True), shots)
            p.emulate_media(reduced_motion='reduce')
            open_section(p, 'overview')
        expect(radio).to_be_checked()
    menu.select_option('crimson')


def check_first_install(p):
    expect(p.locator('[data-cc-section=overview]')).to_be_visible()
    for key in ['enabled', 'glow', 'scan', 'motion', 'integration', 'animated', 'particles', 'login', 'loginMotion']:
        expect(p.locator(f'[name={key}]')).to_be_checked()
    expect(p.locator('[name=loginArt]')).to_have_value('tower')
    for key in ['wordmark', 'compact', 'holidays']:
        expect(p.locator(f'[name={key}]')).not_to_be_checked()
    expect(p.locator('[name=palette]:checked')).to_have_value('crimson')
    expect(p.locator('[name=art]')).to_have_value('tower')
    expect(p.locator('[name=font]')).to_have_value('mono')
    expect(p.locator('[name=intensity]')).to_have_value('subtle')
    expect(p.locator('[name=speed]')).to_have_value('normal')
    root = p.locator('html')
    for suffix, value in [('', 'crimson'), ('-art', 'tower'), ('-font', 'mono')]:
        expect(root).to_have_attribute('data-crimson-core' + suffix, value)
    for flag in ['glow', 'motion', 'scan', 'compact', 'wordmark']:
        assert (root.get_attribute('data-crimson-core-' + flag) is not None) == (flag in ['glow', 'motion', 'scan'])


def check_motion(p):
    """Compare frames with the independent brightness flicker disabled."""
    h = p.locator('#header')
    stage = h.locator('.crimson-core-live')
    sample = p.locator('.crimson-core-brand .crimson-core-live')
    art = p.locator('[name=art]')
    p.emulate_media(reduced_motion='no-preference')
    open_section(p, 'header')
    p.locator('[name=motion]').uncheck()
    p.locator('[name=palette][value=violet]').check()
    for scene, effect in zip(ART[:-1], ['shimmer', 'spin', 'aim', 'flow', 'orbit', 'approach']):
        art.select_option(scene)
        for layer in [stage, sample]:
            expect(layer).to_have_attribute('data-scene', scene)
            expect(layer).to_have_css('pointer-events', 'none')
            assert layer.evaluate('el=>el.shadowRoot.getAnimations().map(a=>a.animationName)').count(effect)
        check_banner_tint(p, h, 'violet')
        check_banner_tint(p, p.locator('.crimson-core-brand'), 'violet')
        frames = []
        for t in [0, 3500]:
            stage.evaluate("""(el,t)=>el.shadowRoot.getAnimations().forEach(a=>{
                a.pause(); a.currentTime=t;
            })""", t)
            frames.append(b64encode(h.screenshot()).decode())
        changed = p.evaluate("""async frames=>{
            const pixels = await Promise.all(frames.map(async f=>{
                const image=new Image();
                image.src='data:image/png;base64,'+f;
                await image.decode();
                const c=document.createElement('canvas');
                c.width=image.width; c.height=image.height;
                const ctx=c.getContext('2d');
                ctx.drawImage(image,0,0);
                return ctx.getImageData(0,0,c.width,c.height).data;
            }));
            return [0,1,2].map(i=>{
                const start=4*Math.floor(innerWidth*i/3), end=4*Math.floor(innerWidth*(i+1)/3);
                let n=0;
                for(let k=start;k<pixels[0].length;k+=innerWidth*4)
                    for(let j=k;j<k+end-start;j+=4) if(Math.abs(pixels[1][j+2]-pixels[0][j+2])>6) n++;
                return n;
            });
        }""", frames)
        assert min(changed) > 8, (scene, changed)
    art.select_option('tower')
    expect(stage).to_have_attribute('data-scene', 'tower')
    open_section(p, 'effects')
    for s, intensity, pace in [('slow', 'subtle', 1.75), ('normal', 'cinematic', 1), ('fast', 'dynamic', .62)]:
        p.locator('[name=speed]').select_option(s)
        p.locator('[name=intensity]').select_option(intensity)
        expect(stage).to_have_attribute('data-intensity', intensity)
        duration = stage.evaluate("""e=>e.shadowRoot.querySelector('.corona').getAnimations()[0].effect.getTiming().duration""")
        assert abs(duration - 9700*pace) < 1
    p.locator('[name=particles]').uncheck()
    expect(stage.locator('.particles')).to_have_css('display', 'none')
    p.locator('[name=particles]').check()
    expect(stage.locator('.particles')).not_to_have_css('display', 'none')
    # Keep both illustrations in view. Offscreen motion is paused independently
    # of document visibility when the palette picker scrolls the preview pane.
    sample.scroll_into_view_if_needed()
    h.scroll_into_view_if_needed()
    expect(sample).to_be_in_viewport()
    expect(stage).to_be_in_viewport()
    for hidden in [True, False]:
        p.evaluate("""hidden=>{
            if(hidden) Object.defineProperty(document,'hidden',{configurable:true,value:true});
            else delete document.hidden;
            document.dispatchEvent(new Event('visibilitychange'));
        }""", hidden)
        for layer in [stage, sample]:
            expect(layer.locator('.corona')).to_have_css('animation-play-state', 'paused' if hidden else 'running')
    p.locator('[name=animated]').uncheck()
    expect(p.locator('.crimson-core-live')).to_have_count(0)
    expect(p.locator('[name=speed]')).to_be_disabled()
    assert 'none' == h.evaluate("h=>getComputedStyle(h,'::before').animationName")
    p.locator('[name=animated]').check()
    open_section(p, 'header')
    art.select_option('none')
    expect(p.locator('.crimson-core-live')).to_have_count(0)
    expect(p.locator('[name=animated]')).to_be_disabled()
    p.locator('[type=reset]').click()
    h.scroll_into_view_if_needed()
    expect(stage).to_have_attribute('data-scene', 'tower')
    p.set_viewport_size({'width': 850, 'height': 820})
    expect(stage).to_have_count(0)
    expect(sample).to_have_count(1)
    p.set_viewport_size({'width': 1440, 'height': 950})
    expect(stage).to_have_count(1)
    p.emulate_media(reduced_motion='reduce')
    expect(p.locator('.crimson-core-live')).to_have_count(0)
    print('PASS  Six moving panoramas, sample, speed, intensity, particles, pause and static fallback')


def check_demo(browser, shots):
    p = browser.new_page(viewport={'width': 1440, 'height': 950}, reduced_motion='reduce')
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('request', lambda req: errors.append(req.url) if req.url.startswith(('http:', 'https:')) else None)
    p.goto((ROOT / 'Crimson-Core-Preview.html').as_uri())
    expect(p).to_have_title('Crimson Core • Offline WebGUI preview')
    expect(p.locator('#menu a[href="#settings"]')).to_have_text('Crimson Core (Theme)')
    assert p.locator('#menu .nav-item a').evaluate_all('''links=>links.length===6 &&
        links.every(a=>getComputedStyle(a,'::before').maskImage.includes('data:image/svg+xml'))''')
    expect(p.locator('#crimson-core-settings')).to_have_attribute('action', '#settings')
    expect(p.locator('.crimson-core-brand')).to_have_attribute('aria-hidden', 'true')
    expect(p.locator('#footer')).to_contain_text('CRIMSON CORE')
    for name in ['dashboard', 'main', 'docker', 'vms', 'apps', 'settings']:
        p.locator(f'.nav-item a[href="#{name}"]').click()
        expect(p.locator('#' + name)).to_be_visible()
        no_overflow(p)
        if name in ['dashboard', 'main', 'apps']:
            compare_screenshot(p, name, p.screenshot(full_page=True), shots)
    p.locator('a[href="#apps"]').click()
    expect(p.locator('#apps .cc-ca-eye')).to_be_visible()
    switch = p.locator('#demo-cards')
    expect(switch).to_have_value('enhanced')
    for mode in ('native','minimal','glass','terminal','compact','enhanced'):
        switch.select_option(mode)
        expect(p.locator('html')).to_have_attribute('data-crimson-core-apps', mode)
        assert p.locator('#apps .ca_holder').evaluate_all('''cards => cards.every(card => {
          const rect = selector => card.querySelector(selector).getBoundingClientRect();
          const logo = rect('.ca_displayIcon'), frame = rect('.ca_iconArea');
          return logo.left >= frame.left - 1 && logo.right <= frame.right + 1 &&
              (rect('.cardDesc').bottom <= rect('.ca_bottomLine').top + 1) ===
                  (document.documentElement.dataset.crimsonCoreApps !== 'native');
        })'''), mode
    for key in ('integration','linkca'):
        for enabled in (False, True):
            p.evaluate('''([key,enabled])=>{
              const form=document.querySelector('#crimson-core-settings');
              form.elements[key].checked=enabled;
              form.dispatchEvent(new Event('change'));
            }''', [key,enabled])
            assert switch.is_enabled() == enabled
            assert p.locator('#apps .ca_holder').evaluate_all(
                'cards=>cards.every(card=>card.scrollHeight<=card.clientHeight+1)')
    assert p.locator('#apps .cardFlagStack > div, #apps .homespotlightIconArea').evaluate_all(
        """els=>els.length===10 && els.every(el=>getComputedStyle(el,'::before').maskImage.includes('data:image/svg+xml'))""")
    p.locator('#searchBox').fill('Harbor')
    expect(p.locator('#apps .ca_holder:visible')).to_have_count(1)
    p.locator('#apps .actionsButton:visible').click()
    expect(p.locator('#demo-detail')).to_be_visible()
    expect(p.locator('#demo-detail .installedCardText')).to_have_text(['Update available', 'Running'])
    p.keyboard.press('Escape')
    p.locator('#searchBox').fill('')
    p.locator('a[href="#settings"]').click()
    check_first_install(p)
    check_tower(p, shots)
    check_header_fit(p)
    check_panoramas(p, shots)
    check_palettes(p, shots)
    check_motion(p)
    check_choices(p)
    open_section(p, 'header')
    p.locator('[name=art]').select_option('dial')
    p.locator('[value=amber][name=palette]').check()
    p.locator('[value=save]').click()
    expect(p.locator('#dashboard')).to_be_visible()
    expect(p.locator('html')).to_have_attribute('data-crimson-core', 'amber')
    expect(p.locator('html')).to_have_attribute('data-crimson-core-art', 'dial')
    assert not p.locator('html').evaluate("el=>el.hasAttribute('data-crimson-core-wordmark')")
    p.locator('#demo-palette').select_option('obsidian')
    expect(p.locator('html')).to_have_attribute('data-crimson-core', 'obsidian')
    p.set_viewport_size({'width': 375, 'height': 812})
    for name in ['dashboard', 'settings', 'main', 'docker', 'vms', 'apps']:
        p.locator(f'.nav-item a[href="#{name}"]').click()
        expect(p.locator('#' + name)).to_be_visible()
        if name == 'settings':
            open_section(p, 'layout')
            expect(p.locator('[name=compact]')).to_be_visible()
        no_overflow(p)
    assert not errors, errors
    p.close()
    print('PASS  Offline preview, navigation, palettes, desktop and mobile')


def submit(p, action):
    with p.expect_response(lambda r: r.url.endswith(SAVE)) as response, p.expect_navigation(wait_until='load'):
        p.locator('button[value=' + action + ']').click()
    assert response.value.status == 200


def check_settings_safety(browser, origin, tmp):
    file = tmp / 'config/settings.json'
    original = file.read_bytes()
    active = json.loads(original) | dict(enabled=True, compact=False, holidays=False,
                                         integration=True, palette='crimson', art='tower')
    file.write_text(json.dumps(active))
    state = tmp / 'var.ini'
    ini = state.read_bytes()
    disable = tmp / 'config/DISABLE'
    p, old = browser.new_page(), browser.new_page()
    try:
        old.goto(origin + SETTINGS)
        p.goto(origin + SETTINGS)
        field = p.locator('#crimson-core-hex')
        for short in ('#e1D','e1d'):
            field.fill(short)
            expect(p.locator('[name=custom]')).to_have_value('#ee11dd')
            field.blur()
            expect(field).to_have_value('#ee11dd')
        field.fill('#19b6ce')
        with p.expect_navigation(wait_until='load'):
            field.press('Enter')
        saved = active | dict(palette='custom', custom='#19b6ce')
        assert json.loads(file.read_text()) == saved

        # Stale appearance saves cannot revert a palette or undo an explicit Restore.
        for restore in (False, True):
            if restore:
                old.reload()
                submit(p, 'restore')
                saved['enabled'] = False
            open_section(old, 'layout')
            old.locator('[name=compact]').check()
            with old.expect_response(lambda r: r.url.endswith(SAVE)) as response:
                old.locator('button[value=save]').click()
            assert response.value.status == 409
            expect(old.locator('#crimson-core-feedback')).to_contain_text('Reload')
            expect(old.locator('[name=compact]')).to_be_checked()
            expect(old.locator('[name=compact]')).to_be_enabled()
            assert json.loads(file.read_text()) == saved
        # An intentional Restore from an old tab only touches the latest enable flag.
        open_section(p, 'overview')
        p.locator('[name=enabled]').check()
        p.locator('[name=palette][value=teal]').check()
        submit(p, 'save')
        # Cancel a dirty Restore without sending a request or losing the draft.
        prompts, posts = [], []
        def cancel_restore(dialog):
            prompts.append((dialog.type, dialog.message))
            dialog.dismiss()
        old.on('request', lambda req: posts.append(req.url) if req.method == 'POST' else None)
        old.once('dialog', cancel_restore)
        old.locator('button[value=restore]').click()
        assert len(prompts) == 1 and prompts[0][0] == 'confirm' and 'unsaved' in prompts[0][1]
        assert not posts and json.loads(file.read_text())['enabled']
        expect(old.locator('[name=compact]')).to_be_checked()
        expect(old.locator('button[value=save]')).to_be_enabled()
        old.once('dialog', lambda dialog: dialog.accept())
        submit(old, 'restore')
        assert json.loads(file.read_text()) == saved | dict(palette='teal')

        # Hold each request open, then simulate failure. Dependent controls must stay disabled.
        pending = []
        p.route('**/save.php', lambda route: pending.append(route))
        p.reload()
        open_section(p, 'integrations')
        p.locator('[name=integration]').uncheck()
        for action in ['save', 'restore']:
            if action == 'restore':
                p.once('dialog', lambda dialog: dialog.accept())
            with p.expect_request(lambda r: r.url.endswith(SAVE)):
                p.locator(f'button[value={action}]').click()
            expect(p.locator('#crimson-core-settings')).to_have_attribute('aria-busy', 'true')
            for selector in ['[name=compact]', '[name=art]', '#crimson-core-hex', '[name=opacity]',
                             '[name=palette][value=violet]', 'button[value=restore]', 'button[type=reset]']:
                expect(p.locator(selector)).to_be_disabled()
            pending.pop().fulfill(status=500, json={'ok': False, 'message': 'Save failed'})
            expect(p.locator('#crimson-core-feedback')).to_have_text('Save failed')
            expect(p.locator('[name=compact]')).to_be_enabled()
            expect(p.locator('[name=apps]')).to_be_disabled()
        p.unroute('**/save.php')

        for mode in ['DISABLE', 'safeMode']:
            file.write_text(json.dumps(active))
            if mode == 'DISABLE':
                disable.touch()
            else:
                state.write_bytes(ini.replace(b'safeMode="no"', b'safeMode="yes"'))
            p.reload()
            expect(p.locator('[name=enabled]')).to_be_disabled()
            open_section(p, 'layout')
            p.locator('[name=compact]').check()
            submit(p, 'save')
            assert json.loads(file.read_text()) == active | dict(compact=True)
            disable.unlink(missing_ok=True)
            state.write_bytes(ini)
            p.reload()
            expect(p.locator('[name=enabled]')).to_be_checked()

            # Applying a block after an explicit opt-out must not resurrect it.
            open_section(p, 'overview')
            p.locator('[name=enabled]').uncheck()
            if mode == 'DISABLE':
                disable.touch()
            else:
                state.write_bytes(ini.replace(b'safeMode="no"', b'safeMode="yes"'))
            submit(p, 'save')
            assert json.loads(file.read_text()) == active | dict(compact=True, enabled=False)
            disable.unlink(missing_ok=True)
            state.write_bytes(ini)
            p.reload()
            expect(p.locator('[name=enabled]')).not_to_be_checked()

        p.goto((ROOT / 'Crimson-Core-Preview.html').as_uri() + '#settings')
        field.fill('#19b6ce')
        field.press('Enter')
        expect(p.locator('html')).to_have_attribute('data-crimson-core', 'custom')
        expect(p.locator('#dashboard')).to_be_visible()
    finally:
        p.close()
        old.close()
        disable.unlink(missing_ok=True)
        state.write_bytes(ini)
        file.write_bytes(original)
    print('PASS  Enter, stale saves, locked restore, pending edits, failed requests and bypass retention')


def check_runtime_recovery(browser, origin, tmp):
    file = tmp / 'config/settings.json'
    original = file.read_bytes()
    active = json.loads(original) | dict(enabled=True, integration=True)
    p = browser.new_page()
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    try:
        style = tmp / 'plugins/dynamix/styles/default-cases.css'
        job = tmp / 'config/login.cron'
        original_style = style.read_bytes()
        original_job = job.read_bytes() if job.exists() else None
        for module in ('Conflicts','Profiles','CalendarIndex','Integrations','Locale','Theme','Recovery'):
            asset = tmp / 'plugins/crimson-core/lib' / (module+'.php')
            before = asset.read_bytes()
            try:
                file.write_text(json.dumps(active))
                p.goto(origin + SETTINGS)
                post = dict(csrf_token=TOKEN, crimson_core_csrf=TOKEN)
                asset.write_bytes(b'SENTINEL')
                blocked = p.request.post(origin+SAVE, form=dict(post, action='save'))
                assert blocked.status == 503 and not blocked.json()['ok'], module
                denied = p.request.post(origin+SAVE, form=dict(post, action='restore', crimson_core_csrf='bad'))
                assert denied.status == 403 and not denied.json()['ok']
                assert json.loads(file.read_text()) == active
                if module == 'Recovery':
                    continue
                style.write_text('native\n/* crimson-core:login:start */\ncss\n/* crimson-core:login:end */\n')
                job.write_text('* * * * * /usr/bin/php /usr/local/emhttp/plugins/crimson-core/login-sync.php\n')
                latest = active | dict(palette='violet')
                file.write_text(json.dumps(latest))
                submit(p, 'restore')
                assert json.loads(file.read_text()) == latest | dict(enabled=False), module
                assert style.read_text() == 'native' and not job.exists()
                expect(p.locator('button[value=restore]')).to_be_visible()
                assert 'SENTINEL' not in p.content()
                file.write_text(json.dumps(active))
                with p.expect_navigation():
                    p.locator('button[value=restore]').click()
                assert json.loads(file.read_text()) == active | dict(enabled=False)
            finally:
                asset.write_bytes(before)
                style.write_bytes(original_style)
                if original_job is None:
                    job.unlink(missing_ok=True)
                else:
                    job.write_bytes(original_job)
        optional = ('dashboard.js', 'scenes.js', 'integration.js', 'integration.css', 'apps.css', 'apps.js', 'appearance-base.js', 'extras.css', 'artwork.css',
                    'profiles.js', 'picture.php', 'lib/Uploads.php', 'health.js', 'lib/Health.php')
        for name in ('lib/Companions.php', 'lib/LoginRecovery.php', 'lib/AssetVersions.php',
                     'lib/Uploads.php', 'lib/Calendar.php', 'lib/Panel.php', 'settings.js'):
            asset = tmp / 'plugins/crimson-core' / name
            original_asset = asset.read_bytes()
            try:
                for damage in (None, b'<?php function incomplete('):
                    file.write_text(json.dumps(active))
                    if damage is None:
                        asset.unlink()
                    else:
                        asset.write_bytes(damage)
                    p.goto(origin + SETTINGS + '?crimson-core=off')
                    if name in ('lib/Calendar.php', 'lib/Panel.php', 'lib/Companions.php', 'settings.js'):
                        expect(p.locator('#crimson-core-settings')).to_have_count(0)
                        expect(p.locator('[role=alert]').first).to_be_visible()
                        with p.expect_navigation(wait_until='load'):
                            p.locator('button[value=restore]').click()
                    else:
                        expect(p.locator('[value=restore]')).to_be_enabled()
                        with p.expect_navigation(wait_until='load'):
                            p.locator('[value=restore]').click()
                    assert json.loads(file.read_text()) == active | dict(enabled=False), name
            finally:
                asset.write_bytes(original_asset)
        for name in ('theme.css', 'appearance.js', 'tokens.css', *optional,
                     'settings.css', 'settings.js', 'save.php'):
            file.write_text(json.dumps(active))
            asset = tmp / 'plugins/crimson-core' / name
            backup = asset.read_bytes()
            asset.unlink()
            try:
                p.goto(origin + SETTINGS)
                if name in optional:
                    open_section(p, 'overview')
                    expect(p.locator('.crimson-core-warning').filter(has_text=name)).to_be_visible()
                    assert p.locator('html').get_attribute('data-crimson-core')
                    expect(p.locator('#crimson-core-state')).to_have_text('Active')
                    expect(p.locator('[name=enabled]')).to_be_enabled()
                    expect(p.locator('script[src*="/' + name + '"],link[href*="/' + name + '"]')).to_have_count(0)
                    if name == 'scenes.js':
                        expect(p.locator('.crimson-core-live')).to_have_count(0)
                    if name in ('integration.js', 'integration.css', 'apps.css', 'apps.js'):
                        p.goto(origin + '/Apps')
                        assert p.locator('html').get_attribute('data-crimson-core')
                        expect(p.locator('link[href*="/apps.css"]')).to_have_count(0)
                    assert json.loads(file.read_text()) == active
                    continue
                assert p.locator('html').get_attribute('data-crimson-core') is None
                expect(p.locator('#crimson-core-repair')).to_contain_text(name)
                assert json.loads(file.read_text()) == active
                if name in ('settings.js', 'save.php'):
                    expect(p.locator('#crimson-core-settings')).to_have_count(0)
                    if name == 'settings.js':
                        with p.expect_navigation(wait_until='load'):
                            p.locator('button[value=restore]').click()
                        assert p.url == origin + SETTINGS
                        assert json.loads(file.read_text()) == active | dict(enabled=False)
                    continue
                expect(p.locator('#crimson-core-state')).to_have_text('Repair needed')
                open_section(p, 'overview')
                expect(p.locator('[name=enabled]')).to_be_disabled()
                if name == 'theme.css':
                    expect(p.locator('#crimson-core-sample')).to_have_attribute('data-crimson-core-art', active['art'])
                submit(p, 'restore')
                assert json.loads(file.read_text()) == active | dict(enabled=False)
            finally:
                asset.write_bytes(backup)
        p.reload()
        expect(p.locator('#crimson-core-state')).to_have_text('Active')
        expect(p.locator('#crimson-core-repair')).to_have_count(0)
        assert not errors, errors
    finally:
        p.close()
        file.write_bytes(original)
    print('PASS  Missing runtime files, recovery, preserved appearance and repaired status')


def check_login_recovery(browser, origin, tmp):
    file = tmp / 'config/settings.json'
    original = file.read_bytes()
    cfg = json.loads(original) | dict(enabled=True, login=True, loginArt='tower', compact=False, holidays=False)
    plugin = tmp / 'plugins/crimson-core'
    p = browser.new_page()
    p.set_default_timeout(5000)
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    warning = p.locator('#crimson-core-login-repair')
    expand = p.locator('#crimson-core-login-expand')

    def open_login():
        open_section(p, 'login')
        expect(p.locator('[name=login]')).to_be_visible()

    try:
        # A damaged optional module must not interrupt the editor, JSON
        # response or removal of a real login block and its retry schedule.
        health = plugin / 'lib/Health.php'
        saved_health = health.read_bytes()
        for contents in (b'', b'<?php function interrupted('):
            file.write_text(json.dumps(cfg))
            subprocess.run(['php', plugin / 'login-sync.php', file.parent], check=True)
            health.write_bytes(contents)
            try:
                p.goto(origin + SETTINGS)
                expect(p.locator('.crimson-core-warning').filter(has_text='lib/Health.php')).to_be_visible()
                submit(p, 'restore')
                assert json.loads(file.read_text()) == cfg | dict(enabled=False)
                assert (tmp / 'plugins/dynamix/styles/default-cases.css').read_bytes() == b'/* case styles */\n'
                assert not (file.parent / 'login.cron').exists()
                expect(warning).to_have_count(0)
            finally:
                health.write_bytes(saved_health)
        for name in ('login-preview.js', 'login.css', 'login-sync.php', 'lib/Login.php', 'lib/LoginRecovery.php',
                     'login-palettes.json',
                     'login-holidays.json', 'assets/login-tower.svg'):
            file.write_text(json.dumps(cfg))
            if name == 'lib/Login.php':
                # Begin with a real managed block and scheduled job. Saving
                # the disabled preference alone would leave sign-in themed.
                style = tmp / 'plugins/dynamix/styles/default-cases.css'
                job = tmp / 'config/login.cron'
                subprocess.run(['php', plugin / 'login-sync.php', file.parent], check=True)
                assert b'crimson-core:login:start' in style.read_bytes() and job.exists()
            asset = plugin / name
            contents = asset.read_bytes()
            asset.unlink()
            try:
                p.goto(origin + SETTINGS)
                expect(warning).to_contain_text(name)
                expect(p.locator('#crimson-core-state')).to_have_text('Login needs repair')
                assert p.locator('html').get_attribute('data-crimson-core')
                expect(p.locator('[name=enabled]')).to_be_enabled()
                expect(p.locator('[value=restore]')).to_be_enabled()
                open_login()
                expect(p.locator('[name=login]')).to_be_enabled()
                if name in ('login-preview.js', 'login.css'):
                    expect(expand).to_have_count(0)
                if name == 'assets/login-tower.svg':
                    expect(p.locator('#crimson-core-login-caption')).to_contain_text('Preview unavailable')
                    expect(expand).to_be_disabled()
                    p.locator('[name=loginArt]').select_option('relay')
                    expect(expand).to_be_enabled()
                if name == 'lib/Login.php':
                    submit(p, 'restore')
                    expect(warning).to_contain_text('Preferences saved')
                    assert json.loads(file.read_text()) == cfg | dict(enabled=False)
                    assert style.read_bytes() == b'/* case styles */\n'
                    assert not job.exists()
            finally:
                asset.write_bytes(contents)

        # The renderer can break between opening Settings and saving a change.
        # A successful response must still be parseable and advance the revision.
        renderer = plugin / 'lib/Login.php'
        contents = renderer.read_bytes()
        file.write_text(json.dumps(cfg))
        subprocess.run(['php', plugin / 'login-sync.php', file.parent], check=True)
        p.goto(origin + SETTINGS)
        form = p.locator('#crimson-core-settings')
        revision = form.get_attribute('data-revision')
        open_section(p, 'layout')
        p.locator('[name=compact]').check()
        try:
            renderer.write_bytes(b'non-PHP renderer output')
            submit(p, 'save')
            assert 'crimson-core-login=warning' in p.url
            expect(warning).to_contain_text('Preferences saved')
            assert form.get_attribute('data-revision') != revision
            assert json.loads(file.read_text()) == cfg | dict(compact=True)
            assert (tmp / 'plugins/dynamix/styles/default-cases.css').read_bytes() == b'/* case styles */\n'
            assert (file.parent / 'login.cron').is_file()
        finally:
            renderer.write_bytes(contents)
            subprocess.run(['php', plugin / 'login-sync.php', file.parent], check=True)

        # The appearance save commits even when the native login layout is unsupported.
        # The second save must operate on the committed revision, including after reload.
        file.write_text(json.dumps(cfg))
        template = tmp / 'plugins/dynamix/include/.login.php'
        contents = template.read_bytes()
        template.write_text('unsupported layout')
        try:
            p.goto(origin + SETTINGS)
            expect(warning).to_have_count(0)
            form = p.locator('#crimson-core-settings')
            revision = form.get_attribute('data-revision')
            open_section(p, 'layout')
            p.locator('[name=compact]').check()
            submit(p, 'save')
            assert 'crimson-core-login=warning' in p.url
            expect(warning).to_contain_text('Preferences saved')
            assert form.get_attribute('data-revision') != revision
            assert json.loads(file.read_text()) == cfg | dict(compact=True)
            p.goto(origin + SETTINGS)  # Scheduled failures must survive a fresh URL.
            expect(warning).to_be_visible()
            expect(p.locator('[data-cc-section=layout]')).to_be_visible()
            assert json.loads(p.locator('#crimson-core-health').get_attribute('data-report'))['login'] == 'failed-layout'
            expect(p.locator('[name=compact]')).to_be_checked()
            expect(p.locator('[value=save]')).to_be_disabled()
            # A login-only retry operates on committed settings and never posts edits.
            open_section(p, 'advanced')
            repair = p.locator('[data-repair-login]')
            saved = file.read_bytes()
            with p.expect_response(lambda r: r.url.endswith('/save.php')) as failed:
                repair.click()
            assert failed.value.status == 503
            assert file.read_bytes() == saved
            template.write_bytes(contents)
            (file.parent / 'login.cron').unlink(missing_ok=True)
            open_section(p, 'layout')
            p.locator('[name=compact]').uncheck()
            open_section(p, 'advanced')
            repair.click()
            expect(p.locator('#crimson-core-health-message')).to_contain_text('Save or discard')
            assert not (file.parent / 'login.cron').exists()
            open_section(p, 'layout')
            p.locator('[name=compact]').check()
            open_section(p, 'advanced')
            with p.expect_navigation(), p.expect_response(lambda r: r.url.endswith('/save.php')) as retry:
                repair.click()
            assert retry.value.status == 200 and 'settings=' not in retry.value.request.post_data
            assert file.read_bytes() == saved and (file.parent / 'login.cron').is_file()
            assert json.loads(p.locator('#crimson-core-health').get_attribute('data-report'))['login'] == 'active'
            expect(warning).to_have_count(0)
            open_login()
            p.locator('[name=login]').uncheck()
            submit(p, 'save')
            expect(warning).to_have_count(0)
            assert json.loads(file.read_text()) == cfg | dict(compact=True, login=False)
            assert not (file.parent / 'login.cron').exists()
            open_section(p, 'advanced')
            health = p.locator('#crimson-core-health')
            with p.expect_download() as download:
                health.locator('[data-report-action=download]').click()
            report = download.value.path().read_text()
            assert json.loads(report)['login'] == 'native'
            assert all(value not in report for value in (TOKEN, str(tmp), '127.0.0.1', '"profiles"'))
            health.get_by_role('button', name='Previous appearance').click()
            open_login()
            expect(p.locator('[name=login]')).to_be_checked()
            assert not json.loads(file.read_text())['login'], 'Restoring should stage, not save'
            p.locator('button[type=reset]').click()
            expect(p.locator('button[type=reset]')).to_be_disabled()
            expect(p.locator('[data-cc-section=login]')).to_be_visible()
            expect(p.locator('[name=login]')).to_be_visible()
            expect(p.locator('#cc-login-monitor')).to_be_visible()
            expect(p.locator('[name=login]')).not_to_be_checked()
        finally:
            template.write_bytes(contents)
        assert not errors, errors
    finally:
        p.close()
        file.write_bytes(original)
    print('PASS  Scoped login dependency warnings, partial saves, recovery and settings revision refresh')


def check_theme_conflicts(browser, origin, tmp, shots=False):
    """The server enforces the lock even on stale forms or direct save requests."""
    file = tmp / 'config/settings.json'
    original = file.read_bytes()
    registry = tmp / 'registry'
    registry.mkdir()
    p = browser.new_page(viewport={'width': 1440, 'height': 960})
    p.set_default_timeout(5000)
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    banner = p.locator('#crimson-core-conflict')
    toggle = p.locator('[name=enabled]')
    root = p.locator('html')

    def install(name):
        (registry / (name + '.plg')).symlink_to(file)

    def paused():
        expect(banner).to_be_visible()
        expect(p.locator('#crimson-core-state')).to_have_text('Paused')
        open_section(p, 'overview')
        expect(toggle).to_be_disabled()
        expect(toggle).not_to_be_checked()
        expect(toggle).to_have_css('filter', 'grayscale(1)')
        expect(toggle).to_have_attribute('aria-describedby', 'crimson-core-conflict')
        assert root.get_attribute('data-crimson-core') is None
        expect(p.locator('#header .crimson-core-live')).to_have_count(0)
        assert root.get_attribute('data-fvplus-theme-name') is None

    try:
        # Isolate the reviewed baseline from the preceding holiday and banner tests.
        cfg = fresh_defaults() | dict(enabled=True, palette='violet', integration=True, holidays=True)
        file.write_text(json.dumps(cfg))
        saved = file.read_bytes()
        for name in ('crimson-core', 'community.applications', 'folderview.plus', 'theme.music',
                     'themeswitch', 'dynamix', 'glass-theme-helper'):
            install(name)
        (registry / 'theme.engine.plg').symlink_to(tmp / 'missing')
        (registry / 'aether-glass.plg').touch()  # Plugin Manager ignores unregistered files
        p.goto(origin + SETTINGS)
        expect(banner).to_be_hidden()
        expect(toggle).to_be_checked()
        expect(toggle).to_be_enabled()

        # A new conflicting theme cannot cancel a change made while unlocked.
        toggle.uncheck()
        install('Aurora-Theme')
        submit(p, 'save')
        paused()
        (registry / 'Aurora-Theme.plg').unlink()
        p.reload()
        expect(toggle).not_to_be_checked()
        assert json.loads(file.read_text()) == cfg | dict(enabled=False)
        file.write_bytes(saved)
        p.reload()

        # Detect a plugin installed in another tab, without discarding unsaved work.
        install('Aurora-Theme')
        open_section(p, 'layout')
        p.locator('[name=compact]').set_checked(not cfg['compact'])
        with p.expect_response(lambda r: r.url.endswith(SAVE)) as result:
            p.locator('button[value=save]').click()
        assert result.value.status == 409
        paused()
        expect(banner.locator('b')).to_have_text('Aurora Theme')
        assert p.locator('[name=compact]').is_checked() != cfg['compact']
        p.locator('[type=reset]').click()
        paused()
        expect(p.locator('[value=save]')).to_be_disabled()
        assert file.read_bytes() == saved

        install('unraid-themer-beta')
        for route in ('/Dashboard', '/Apps', '/Settings', '/Plugins'):
            p.goto(origin + route)
            assert root.get_attribute('data-crimson-core') is None
            assert not p.locator('link[href*="/plugins/crimson-core/"], script[src*="/plugins/crimson-core/"]').count()
        if not os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
            p.goto(origin + SETTINGS)
            paused()
            clip = p.locator('#crimson-core-settings').bounding_box()
            sample = p.locator('#crimson-core-sample').bounding_box()
            clip['height'] = sample['y'] + sample['height'] - clip['y'] + 10
            compare_screenshot(p, 'theme-conflict', p.screenshot(clip=clip), shots)
        p.goto(origin + SETTINGS + '?crimson-core=off')
        paused()
        expect(banner.locator('b')).to_have_text('Aurora Theme, Unraid Themer')
        expect(banner.locator('a')).to_have_attribute('href', '/Plugins')
        assert not p.locator('[href*="theme.css"], [href*="integration.css"], [src*="integration.js"]').count()
        p.set_viewport_size({'width': 375, 'height': 812})
        no_overflow(p)
        revision = p.locator('#crimson-core-settings').get_attribute('data-revision')
        denied = p.request.post(origin + SAVE, form=BASIC | {'settings': json.dumps(cfg), 'paused': '1', 'revision': revision})
        assert denied.status == 409 and denied.json()['conflicts'] == ['Aurora Theme', 'Unraid Themer']
        assert file.read_bytes() == saved
        p.locator('[name=palette][value=amber]').check()
        submit(p, 'save')
        paused()
        assert json.loads(file.read_text()) == cfg | {'palette': 'amber'}
        (registry / 'Aurora-Theme.plg').unlink()
        p.reload()
        paused()
        expect(banner.locator('b')).to_have_text('Unraid Themer')
        (registry / 'unraid-themer-beta.plg').unlink()
        p.reload()
        expect(banner).to_be_hidden()
        expect(toggle).to_be_checked()
        expect(toggle).to_be_enabled()
        assert root.get_attribute('data-crimson-core')

        install('Glass-Theme')
        p.reload()
        submit(p, 'restore')
        paused()
        p.locator('[name=palette][value=teal]').check()
        submit(p, 'save')
        assert json.loads(file.read_text()) == cfg | {'palette': 'teal', 'enabled': False}
        (registry / 'Glass-Theme.plg').unlink()
        p.reload()
        expect(toggle).to_be_enabled()
        expect(toggle).not_to_be_checked()
        assert root.get_attribute('data-crimson-core') is None
        assert not errors, errors
    finally:
        p.close()
        shutil.rmtree(registry)
        file.write_bytes(original)
    print('PASS  Installed theme conflicts, stale saves, multiple removals, appearance and opt-out retention')


def check_navigation(browser, origin, tmp):
    """Match task URLs even with translated labels and reordered plugin tabs."""
    tasks = ['Dashboard', 'Main', 'Favorites', 'Shares', 'Users', 'Settings',
             'Plugins', 'Docker', 'VMs', 'Apps', 'Tools']
    file = tmp / 'config/settings.json'
    saved = file.read_bytes()
    p = browser.new_page(reduced_motion='reduce')
    try:
        cfg = json.loads(saved) | dict(enabled=True, integration=False, holidays=False, palette='violet')
        file.write_text(json.dumps(cfg))
        for base in ['black', 'white', 'gray', 'azure']:
            sidebar = base in ['gray', 'azure']
            p.set_viewport_size({'width': 1600, 'height': 920})
            p.goto(origin + '/Dashboard?base=' + base)
            # Model PageBuilder's font glyph and keep an existing plugin icon.
            p.add_style_tag(content="""
              .Theme--sidebar .nav-item a[href="/Main"]::before { content:"M" }
              .nav-item a[href="/ImpactGuard"]::before { content:"IG" }
            """)
            if os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
                p.evaluate("document.querySelector('head style').remove()")
            else:
                p.add_style_tag(content="""
                    #menu { display:block }
                    .nav-tile { display:flex; overflow:auto; white-space:nowrap }
                    .nav-item { flex:none }
                    .Theme--sidebar .nav-tile { flex-direction:column }
                """)
            p.evaluate("""names=>{
              const tabs = names.toReversed().map(name=>
                '<div class="nav-item'+(name==='Main'?' active':'')+'"><a href="/'+name+'">'+
                (name==='Settings'?'Einstellungen':name)+'</a></div>').join('');
              const menu=document.querySelector('#menu');
              const tiles='<div class="nav-tile">'+tabs+
                '<div class="nav-item"><a href="/ImpactGuard">ImpactGuard</a></div></div>'+
                '<div class="nav-tile right"><div class="nav-item util"><a href="/Apps">Utility</a></div></div>';
              menu.innerHTML=document.documentElement.classList.contains('Theme--sidebar') ?
                '<div id="nav-block">'+tiles+'</div>' : tiles;
              menu.onclick=e=>{e.preventDefault();window.clicked=e.target.getAttribute('href')};
            }""", tasks)
            icons = p.evaluate("""names=>names.map(name=>{
              const a=document.querySelector('.nav-tile:not(.right) a[href="/'+name+'"]');
              const s=getComputedStyle(a,'::before');
              return [s.content,s.maskImage.endsWith('/assets/navigation.svg")'),s.maskPosition.split(' ').at(-1),
                      s.width,s.height,s.backgroundColor===getComputedStyle(a).color];
            })""", tasks)
            for i, (content, sprite, row, width, height, tint) in enumerate(icons):
                assert content == '""' and sprite and row == f'{10*i}%' and tint, (base, tasks[i], icons[i])
                assert width == height and (width == '26px' if sidebar else float(width[:-2]) >= 14)
            assert p.evaluate("""()=>performance.getEntriesByType('resource')
                .filter(r=>r.name.endsWith('/assets/navigation.svg')).length""") == 1
            assert p.locator('[href="/ImpactGuard"]').evaluate("a=>getComputedStyle(a,'::before').content") == '"IG"'
            assert p.locator('.right a').evaluate("a=>getComputedStyle(a,'::before').maskImage") == 'none'
            if not sidebar:
                p.set_viewport_size({'width': 375, 'height': 820})
                assert p.locator('.nav-tile').first.evaluate('e=>e.scrollWidth>e.clientWidth && e.clientWidth<=innerWidth')
            settings = p.get_by_role('link', name='Einstellungen')
            settings.focus()
            p.keyboard.press('Enter')
            assert p.evaluate('window.clicked') == '/Settings'
            main = p.locator('[href="/Main"]')
            main.click(position={'x': 21, 'y': 15})
            assert p.evaluate('window.clicked') == '/Main'
            p.emulate_media(forced_colors='active')
            assert main.evaluate("a=>getComputedStyle(a,'::before').maskImage") == 'none'
            if sidebar:
                assert main.evaluate("a=>getComputedStyle(a,'::before').content") == '"M"'
            p.emulate_media(forced_colors='none')
        p.goto(origin + '/Dashboard?crimson-core=off')
        assert p.locator('[href="/Dashboard"]').evaluate("a=>getComputedStyle(a,'::before').maskImage") == 'none'
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  All eleven SVG task icons, native sidebar, utility and plugin isolation, focus and scrolling')


def check_menu_tiles(p, origin):
    """Short and wrapped captions share the row height on native menu pages."""
    for path, width in [('/Settings', 1914), ('/Tools', 1024), ('/Favorites', 375)]:
        p.set_viewport_size({'width': width, 'height': 820})
        p.goto(origin + path)
        panels = p.locator('.Panels > .Panel')
        expect(panels).to_have_count(5)
        sizes = panels.evaluate_all("""nodes=>nodes.map(tile=>{
            const link = tile.querySelector('a');
            const icon = link.querySelector('span').getBoundingClientRect();
            const text = link.querySelector('.PanelText').getBoundingClientRect();
            const box = tile.getBoundingClientRect();
            return [icon.top-box.top, box.bottom-text.bottom, text.height,
                    tile.clientHeight-link.offsetHeight, link.scrollWidth-link.clientWidth];
        })""")
        assert sizes[1][2] > sizes[0][2] * 2, (path, sizes)
        for top, bottom, _, uncovered, overflow in sizes:
            assert abs(top-bottom) < 1, (path, top, bottom)
            assert uncovered == 0 and overflow <= 1, (path, uncovered, overflow)
        no_overflow(p)
        link = panels.locator('a:has(img.PanelImg)')
        expect(link.locator('.PanelText')).to_have_text('Crimson Core (Theme)')
        link.focus()
        expect(link).to_be_focused()
        link.click(position={'x': 4, 'y': 4})
        expect(p).to_have_url(origin + SETTINGS)
        expect(p.locator('#displaybox .title')).to_have_text('Crimson Core (Theme)')
    p.set_viewport_size({'width': 1440, 'height': 960})
    print('PASS  Settings, Tools and Favorites tile centering and link coverage')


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
    print('PASS  Missing settings, authentication, request token checks and rejected input')
    subprocess.run(['php', '-r', r'require $argv[1]; exit(\CrimsonCore\storeConfig(\CrimsonCore\DEFAULTS, $argv[2]) ? 0 : 1);',
                    tmp / 'plugins/crimson-core/lib/Theme.php', file.parent], check=True)
    initial = file.read_bytes()
    p.goto(origin + '/Dashboard')
    expect(p.locator('html')).to_have_attribute('data-fvplus-theme-name', 'Crimson Core')
    assert get('') == 'crimson' and get('-art') == 'tower' and get('-wordmark') is None
    p.goto(origin + SETTINGS)
    check_first_install(p)
    expect(p.locator('#crimson-core-state')).to_have_text('Active')
    print('PASS  First-install appearance, active theme and integration')
    expect(p.locator('#crimson-core-settings')).to_have_attribute('action', SAVE)
    expect(p.locator('.crimson-core-help a')).to_have_attribute('href', SETTINGS + '?crimson-core=off')
    assert p.evaluate("typeof document.getElementById('crimson-core-settings').action") == 'string'
    expect(p.locator('[value=save]')).to_be_disabled()
    open_section(p, 'header')
    p.locator('[name=wordmark]').check()
    open_section(p, 'layout')
    p.locator('[name=compact]').check()
    p.locator('[type=reset]').click()
    expect(p.locator('[name=compact]')).not_to_be_checked()
    expect(p.locator('[name=wordmark]')).not_to_be_checked()
    expect(p.locator('[value=save]')).to_be_disabled()
    open_section(p, 'layout')
    p.locator('[name=compact]').check()
    p.locator('[name=palette][value=amber]').check()
    open_section(p, 'header')
    p.locator('[name=art]').select_option('dial')
    open_section(p, 'typography')
    p.locator('[name=font]').select_option('native')
    open_section(p, 'effects')
    p.locator('[name=speed]').select_option('slow')
    p.locator('[name=intensity]').select_option('cinematic')
    p.locator('[name=particles]').uncheck()
    expect(p.locator('#crimson-core-sample')).to_have_attribute('data-crimson-core', 'amber')
    assert get('') == 'amber' and file.read_bytes() == initial
    submit(p, 'save')
    active = json.loads(file.read_text())
    assert active['enabled'] and active['compact'] and active['art'] == 'dial'
    assert active['animated'] and not active['particles'] and active['speed'] == 'slow' and active['intensity'] == 'cinematic'
    cases = tmp / 'plugins/dynamix/styles/default-cases.css'
    assert active['login'] and 'crimson-core:login:start' in cases.read_text()
    open_section(p, 'login')
    p.locator('[name=login]').uncheck()
    submit(p, 'save')
    expect(p.locator('[data-cc-section=login]')).to_be_visible()
    expect(p.locator('[name=login]')).not_to_be_checked()
    assert json.loads(file.read_text()) == active | {'login': False}
    assert cases.read_text() == '/* case styles */\n' and not (file.parent / 'login.cron').exists()
    p.locator('[name=login]').check()
    submit(p, 'save')
    expect(p.locator('[name=login]')).to_be_checked()
    assert json.loads(file.read_text()) == active and 'crimson-core:login:start' in cases.read_text()
    expect(p.locator('#header .crimson-core-live')).to_have_attribute('data-speed', 'slow')
    expect(p.locator('#header .crimson-core-live')).to_have_attribute('data-intensity', 'cinematic')
    assert get('-particles') is None
    open_section(p, 'effects')
    p.locator('[name=animated]').uncheck()
    submit(p, 'save')
    assert json.loads(file.read_text()) == active | {'animated': False}
    expect(p.locator('.crimson-core-live')).to_have_count(0)
    expect(p.locator('[name=speed]')).to_be_disabled()
    expect(p.locator('[name=speed]')).to_have_value('slow')
    assert p.locator('#header').evaluate("h=>getComputedStyle(h,'::before').animationName") == 'crimson-core-carrier'
    open_section(p, 'effects')
    p.locator('[name=animated]').check()
    submit(p, 'save')
    assert json.loads(file.read_text()) == active
    assert get('') == 'amber' and get('-art') == 'dial' and get('-font') == 'native'
    p.goto(origin + '/Dashboard')
    expect(p.locator('html')).to_have_attribute('data-fvplus-theme-name', 'Crimson Core')
    animation = "() => getComputedStyle(document.querySelector('#header'), '::before').animationName"
    p.emulate_media(reduced_motion='no-preference')
    expect(p.locator('#header .crimson-core-live')).to_have_css('animation-name', 'crimson-core-carrier')
    check_header_controls(p)
    p.emulate_media(reduced_motion='reduce')
    expect(p.locator('.crimson-core-live')).to_have_count(0)
    assert p.evaluate(animation) == 'none'
    print('PASS  Save, page reload, FolderView Plus identity and reduced motion')
    check_menu_tiles(p, origin)
    p.goto(origin + SETTINGS)
    p.locator('[name=palette][value=violet]').check()
    check_panel_colors(p, 'violet')
    assert get('') == 'violet' and json.loads(file.read_text()) == active
    check_banner_tint(p, p.locator('#header'), 'violet')
    p.locator('[type=reset]').click()
    expect(p.locator('html')).to_have_attribute('data-crimson-core', 'amber')
    check_panel_colors(p, 'amber')
    expect(p.locator('[value=save]')).to_be_disabled()
    check_choices(p, installed=True)
    print('PASS  Header bounds, offline artwork, font loading and saved appearance choices')
    assert p.request.post(target, form=BASIC | {'settings': json.dumps(active)}).status == 409
    for palette in (*PALETTES[1:], 'crimson'):
        cfg = active | {'palette': palette, 'integration': False}
        revision = p.locator('#crimson-core-settings').get_attribute('data-revision')
        result = p.request.post(target, form=BASIC | {'settings': json.dumps(cfg), 'revision': revision})
        assert result.status == 200 and result.json()['ok']
        for base in ['black', 'gray', 'white', 'azure']:
            p.goto(origin + '/Dashboard?base=' + base)
            assert get('') == palette and p.locator('html').get_attribute('data-fvplus-theme-name') is None
            assert not p.locator('[src*="integration.js"],[href*="integration.css"]').count()
            assert len(set(p.locator('td span').evaluate_all('nodes=>nodes.map(n=>getComputedStyle(n).color)'))) == 3
            assert p.locator('.usage-disk span').first.evaluate('n=>n.style.width') == '45%'
            assert p.locator('body').evaluate('n=>getComputedStyle(n).backgroundColor') == {
                'crimson': 'rgb(5, 3, 4)', 'obsidian': 'rgb(5, 5, 6)', 'amber': 'rgb(9, 6, 4)',
                'emerald': 'rgb(3, 11, 7)', 'teal': 'rgb(2, 11, 14)', 'cobalt': 'rgb(4, 9, 20)',
                'violet': 'rgb(11, 7, 19)', 'rose': 'rgb(14, 5, 11)', 'frost': 'rgb(8, 12, 16)',
            }[palette]
            p.goto(origin + SETTINGS + '?base=' + base)
            expect(p.locator('[name=enabled]')).to_be_checked()
            expect(p.locator(f'[name=palette][value="{palette}"]')).to_be_checked()
            check_panel_colors(p, palette)
            no_overflow(p)
    print('PASS  36 base theme and palette combinations, semantic colors and meter widths')
    p.set_viewport_size({'width': 375, 'height': 812})
    p.goto(origin + SETTINGS + '?crimson-core=off')
    assert get('') is None
    expect(p.locator('#crimson-core-state')).to_have_text('Bypassed')
    no_overflow(p)
    submit(p, 'restore')
    assert 'crimson-core=off' not in p.url and get('') is None
    assert json.loads(file.read_text()) == cfg | {'enabled': False}
    open_section(p, 'overview')
    p.locator('[name=enabled]').check()
    submit(p, 'save')
    assert get('') == 'crimson'
    disable.touch()
    p.reload()
    assert get('') is None
    expect(p.locator('[name=enabled]')).to_be_disabled()
    revision = p.locator('#crimson-core-settings').get_attribute('data-revision')
    assert p.request.post(target, form=BASIC | {'settings': json.dumps(active), 'revision': revision}).status == 409
    disable.unlink()
    (tmp / 'var.ini').write_text(f'csrf_token="{TOKEN}"\nsafeMode="yes"\n')
    p.reload()
    assert get('') is None
    assert p.request.post(target, form=BASIC | {'settings': json.dumps(active), 'revision': revision}).status == 409
    (tmp / 'var.ini').write_text(f'csrf_token="{TOKEN}"\nsafeMode="no"\n')
    file.write_text('malformed')
    p.reload()
    assert get('') is None
    expect(p.locator('.crimson-core-warning[role=alert]')).to_be_visible()
    submit(p, 'restore')
    assert json.loads(file.read_text())['enabled'] is False
    assert not failures, failures
    p.close()
    print('PASS  Mobile controls, restore, persistent and per-page bypass, Safe Mode and malformed data')


def check_editor(browser, origin, tmp):
    file = tmp / 'config/settings.json'
    original = file.read_bytes()
    active = json.loads(original) | dict(enabled=True, compact=False, holidays=False, login=True,
                                         art='tower', brightness=100, surface='classic')
    p = browser.new_page(viewport=dict(width=1440, height=920))
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    try:
        file.write_text(json.dumps(active))
        p.goto(origin + SETTINGS)
        sample = p.locator('#crimson-core-sample')
        # The settings page follows the host content box even on ultrawide displays.
        form = p.locator('#crimson-core-settings')
        for width in (320, 768, 1440, 1906, 3440):
            p.set_viewport_size(dict(width=width, height=920))
            assert form.evaluate("""el => {
                const box=el.parentElement, style=getComputedStyle(box);
                const available=box.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight);
                return Math.abs(el.getBoundingClientRect().width-available) <= 1;
            }"""), width
        p.set_viewport_size(dict(width=1440, height=920))
        active_tab = p.locator('[role=tab][aria-selected=true]')
        visible = p.locator('[role=tabpanel]:visible')
        expect(visible).to_have_attribute('data-cc-section', 'overview')
        initial_y = p.evaluate('scrollY')
        for key, target in [('ArrowDown','profiles'), ('End','advanced'), ('Home','overview'),
                            ('ArrowUp','advanced'), ('ArrowDown','overview')]:
            active_tab.press(key)
            expect(active_tab).to_have_attribute('data-cc-go', target)
            expect(active_tab).to_be_focused()
            expect(visible).to_have_attribute('data-cc-section', target)
            assert p.evaluate('scrollY') == initial_y
        p.locator('[data-cc-link=profiles]').click()
        expect(visible).to_have_attribute('data-cc-section','profiles')
        p.locator('.cc-editor').evaluate("node=>node.scrollTop=node.scrollHeight")
        expect(active_tab).to_have_attribute('data-cc-go','profiles')
        open_section(p,'overview')
        assert p.locator('.cc-editor').evaluate('node=>node.scrollTop') == 0
        for name in ('Main', 'Docker', 'VMs', 'Apps', 'Settings', 'Notifications', 'Login', 'Dashboard'):
            p.locator('#cc-view').select_option(name)
            if name == 'Login':
                expect(sample).to_be_hidden()
                expect(p.locator('#cc-login-monitor')).to_be_visible()
                expect(p.locator('#crimson-core-login-preview')).to_have_attribute('data-scene',active['loginArt'])
            else:
                expect(sample).to_be_visible()
                expect(sample).to_have_attribute('data-preview', name)
                expect(p.locator('#cc-login-monitor')).to_be_hidden()
        p.locator('[data-cc-go=layout]').click()
        p.locator('[aria-label="Browse Surface style"]').click()
        p.locator('[data-choice=modern]').click()
        surface = p.locator('[name=surface]')
        expect(surface).to_have_value('modern')
        guarded = "!window.dispatchEvent(new Event('beforeunload',{cancelable:true}))"
        assert p.evaluate(guarded)
        p.locator('#cc-undo').click()
        expect(surface).to_have_value('classic')
        p.locator('#cc-redo').click()
        expect(surface).to_have_value('modern')
        p.locator('[aria-label="Reset Surface style"]').click()
        expect(surface).to_have_value('classic')
        assert not p.evaluate(guarded)
        p.locator('#cc-compare').click()
        assert p.locator('html').get_attribute('data-crimson-core') is None
        p.keyboard.press('Escape')
        assert p.locator('html').get_attribute('data-crimson-core')
        search = p.locator('.cc-search input')
        panels = p.locator('[role=tabpanel]:visible')
        search.fill('no-such-control')
        expect(p.locator('#cc-no-results')).to_be_visible()
        expect(panels).to_have_count(0)
        search.fill('artwork')
        assert p.locator('[role=tab]:visible').count() > 1
        expect(panels).to_have_count(1)
        search.press('Escape')
        expect(panels).to_have_attribute('data-cc-section', 'layout')
        search.fill('brightness')
        expect(panels).to_have_attribute('data-cc-section', 'effects')
        number = p.locator('[aria-label="Brightness percent"]')
        number.fill('78')
        number.press('Enter')
        expect(p.locator('[name=brightness]')).to_have_value('78')
        p.locator('#cc-undo').click()
        expect(number).to_have_value('100')
        expect(p.locator('[name=brightness]')).to_have_value('100')
        p.locator('#cc-redo').click()
        expect(number).to_have_value('78')
        expect(p.locator('[name=brightness]')).to_have_value('78')
        p.locator('[data-cc-reset-section=effects]').click()
        expect(number).to_have_value('100')
        search.clear()
        p.locator('[data-cc-go=layout]').click()
        compact = p.locator('[name=compact]')
        compact.check()
        open_section(p, 'advanced')
        expect(compact).to_be_hidden()
        p.locator('#cc-factory').click()
        expect(compact).not_to_be_checked()
        p.locator('#cc-undo').click()
        expect(compact).to_be_checked()
        p.locator('button[type=reset]').click()
        expect(compact).not_to_be_checked()
        expect(p.locator('#cc-undo')).to_be_disabled()
        assert p.locator('.cc-value').evaluate_all(
            'els => els.every(n => n.value === n.closest(".cc-row").querySelector("input[type=range]").value)')
        p.set_viewport_size(dict(width=375, height=812))
        p.locator('#cc-jump').select_option('login')
        expect(p.locator('[name=login]')).to_be_visible()
        expect(panels).to_have_attribute('data-cc-section', 'login')
        no_overflow(p)
        search.fill('brightness')
        # Dynamic lighting also describes brightness. The exact label still wins.
        expect(p.locator('#cc-jump option')).to_have_count(3)
        expect(p.locator('#cc-jump option[value=login]')).to_have_count(1)
        expect(p.locator('#cc-jump')).to_have_value('effects')
        expect(panels).to_have_attribute('data-cc-section', 'effects')
        search.clear()
        expect(p.locator('#cc-jump option')).to_have_count(13)
        expect(panels).to_have_attribute('data-cc-section', 'login')
        assert not errors and json.loads(file.read_text()) == active, errors
        open_section(p, 'layout')
        compact.check()
        open_section(p, 'header')
        p.locator('[name=art]').select_option('neon')
        open_section(p, 'typography')
        submit(p, 'save')
        expect(panels).to_have_attribute('data-cc-section', 'typography')
        assert json.loads(file.read_text()) == active | dict(compact=True, art='neon')
        assert not errors, errors
    finally:
        p.close()
        file.write_bytes(original)
    print('PASS  Editor previews, galleries, search, history, comparison, draft guard and mobile navigation')


def check_design(browser, origin, tmp):
    """Exercise both Apps renderers, component colors and persisted controls."""
    file = tmp / 'config' / 'settings.json'
    original = file.read_bytes()
    cfg = json.loads(original) | dict(enabled=True, integration=True, animated=True, art='tower', holidays=False)
    file.write_text(json.dumps(cfg))
    p = browser.new_page(viewport={'width': 1366, 'height': 850}, reduced_motion='no-preference')
    p.set_default_timeout(5000)
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    p.goto(origin + SETTINGS)
    open_section(p, 'colors')
    p.locator('#crimson-core-hex').fill('00ccaa')
    open_section(p, 'integrations')
    p.locator('input[name=integration]').uncheck()
    expect(p.locator('[name=apps]')).to_be_disabled()
    p.locator('[type=reset]').click()
    expect(p.locator('#crimson-core-hex')).to_have_value(cfg['custom'])
    expect(p.locator('[name=apps]')).to_be_enabled()
    open_section(p, 'colors')
    p.locator('#crimson-core-hex').fill('00ccaa')
    expect(p.locator('[name=custom]')).to_have_value('#00ccaa')
    expect(p.locator('[name=palette][value=custom]')).to_be_checked()
    strip = p.locator('[name=palette][value=custom] + span')
    expect(strip).to_have_css('display', 'block')
    assert '0, 204, 170' in strip.evaluate('e=>getComputedStyle(e).backgroundImage')
    # Expand the disclosures in their own tabs. Login options open on entry.
    for section in p.locator('[data-cc-section]:has(summary)').all():
        open_section(p, section.get_attribute('data-cc-section'))
        for detail in section.locator('details').all():
            if detail.get_attribute('open') is None:
                detail.locator('summary').click()
            expect(detail).to_have_js_property('open', True)
    open_section(p, 'layout')
    for surface, radius in [('terminal', '0px'), ('modern', '12px'), ('glass', '14px')]:
        p.locator('[name=surface]').select_option(surface)
        expect(p.locator('#crimson-core-sample')).to_have_css('border-top-left-radius', radius)
    open_section(p, 'background')
    for choice in ['aurora', 'grid', 'grain', 'lines', 'shade', 'oled', 'dust']:
        p.locator('[name=ambient]').select_option(choice)
        if choice == 'oled':
            expect(p.locator('body')).to_have_css('background-color', 'rgb(0, 0, 0)')
        else:
            expect(p.locator('body')).not_to_have_css('background-image', 'none')
    open_section(p, 'typography')
    for name, value in dict(heading='oxanium', numbers='jetbrains-mono', code='serif', size='large',
                            weight='medium').items():
        p.locator('[name=' + name + ']').select_option(value)
    open_section(p, 'integrations')
    p.locator('[name=apps]').select_option('glass')
    open_section(p, 'effects')
    for key, value in dict(brightness=80, saturation=70, opacity=65, strength=120).items():
        p.locator('[name=' + key + ']').fill(str(value))
    for key in ['vignette', 'halo', 'reduce']:
        p.locator('[name=' + key + ']').check()
    expect(p.locator('.crimson-core-live')).to_have_count(0)
    submit(p, 'save')
    persisted = json.loads(file.read_bytes())
    assert persisted['custom'] == '#00ccaa' and persisted['opacity'] == 65 and persisted['reduce']
    assert persisted['heading'] == 'oxanium' and persisted['apps'] == 'glass'
    p.goto(origin + '/Apps')
    expect(p.locator('body')).to_have_css('animation-name', 'none')
    art = p.locator('#header').evaluate("""e=>{
      const s=getComputedStyle(e,'::before'); return [s.filter,s.opacity,s.animationName];
    }""")
    assert art == ['brightness(0.8) saturate(0.7)', '0.65', 'none'], art
    p.evaluate("""() => {
      document.body.insertAdjacentHTML('beforeend', `
        <div class="unapi dark"><b id="token" style="background:hsl(var(--primary));color:var(--ui-text)"></b></div>
        <pre id="code"></pre><div class="ca_templatesDisplay"><div class="ca_holder">
        <div class="ca_applicationName">App</div><div class="ca_bottomLine"><button class="actionsButton">Install</button></div>
        </div><div class="officialCardBackground"><span class="installedCardText">Official</span></div></div>
        <div id="asga-view"><div class="asga-grid"><div class="asga-tile"><div class="asga-tile-name">App</div>
        <button class="asga-btn asga-install">Install</button></div></div></div>
        <div class="sidenav"><div id="sidenavContent"></div></div>`);
      window.testClicks=0;
      document.querySelectorAll('.actionsButton,.asga-install').forEach(e=>e.onclick=()=>window.testClicks++);
    }""")
    expect(p.locator('#token')).to_have_css('background-color', 'rgb(0, 204, 170)')
    expect(p.locator('.installedCardText')).to_have_css('transform', 'none')
    assert 'Georgia' in p.locator('#code').evaluate('e=>getComputedStyle(e).fontFamily')
    assert 'JetBrains' in p.locator('.usage-disk').first.evaluate('e=>getComputedStyle(e).fontFamily')
    for card, title, button in [('.ca_holder', '.ca_applicationName', '.actionsButton'),
                                ('.asga-tile', '.asga-tile-name', '.asga-install')]:
        if card == '.asga-tile':
            p.evaluate("document.body.classList.add('asga-active')")
        expect(p.locator(card)).to_have_css('backdrop-filter', 'none')
        assert 'linear-gradient' in p.locator(card).evaluate('e=>getComputedStyle(e).backgroundImage')
        assert 'Oxanium' in p.locator(title).evaluate('e=>getComputedStyle(e).fontFamily')
        assert '0, 204, 170' in p.locator(button).evaluate('e=>getComputedStyle(e).backgroundImage')
        p.locator(button).click()
    assert p.evaluate('window.testClicks') == 2
    assert not errors, errors
    file.write_bytes(original)
    p.close()
    print('PASS  Custom colors, surfaces, typography, art, motion, Unraid components and both Apps views')


def check_holidays(browser, origin, tmp):
    """Drive the clock at the fixture boundary. No date override exists in the plugin."""
    import datetime
    file = tmp / 'config' / 'settings.json'
    stored = json.loads(file.read_text())
    normal = stored | dict(enabled=True, art='none', palette='violet', animated=True, holidays=False)
    file.write_text(json.dumps(normal))
    p = browser.new_page(viewport={'width': 1440, 'height': 960}, timezone_id='Asia/Tokyo')
    p.set_default_timeout(5000)
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.clock.install(time=datetime.datetime.fromisoformat('2026-01-03T13:00:00+00:00'))
    server = '2026-12-23T23:59:55-05:00'

    def fake_server_clock(route):
        response = route.fetch(headers={'X-Fixture-Date': server})
        stamp = int(datetime.datetime.fromisoformat(server).timestamp() * 1000)
        body = replace_server_clock(response.text(), stamp, 'UTC' if server.endswith('+00:00') else 'America/New_York')
        route.fulfill(response=response, body=body)
    p.route('**/Settings/CrimsonCore*', fake_server_clock)
    p.route('**/Dashboard*', fake_server_clock)
    root = p.locator('html')
    switch = p.locator('[name=holidays]')
    art = p.locator('select[name=art]')
    def appearance(palette, scene):
        expect(root).to_have_attribute('data-crimson-core', palette)
        expect(root).to_have_attribute('data-crimson-core-art', scene)

    shutil.copyfile(ROOT / 'src/crimson-core.png', tmp / 'banner.png')
    banner = f'url("{origin}/banner.png?v=42")'
    p.goto(origin + SETTINGS + '?holiday=halloween')
    expect(p.locator('#header')).to_have_css('background-image', banner)
    appearance('violet', 'none')
    assert art.evaluate('e=>Array.from(e.options,o=>o.value)') == list(ART[:-1] + MORE_ART + ('none','upload'))
    assert p.locator('[name=palette]').evaluate_all('els=>els.map(e=>e.value)') == list(PALETTE_OPTIONS)
    open_section(p, 'holidays')
    switch.check()
    appearance('violet', 'none')
    submit(p, 'save')
    expected = normal | {'holidays': True}
    assert json.loads(file.read_text()) == expected
    p.clock.fast_forward(6100)
    appearance('holiday-eve', 'holiday-eve')
    for el in (p.locator('#header'), p.locator('.crimson-core-brand')):
        expect(el).not_to_have_css('background-image', banner)
    expect(art).to_be_disabled()
    expect(p.locator('[name=custom]')).to_be_disabled()
    expect(p.locator('#crimson-core-hex')).to_be_disabled()
    named = ('#cc-edit-palette', '[name=palette][value=named]', '[name=paletteName]',
             '[name=paletteBorder]', '[name=paletteAccent]', '[name=paletteSoft]')
    for selector in named:
        expect(p.locator(selector)).to_be_disabled()
    expect(art).to_have_value('none')
    expect(p.locator('[name=palette][value=violet]')).to_be_checked()
    expect(p.locator('#crimson-core-holiday-status')).to_contain_text('Christmas Eve')
    expect(p.locator('#header .crimson-core-live')).to_have_attribute('data-scene', 'holiday-eve')
    expect(p.locator('#crimson-core-sample .crimson-core-live')).to_have_attribute('data-scene', 'holiday-eve')
    expect(p.locator('[value=save]')).to_be_disabled()
    open_section(p, 'holidays')
    switch.uncheck()
    appearance('violet', 'none')
    expect(art).to_be_enabled()
    for selector in named:
        expect(p.locator(selector)).to_be_enabled()
    p.locator('[type=reset]').click()
    appearance('holiday-eve', 'holiday-eve')
    open_section(p, 'layout')
    p.locator('[name=compact]').check()
    p.clock.fast_forward(86400000)
    appearance('holiday-christmas', 'holiday-christmas')
    expect(p.locator('[name=compact]')).to_be_checked()
    expect(p.locator('#crimson-core-holiday-status')).to_contain_text('Christmas Day')
    p.emulate_media(reduced_motion='reduce')
    expect(p.locator('.crimson-core-live')).to_have_count(0)
    assert p.locator('#header').evaluate("""e=>getComputedStyle(e,'::before').backgroundImage.includes('Christmas')""")
    p.clock.fast_forward(86400000)
    appearance('violet', 'none')
    expect(art).to_be_enabled()
    expect(p.locator('[name=compact]')).to_be_checked()
    assert json.loads(file.read_text()) == expected

    for el in (p.locator('#header'), p.locator('.crimson-core-brand')):
        expect(el).to_have_css('background-image', banner)
    (tmp / 'banner.png').unlink()

    # Hold the deferred animation script across a real paint. Check the very
    # first assigned palette and artwork as well as the resulting CSS. A final
    # screenshot alone would miss a flash or a saved scene behind the live SVG.
    p.add_init_script("""
      window.paints = [];
      new MutationObserver(records => {
        for (const r of records) {
          if (r.target !== document.documentElement) continue;
          window.paints.push(r.oldValue, r.target.getAttribute(r.attributeName));
        }
      }).observe(document, {subtree:true, attributeOldValue:true,
        attributeFilter:['data-crimson-core','data-crimson-core-art']});
    """)
    p.emulate_media(reduced_motion='no-preference')
    server = '2026-12-25T12:00:00-05:00'
    vivid = expected | dict(palette='custom', custom='#f408d4', art='reactor', wordmark=True)
    file.write_text(json.dumps(vivid))
    held = []
    p.route('**/scenes.js*', lambda route: held.append(route))
    for path in ['/Dashboard', None, SETTINGS]:
        if path:
            p.goto(origin + path, wait_until='commit')
        else:
            p.reload(wait_until='commit')
        p.wait_for_function("document.readyState === 'interactive'")
        # The browser can reach interactive before Playwright delivers the
        # intercepted request on reload. Keep the script blocked during paint.
        deadline = time.monotonic() + 5
        while not held and time.monotonic() < deadline:
            p.wait_for_timeout(10)
        assert len(held) == 1
        appearance('holiday-christmas', 'holiday-christmas')
        expect(p.locator('#crimson-core-season')).to_have_count(1)
        expect(p.locator('.crimson-core-live')).to_have_count(0)
        if path == SETTINGS:
            expect(p.locator('#crimson-core-settings')).to_have_css('background-color', 'rgb(4, 31, 28)')
        for selector in ['#header'] + (['.crimson-core-brand'] if path == SETTINGS else []):
            layer = p.locator(selector).evaluate("""el=>{
              const s=getComputedStyle(el,'::before');
              return [s.getPropertyValue('--crimson-core-accent').trim(),
                s.backgroundImage.includes('Christmas'), s.backgroundImage.includes('reactor'),
                s.backgroundImage.includes('signal-tower'),s.display];
            }""")
            assert layer[:4] == ['#55e195', True, False, False] and layer[4] != 'none', layer
        held.pop().continue_()
        p.wait_for_load_state()
        expect(p.locator('#header > .crimson-core-live')).to_have_attribute('data-scene', 'holiday-christmas')
        expect(p.locator('#crimson-core-season')).to_have_count(1)
        assert p.locator('#header').evaluate("el=>getComputedStyle(el,'::before').display") == 'none'
        if path == SETTINGS:
            open_section(p, 'layout')
            p.locator('[name=compact]').check()
            await_preview_batch(p)
        assert set(p.evaluate('window.paints.filter(Boolean)')) == {'holiday-christmas'}
        assert json.loads(file.read_text()) == vivid
    p.unroute('**/scenes.js*')
    open_section(p, 'holidays')
    switch.uncheck()
    appearance('custom', 'reactor')
    expect(p.locator('#crimson-core-season')).to_have_count(0)
    expect(p.locator('#header > .crimson-core-live')).to_have_attribute('data-scene', 'reactor')
    file.write_text(json.dumps(expected))
    print('PASS  Holiday first paint during delayed startup, reload, navigation and settings edits')

    server = '2026-10-31T23:59:55-04:00'
    p.goto(origin + '/Dashboard')
    appearance('holiday-halloween', 'holiday-halloween')
    p.clock.fast_forward(6100)
    appearance('violet', 'none')
    p.goto(origin + SETTINGS)
    appearance('holiday-halloween', 'holiday-halloween')
    for field in ['art', 'palette']:
        payload = BASIC | {'settings': json.dumps(expected | {field: 'holiday-halloween'})}
        assert p.request.post(origin + SAVE, form=payload).status == 422
    open_section(p, 'layout')
    p.locator('[name=compact]').check()
    submit(p, 'save')
    assert json.loads(file.read_text()) == expected | {'compact': True}
    open_section(p, 'holidays')
    switch.uncheck()
    submit(p, 'save')
    appearance('violet', 'none')
    assert json.loads(file.read_text()) == normal | {'compact': True}
    file.write_text(json.dumps(expected))
    # Ordinary dates avoid the holiday bundle. Bind it once at the next
    # midnight, then cross the holiday boundary without a second navigation.
    server = '2026-10-29T23:59:55+00:00'
    calendars = []
    p.on('request', lambda req: calendars.append(req.url) if '/appearance.js?' in req.url else None)
    p.goto(origin + '/Dashboard')
    start = p.locator('#crimson-core-start')
    assert 'appearance-base.js' in start.get_attribute('src')
    assert start.get_attribute('data-calendar-src')
    appearance('violet', 'none')
    assert not calendars
    with p.expect_response(lambda response: '/appearance.js?' in response.url) as calendar:
        p.clock.fast_forward(6100)
    assert calendar.value.ok
    p.wait_for_function("!document.querySelector('script[src*=\"/appearance.js?\"]')")
    p.clock.fast_forward(86400000)
    appearance('holiday-halloween', 'holiday-halloween')
    p.clock.fast_forward(86400000)
    appearance('violet', 'none')
    assert len(calendars) == 1
    # A failed lazy download gets one retry deadline, regardless of how often
    # the tab is restored. If the deadline expires in the background, catch up
    # on the next visible frame, including a missed holiday boundary.
    calendars.clear()
    p.goto(origin + '/Dashboard')
    p.route('**/appearance.js?*', lambda route: route.abort(), times=6)
    def hide(hidden):
        p.evaluate("""value => {
            Object.defineProperty(document,'hidden',{value,configurable:true});
            document.dispatchEvent(new Event('visibilitychange'));
        }""", hidden)
    for attempt, delay in enumerate((60, 120, 240, 300, 300, None), 1):
        with p.expect_event('requestfailed', predicate=lambda req: '/appearance.js?' in req.url):
            p.clock.fast_forward(6100 if attempt == 1 else 12000)
        p.wait_for_function("!document.querySelector('script[src*=\"/appearance.js?\"]')")
        if delay is None:
            break
        for _ in range(3):
            hide(True)
            p.clock.fast_forward(5000)
            hide(False)
        p.clock.fast_forward((delay - 25) * 1000)
        assert len(calendars) == attempt
    hide(True)
    p.clock.fast_forward(86400000)
    assert len(calendars) == 6
    with p.expect_response(lambda response: '/appearance.js?' in response.url):
        hide(False)
    appearance('holiday-halloween', 'holiday-halloween')
    p.clock.fast_forward(120000)
    assert len(calendars) == 7
    p.goto(origin + SETTINGS + '?crimson-core=off')
    assert root.get_attribute('data-crimson-core') is None
    assert not errors, errors
    p.close()
    print('PASS  Holiday opt-in, server midnight, adjacent holidays, restoration, protected choices and recovery')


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
            with host() as (origin, tmp):
                check_plugin(browser, origin, tmp)
                check_settings_safety(browser, origin, tmp)
                check_editor(browser, origin, tmp)
                check_runtime_recovery(browser, origin, tmp)
                check_login_recovery(browser, origin, tmp)
                check_visual_regressions(browser, origin, tmp)
                check_login(browser, origin, tmp, submit, args.screenshots)
                check_design(browser, origin, tmp)
                check_holidays(browser, origin, tmp)
                check_ca_store(browser, origin, tmp)
                from devices_tools import check_devices_tools
                import native_widgets
                from dashboard_widgets import check_dashboard_widgets
                native_widgets.run(browser)
                check_dashboard_widgets(browser)
                check_devices_tools(browser, origin, tmp)
                check_performance(browser, origin, tmp)
                check_landscapes(browser, origin, tmp)
                check_theme_conflicts(browser, origin, tmp, args.screenshots)
                check_unraid_banner(browser, origin, tmp)
                check_navigation(browser, origin, tmp)
        finally:
            browser.close()


if __name__ == '__main__':
    main()
