"""Animated scene, presentation and background checks against the installed WebGUI fixture."""
import json
from pathlib import Path
import subprocess

from playwright.sync_api import expect


SCENES = ('storm', 'neon', 'singularity', 'ghost', 'divide', 'iron', 'grid', 'forest', 'station', 'stream')


def check_landscapes(browser, origin, tmp):
    check_new_login_art(browser)
    settings = tmp / 'config/settings.json'
    original = settings.read_bytes()
    cfg = json.loads(original) | dict(enabled=True, art='storm', holidays=False, animated=True,
                                      motion=False, palette='violet', opacity=100, reduce=False,
                                      schedule='off', rotation='off', presentation='panorama')
    page = browser.new_page(viewport=dict(width=1680, height=900), reduced_motion='no-preference')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    requests = []
    page.on('request', lambda r: requests.append(r.url) if r.resource_type == 'fetch' else None)
    try:
        settings.write_text(json.dumps(cfg))
        page.goto(origin + '/Dashboard')
        holder = page.locator('#header')
        live = holder.locator('.crimson-core-live')
        expect(live).to_have_attribute('data-scene', 'storm')
        assert [url.rsplit('/', 1)[1] for url in requests if '/assets/' in url] == ['storm-wide.svg'], requests
        for name in SCENES:
            page.evaluate('id => document.documentElement.dataset.crimsonCoreArt=id', name)
            expect(live).to_have_attribute('data-scene', name)
            assert live.evaluate("""el => el.shadowRoot.getAnimations().length >= 2 &&
                el.shadowRoot.querySelector('svg.wide').getBoundingClientRect().width >= innerWidth * .94"""), name
            assert name + '-wide.svg' in holder.evaluate("el=>getComputedStyle(el,'::before').backgroundImage"), name
            if name in ('forest', 'divide', 'storm', 'ghost', 'neon'):
                expect(live.locator('.ripples')).to_have_css('animation-name', 'shimmer')
            if name == 'storm':
                # The rain strip must loop by a whole pattern tile. Its parent
                # supplies the crosswind without adding a lateral seam.
                assert live.evaluate("""el => {
                    const scene = el.shadowRoot, rain = scene.querySelector('.shower');
                    const tile = scene.getElementById('rain');
                    const last = rain.getAnimations()[0].effect.getKeyframes().at(-1);
                    const step = new DOMMatrix(last.transform);
                    const wind = rain.parentNode.transform.baseVal.getItem(0).matrix;
                    return step.e === 0 && step.f === tile.height.baseVal.value &&
                      Math.abs(step.f * wind.c + 8) < .01;
                }""")
                delays = live.locator('.blink').evaluate_all('els=>els.map(e=>getComputedStyle(e).animationDelay)')
                assert len(set(delays)) == 3, delays
            if name == 'ghost':
                expect(live.locator('.track')).to_have_css('animation-name','aim')
        page.evaluate("document.documentElement.dataset.crimsonCoreArt='storm'")
        expect(live).to_have_attribute('data-scene','storm')
        assert sum('storm-wide.svg' in url for url in requests) == 1, requests
        # Viewport hiding freezes the live layer. Returning to view resumes
        # motion without reloading the asset or overriding a background tab.
        holder.evaluate("el=>el.style.display='none'")
        expect(live.locator('.shower')).to_have_css('animation-play-state','paused')
        holder.evaluate("el=>el.style.removeProperty('display')")
        expect(live.locator('.shower')).to_have_css('animation-play-state','running')
        # A hidden tab may receive several schedule updates. No live fetch or
        # detached tree for an intermediate scene should survive the change.
        page.evaluate("""() => {
            window.oldHost = document.querySelector('#header .crimson-core-live');
            Object.defineProperty(document,'hidden',{configurable:true,value:true});
            document.dispatchEvent(new Event('visibilitychange'));
            document.documentElement.dataset.crimsonCoreArt='reactor';
        }""")
        expect(live).to_have_count(0)
        assert page.evaluate("!oldHost.shadowRoot.childNodes.length")
        page.evaluate("""() => {
            document.documentElement.dataset.crimsonCoreArt='relay';
            delete document.hidden;
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        expect(live).to_have_attribute('data-scene','relay')
        assert not any('reactor' in url for url in requests), requests
        assert page.evaluate("""() => {
          const shadow = document.querySelector('#header .crimson-core-live').shadowRoot;
          return !('adoptedStyleSheets' in shadow) ||
            (shadow.adoptedStyleSheets.length === 1 &&
             oldHost.shadowRoot.adoptedStyleSheets[0] === shadow.adoptedStyleSheets[0]);
        }""")
        page.evaluate('delete window.oldHost')
        for mode in ['original','duo','minimal','mono','cinematic','centered','panorama']:
            # A scheduled page supports switching between an animated scene, an
            # upload and a native banner without navigation. A fixed scene only
            # requests the styles it actually needs.
            settings.write_text(json.dumps(cfg | dict(presentation=mode, schedule='system')))
            page.reload()
            expect(live).to_have_attribute('data-scene','storm')
            tint, effect, inset, mask = live.evaluate("""el=>{
                const style=getComputedStyle(el);
                return [style.getPropertyValue('--crimson-core-tint').trim(), style.filter,style.top,style.maskImage];
            }""")
            assert (tint == 'none') == (mode == 'original'), (mode,tint)
            if mode == 'duo':
                assert '105deg' in tint, tint
            if mode == 'mono':
                assert 'grayscale' in effect, effect
            if mode == 'minimal':
                assert 'contrast' in effect, effect
            if mode == 'cinematic':
                assert inset != '0px', inset
            if mode == 'centered':
                assert '18%' in mask, mask
            # Presentation must not let a previous built-in scene hide an
            # uploaded image or add a new layer over the native Unraid banner.
            holder.evaluate("""el => {
                el.style.setProperty('--cc-upload', 'linear-gradient(rgb(8, 71, 91),rgb(8, 71, 91))');
                document.documentElement.dataset.crimsonCoreArt = 'upload';
            }""")
            expect(live).to_have_count(0)
            assert 'rgb(8, 71, 91)' in holder.evaluate("el=>getComputedStyle(el,'::before').backgroundImage"), mode
            page.evaluate("document.documentElement.dataset.crimsonCoreArt='none'")
            assert 'rgb(8, 71, 91)' not in holder.evaluate("el=>getComputedStyle(el,'::before').backgroundImage"), mode
            expect(live).to_have_count(0)
            page.evaluate("document.documentElement.dataset.crimsonCoreArt='storm'")
            expect(live).to_have_attribute('data-scene','storm')
        for effect in ['blueprint','circuit','terrain','hex','carbon','stars','mesh','rain']:
            page.evaluate('effect=>document.documentElement.dataset.crimsonCoreAmbient=effect',effect)
            background, mask = page.evaluate("""()=>[getComputedStyle(document.body).backgroundImage,
                getComputedStyle(document.body,'::before').maskImage]""")
            if effect in ['circuit','terrain','hex','rain']:
                assert 'texture-' + effect + '.svg' in mask, (effect,mask)
            else:
                assert background.count('gradient(') >= 2, (effect,background)
        assert page.evaluate("getComputedStyle(document.body,'::before').animationName") == 'cc-data-rain'
        page.evaluate("document.documentElement.dataset.crimsonCoreAmbientMotion='false'")
        assert page.evaluate("getComputedStyle(document.body,'::before').animationName") == 'none'
        page.emulate_media(reduced_motion='reduce')
        expect(live).to_have_count(0)
        assert 'storm-wide' in holder.evaluate("el=>getComputedStyle(el,'::before').backgroundImage")
        # CSS still loads if the live SVG fails its integrity check.
        page.route('**/assets/storm-wide.svg', lambda route:
                   route.fulfill(status=200, content_type='image/svg+xml', body='<svg/>')
                   if route.request.resource_type == 'fetch' else route.continue_())
        page.emulate_media(reduced_motion='no-preference')
        page.reload(wait_until='networkidle')
        expect(live).to_have_count(0)
        assert 'storm-wide' in holder.evaluate("el=>getComputedStyle(el,'::before').backgroundImage")
        page.unroute('**/assets/storm-wide.svg')
        settings.write_text(json.dumps(cfg | dict(ambient='rain', ambientMotion=True, ambientOpacity=100)))
        page.goto(origin + '/Settings/CrimsonCore')
        page.locator('[data-cc-go=background]').click()
        page.locator('#cc-background-expand').click()
        expect(live.locator('.shower')).to_have_css('animation-play-state','paused')
        assert page.evaluate("""() =>
            getComputedStyle(document.body,'::before').animationPlayState === 'paused' &&
            getComputedStyle(document.querySelector('#cc-background-dialog .cc-background-canvas'),'::before')
              .animationPlayState === 'running'""")
        page.keyboard.press('Escape')
        expect(live.locator('.shower')).to_have_css('animation-play-state','running')
        assert page.evaluate("getComputedStyle(document.body,'::before').animationPlayState === 'running'")
        page.locator('[data-cc-go=header]').click()
        sample = page.locator('#crimson-core-sample .crimson-core-live .shower')
        expect(sample).to_have_css('animation-play-state', 'running')
        page.locator('.cc-row:has([name=art]) .cc-gallery-button').click()
        for state in ('paused', 'running'):
            expect(sample).to_have_css('animation-play-state', state)
            expect(live.locator('.shower')).to_have_css('animation-play-state', state)
            assert page.evaluate("getComputedStyle(document.body,'::before').animationPlayState") == state
            if state == 'paused':
                page.keyboard.press('Escape')
        assert not errors, errors
    finally:
        settings.write_bytes(original)
        page.close()
    print('PASS  All ten added panoramas, lazy requests, pause, presentation modes, backgrounds and static motion fallback')


def check_new_login_art(browser):
    """Compare each emitted login image's timeline with its real reduced-motion fallback."""
    encoded = json.loads(subprocess.check_output(['php', '-r', r"""
        namespace CrimsonCore;
        require 'src/lib/Login.php';
        $settings = [];
        foreach (NEW_ART as $name => $label) {
            $settings[$name] = loginCss(['loginArt'=>$name,'motionRate'=>'full'] + DEFAULTS, new \DateTimeImmutable('2026-04-20'));
        }
        foreach (['ca'=>'2026-07-01', 'au'=>'2026-01-26'] as $region=>$date) {
            $settings[$region] = loginCss(['region'=>$region, 'holidays'=>true,'motionRate'=>'full'] + DEFAULTS, new \DateTimeImmutable($date));
        }
        foreach ($settings as $key=>$css) {
            preg_match_all('~base64,([a-zA-Z0-9+/=]+)~', $css, $images);
            $pairs[$key] = $images[1];
        }
        echo json_encode($pairs, JSON_THROW_ON_ERROR);
    """], cwd=Path(__file__).resolve().parents[1]))
    assert set(encoded) == {*SCENES, 'ca', 'au'}
    view = browser.new_page(viewport={'width': 1024, 'height': 432})
    try:
        for mode in [0, 1]:
            view.set_content('<style>body{margin:0}div{float:left;width:256px;height:144px}</style>' +
                             ''.join(f'<div style="background:url(data:image/svg+xml;base64,{pair[mode]}) center/cover"></div>'
                                     for pair in encoded.values()))
            view.wait_for_timeout(180)
            if mode:
                before = view.screenshot()
                view.wait_for_timeout(350)
                assert before == view.screenshot()
            else:
                def frame(i):
                    return view.screenshot(clip=dict(x=i % 4 * 256, y=i // 4 * 144, width=256, height=144))
                frames = [frame(i) for i in range(len(encoded))]
                view.wait_for_timeout(290)
                for i, name in enumerate(encoded):
                    assert frame(i) != frames[i], f'Frozen login artwork for {name}'
    finally:
        view.close()
    print('PASS  Ten additional login timelines and Canadian and Australian holiday alternatives')
