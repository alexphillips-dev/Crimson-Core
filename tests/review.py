"""Saved-versus-draft comparison in the installed editor and offline demo."""
from playwright.sync_api import expect, sync_playwright
from profiles_ui import seed
from browser import ROOT, SETTINGS, host


def check(browser, url, offline):
    page = browser.new_page(viewport=dict(width=390 if offline else 1280, height=820))
    requests = []
    page.on('request', lambda req: requests.append(req.url) if '/review.js' in req.url else None)
    try:
        page.goto(url)
        form = page.locator('#crimson-core-settings')
        page.wait_for_function("!!document.querySelector('#crimson-core-settings')?.crimsonCoreEditor")
        panel = form.locator('#cc-review')
        rows = panel.locator('.cc-review-row')
        assert not requests
        panel.evaluate('el=>el.open=true')
        expect(panel.locator('#cc-review-list')).to_have_text('No changes')
        base = form.evaluate('el=>el.crimsonCoreEditor.read()')
        apply = lambda patch: form.evaluate('(el,patch)=>el.crimsonCoreEditor.apply(patch)', patch)
        apply(dict(palette='violet', glow=not base['glow']))
        expect(rows).to_have_count(2)
        expect(panel.locator('.cc-review-group')).to_have_count(2)
        expect(rows.first.locator('ins')).to_have_text('Violet')
        expect(rows.first.locator('del')).to_have_text('Crimson')
        panel.evaluate('el=>el.open=false')
        apply(dict(palette='emerald'))
        panel.evaluate('el=>el.open=true')
        expect(rows.first.locator('ins')).to_have_text('Emerald')
        assert len(requests) == (0 if offline else 1), requests
        apply(base)
        expect(rows).to_have_count(0)
        expect(panel.locator('#cc-review-list')).to_have_text('No changes')
        # Remove names and IDs even when a stored profile changes in place.
        form.evaluate("""el=>{
          const saved = el.crimsonCoreEditor.read();
          const profile = id=>JSON.stringify([{id,name:'private-name',values:{}}]);
          saved.profiles=profile('private-old');
          window.ccReview(el,saved,{...saved, profiles:profile('private-new'),
            paletteName:'private-palette',deviceFont:'private-font',dayProfile:'private-day'});
        }""")
        expect(rows).to_have_count(4)
        assert 'private-' not in panel.inner_html()
        expect(panel.locator('ins',has_text='1 · Changed')).to_have_count(1)
        if not offline:
            # A 409 retires the original activation state even if the draft
            # was already disabled when the other theme appeared.
            page.route('**/save.php', lambda r: r.fulfill(status=409, json=dict(conflicts=['Example'])))
            compare = form.locator('#cc-compare')
            compare.click()
            expect(compare).to_have_attribute('aria-pressed', 'true')
            apply(dict(enabled=False))
            expect(rows).to_have_count(1)
            page.locator('button[value=save]').click()
            expect(form.locator('[name=enabled]')).to_be_disabled()
            expect(rows).to_have_count(0)
            expect(compare).to_have_attribute('aria-pressed', 'false')
            expect(compare).to_have_text('Compare with Unraid')
            expect(compare).to_be_disabled()
            assert form.get_attribute('data-cc-comparing') is None
            assert page.locator('html').get_attribute('data-crimson-core') is None
    finally:
        page.close()


