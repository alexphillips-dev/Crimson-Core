"""Exercise uploaded WebGUI assets and the named three-color palette on the real editor."""
import hashlib
import json

from playwright.sync_api import expect, sync_playwright

from browser import BASIC, ROOT, SAVE, SETTINGS, host, no_overflow, open_section, submit
from interactions import PICTURE
from light_mode import contrast
from profiles_ui import seed


PNG = ROOT / 'src/crimson-core.png'
FONTS = ROOT / 'src/assets/fonts'
COLORS = {'paletteBorder': '#244666', 'paletteAccent': '#65dbc2', 'paletteSoft': '#ffcd81'}
NAME = 'Coastal Light'
RADIO = '[name=palette][value=named]'


def choose_palette(page):
    page.locator(RADIO).check()
    name = page.locator('[name=paletteName]')
    name.fill(NAME)
    name.blur()
    for field, value in COLORS.items():
        if field == 'paletteAccent':
            hex_input = page.locator(f'[name={field}] + input')
            hex_input.fill(value.lstrip('#'))
            hex_input.press('Enter')
            expect(hex_input).to_have_value(value)
        else:
            page.locator(f'[name={field}]').fill(value)
        expect(page.locator(f'[name={field}]')).to_have_value(value)
    expect(page.locator(RADIO)).to_be_checked()
    expect(page.locator('[name=custom]')).to_have_value('#29b3fa')
    expect(page.locator('label[data-crimson-core=named]')).to_contain_text(NAME)
    expect(page.locator('#crimson-core-sample')).to_have_attribute('data-crimson-core', 'named')
    page.wait_for_function("""() => {
        const strip = document.querySelector('label[data-crimson-core=named] .crimson-core-swatches');
        const gradient = getComputedStyle(strip).backgroundImage;
        return /36, 70, 102.*101, 219, 194.*255, 205, 129/.test(gradient);
    }""")
    no_overflow(page)


def upload(page, slot, file):
    box = page.locator(f'.cc-upload[data-slot={slot}]')
    if not box.evaluate('el=>el.open'):
        box.locator('summary').click()
    box.locator('input[type=file]').set_input_files(file)
    box.locator('[data-upload]').click()
    expect(box.locator('[data-clear]')).to_be_enabled()
    no_overflow(page)


def check_background(page):
    expect(page.locator('[name=ambient]')).to_have_value('upload')
    page.wait_for_function("""() => {
        const bg = el => [getComputedStyle(el),getComputedStyle(el,'::before')].map(s=>s.backgroundImage).join();
        const preview = bg(document.querySelector('.cc-background-canvas'));
        return preview.includes('url(') && preview === bg(document.body);
    }""")
    page.locator('#cc-background-expand').click()
    expect(page.locator('#cc-background-dialog .cc-background-canvas')).to_be_visible()
    page.keyboard.press('Escape')


def check_font(page, selector, number):
    assert page.locator(selector).evaluate("""async (el, number) => {
        const family = getComputedStyle(el).fontFamily;
        return family.includes('Crimson Upload '+number) &&
               (await document.fonts.load('16px '+family)).some(face=>face.status==='loaded');
    }""", number)


