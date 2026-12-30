"""Verify the installed header and offline preview use the same artwork controls."""
from base64 import b64encode
import json
from pathlib import Path

from playwright.sync_api import expect
from editor_matrix import check_editor_matrix


def compare_screenshot(page, name, captured, refresh):
    """Compare whole views and high-contrast regions without a pixel-perfect font dependency."""
    path = Path(__file__).resolve().parents[1] / 'screenshots' / f'{name}.png'
    if refresh:
        path.write_bytes(captured)
        return
    # Reduce both frames to ~16px tiles. Small font/antialiasing differences
    # average out while missing artwork, palette and layout changes remain.
    width, height, mean, changed = page.evaluate("""async frames => {
        const [baseline, current] = await Promise.all(frames.map(async png => {
            const img = new Image();
            img.src = 'data:image/png;base64,' + png;
            await img.decode();
            return img;
        }));
        const canvas = document.createElement('canvas');
        const w = canvas.width = Math.ceil(baseline.width / 16);
        const h = canvas.height = Math.ceil(baseline.height / 16);
        const ctx = canvas.getContext('2d');
        ctx.imageSmoothingQuality = 'high';
        const [a, b] = [baseline, current].map(img => {
            ctx.drawImage(img, 0, 0, w, h);
            return ctx.getImageData(0, 0, w, h).data;
        });
        let total = 0, changed = 0;
        for (let i = 0; i < a.length; i += 4) {
            const delta = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i+1] - b[i+1]), Math.abs(a[i+2] - b[i+2]));
            total += delta;
            if (delta > 32) changed++;
        }
        return [current.width - baseline.width, current.height / baseline.height - 1,
                total / (w*h), changed / (w*h)];
    }""", [b64encode(frame).decode() for frame in (path.read_bytes(), captured)])
    assert abs(width) <= 1 and abs(height) <= .03 and mean <= 4 and changed <= .025, (
        f'{path.name} differs from the reviewed screenshot. Width change {width}px, height change {height:.1%}, '
        f'mean tile difference {mean:.2f}/255, high-contrast changes {changed:.1%}. '
        'Inspect the rendered view before refreshing screenshots.')
    print(f'PASS  {path.name} compared to baseline (mean {mean:.2f}/255, changed {changed:.1%})')


def check_scene_timing(p, layers):
    """Check the cascaded animation values on both the live header and sample."""
    from browser import open_section

    motions = {
        'tower': ('.lamp', 3.6, 'ease-in-out'),
        'relay': ('.subject .track', 18, 'ease-in-out'),
        'dial': ('.dial.spin', 62, 'linear'),
        'reactor': ('.spin', 26, 'linear'),
        'orbit': ('.moon', 72, 'linear'),
        'horizon': ('.grid', 2.8, 'linear'),
    }
    for scene, (selector, base, easing) in motions.items():
        open_section(p, 'header')
        p.locator('[name=art]').select_option(scene)
        open_section(p, 'effects')
        for intensity, turn in [('subtle', 1), ('cinematic', .8), ('dynamic', .64)]:
            p.locator('[name=intensity]').select_option(intensity)
            for speed, pace in [('normal', 1), ('slow', 1.75), ('fast', .62)]:
                p.locator('[name=speed]').select_option(speed)
                duration = base * pace * (turn if scene in ('dial', 'reactor', 'orbit') else 1)
                timings = layers.evaluate_all("""(els,selector)=>els.map(el=>{
                  const root=el.shadowRoot, s=getComputedStyle(root.querySelector(selector));
                  const linear=[...root.querySelectorAll('.spin,.moon,.grid,.meteor,.float')]
                    .every(n=>getComputedStyle(n).animationTimingFunction==='linear');
                  const synced=[...root.querySelectorAll('.moon > .near,.moon > .far')]
                    .every(n=>getComputedStyle(n).animationDuration===getComputedStyle(n.parentNode).animationDuration);
                  return [parseFloat(s.animationDuration),s.animationTimingFunction,linear,synced];
                })""", selector)
                assert len(timings) == 2
                for seconds, curve, linear, synced in timings:
                    assert abs(seconds-duration) < .001 and curve == easing and linear and synced, (
                        scene, intensity, speed, timings)


