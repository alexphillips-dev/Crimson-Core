"""Exercise uploaded WebGUI assets and the named three-color palette on the real editor."""
import hashlib
import json
import os

from playwright.sync_api import expect, sync_playwright

from browser import BASIC, ROOT, SAVE, SETTINGS, host, no_overflow, open_section, submit
from interactions import PICTURE
from light_mode import contrast
from profiles_ui import seed


PNG = ROOT / 'src/crimson-core.png'
FONTS = ROOT / 'src/assets/fonts'
FILES = [FONTS / f'{stem}.woff2' for stem in ('inter', 'orbitron', 'fira-code', 'rajdhani', 'oxanium')]
IDS = ['font-' + hashlib.sha256(file.read_bytes()).hexdigest()[:32] for file in FILES]
ROLES = dict(font=IDS[3], heading=IDS[1], numbers=IDS[0], code=IDS[2])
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
    expect(box.locator('input[type=file]')).to_be_visible()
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


def check_font(page, selector, slot):
    assert page.locator(selector).evaluate("""async (el, suffix) => {
        const family = getComputedStyle(el).fontFamily;
        return family.includes('Crimson Upload '+suffix) &&
               (await document.fonts.load('16px '+family)).some(face=>face.status==='loaded');
    }""", slot.removeprefix('font').lstrip('-')), (selector, slot)


def library(page):
    box = page.locator('details#cc-font-library')
    expect(box.locator('input[type=file]')).to_be_visible()
    return box


def select_font(page, slot):
    page.locator('.cc-row:has([name=font]) .cc-gallery-button').click()
    card = f'#cc-gallery [data-choice="{slot}"]'
    expect(page.locator(card)).to_be_visible()
    check_font(page, card + ' .cc-card-image', slot)
    no_overflow(page)
    page.locator(card).click()
    expect(page.locator('#cc-gallery')).to_be_hidden()
    expect(page.locator('[name=font]')).to_have_value(slot)
    check_font(page, '#crimson-core-sample', slot)


def check_roles(page, roles):
    for key, selector in [('font', '#crimson-core-sample'), ('heading', '.cc-type-proof b'),
                          ('numbers', '.cc-type-proof span'), ('code', '.cc-type-proof code')]:
        expect(page.locator(f'[name={key}]')).to_have_value(roles[key])
        check_font(page, selector, roles[key])


def upload_fonts(page):
    open_section(page, 'typography')
    box = library(page)
    expect(page.locator('input[type=file][multiple]')).to_have_count(1)
    box.locator('input[type=file][multiple]').set_input_files(FILES)
    box.locator('button[data-upload]').click()
    for slot, file in zip(IDS, FILES):
        row = box.locator(f'[data-font-id="{slot}"]')
        expect(row).to_contain_text(file.stem)
        expect(row.locator('[data-clear]')).to_be_enabled()
        for key in ROLES:
            expect(page.locator(f'[name={key}] option[value="{slot}"]')).to_contain_text(file.stem)
    expect(page.locator('[name=font]')).to_have_value(IDS[0])
    check_font(page, '#crimson-core-sample', IDS[0])
    no_overflow(page)
    page.locator('[name=font]').select_option(IDS[4])
    check_font(page, '#crimson-core-sample', IDS[4])
    select_font(page, ROLES['font'])
    page.locator('details:has([name=heading]) > summary').click()
    for key in ['heading', 'numbers', 'code']:
        page.locator(f'[name={key}]').select_option(ROLES[key])
    check_roles(page, ROLES)
    # A duplicate and an invalid file must not block the next valid font or
    # change the user's draft assignments.
    extra = FONTS / 'exo-2.woff2'
    box.locator('input[type=file]').set_input_files([FILES[0], PNG, extra])
    box.locator('button[data-upload]').click()
    expect(box.locator('button[data-upload]')).to_be_enabled()
    expect(box.locator('[role=status]')).to_contain_text(PNG.name)
    expect(box.locator('[data-font-id]')).to_have_count(len(FILES) + 1)
    row = box.locator('[data-font-id]').filter(has_text=extra.stem)
    row.locator('[data-clear]').click()
    expect(row).to_have_count(0)
    check_roles(page, ROLES)
    no_overflow(page)


