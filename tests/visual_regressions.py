"""Verify the installed header and offline preview use the same artwork controls."""
import json
from pathlib import Path

from playwright.sync_api import expect


def check_visual_regressions(browser, origin, tmp):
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
        p.locator('[name=art]').select_option('none')
        expect(layers).to_have_count(0)
        assert shadows() == off

        file.write_text(json.dumps(cfg | dict(opacity=0, halo=True)))
        p.goto(origin + '/Dashboard')
        expect(layers).to_have_count(0)
        assert p.locator('#header').evaluate("el=>getComputedStyle(el,'::before').animationName") == 'none'

        preview = Path(__file__).resolve().parents[1] / 'Crimson-Core-Preview.html'
        p.clock.set_fixed_time('2026-12-25T12:00:00Z')
        p.goto(preview.as_uri() + '#settings')
        root = p.locator('html')
        for customize in (False, True):
            p.locator('[value=restore]').click()
            expect(p.locator('#dashboard')).to_be_visible()
            assert root.get_attribute('data-crimson-core') is None
            p.locator('a[href="#settings"]').click()
            if customize:
                for name, value in [('surface', 'glass'), ('ambient', 'grid'), ('apps', 'glass'), ('art', 'relay')]:
                    p.locator(f'[name={name}]').select_option(value)
                p.locator('[name=compact]').check()
                p.locator('[name=scan]').uncheck()
            p.locator('[name=enabled]').check()
            expect(p.locator('[value=save]')).to_be_enabled()
            p.locator('[value=save]').click()
            expect(root).to_have_attribute('data-crimson-core', 'crimson')
            p.locator('a[href="#settings"]').click()
        assert root.evaluate("""el=> {
          const d=el.dataset;
          return d.crimsonCoreSurface==='glass' && d.crimsonCoreAmbient==='grid' &&
            d.crimsonCoreApps==='glass' && d.crimsonCoreArt==='relay' &&
            'crimsonCoreCompact' in d && !('crimsonCoreScan' in d);
        }""")
        p.locator('[name=holidays]').check()
        p.get_by_text('Artwork and effects', exact=True).click()
        holiday_layers = p.locator('.crimson-core-live[data-scene="holiday-christmas"]')
        expect(holiday_layers).to_have_count(2)
        hide_art()
        slider.fill('100')
        expect(holiday_layers).to_have_count(2)
        assert not errors, errors
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  Header glow, zero-opacity motion, holiday remount and full preview reactivation')
