"""Check the deferred artwork browser without writing user preferences."""
import json

from playwright.sync_api import expect, sync_playwright

from browser import ROOT, SETTINGS, host, open_section
from profiles_ui import seed


def gallery(page, section, name):
    open_section(page, section)
    page.locator(f'.cc-row:has([name={name}]) .cc-gallery-button').click()
    dialog = page.locator('#cc-gallery')
    expect(dialog).to_be_visible()
    return dialog


def fits(dialog):
    assert dialog.evaluate('d=>d.scrollWidth <= d.clientWidth+1')
    assert dialog.locator('.cc-art-bar:visible,.cc-gallery-grid:visible').evaluate_all(
        'nodes=>nodes.every(d=>d.scrollWidth<=d.clientWidth+1)')


def check_pair(page, url, offline=False):
    page.goto(url)
    dialog = gallery(page, 'header', 'art')
    grid = dialog.locator('.cc-gallery-grid')
    inspector = dialog.locator('#cc-art-inspector')
    login = inspector.locator('.cc-screen')
    live = inspector.locator('.crimson-core-live')
    stars = dialog.get_by_label('Favorite on this browser')
    group = dialog.get_by_label('Artwork category')
    animate = dialog.get_by_label('Animate on hover or focus')
    keys = grid.locator('button:not([data-choice=upload],[data-choice=none])').evaluate_all(
        'nodes=>nodes.map(b=>b.dataset.choice)')
    assert len(keys) == 16
    expect(grid.locator('.cc-art-card>a')).to_have_count(len(keys))
    expect(grid.locator('.crimson-core-live,.cc-screen')).to_have_count(0)
    fits(dialog)
    group.select_option('favorites')
    expect(dialog.locator('.cc-art-empty')).to_be_visible()
    group.select_option('Space')
    expect(grid.locator('[data-choice=relay]')).to_be_visible()
    expect(grid.locator('[data-choice=tower]')).to_be_hidden()
    if not offline:
        # No login module or automatic animations when browsing stills.
        expect(page.locator('script[src*="login-preview.js"]')).to_have_count(0)
        animate.click()
        grid.locator('[data-choice=relay]').focus()
        expect(grid.locator('.crimson-core-live')).to_have_attribute('data-scene', 'relay')
        grid.locator('[data-choice=orbit]').focus()
        expect(grid.locator('.crimson-core-live')).to_have_attribute('data-scene', 'orbit')
        animate.click()
        expect(grid.locator('.crimson-core-live')).to_have_count(0)
    group.select_option('all')
    link = grid.locator('[data-choice=relay]+a')
    link.press('Enter')
    expect(login).to_have_attribute('data-art-key', 'relay')
    expect(live).to_have_attribute('data-scene', 'relay')
    if not offline:
        expect(page.locator('script[src*="login-preview.js"]')).to_have_count(1)
        expect(inspector.locator('.cc-art-landscape[data-tinted]')).to_have_count(1)
        assert login.evaluate("s=>s.style.getPropertyValue('--cc-accent')") != '#ff4050'
        expect(login).to_have_css('color-scheme', 'light')
        page.emulate_media(color_scheme='dark')
        expect(login).to_have_css('color-scheme', 'dark')
    stars.click()
    expect(stars).to_have_attribute('aria-pressed', 'true')
    inspector.get_by_label('Artwork colors').select_option('original')
    expect(inspector.locator('.cc-art-landscape[data-tinted]')).to_have_count(0)
    expect(login).to_have_count(1)
    assert login.evaluate("s=>s.style.getPropertyValue('--cc-accent')") == '#ff4050'
    inspector.get_by_label('Header motion').select_option('dynamic')
    expect(live).to_have_attribute('data-intensity', 'dynamic')
    inspector.get_by_label('Pause motion').click()
    expect(live).to_have_count(0)
    expect(inspector.locator('.cc-art-landscape canvas')).to_be_visible()
    expect(login).to_have_count(1)
    assert login.evaluate("s=>s.style.getPropertyValue('--cc-sparks')") == 'none'
    for device, width in [('wide', 2560), ('phone', 390), ('desktop', 1440)]:
        inspector.get_by_label('Login preview size').select_option(device)
        expect(inspector.locator('.cc-device')).to_have_css('width', f'{width}px')
        fits(dialog)
    inspector.get_by_label('Resume motion').click()
    inspector.get_by_label('Next scene').click()
    inspector.get_by_label('Previous scene').click()
    expect(live).to_have_attribute('data-scene', 'relay')
    expect(login).to_have_attribute('data-art-key', 'relay')
    # Escape only dismisses the open comparison, preserving the filtered card.
    page.keyboard.press('Escape')
    expect(link).to_be_focused()
    expect(inspector.locator('.cc-art-frame')).to_have_count(0)
    page.keyboard.press('Escape')
    expect(inspector).to_have_count(0)
    expect(page.locator('[name=art]')).to_have_value('tower')
    expect(page.locator('[name=intensity]')).to_have_value('subtle')
    if not offline:
        assert page.evaluate("JSON.parse(localStorage.getItem('crimson-core.gallery.favorites'))") == ['relay']
        page.reload()
    dialog = gallery(page, 'login', 'loginArt')
    group.select_option('favorites')
    expect(grid.locator('button:visible')).to_have_count(1)
    expect(grid.locator('[data-choice=relay]')).to_be_visible()
    page.emulate_media(reduced_motion='reduce')
    expect(animate).to_be_disabled()
    link.click()
    expect(inspector.locator('.cc-art-landscape canvas')).to_be_visible()
    expect(live).to_have_count(0)
    expect(inspector.get_by_label('Resume motion')).to_be_disabled()
    inspector.get_by_label('Use on login screen').click()
    expect(dialog).to_be_hidden()
    expect(page.locator('[name=loginArt]')).to_have_value('relay')
    expect(page.locator('[name=art]')).to_have_value('tower')
    # Other pickers share this dialog and must not retain the catalog UI.
    gallery(page, 'background', 'ambient')
    expect(dialog.locator('.cc-art-bar')).to_have_count(0)
    expect(dialog.locator('[data-choice=grid]')).to_be_visible()
    match = dialog.locator('[data-choice=match] .cc-background-canvas')
    expect(match).to_be_visible()
    if not offline:
        assert '90deg' in match.evaluate('n=>getComputedStyle(n).backgroundImage')
    page.keyboard.press('Escape')