def preview(browser, url, offline):
    page = browser.new_page(viewport=dict(width=1280,height=930))
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    try:
        page.goto(url)
        sample = page.locator('#crimson-core-sample')
        view = page.locator('#cc-view')
        form = page.locator('#crimson-core-settings')
        page.wait_for_function("!!document.querySelector('#crimson-core-settings')?.crimsonCoreEditor")

        def change(**fields):
            form.evaluate('(el,p)=>el.crimsonCoreEditor.apply(p)', fields)

        change(holidays=False,graph='gradient',widgetLine='bottom',widgetAlerts=True,
               cpuWarm=40,cpuHot=60,ramWarm=60,ramHot=70,contrast=False)
        expect(sample.locator('[data-resource=cpu]')).to_have_attribute('data-tone','warm')
        expect(sample.locator('[data-resource=ram]')).to_have_attribute('data-tone','hot')
        fills = sample.locator('.cc-trace').evaluate_all("els=>els.map(el=>getComputedStyle(el).fill)")
        assert 'cc-net-rx' in fills[0] and 'cc-net-tx' in fills[1], fills
        assert sample.locator('.crimson-core-sample-row').first.evaluate("e=>getComputedStyle(e).boxShadow.includes('-3px')")
        change(contrast=True)
        expect(sample.locator('.cc-trace').last).to_have_css('fill','none')
        change(graph='minimal',contrast=False)
        expect(sample.locator('.cc-trace').first).to_have_css('fill','none')
        expect(sample.locator('.cc-metrics svg')).to_have_css('background-image','none')
        change(graph='gradient',scheme='dark',ramHot=95,ramWarm=85,cpuWarm=70,cpuHot=95)
        expect(sample.locator('[data-resource=cpu]')).to_have_css('color','rgb(107, 227, 164)')
        expect(sample.locator('[data-resource=ram]')).to_have_css('color','rgb(199, 167, 255)')
        expect(sample.locator('.cc-trace').first).to_have_css('color','rgb(83, 220, 255)')
        change(graph='mono')
        assert sample.locator('.cc-resource').evaluate_all("els=>new Set(els.map(e=>getComputedStyle(e).color)).size") == 1
        change(graph='classic',scheme='dark',palette='crimson')
        expect(sample.locator('.cc-trace').last).to_have_css('color','rgb(137, 207, 255)')
        expect(form.locator('[data-cc-go=layout]')).to_have_attribute('data-cc-changed','')
        change(capEnabled=True,capStyle='slim',tempEnabled=True,tempStyle='spectrum')
        view.select_option('Main')
        cells = sample.locator('.cc-drives [data-cc-cap]')
        expect(cells).to_have_count(6)
        expect(sample.locator('[data-cc-temperature]')).to_have_count(3)
        change(capStyle='numbers',tempEnabled=False)
        expect(sample.locator('[data-cc-temperature]')).to_have_count(0)
        expect(cells.first).to_have_attribute('data-cc-cap','numbers')
        for width in (1080,360,320):
            page.set_viewport_size(dict(width=width,height=930))
            for name in ('VMs','Docker','Main','Dashboard'):
                view.select_option(name)
                if name in ('VMs','Docker'):
                    expect(sample.locator('.cc-work')).to_have_count(3)
                    expect(sample.locator('.cc-work svg').first).to_be_visible()
                if name == 'Main':
                    expect(cells).to_have_count(6)
                assert sample.evaluate('e=>e.scrollWidth<=e.clientWidth+1'),(width,name)
        if not offline:
            expect(page.locator('script[src*="temperatures.js"]')).to_have_count(1)
        field = page.locator('#crimson-core-hex')
        field.fill('ggg')
        expect(field).to_have_attribute('aria-invalid','true')
        field.fill('#a67')
        expect(field).not_to_have_attribute('aria-invalid','true')
        expect(form.locator('[name=custom]')).to_have_value('#aa6677')
        assert not errors, errors
    finally:
        page.close()


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin,tmp):
        seed(tmp)
        browser = pw.chromium.launch()
        check(browser, origin + SETTINGS, False)
        check(browser, (ROOT / 'Crimson-Core-Preview.html').as_uri() + '#settings', True)
        preview(browser, origin + SETTINGS, False)
        preview(browser, (ROOT / 'Crimson-Core-Preview.html').as_uri() + '#settings', True)
        browser.close()
        print('PASS saved and draft comparison, privacy, lazy load and offline demo')