def check_installed(browser, origin, tmp):
    path, defaults = seed(tmp)
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(origin + SETTINGS)
    revision = page.locator('#crimson-core-settings').get_attribute('data-revision')
    for patch in [dict(ambient='upload'), dict(font='font1'), dict(code='font3'),
                  dict(palette='named', paletteName='<invalid>'), dict(paletteBorder='red')]:
        response = page.request.post(origin + SAVE, form=BASIC | dict(
            revision=revision, settings=json.dumps(defaults | patch)))
        assert response.status == 422, (patch, response.text())
    assert json.loads(path.read_text()) == defaults
    page.locator('#cc-edit-palette').click()
    expect(page.locator('[name=paletteName]')).to_be_focused()
    page.locator('[name=paletteName]').fill('')
    page.locator('[name=palette][value=rose]').check()
    # An invalid, hidden name must not prevent saving any other palette.
    assert page.locator('[name=paletteName]').evaluate('el=>el.form.checkValidity()')
    choose_palette(page)
    page.locator('#cc-undo').click()
    expect(page.locator('[name=paletteSoft]')).not_to_have_value(COLORS['paletteSoft'])
    page.locator('#cc-redo').click()
    expect(page.locator('[name=paletteSoft]')).to_have_value(COLORS['paletteSoft'])

    open_section(page, 'background')
    upload(page, 'background', PNG)
    check_background(page)
    open_section(page, 'typography')
    for i, family in enumerate(['inter', 'orbitron', 'fira-code'], 1):
        upload(page, f'font{i}', FONTS / f'{family}.woff2')
    page.locator('details:has([name=heading]) > summary').click()
    roles = dict(font='font1', heading='font2', numbers='font3', code='font3')
    for key, value in roles.items():
        page.locator(f'[name={key}]').select_option(value)
    check_font(page, '#crimson-core-sample', 1)
    check_font(page, '.cc-type-proof b', 2)
    check_font(page, '.cc-type-proof span', 3)
    check_font(page, '.cc-type-proof code', 3)
    # Uploads persist immediately but the selected look is still a draft.
    assert json.loads(path.read_text()) == defaults
    open_section(page, 'profiles')
    page.locator('#cc-name').fill('Harbor')
    page.locator('#cc-capture').click()
    submit(page, 'save')
    saved = json.loads(path.read_text())
    wanted = dict(palette='named', paletteName=NAME, ambient='upload', **COLORS, **roles)
    for config in [saved, json.loads(saved['profiles'])[0]['values']]:
        assert wanted.items() <= config.items(), config
    assert '--cc-accent:' + COLORS['paletteAccent'] in (tmp/'plugins/dynamix/styles/default-cases.css').read_text()
    expect(page.locator(RADIO)).to_be_checked()
    open_section(page, 'background')
    check_background(page)
    open_section(page, 'profiles')
    page.locator('[data-preset=rose]').click()
    expect(page.locator('[name=palette][value=rose]')).to_be_checked()
    for field, value in dict(paletteName=NAME, **COLORS).items():
        expect(page.locator(f'[name={field}]')).to_have_value(value)
    page.locator('#cc-saved button:text-is("Harbor")').click()
    expect(page.locator(RADIO)).to_be_checked()
    expect(page.locator('[name=paletteName]')).to_have_value(NAME)
    assert not page.locator('button[value=save]').is_enabled()

    page.goto(origin + '/Dashboard')
    expect(page.locator('html')).to_have_attribute('data-crimson-core', 'named')
    check_font(page, 'body', 1)
    assert page.evaluate("""() => {
        const css = getComputedStyle(document.documentElement);
        return ['border','accent','soft'].map(k=>css.getPropertyValue('--crimson-core-'+k).trim());
    }""") == list(COLORS.values())
    assert page.evaluate("""async () => {
        const layers = [getComputedStyle(document.body),getComputedStyle(document.body,'::before')];
        const bg = layers.map(s=>s.backgroundImage).find(s=>s.includes('slot=background'));
        const url = bg?.split('"').find(s=>s.includes('slot=background'));
        if (!url) return false;
        const image = new Image();
        image.src = url;
        await image.decode();
        return image.naturalWidth > 0;
    }""")
    # A scheduled profile still owns the files while a different base look is active.
    profile = json.loads(saved['profiles'])[0]
    path.write_text(json.dumps(defaults | dict(schedule='time', dayProfile=profile['id'],
                                              nightProfile=profile['id'], profiles=saved['profiles'])))
    page.reload()
    expect(page.locator('html')).to_have_attribute('data-crimson-core', 'named')
    assert NAME not in page.locator('#cc-schedule').text_content()
    check_font(page, 'body', 1)
    outsider = browser.new_context()
    removals = []
    for slot in ['font1', 'font2', 'font3', 'background']:
        url = origin + PICTURE + slot
        assert outsider.request.get(url).status == 404
        data = page.request.get(url)
        assert data.ok and data.body() == (tmp/'config'/f'{slot}.image').read_bytes()
        clear = BASIC | dict(action='upload', slot=slot, clear='yes', imageRevision='')
        assert page.request.post(origin + SAVE, form=clear).status == 409
        clear['imageRevision'] = hashlib.sha256(data.body()).hexdigest()
        assert page.request.post(origin + SAVE, form=clear).status == 409
        removals.append(clear)
    outsider.close()
    for high in [False, True]:
        path.write_text(json.dumps(saved | dict(scheme='light', contrast=high)))
        page.reload()
        expect(page.locator('html')).to_have_attribute('data-crimson-core-light', 'on')
        contrast(page, high=high)
    assert page.evaluate("""() => getComputedStyle(document.body).backgroundImage==='none' &&
        getComputedStyle(document.body,'::before').content==='none'""")
    path.write_text(json.dumps(saved | dict(holidays=True)))
    for date, palette in [('2026-12-25', 'holiday-christmas'), ('2026-12-27', 'named')]:
        page.set_extra_http_headers({'X-Fixture-Date': date + 'T12:00:00+00:00'})
        page.reload()
        expect(page.locator('html')).to_have_attribute('data-crimson-core', palette)
    assert json.loads(path.read_text()) == saved | dict(holidays=True)
    path.write_text(json.dumps(defaults))
    for clear in removals:
        assert page.request.post(origin + SAVE, form=clear).ok
        assert page.request.get(origin + PICTURE + clear['slot']).status == 404
    assert not errors, errors
    page.close()


def check_offline(browser):
    page = browser.new_page(viewport={'width': 390, 'height': 800}, reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda req: errors.append(req.url) if req.url.startswith(('http:', 'https:')) else None)
    page.goto((ROOT / 'Crimson-Core-Preview.html').as_uri())
    page.locator('a[href="#settings"]').click()
    choose_palette(page)
    open_section(page, 'background')
    upload(page, 'background', PNG)
    check_background(page)
    open_section(page, 'typography')
    upload(page, 'font1', FONTS/'inter.woff2')
    page.locator('[name=font]').select_option('font1')
    check_font(page, '#crimson-core-sample', 1)
    page.locator('[value=save]').click()
    expect(page.locator('#dashboard')).to_be_visible()
    expect(page.locator('html')).to_have_attribute('data-crimson-core', 'named')
    check_font(page, 'body', 1)
    no_overflow(page)
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    with host() as (origin, tmp), sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            check_installed(browser, origin, tmp)
            check_offline(browser)
        finally:
            browser.close()
    print('PASS  Named palette, background and font uploads, persistence, profiles and offline mobile preview')
