"""Exercise actual installed preferences, rendering and channel-independent workflows."""
import json

from playwright.sync_api import expect, sync_playwright
from surfaces import check_surfaces
from browser import fresh_defaults, host, open_section, submit, SETTINGS, SAVE, BASIC, ROOT, MORE_FONTS


def seed(tmp):
    path = tmp/'config/settings.json'
    path.parent.mkdir(exist_ok=True)
    cfg = fresh_defaults()
    path.write_text(json.dumps(cfg))
    return path, cfg


def run(browser, engine, origin, tmp):
    config, defaults = seed(tmp)
    page = browser.new_page(viewport={'width': 1420, 'height': 950}, has_touch=engine!='chromium', device_scale_factor=1.25)
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(origin + SETTINGS)
    root = page.locator('html')
    field = lambda k: page.locator(f'[name="{k}"]')
    read = lambda: page.evaluate("document.querySelector('#crimson-core-settings').crimsonCoreEditor.read()")
    def import_file(source):
        with page.expect_file_chooser() as chooser:
            page.locator('#cc-import').click()
        chooser.value.set_files(source)
    expect(page.locator('[data-preset]')).to_have_count(10)
    assert read() == defaults, [(k,read().get(k),v) for k,v in defaults.items() if read().get(k)!=v]
    open_section(page, 'profiles')
    page.locator('[data-preset=cobalt]').click()
    assert read()['surface']=='glass'
    page.locator('#cc-name').fill('Blue server')
    page.locator('#cc-capture').click()
    page.locator('#cc-saved button:text-is("Copy")').click()
    expect(page.locator('#cc-saved .cc-tools')).to_have_count(2)
    page.locator('#cc-name').fill('Evening')
    page.locator('#cc-saved button:text-is("Rename")').last.click()
    page.locator('[data-preset=emerald]').click()
    page.locator('#cc-saved button:text-is("Update")').last.click()
    page.locator('#cc-saved button:text-is("Blue server")').click()
    submit(page,'save')
    assert read()==json.loads(config.read_text())
    saved=read()
    assert saved['palette']=='cobalt' and len(json.loads(saved['profiles']))==2
    assert json.loads(saved['profiles'])[1]['values']['palette']=='emerald'
    expect(page.locator('[data-cc-section=profiles]')).to_be_visible()
    page.locator('#cc-saved button:text-is("Remove")').last.click()
    page.locator('button[type=reset]').click()
    expect(page.locator('#cc-saved .cc-tools')).to_have_count(2)
    import_file(dict(name='unsafe.json',mimeType='application/json',
        buffer=b'{"format":"crimson-core","version":1,"values":{"enabled":false}}'))
    expect(page.locator('#cc-profile-message')).to_contain_text('Invalid')
    assert read()==saved
    if engine=='chromium':
        with page.expect_download() as download:
            page.locator('#cc-export').click()
        exported=json.loads(download.value.path().read_text())
        assert exported['values']['palette']=='cobalt' and 'enabled' not in exported['values']
        page.locator('[data-preset=rose]').click()
        import_file(download.value.path())
        expect(page.locator('#cc-profile-message')).to_contain_text('Imported')
        assert read()==saved
        open_section(page, 'typography')
        for family in MORE_FONTS:
            field('font').select_option(family)
            assert page.evaluate("""async () => {
              const family=getComputedStyle(document.querySelector('#crimson-core-sample')).fontFamily;
              return family.includes('CC ') && (await document.fonts.load('14px '+family)).length>0;
            }"""), family
        open_section(page, 'colors')
        glow=page.locator('#cc-colors label').filter(has_text='Glow')
        original=glow.locator('input').input_value()
        assert original!='#000000'
        glow.locator('input').fill('#ccaabb')
        expect(glow.locator('input')).to_have_value('#ccaabb')
        glow.locator('..').get_by_role('button',name='Reset').click()
        expect(glow.locator('input')).to_have_value(original)
        page.locator('#cc-colors input').first.fill('#c0ffee')
        assert json.loads(read()['colors'])['soft']=='#c0ffee'
        expect(page.locator('#cc-contrast')).to_contain_text('Pass')
        for slot in ['header','login']:
            open_section(page, slot)
            group = page.locator('.cc-upload[data-slot='+slot+']')
            group.locator('summary').click()
            expect(group.locator('input[type=file]')).to_be_visible()
            group.locator('input[type=file]').set_input_files(ROOT/'src/crimson-core.png')
            group.locator('[data-upload]').click()
            expect(group.locator('[role=status]')).to_contain_text('Image stored')
            assert (tmp/f'config/{slot}.image').read_bytes()==(ROOT/'src/crimson-core.png').read_bytes()
        submit(page,'save')
        expect(page.locator('[data-cc-section=login]')).to_be_visible()
        expect(field('loginArt')).to_be_visible()
        assert read()['art']==read()['loginArt']=='upload'
        assert 'data:image/png;base64' in (tmp/'plugins/dynamix/styles/default-cases.css').read_text()
        expect(page.locator('#header')).to_be_visible()
        assert 'picture.php' in page.locator('#header').evaluate("el=>getComputedStyle(el,'::before').backgroundImage")
        assert page.request.post(origin+SAVE,multipart=BASIC | dict(action='upload',slot='header',
            image=dict(name='file.png',mimeType='image/png',buffer=b'<svg/>'))).status==422
        assert page.request.post(origin+SAVE,form=BASIC | dict(action='upload',slot='../settings',clear='yes')).status==422
    open_section(page, 'performance')
    field('performance').select_option('light')
    assert not read()['animated'] and not read()['effects']
    page.locator('#cc-device-palette').select_option('amber')
    page.locator('#cc-device-still').check()
    page.locator('#cc-device-save').click()
    page.locator('button[type=reset]').click()
    page.wait_for_timeout(100)
    expect(page.locator('#cc-device-palette')).to_have_value('amber')
    expect(page.locator('#cc-device-still')).to_be_checked()
    open_section(page, 'colors')
    assert page.locator('#cc-colors input').first.input_value()!='#000000'
    config.write_text(json.dumps(saved))
    page.goto(origin+'/Dashboard')
    expect(root).to_have_attribute('data-crimson-core','amber')
    expect(root).to_have_attribute('data-crimson-core-reduce','true')
    assert json.loads(config.read_text())==saved
    page.evaluate("localStorage.removeItem('crimson-core-device-1')")
    a,b=json.loads(saved['profiles'])
    cfg=saved|dict(schedule='system', dayProfile=a['id'],nightProfile=b['id'])
    config.write_text(json.dumps(cfg))
    page.emulate_media(color_scheme='dark')
    page.reload()
    expect(root).to_have_attribute('data-crimson-core','emerald')
    page.emulate_media(color_scheme='light')
    expect(root).to_have_attribute('data-crimson-core','cobalt')
    if engine=='chromium':
        import re
        from datetime import datetime,timezone
        fixed = int(datetime(2026,10,30,17,59,55,tzinfo=timezone.utc).timestamp()*1000)
        def server_clock(route):
            reply=route.fetch()
            body=re.sub(r'data-zone="[^"]+" data-clock="\d+"',
                        f'data-zone="UTC" data-clock="{fixed}"',reply.text())
            route.fulfill(response=reply,body=body)
        page.route('**/Dashboard',server_clock)
        cfg=defaults|dict(schedule='time',clockDay='07:00',clockNight='18:00',
                          profiles=saved['profiles'],dayProfile=b['id'])
        config.write_text(json.dumps(cfg))
        page.clock.install()
        page.goto(origin+'/Dashboard')
        expect(root).to_have_attribute('data-crimson-core','emerald')
        page.evaluate("""() => {
            window.profileEvents=0;
            document.addEventListener('crimson-core:appearance', () => window.profileEvents++);
        }""")
        page.clock.fast_forward(7100)
        expect(root).to_have_attribute('data-crimson-core','crimson')
        expect(root).to_have_attribute('data-crimson-core-art','tower')
        page.clock.fast_forward(61000)
        assert page.evaluate('window.profileEvents') == 1
        page.unroute('**/Dashboard')
        page.clock.resume()
    config.write_text(json.dumps(saved|dict(art='none',rotation='session',rotationList='forest,storm')))
    page.reload()
    scene=root.get_attribute('data-crimson-core-art')
    assert scene in ('forest','storm')
    expect(page.locator('#header .crimson-core-live')).to_have_attribute('data-scene',scene)
    page.reload()
    expect(root).to_have_attribute('data-crimson-core-art',scene)
    page.goto(origin + SETTINGS)
    sections = page.locator('[data-cc-section]').evaluate_all("items=>items.map(item=>item.dataset.ccSection)")
    assert 'overview' in sections and 'profiles' in sections
    for width in (375,768,1280):
        page.set_viewport_size(dict(width=width,height=830))
        for key in sections:
            open_section(page, key)
            expect(page.locator('[data-cc-section]:visible')).to_have_count(1)
            assert page.evaluate("document.querySelector('#crimson-core-settings').scrollWidth<=innerWidth+1"), (width,engine,key)
    assert not errors,errors
    page.close()
    print('PASS',engine,browser.version,'profiles, import validation, scheduling, browser overrides, rotation, responsive widths')


if __name__=='__main__':
    import sys
    with sync_playwright() as pw:
        for engine in sys.argv[1:] or ['chromium','firefox','webkit']:
            browser=getattr(pw,engine).launch()
            try:
                check_surfaces(browser)
                with host() as (origin,tmp):
                    run(browser,engine,origin,tmp)
            finally:
                browser.close()