def check_visual_regressions(browser, origin, tmp):
    from browser import open_section

    file = tmp / 'config/settings.json'
    saved = file.read_bytes()
    cfg = json.loads(saved) | dict(enabled=True, animated=True, motion=True, reduce=False,
                                   art='tower', holidays=False, opacity=100, halo=False)
    p = browser.new_page(viewport=dict(width=1440, height=950), reduced_motion='no-preference')
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    panels = p.locator('#header, #crimson-core-sample .crimson-core-brand')
    layers = p.locator('.crimson-core-live')
    slider = p.locator('[name=opacity]')

    def shadows():
        header, sample = panels.evaluate_all('els=>els.map(el=>getComputedStyle(el).boxShadow)')
        assert header == sample and 'inset' in header, (header, sample)
        return header

    def hide_art():
        slider.fill('0')
        expect(layers).to_have_count(0)
        assert panels.evaluate_all("""els=>els.every(el=>{
          const css=getComputedStyle(el,'::before');
          return css.animationName==='none' && css.opacity==='0' && !el.hasAttribute('data-crimson-core-live');
        })""")

    try:
        file.write_text(json.dumps(cfg))
        p.goto(origin + '/Settings/CrimsonCore')
        check_scene_timing(p, layers)
        open_section(p, 'header')
        p.locator('[name=art]').select_option('tower')
        open_section(p, 'effects')
        p.get_by_text('Artwork and effects', exact=True).click()
        expect(layers).to_have_count(2)
        off = shadows()
        p.locator('[name=halo]').check()
        full = shadows()
        assert full != off
        hide_art()
        assert shadows() == off
        slider.fill('40')
        expect(layers).to_have_count(2)
        assert shadows() not in (off, full)
        open_section(p, 'header')
        p.locator('[name=art]').select_option('none')
        expect(layers).to_have_count(0)
        assert shadows() == off

        file.write_text(json.dumps(cfg | dict(opacity=0, halo=True)))
        p.goto(origin + '/Dashboard')
        expect(layers).to_have_count(0)
        assert p.locator('#header').evaluate("el=>getComputedStyle(el,'::before').animationName") == 'none'

        # Uploaded artwork uses CSS instead of the layered SVG controller.
        # Match the header pan in the sample and retire both when transparent.
        upload = file.with_name('header.image')
        old_image = upload.read_bytes() if upload.is_file() else None
        try:
            upload.write_bytes((tmp/'plugins/crimson-core/crimson-core.png').read_bytes())
            file.write_text(json.dumps(cfg | dict(art='upload',imageMove=True,motion=False)))
            p.goto(origin + '/Settings/CrimsonCore')
            open_section(p,'effects')
            p.get_by_text('Artwork and effects',exact=True).click()
            assert panels.evaluate_all("els=>els.map(el=>getComputedStyle(el,'::before').animationName)") == ['cc-header-pan']*2
            hide_art()
            assert p.evaluate("!document.getAnimations().some(a=>a.animationName==='cc-header-pan')")
            # The preview owns its frame budget even when html has no theme.
            file.write_text(json.dumps(cfg | dict(enabled=False, art='upload', imageMove=True, motion=False)))
            p.goto(origin + '/Settings/CrimsonCore')
            assert p.locator('html').get_attribute('data-crimson-core') is None
            for rate, curve in [('15','steps(270)'), ('30','steps(540)'), ('full','ease-in-out')]:
                p.evaluate("motionRate=>document.querySelector('#crimson-core-settings').crimsonCoreEditor.apply({motionRate})",rate)
                p.wait_for_function("""curve=>{
                    const el=document.querySelector('#crimson-core-sample .crimson-core-brand');
                    const style=getComputedStyle(el,'::before');
                    return style.animationName==='cc-header-pan' && style.animationTimingFunction===curve;
                }""", arg=curve)
        finally:
            if old_image is None:
                upload.unlink(missing_ok=True)
            else:
                upload.write_bytes(old_image)

        preview = Path(__file__).resolve().parents[1] / 'Crimson-Core-Preview.html'
        p.clock.set_fixed_time('2026-12-25T12:00:00Z')
        p.goto(preview.as_uri() + '#settings')
        root = p.locator('html')
        for customize in (False, True):
            p.locator('[value=restore]').click()
            expect(p.locator('#dashboard')).to_be_visible()
            assert root.get_attribute('data-crimson-core') is None
            p.locator('a[href="#settings"]').click()
            expect(p.locator('#settings')).to_be_visible()
            if customize:
                open_section(p, 'layout')
                p.locator('[name=surface]').select_option('glass')
                p.locator('[name=compact]').check()
                open_section(p, 'background')
                p.locator('[name=ambient]').select_option('grid')
                open_section(p, 'integrations')
                p.locator('[name=apps]').select_option('glass')
                open_section(p, 'header')
                p.locator('[name=art]').select_option('relay')
                p.locator('[name=scan]').uncheck()
            open_section(p, 'overview')
            p.locator('[name=enabled]').check()
            expect(p.locator('[value=save]')).to_be_enabled()
            p.locator('[value=save]').click()
            expect(root).to_have_attribute('data-crimson-core', 'crimson')
            p.locator('a[href="#settings"]').click()
            expect(p.locator('#settings')).to_be_visible()
        assert root.evaluate("""el=> {
          const d=el.dataset;
          return d.crimsonCoreSurface==='glass' && d.crimsonCoreAmbient==='grid' &&
            d.crimsonCoreApps==='glass' && d.crimsonCoreArt==='relay' &&
            'crimsonCoreCompact' in d && !('crimsonCoreScan' in d);
        }""")
        open_section(p, 'holidays')
        p.locator('[name=holidays]').check()
        open_section(p, 'effects')
        p.get_by_text('Artwork and effects', exact=True).click()
        holiday_layers = p.locator('.crimson-core-live[data-scene="holiday-christmas"]')
        expect(holiday_layers).to_have_count(2)
        hide_art()
        slider.fill('100')
        expect(holiday_layers).to_have_count(2)
        expect(holiday_layers.first.locator('.fall').first).to_have_css('animation-timing-function', 'linear')
        p.clock.set_fixed_time('2026-07-04T12:00:00Z')
        p.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
        rings = p.locator('.crimson-core-live[data-scene="holiday-fourth"] .ring')
        expect(rings).to_have_count(2)
        assert rings.evaluate_all("""rings=>rings.every(ring=>{
            const a=ring.getAnimations()[0];
            a.pause();
            a.currentTime=0;
            const before=ring.getBoundingClientRect();
            a.currentTime=a.effect.getTiming().duration / 4;
            const after=ring.getBoundingClientRect();
            const m=new DOMMatrix(getComputedStyle(ring).transform);
            return Math.abs(m.b-1)<.001 && Math.abs(before.x-after.x)<1 && Math.abs(before.y-after.y)<1;
        })""")
        assert not errors, errors
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  Header timing, glow, zero-opacity motion, holiday rings and full preview reactivation')
    check_editor_matrix(browser, origin, tmp)