def remove_unused_font(page):
    slot = IDS[4]
    row = library(page).locator(f'[data-font-id="{slot}"]')
    row.locator('[data-clear]').click()
    expect(row).to_have_count(0)
    for key in ROLES:
        expect(page.locator(f'[name={key}] option[value="{slot}"]')).to_have_count(0)
    check_roles(page, ROLES)


def check_upload_defaults(page):
    for tab, selector in [('background', '.cc-upload[data-slot=background]'),
                          ('typography', '#cc-font-library')]:
        open_section(page, tab)
        box = page.locator(selector)
        expect(box.locator('input[type=file]')).to_be_visible()
        box.locator('summary').click()
        expect(box).to_have_js_property('open', False)
        open_section(page, 'overview')
        open_section(page, tab)
        expect(box).to_have_js_property('open', False)
        box.locator('summary').click()
        expect(box.locator('input[type=file]')).to_be_visible()
    open_section(page, 'overview')
    for tab in ('header', 'login'):
        expect(page.locator(f'.cc-upload[data-slot={tab}]')).to_have_js_property('open', False)


def check_deleted_uploads(page, defaults):
    # Keep unrelated edits on both sides of the history cursor. Neither undo
    # nor redo may select an image after the server has removed it.
    undo, redo = page.locator('#cc-undo'), page.locator('#cc-redo')
    for tab, key in [('background','ambient'), ('header','art'), ('login','loginArt')]:
        open_section(page, tab)
        box = page.locator(f'.cc-upload[data-slot={tab}]')
        if tab != 'background':
            box.locator('summary').click()
        upload(page, tab, PNG)
        choice = page.locator(f'[name={key}]')
        expect(choice).to_have_value('upload')
        page.locator('[name=palette][value=teal]').check()
        if tab == 'header':
            undo.click()
        box.locator('[data-clear]').click()
        expect(box.locator('[role=status]')).to_contain_text('Image removed')
        expect(choice).to_have_value(defaults[key])
        if tab != 'header':
            undo.click()
        expect(undo).to_be_disabled()
        expect(choice).to_have_value(defaults[key])
        redo.click()
        expect(page.locator('[name=palette][value=teal]')).to_be_checked()
        expect(choice).to_have_value(defaults[key])
        expect(redo).to_be_disabled()
        page.locator('button[type=reset]').click()
        expect(page.locator('[value=save]')).to_be_disabled()


def check_named_login(page):
    page.locator('#cc-view').select_option('Login')
    def expect_accent(color):
        page.wait_for_function("""color => {
          const screen = document.querySelector('#crimson-core-login-preview').shadowRoot?.querySelector('.cc-screen');
          return screen?.style.getPropertyValue('--cc-accent') === color &&
            decodeURIComponent(screen.style.getPropertyValue('--cc-image')).includes(color);
        }""", arg=color)
    expect_accent(COLORS['paletteAccent'])
    page.locator('[name=paletteAccent] + input').fill('#ffb347')
    page.locator('[name=paletteAccent] + input').press('Enter')
    expect_accent('#ffb347')
    page.locator('#cc-undo').click()
    expect_accent(COLORS['paletteAccent'])
    page.locator('#cc-view').select_option('Dashboard')