def check_recovery(page, url):
    page.goto(url)
    page.route('**/login-preview.js*', lambda route: route.abort())
    dialog = gallery(page, 'header', 'art')
    link = dialog.locator('[data-choice=tower]+a')
    link.click()
    # Keep a static login poster and the working header when the helper fails.
    expect(dialog.locator('.cc-art-screen canvas')).to_be_visible()
    expect(dialog.locator('.cc-art-landscape .crimson-core-live')).to_be_visible()
    page.unroute('**/login-preview.js*')
    page.keyboard.press('Escape')
    link.click()
    expect(dialog.locator('.cc-screen')).to_have_attribute('data-art-key', 'tower')
    # Modal dismiss during a render must not leave a hidden player or change the draft.
    dialog.get_by_label('Next scene').click()
    dialog.locator('#cc-gallery-close').click()
    expect(dialog.locator('.cc-art-frame')).to_have_count(0)
    expect(page.locator('[name=art]')).to_have_value('tower')


def main():
    with sync_playwright() as pw, host() as (origin, tmp):
        path, defaults = seed(tmp)
        path.write_text(json.dumps(defaults | dict(holidays=False, palette='violet', scheme='system')))
        saved = path.read_text()
        browser = pw.chromium.launch()
        errors = []
        for offline, width in [(False, 1440), (True, 390)]:
            page = browser.new_page(viewport=dict(width=width, height=860), color_scheme='light')
            page.set_default_timeout(5000)
            page.on('pageerror', lambda error: errors.append(str(error)))
            if offline:
                page.context.set_offline(True)
                page.add_init_script("""Object.defineProperty(window, 'localStorage',
                    {get() { throw new Error('Storage unavailable'); }});""")
            check_pair(page, (ROOT / 'Crimson-Core-Preview.html').as_uri() + '#settings'
                       if offline else origin + SETTINGS, offline)
            if not offline:
                page.emulate_media(reduced_motion='no-preference')
                check_recovery(page, origin + SETTINGS)
            page.close()
        assert saved == path.read_text()
        assert not errors, errors
        browser.close()
    print('PASS  Artwork gallery, scene pairing, favorites, motion and offline fallback')


if __name__ == '__main__':
    main()