def check_installed(browser, origin, tmp):
    path, defaults = seed(tmp)
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(origin + SETTINGS)
    check_upload_defaults(page)
    check_deleted_uploads(page, defaults)
    revision = page.locator('#crimson-core-settings').get_attribute('data-revision')
    for patch in [dict(ambient='upload'), dict(font='font1'), dict(code='font3'), dict(font=IDS[0]),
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
    check_named_login(page)

    open_section(page, 'background')
    upload(page, 'background', PNG)
    check_background(page)
    upload_fonts(page)
    # Uploads persist immediately but the selected look is still a draft.
    assert json.loads(path.read_text()) == defaults
    open_section(page, 'profiles')
    page.locator('#cc-name').fill('Harbor')
    page.locator('#cc-capture').click()
    submit(page, 'save')
    saved = json.loads(path.read_text())
    report = page.locator('#crimson-core-health').get_attribute('data-report')
    assert json.loads(report)['settings']['font'] == 'uploaded'
    assert all(slot not in report for slot in IDS)
    wanted = dict(palette='named', paletteName=NAME, ambient='upload', **COLORS, **ROLES)
    for config in [saved, json.loads(saved['profiles'])[0]['values']]:
        assert wanted.items() <= config.items(), config
    assert '--cc-accent:' + COLORS['paletteAccent'] in (tmp/'plugins/dynamix/styles/default-cases.css').read_text()
    expect(page.locator(RADIO)).to_be_checked()
    open_section(page, 'typography')
    check_roles(page, ROLES)
    for slot, file in zip(IDS, FILES):
        expect(library(page).locator(f'[data-font-id="{slot}"]')).to_contain_text(file.stem)
    # Simulate a failing metadata unlink after the actual font is gone.
    # Only this disposable installation overrides PHP's filesystem function.
    uploads = tmp / 'plugins/crimson-core/lib/Uploads.php'
    original = uploads.read_text()
    uploads.write_text(original.replace('namespace CrimsonCore;', r"""namespace CrimsonCore;
        function unlink(string $path): bool {
            return !str_ends_with($path, '.name') && \unlink($path);
        }"""))
    try:
        remove_unused_font(page)
        expect(library(page).locator('[role=status]')).to_contain_text('Font removed.')
        expect(library(page).locator('[role=status]')).to_contain_text('label')
        assert (path.parent / (IDS[4]+'.name')).exists()
        assert not (path.parent / (IDS[4]+'.image')).exists()
    finally:
        uploads.write_text(original)
    page.reload()
    expect(library(page).locator(f'[data-font-id="{IDS[4]}"]')).to_have_count(0)
    assert page.request.get(origin + PICTURE + IDS[4]).status == 404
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
    check_font(page, 'body', ROLES['font'])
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
    check_font(page, 'body', ROLES['font'])
    outsider = browser.new_context()
    removals = []
    for slot in [*ROLES.values(), 'background']:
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
    # Simulate upgrading a server with the three numbered font slots.
    for i, file in enumerate(FILES[:3], 1):
        (tmp/'config'/f'font{i}.image').write_bytes(file.read_bytes())
    legacy = dict(font='font1', heading='font2', numbers='font3', code='font3')
    path.write_text(json.dumps(defaults | legacy))
    page.goto(origin + '/Dashboard')
    check_font(page, 'body', 'font1')
    page.goto(origin + SETTINGS)
    open_section(page, 'typography')
    check_roles(page, legacy)
    select_font(page, 'font2')
    submit(page, 'save')
    check_roles(page, legacy | dict(font='font2'))
    assert not errors, errors
    page.close()


def check_pending_uploads(browser, origin, tmp):
    path, defaults = seed(tmp)
    page = browser.new_page()
    page.set_default_timeout(5000)
    page.goto(origin + SETTINGS)
    # Store real media through PHP. Hold only delivery of the success
    # response while the user chooses a different draft value.
    page.evaluate("""() => {
      const fetch = window.fetch;
      window.fetch = async (...args) => {
        const result = await fetch(...args);
        if (args[1]?.body instanceof FormData) await new Promise(resolve => {window.releaseUpload=resolve});
        return result;
      };
    }""")
    for section, selector, upload_file, field, choice in [
            ('background','.cc-upload[data-slot=background]',PNG,'ambient','grid'),
            ('typography','#cc-font-library',FILES[0],'font','system')]:
        open_section(page,section)
        box = page.locator(selector)
        box.locator('input[type=file]').set_input_files(upload_file)
        with page.expect_response(lambda r:r.url.endswith(SAVE)) as response:
            box.locator('[data-upload]').click()
        assert response.value.ok
        page.wait_for_function('()=>!!window.releaseUpload')
        assert not page.evaluate("()=>window.dispatchEvent(new Event('beforeunload',{cancelable:true}))")
        page.locator('[name='+field+']').select_option(choice)
        page.evaluate('() => {window.releaseUpload(); delete window.releaseUpload}')
        expect(box.locator('[data-upload]')).to_be_enabled()
        expect(page.locator('[name='+field+']')).to_have_value(choice)
        page.locator('#cc-undo').click()
        expect(page.locator('[name='+field+']')).to_have_value(defaults[field])
        assert page.evaluate("()=>window.dispatchEvent(new Event('beforeunload',{cancelable:true}))")
        page.locator('#cc-redo').click()
        page.locator('button[type=reset]').click()
        expect(page.locator('[value=save]')).to_be_disabled()
    assert json.loads(path.read_text()) == defaults
    page.close()


def check_media_recovery(browser, origin, tmp):
    path, defaults = seed(tmp)
    page = browser.new_page()
    page.set_default_timeout(5000)
    image = path.parent/'background.image'
    image.write_bytes(PNG.read_bytes())
    (path.parent/'settings.previous.json').write_text(json.dumps(defaults | dict(ambient='upload')))
    page.goto(origin + SETTINGS)
    open_section(page, 'background')
    box = page.locator('.cc-upload[data-slot=background]')
    box.locator('[data-clear]').click()
    expect(box.locator('[role=status]')).to_contain_text('Image removed')
    open_section(page, 'advanced')
    restore = page.get_by_role('button', name='Previous appearance')
    restore.click()
    expect(page.locator('#crimson-core-health-message')).to_contain_text('needs a stored background')
    expect(page.locator('[name=ambient]')).to_have_value(defaults['ambient'])
    expect(page.locator('#cc-undo')).to_be_disabled()
    open_section(page, 'background')
    upload(page,'background',PNG)
    page.locator('#cc-undo').click()
    open_section(page,'advanced')
    restore.click()
    expect(page.locator('[name=ambient]')).to_have_value('upload')
    page.locator('button[type=reset]').click()

    # Remove a previously active background after disabling the theme.
    # A reload keeps the dormant preference and must flag its missing file.
    open_section(page, 'background')
    page.locator('[name=ambient]').select_option('upload')
    submit(page, 'save')
    open_section(page, 'overview')
    page.locator('[name=enabled]').uncheck()
    submit(page, 'save')
    open_section(page, 'background')
    box.locator('[data-clear]').click()
    expect(box.locator('[role=status]')).to_contain_text('Image removed')
    page.reload()
    open_section(page, 'advanced')
    expect(page.locator('#crimson-core-health')).to_contain_text('Missing or damaged uploaded background image')
    assert json.loads(path.read_text())['ambient'] == 'upload' and not image.exists()
    path.write_text(json.dumps(defaults))

    # A snapshot carries the login master switch and may legitimately
    # reference a removed dormant scene. Its active counterpart stays blocked.
    native = defaults | dict(login=False,loginArt='upload',palette='teal')
    (path.parent/'settings.previous.json').write_text(json.dumps(native))
    page.reload()
    restore.click()
    expect(page.locator('[name=login]')).not_to_be_checked()
    expect(page.locator('[name=palette]:checked')).to_have_value('teal')
    submit(page,'save')
    assert json.loads(path.read_text()) == native
    path.write_text(json.dumps(defaults))
    page.reload()

    def add(file):
        box = library(page)
        box.locator('input[type=file]').set_input_files(file)
        with page.expect_response(lambda r:r.url.endswith(SAVE)) as response:
            box.locator('button[data-upload]').click()
        assert response.value.ok, response.value.text()
        expect(box.locator('button[data-upload]')).to_be_enabled()
        return response.value.json()

    # A second library entry would win native form reset if the placeholder's
    # defaultSelected were lost when repairing a missing saved font.
    open_section(page,'typography')
    add(FILES[1])
    path.write_text(json.dumps(defaults | dict(font=IDS[0])))
    page.reload()
    add(FILES[0])
    page.locator('[name=palette][value=teal]').check()
    page.locator('button[type=reset]').click()
    expect(page.locator('[name=font]')).to_have_value(IDS[0])
    expect(page.locator('[value=save]')).to_be_disabled()

    font = path.parent/(IDS[0]+'.image')
    row = library(page).locator(f'[data-font-id="{IDS[0]}"]')
    font.write_bytes(font.read_bytes()[:60])
    page.reload()
    add(FILES[0])
    assert font.read_bytes() == FILES[0].read_bytes()
    expect(row).to_have_count(1)
    check_font(page, '#crimson-core-sample', IDS[0])
    # A label-write failure follows the committed repair. Keep the preexisting
    # label, register the repaired face immediately and refresh Remove's digest.
    meta = font.with_suffix('.name')
    label = meta.read_bytes()
    font.write_bytes(font.read_bytes()[:60])
    page.reload()
    uploads = tmp / 'plugins/crimson-core/lib/Uploads.php'
    source = uploads.read_text()
    uploads.write_text(source.replace('namespace CrimsonCore;', r"""namespace CrimsonCore;
        function rename(string $from, string $to): bool {
            return !str_ends_with($to, '.name') && \rename($from, $to);
        }"""))
    try:
        repaired = add(FILES[0])
        assert repaired['ok'] and repaired['fontWarning'] and repaired['fontId'] == IDS[0]
        assert repaired['imageRevision'] == hashlib.sha256(FILES[0].read_bytes()).hexdigest()
        expect(library(page).locator('[role=status]')).to_contain_text('Font restored.')
        assert font.read_bytes() == FILES[0].read_bytes() and meta.read_bytes() == label
        expect(row).to_have_count(1)
        expect(page.locator('[name=font] option:checked')).to_have_attribute('data-revision',repaired['imageRevision'])
        check_font(page, '#crimson-core-sample', IDS[0])
    finally:
        uploads.write_text(source)
    row.locator('[data-clear]').click()
    expect(library(page).locator('[role=status]')).to_contain_text('in use')
    path.write_text(json.dumps(defaults))
    font.write_bytes(font.read_bytes()[:60])
    page.reload()
    row.locator('[data-clear]').click()
    expect(row).to_have_count(0)
    assert not font.exists()

    # Disable the theme before removing a saved font. Discard must reproduce
    # the same missing option as a reload, even with other fonts available.
    add(FILES[0])
    path.write_text(json.dumps(defaults | dict(enabled=False,font=IDS[0],heading=IDS[0])))
    page.reload()
    row.locator('[data-clear]').click()
    expect(row).to_have_count(0)
    page.locator('button[type=reset]').click()
    for role in ('font','heading'):
        expect(page.locator(f'[name={role}]')).to_have_value(IDS[0])
        expect(page.locator(f'[name={role}] option:checked')).to_be_disabled()
    expect(page.locator('[value=save]')).to_be_disabled()
    path.write_text(json.dumps(defaults))

    # Same-length damage in the same timestamp tick can evade the initial
    # metadata check. Reject the stale delete, then allow it after reload.
    font = path.parent/(IDS[1]+'.image')
    meta = font.with_suffix('.name')
    original = font.read_bytes()
    font.write_bytes(b'?' + original[1:])
    os.utime(font, ns=(meta.stat().st_mtime_ns,)*2)
    row = library(page).locator(f'[data-font-id="{IDS[1]}"]')
    with page.expect_response(lambda r:r.url.endswith(SAVE)) as response:
        row.locator('[data-clear]').click()
    assert response.value.status == 409 and font.exists()
    page.reload()
    held = []
    page.route(origin+SAVE, lambda route: held.append(route))
    with page.expect_request(origin+SAVE):
        row.locator('[data-clear]').click()
    gallery_button = page.locator('.cc-row:has([name=font]) .cc-gallery-button')
    expect(gallery_button).to_be_disabled()
    held[0].continue_()
    expect(row).to_have_count(0)
    expect(gallery_button).to_be_enabled()
    gallery_button.click()
    expect(page.locator(f'#cc-gallery [data-choice="{IDS[1]}"]')).to_have_count(0)
    assert not font.exists() and not meta.exists()
    page.close()


def check_library_loading(browser, origin, tmp):
    path, defaults = seed(tmp)
    page = browser.new_page(viewport={'width': 390, 'height': 800}, reduced_motion='reduce')
    page.set_default_timeout(10000)
    requests = []
    page.on('request', lambda r: requests.append(r.url) if 'picture.php?slot=font' in r.url else None)
    page.goto(origin + SETTINGS)
    open_section(page, 'typography')
    box = library(page)
    files = sorted(FONTS.glob('*.woff2'))
    # A duplicate display name must still give each distinct file its own entry.
    box.locator('input[type=file]').set_input_files([
        dict(name='Variable.woff2', mimeType='font/woff2', buffer=file.read_bytes()) for file in files])
    box.locator('button[data-upload]').click()
    expect(box.locator('button[data-upload]')).to_be_enabled()
    expect(box.locator('[data-font-id]')).to_have_count(len(files))
    labels = page.locator('[name=font] optgroup option').all_text_contents()
    assert len(set(labels)) == len(files), labels
    path.write_text(json.dumps(defaults | dict(font=IDS[0])))
    requests.clear()
    page.goto(origin + '/Dashboard')
    check_font(page, 'body', IDS[0])
    expect(page.locator('style[id^="cc-file-font"]')).to_have_count(1)
    assert all(IDS[0] in url for url in requests), requests
    path.write_text(json.dumps(defaults))
    requests.clear()
    page.goto(origin + SETTINGS)
    open_section(page, 'typography')
    assert not requests, requests
    page.locator('.cc-row:has([name=font]) .cc-gallery-button').click()
    previews = page.locator('#cc-gallery [data-choice^="font-"]')
    expect(previews).to_have_count(len(files))
    first = previews.first.get_attribute('data-choice')
    page.wait_for_function("""id=>document.querySelector('[data-choice="'+id+'"] .cc-card-image').style.fontFamily""", arg=first)
    check_font(page, f'[data-choice="{first}"] .cc-card-image', first)
    assert len(set(requests)) < len(files), requests
    print('Mobile font gallery initial requests', len(set(requests)), 'of', len(files))
    previews.last.scroll_into_view_if_needed()
    last = previews.last.get_attribute('data-choice')
    page.wait_for_function("""id=>document.querySelector('[data-choice="'+id+'"] .cc-card-image').style.fontFamily""", arg=last)
    check_font(page, f'[data-choice="{last}"] .cc-card-image', last)
    no_overflow(page)
    page.close()


def check_offline(browser):
    page = browser.new_page(viewport={'width': 390, 'height': 800}, reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda req: errors.append(req.url) if req.url.startswith(('http:', 'https:')) else None)
    page.goto((ROOT / 'Crimson-Core-Preview.html').as_uri())
    page.locator('a[href="#settings"]').click()
    check_upload_defaults(page)
    choose_palette(page)
    open_section(page, 'background')
    upload(page, 'background', PNG)
    check_background(page)
    upload_fonts(page)
    remove_unused_font(page)
    page.locator('[value=save]').click()
    expect(page.locator('#dashboard')).to_be_visible()
    expect(page.locator('html')).to_have_attribute('data-crimson-core', 'named')
    check_font(page, 'body', ROLES['font'])
    no_overflow(page)
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    with host() as (origin, tmp), sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            check_installed(browser, origin, tmp)
            check_offline(browser)
            with host() as (pending_origin, pending_tmp):
                check_pending_uploads(browser, pending_origin, pending_tmp)
            with host() as (repair_origin, repair_tmp):
                check_media_recovery(browser, repair_origin, repair_tmp)
            with host() as (library_origin, library_tmp):
                check_library_loading(browser, library_origin, library_tmp)
        finally:
            browser.close()
    print('PASS  Named palette, background, multi-file font library, legacy slots, profiles and offline mobile preview')
