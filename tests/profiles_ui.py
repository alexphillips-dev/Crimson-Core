"""Exercise actual installed preferences, rendering and channel-independent workflows."""
import json
from base64 import b64encode

from playwright.sync_api import expect, sync_playwright
from surfaces import check_surfaces
from browser import fresh_defaults, host, open_section, replace_server_clock, submit, SETTINGS, SAVE, BASIC, ROOT, MORE_FONTS


def seed(tmp):
    path = tmp/'config/settings.json'
    path.parent.mkdir(exist_ok=True)
    cfg = fresh_defaults()
    path.write_text(json.dumps(cfg))
    return path, cfg


def check_backgrounds(browser, origin, tmp):
    config, defaults = seed(tmp)
    config.write_text(json.dumps(defaults | dict(ambient='grid', palette='obsidian', holidays=False)))
    page = browser.new_page(viewport=dict(width=1340, height=850))
    page.set_default_timeout(5000)
    page.add_init_script('window.FolderViewPlusThemeResolver = {}')
    page.goto(origin + SETTINGS)
    view = page.locator('#cc-view')
    view.select_option('Docker')
    open_section(page, 'background')
    expect(view).to_have_value('Background')
    expect(page.locator('#crimson-core-sample')).to_be_hidden()
    canvas = page.locator('.cc-background-canvas')
    expect(canvas).to_be_visible()
    # Compare the actual installed surface and preview, including masked SVG layers.
    count = page.evaluate("""() => {
      const form = document.querySelector('#crimson-core-settings');
      const canvas = form.querySelector('.cc-background-canvas');
      const paint = e => {
        const s = getComputedStyle(e), b = getComputedStyle(e,'::before');
        return [s.backgroundColor,s.backgroundImage,s.backgroundSize,b.content,b.backgroundImage,
                b.backgroundSize,b.maskImage,b.maskSize,b.opacity,b.animationName];
      };
      const choices = [...form.elements.ambient.options];
      for (const contrast of [false,true]) for (const {value:ambient} of choices) {
        form.crimsonCoreEditor.apply({ambient,contrast,ambientMotion:true,reduce:false});
        const actual = paint(canvas);
        if (JSON.stringify(actual) !== JSON.stringify(paint(document.body))) throw Error(ambient);
        if (contrast && (actual[1] !== 'none' || actual[3] !== 'none')) throw Error('contrast '+ambient);
        if (!contrast && ['dust','rain'].includes(ambient) && actual[9] === 'none') throw Error('motion '+ambient);
      }
      return choices.length;
    }""")
    assert count == 18
    expect(page.locator('[name=ambient] option[value=upload]')).to_have_count(1)
    def apply(**patch):
        page.evaluate("v=>document.querySelector('#crimson-core-settings').crimsonCoreEditor.apply(v)", patch)
    # Follow actual artwork changes without overwriting the saved preference.
    for art,pattern in [('tower','grid'), ('stream','rain'), ('reactor','circuit'), ('none','aurora')]:
        apply(contrast=False, ambient=pattern, art=art)
        styles = """n => {
          const s=getComputedStyle(n), b=getComputedStyle(n,'::before');
          return [s.backgroundImage,s.backgroundSize,b.maskImage,b.animationName];
        }"""
        reference = canvas.evaluate(styles)
        apply(ambient='match')
        assert canvas.evaluate(styles) == reference == page.locator('body').evaluate(styles), art
    for pattern in ('circuit','terrain'):
        apply(contrast=False, ambient=pattern)
        # Rasterize the actual mask. A correct URL and tile size alone cannot
        # detect missing tracks or the blank strip between contour rows.
        edges = canvas.evaluate("""async el => {
          const layer = getComputedStyle(el, '::before');
          const image = new Image();
          image.src = layer.maskImage.slice(4,-1).replaceAll('"','');
          await image.decode();
          const size = image.naturalWidth;
          if (size !== 480 || parseFloat(layer.maskSize) !== size) throw Error('Unexpected tile size');
          const c = document.createElement('canvas');
          c.width = c.height = size;
          const ctx = c.getContext('2d');
          ctx.drawImage(image,0,0);
          const pixels = ctx.getImageData(0,0,size,size).data;
          const alpha = (x,y) => pixels[4*(y*size+x)+3];
          const sides = [i=>alpha(0,i), i=>alpha(size-1,i), i=>alpha(i,0), i=>alpha(i,size-1)];
          return sides.map((side,k) => {
            let crossings = 0;
            const opposite = sides[k ^ 1];
            for (let i=0; i<size; i++) {
              if (side(i) <= 75) continue;
              // Allow for slopes and antialiasing between adjacent pixel centers.
              if (![-3,-2,-1,0,1,2,3].some(d => opposite((i+d+size)%size) >= 32)) return false;
              crossings++;
            }
            return crossings > 0;
          });
        }""")
        assert all(edges), (pattern, edges)
    apply(contrast=False, ambient='rain')
    page.emulate_media(reduced_motion='reduce')
    assert canvas.evaluate("n=>getComputedStyle(n,'::before').animationName") == 'none'
    page.emulate_media(reduced_motion='no-preference')
    apply(ambient='grid', ambientOpacity=0)
    expect(canvas).to_have_css('background-image','none')
    apply(ambientOpacity=100)
    for scale in (50,100,200):
        apply(ambientScale=scale)
        page.locator('#cc-background-expand').click()
        expect(page.locator('#cc-background-dialog')).to_be_visible()
        assert canvas.bounding_box() == dict(x=0, y=0, width=1340, height=850)
        # A valid gradient list can still render a single line on one axis.
        png = page.screenshot(clip=dict(x=0, y=0, width=192, height=192))
        assert page.evaluate("""async ([png,step]) => {
          const img = new Image();
          img.src = 'data:image/png;base64,'+png;
          await img.decode();
          const canvas = document.createElement('canvas');
          canvas.width = canvas.height = 192;
          const ctx = canvas.getContext('2d');
          ctx.drawImage(img,0,0);
          const pixels = new Uint32Array(ctx.getImageData(0,0,192,192).data.buffer);
          const base = pixels[193];
          // Allow individual rasterization differences while checking every row and column.
          for (let i = 0; i < 192; i++) {
            let row = 0, column = 0;
            for (let j = 0; j < 192; j++) {
              row += pixels[i*192+j] !== base;
              column += pixels[j*192+i] !== base;
            }
            if (i%step === 0 ? Math.min(row,column) < 180 : Math.max(row,column) > 20) return false;
          }
          return true;
        }""", [b64encode(png).decode(), 32*scale//100]), scale
        if scale == 100:
            page.locator('#cc-background-dialog button').click()
        else:
            page.keyboard.press('Escape')
        expect(page.locator('#cc-background-slot .cc-background-canvas')).to_be_visible()
    root = page.locator('html')
    expect(root).to_have_attribute('data-fvplus-theme-name', 'Crimson Core')
    page.locator('#cc-compare').click()
    expect(page.locator('html[data-fvplus-theme-name]')).to_have_count(0)
    # Firefox serializes the repeated size for each background layer.
    assert canvas.evaluate("n=>getComputedStyle(n).backgroundSize.split(',').every(s=>s.trim()==='64px 64px')")
    page.locator('#cc-compare').click()
    expect(root).to_have_attribute('data-fvplus-theme-name', 'Crimson Core')
    open_section(page, 'overview')
    expect(view).to_have_value('Docker')
    expect(canvas).to_be_hidden()
    assert json.loads(config.read_text())['ambientScale'] == 100
    page.close()
    print('PASS  Background preview, WebGUI parity, two-axis grid spacing, contrast and motion')


def check_art_galleries(browser, origin, tmp):
    config, defaults = seed(tmp)
    config.write_text(json.dumps(defaults | dict(holidays=False)))
    page = browser.new_page(viewport=dict(width=390, height=800))
    page.set_default_timeout(5000)
    page.goto(origin + SETTINGS)
    grid = page.locator('.cc-gallery-grid')
    scenes = grid.locator('button:not([data-choice=none],[data-choice=upload])')
    for section, name in [('header', 'art'), ('login', 'loginArt')]:
        open_section(page, section)
        browse = page.locator(f'.cc-row:has([name={name}]) .cc-gallery-button')
        browse.click()
        expect(scenes.first.locator('canvas')).to_be_visible()
        # Offscreen gallery cards should not allocate a canvas until approached.
        expect(scenes.last.locator('canvas')).to_have_count(0)
        scenes.last.focus()
        expect(scenes.last.locator('canvas')).to_be_visible()
        chosen = scenes.last.get_attribute('data-choice')
        scenes.last.press('Enter')
        expect(grid.locator('button')).to_have_count(0)
        expect(page.locator(f'[name={name}]')).to_have_value(chosen)
        # Opening on the last selection must draw the focused thumbnail too.
        browse.click()
        expect(scenes.last).to_be_focused()
        expect(scenes.last.locator('canvas')).to_be_visible()
        page.keyboard.press('Escape')
        expect(grid.locator('button')).to_have_count(0)
    # Withhold the last intersection notification. Focus must still load the card.
    page.evaluate("""() => {
      const Observer = window.IntersectionObserver;
      window.IntersectionObserver = class extends Observer {
        constructor(callback, options) {
          super((entries, observer) => callback(entries.filter(entry =>
            !entry.target.closest('[data-choice="stream"]')), observer), options);
        }
      };
    }""")
    page.locator('[name=loginArt]').select_option('tower')
    browse.click()
    last = grid.locator('[data-choice=stream]')
    expect(last.locator('canvas')).to_have_count(0)
    last.focus()
    expect(last).to_be_focused()
    expect(last.locator('canvas')).to_be_visible()
    scenes.first.focus()
    last.focus()
    expect(last.locator('canvas')).to_have_count(1)
    page.keyboard.press('Escape')
    page.close()
    print('PASS  Mobile artwork gallery decoding, keyboard selection and reopen')


def check_store_gallery(browser, origin, tmp):
    config, defaults = seed(tmp)
    assert defaults['apps'] == 'enhanced'
    legacy = dict(id='6789abcdef123450', name='Previous look', values={'apps': 'classic'})
    config.write_text(json.dumps(defaults | dict(apps='classic', profiles=json.dumps([legacy]), holidays=False)))
    page = browser.new_page(viewport=dict(width=1460, height=900))
    page.set_default_timeout(5000)
    page.goto(origin + SETTINGS)
    open_section(page, 'integrations')
    select = page.locator('[name=apps]')
    view = page.locator('#cc-view')
    sample = page.locator('#crimson-core-sample')
    cards = sample.locator('.cc-demoapp')
    sheet = page.locator('link[href*="apps-preview.css"]')
    expect(select).to_have_value('native')
    expect(sheet).to_have_count(0)
    assert not page.locator('script[src*="/apps.js"],link[href*="/apps.css"]').count()
    styles = ['enhanced', 'compact', 'glass', 'minimal', 'terminal', 'native']
    assert select.locator('option').evaluate_all('options=>options.map(o=>o.value)') == styles
    page.locator('.cc-row:has([name=apps]) .cc-gallery-button').click()
    gallery = page.locator('#cc-gallery')
    expect(gallery.locator('.cc-demoapp[data-state=Beta]')).to_have_count(len(styles))
    expect(gallery.locator('.cc-demoapp').first).to_have_css('display', 'grid')
    for width in [320, 1460]:
        page.set_viewport_size(dict(width=width, height=900))
        assert gallery.locator('.cc-demoapps,.cc-demoapp,.cc-demo-footer').evaluate_all(
            'els=>els.every(el=>el.scrollWidth<=el.clientWidth+1)'), width
    gallery.locator('[data-choice=enhanced]').press('Enter')
    expect(view).to_have_value('Apps')
    expect(cards).to_have_count(2)
    expect(cards.locator('.cc-demo-status')).to_have_text(['Running','Update'])
    assert not cards.locator('button,a,input').count()
    signatures = set()
    for style in styles:
        select.select_option(style)
        expect(sample).to_have_attribute('data-cc-apps', style)
        signatures.add(cards.first.evaluate("""e=>{
          const s=getComputedStyle(e);
          return [s.backgroundImage,s.padding,s.borderRadius,s.gridTemplateAreas].join('|');
        }"""))
    assert len(signatures) == len(styles)
    select.select_option('terminal')
    page.locator('[name=integration]').uncheck()
    expect(sample).to_have_attribute('data-cc-apps', 'native')
    page.locator('[name=integration]').check()
    expect(sample).to_have_attribute('data-cc-apps', 'terminal')
    apply = lambda patch: page.evaluate("patch=>document.querySelector('#crimson-core-settings').crimsonCoreEditor.apply(patch)", patch)
    apply(dict(contrast=True, reduce=True, palette='cobalt'))
    expect(cards.first).to_have_css('background-image', 'none')
    expect(cards.first.locator('.cc-demo-icon')).to_have_css('transition-duration', '0s')
    expect(sample).to_have_attribute('data-crimson-core', 'cobalt')
    view.select_option('Dashboard')
    expect(cards).to_have_count(0)
    view.select_option('Apps')
    expect(cards).to_have_count(2)
    expect(sheet).to_have_count(1)
    # Reading existing settings or trying different previews must not rewrite
    # the saved file. Old profiles, imports and schedules retain Native too.
    assert json.loads(config.read_text())['apps'] == 'classic'
    open_section(page, 'profiles')
    page.locator('#cc-saved button:text-is("Previous look")').click()
    expect(select).to_have_value('native')
    apply(dict(apps='minimal'))
    page.locator('#cc-file').set_input_files(dict(name='legacy.json',mimeType='application/json',
        buffer=b'{"format":"crimson-core","version":1,"values":{"apps":"classic"}}'))
    expect(select).to_have_value('native')
    apply(dict(apps='enhanced', schedule='system', nightProfile=legacy['id']))
    submit(page, 'save')
    page.emulate_media(color_scheme='dark')
    page.goto(origin+'/Apps')
    expect(page.locator('html')).to_have_attribute('data-crimson-core-apps','native')
    page.emulate_media(color_scheme='light')
    expect(page.locator('html')).to_have_attribute('data-crimson-core-apps','enhanced')
    page.close()
    print('PASS  App card gallery, live previews, opt-out, legacy imports and scheduled styles')


def check_dependencies(browser, origin, tmp):
    # Preset expansion and recovery must remain functional if the optional
    # profile manager is unavailable. Check the saved values, not just labels.
    config, defaults = seed(tmp)
    script = tmp/'plugins/crimson-core/profiles.js'
    original = script.read_bytes()
    for missing in (False, True):
        if missing:
            script.unlink()
        config.write_text(json.dumps(defaults))
        page = browser.new_page()
        try:
            page.goto(origin+SETTINGS)
            open_section(page, 'performance')
            preset = page.locator('[name=performance]')
            preset.select_option('light')
            submit(page, 'save')
            light = json.loads(config.read_text())
            assert light['performance']=='light' and light['motionRate']=='15'
            assert not any(light[k] for k in ('animated','effects','motion','loginMotion','particles','ambientMotion'))
            open_section(page, 'advanced')
            page.get_by_role('button',name='Reset login design').click()
            expect(preset).to_have_value('custom')
            expect(page.locator('[name=loginMotion]')).to_be_checked()
            page.locator('#cc-undo').click()
            expect(preset).to_have_value('light')
            expect(page.locator('[name=loginMotion]')).not_to_be_checked()
            page.locator('#cc-redo').click()
            submit(page, 'save')
            assert json.loads(config.read_text()) == light | dict(loginMotion=True,performance='custom')
        finally:
            page.close()
            if missing:
                script.write_bytes(original)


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
    feedback = page.locator('#cc-profile-message')
    saved_rows = page.locator('#cc-saved .cc-tools')
    for action in ['#cc-undo', 'button[type=reset]']:
        page.locator('#cc-name').fill('Demo')
        page.locator('#cc-capture').click()
        expect(feedback).to_contain_text('Profile list changed')
        page.locator(action).click()
        expect(saved_rows).to_have_count(0)
        expect(feedback).to_be_empty()
        assert read() == defaults
        if action == '#cc-undo':
            page.locator('#cc-redo').click()
            expect(saved_rows).to_have_count(1)
            expect(feedback).to_be_empty()
            page.locator('#cc-undo').click()
    page.locator('[data-preset=cobalt]').click()
    expect(feedback).to_contain_text('previewed')
    page.locator('#cc-undo').click()
    expect(feedback).to_be_empty()
    assert read() == defaults
    # Opening Settings should not mount the login sample or construct every
    # override picker. Searching an unmounted control must still find it.
    expect(page.locator('#cc-colors input')).to_have_count(0)
    assert page.locator('#crimson-core-login-preview').evaluate('el=>!el.shadowRoot')
    search = page.locator('.cc-search input')
    search.fill('secondary accent')
    expect(page.locator('#cc-colors input').first).to_be_visible()
    # Refiltering the same result should leave tabs and mobile options intact.
    assert search.evaluate("""input => {
      const observer = new MutationObserver(() => {});
      observer.observe(input.closest('.cc-navigation'), {attributes:true, childList:true, subtree:true});
      input.value += ' ';
      input.dispatchEvent(new Event('input', {bubbles:true}));
      const count = observer.takeRecords().length;
      observer.disconnect();
      return count;
    }""") == 0
    search.clear()
    assert page.locator('#crimson-core-login-preview').evaluate('el=>!el.shadowRoot')
    open_section(page, 'performance')
    rate = field('motionRate')
    expect(rate).to_have_value('auto')
    assert rate.locator('option').evaluate_all('opts=>opts.map(o=>o.value)') == ['auto','15','30','full']
    # Both reset buttons must apply the same preset as choosing it directly.
    # Undo and redo should still step through whole drafts, not individual flags.
    field('performance').select_option('light')
    light = read()
    field('performance').select_option('balanced')
    balanced = read()
    for selector in ['.cc-row:has([name=performance]) .cc-reset','[data-cc-reset-section=performance]']:
        field('performance').select_option('light')
        page.locator(selector).click()
        assert read() == balanced
        page.locator('#cc-undo').click()
        assert read() == light
        page.locator('#cc-redo').click()
        assert read() == balanced
    field('performance').select_option('light')
    page.locator('.cc-row:has([name=motionRate]) .cc-reset').click()
    assert read() == light | dict(performance='custom', motionRate='auto')
    field('performance').select_option('light')
    open_section(page, 'effects')
    page.locator('[data-cc-reset-section=effects]').click()
    expect(field('performance')).to_have_value('custom')
    open_section(page, 'performance')
    for preset,choice in [('maximum','full'), ('light','15'), ('balanced','auto')]:
        field('performance').select_option(preset)
        expect(rate).to_have_value(choice)
        assert read()['animated']==read()['loginMotion']==(preset!='light')
        for target in [root, page.locator('#crimson-core-settings'), page.locator('#crimson-core-sample'),
                       page.locator('#cc-background-renderer')]:
            expect(target).to_have_attribute('data-crimson-core-motion-rate',choice)
    timeout = field('idleMotion')
    expect(timeout).to_have_value('60')
    assert timeout.locator('option').evaluate_all('opts=>opts.map(o=>o.value)') == ['30','60','300','900','off']
    timeout.select_option('300')
    for target in [root, page.locator('#crimson-core-settings'), page.locator('#crimson-core-sample')]:
        expect(target).to_have_attribute('data-crimson-core-idle-motion','300')
    expect(field('performance')).to_have_value('balanced')
    open_section(page, 'profiles')
    # Presets and profiles own only the preferences used by the incoming
    # look. Changing to a built-in palette must leave the custom slots intact.
    personal = dict(custom='#04ad9d', deviceFont='Private Family')
    apply = lambda patch: page.locator('#crimson-core-settings').evaluate(
        '(el, patch) => el.crimsonCoreEditor.apply(patch)', patch)
    apply(personal)
    page.locator('[data-preset=cobalt]').click()
    assert read()['surface']=='glass'
    assert personal.items() <= read().items()
    open_section(page, 'performance')
    rate.select_option('30')
    expect(field('performance')).to_have_value('custom')
    open_section(page, 'effects')
    field('particles').uncheck()
    expect(rate).to_have_value('30')
    field('particles').check()
    open_section(page, 'profiles')
    # A bad device name must never persist inside a hidden profile draft.
    open_section(page,'typography')
    field('deviceFont').fill('Arial, Helvetica')
    open_section(page,'profiles')
    page.locator('#cc-name').fill('Rejected look')
    page.locator('#cc-capture').click()
    expect(field('deviceFont')).to_be_visible()
    assert read()['profiles'] == '[]'
    field('deviceFont').fill(personal['deviceFont'])
    open_section(page,'profiles')
    page.locator('#cc-name').fill('Blue server')
    # The input serves three actions. Enter must not save server-wide changes.
    page.evaluate("""() => {
      window.profileSubmits = 0;
      document.addEventListener('submit', () => window.profileSubmits++, true);
    }""")
    page.locator('#cc-name').press('Enter')
    assert page.evaluate('window.profileSubmits') == 0
    expect(page.locator('#cc-name')).to_have_value('Blue server')
    assert read()['profiles'] == '[]' and json.loads(config.read_text()) == defaults
    page.locator('#cc-capture').click()
    page.locator('#cc-saved button:text-is("Copy")').click()
    expect(page.locator('#cc-saved .cc-tools')).to_have_count(2)
    page.locator('#cc-name').fill('Evening')
    page.locator('#cc-saved button:text-is("Rename")').last.click()
    page.locator('[data-preset=emerald]').click()
    open_section(page, 'performance')
    rate.select_option('15')
    open_section(page, 'profiles')
    page.locator('#cc-saved button:text-is("Update")').last.click()
    page.locator('#cc-saved button:text-is("Blue server")').click()
    submit(page,'save')
    assert read()==json.loads(config.read_text())
    saved=read()
    assert personal.items() <= saved.items()
    assert all(not personal.keys() & profile['values'].keys() for profile in json.loads(saved['profiles']))
    assert saved['motionRate']=='30' and saved['performance']=='custom'
    expect(root).to_have_attribute('data-crimson-core-motion-rate','30')
    assert saved['idleMotion']=='300'
    expect(root).to_have_attribute('data-crimson-core-idle-motion','300')
    assert saved['palette']=='cobalt' and len(json.loads(saved['profiles']))==2
    assert json.loads(saved['profiles'])[1]['values']['palette']=='emerald'
    expect(page.locator('[data-cc-section=profiles]')).to_be_visible()
    # Removing a scheduled look switches scheduling off programmatically.
    # A cleared hour must not leave the disabled controls impossible to save.
    field('schedule').select_option('time')
    page.locator('#cc-dayProfile').select_option(index=2)
    field('clockDay').clear()
    field('clockNight').fill('21:30')
    page.locator('#cc-saved button:text-is("Remove")').last.click()
    assert read()['schedule']=='off' and not read()['dayProfile']
    expect(field('clockDay')).to_be_disabled()
    assert read()['clockDay']==saved['clockDay'] and read()['clockNight']=='21:30'
    page.locator('#cc-undo').click()
    expect(field('clockDay')).to_be_enabled()
    page.locator('#cc-redo').click()
    assert read()['clockDay']==saved['clockDay'] and read()['schedule']=='off'
    page.locator('button[type=reset]').click()
    expect(page.locator('#cc-saved .cc-tools')).to_have_count(2)
    import_file(dict(name='unsafe.json',mimeType='application/json',
        buffer=b'{"format":"crimson-core","version":1,"values":{"enabled":false}}'))
    expect(page.locator('#cc-profile-message')).to_contain_text('Invalid')
    assert read()==saved
    import_file(dict(name='overrides.json',mimeType='application/json',
        buffer=b'{"format":"crimson-core","version":1,"values":{"performance":"light","motionRate":"30","loginMotion":true,"deviceFont":"Unrelated","custom":"#abcdef"}}'))
    expect(page.locator('#cc-profile-message')).to_contain_text('Imported')
    assert personal.items() <= read().items()
    assert read()['performance']=='custom' and read()['motionRate']=='30' and read()['loginMotion']
    import_file(dict(name='legacy.json',mimeType='application/json',
        buffer=b'{"format":"crimson-core","version":1,"values":{"performance":"maximum"}}'))
    expect(rate).to_have_value('full')
    open_section(page, 'performance')
    rate.select_option('auto')
    open_section(page, 'profiles')
    page.locator('#cc-name').fill('Adaptive custom')
    page.locator('#cc-capture').click()
    assert json.loads(read()['profiles'])[-1]['values']['motionRate']=='auto'
    page.locator('button[type=reset]').click()
    assert read()==saved
    if engine=='chromium':
        with page.expect_download() as download:
            page.locator('#cc-export').click()
        exported=json.loads(download.value.path().read_text())
        assert exported['values']['palette']=='cobalt' and 'enabled' not in exported['values']
        assert not personal.keys() & exported['values'].keys()
        assert 'idleMotion' not in exported['values']
        assert exported['values']['motionRate']=='30'
        page.locator('[data-preset=rose]').click()
        import_file(download.value.path())
        expect(page.locator('#cc-profile-message')).to_contain_text('Imported')
        assert read()==saved
        # A secondary role alone can activate the device font.
        apply(dict(heading='device', palette='custom'))
        with page.expect_download() as active:
            page.locator('#cc-export').click()
        assert personal.items() <= json.loads(active.value.path().read_text())['values'].items()
        page.locator('button[type=reset]').click()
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
    timeout.select_option('off')
    field('performance').select_option('light')
    expect(timeout).to_have_value('off')
    expect(root).to_have_attribute('data-crimson-core-idle-motion','off')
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
    expect(root).to_have_attribute('data-crimson-core-motion-rate','15')
    page.emulate_media(color_scheme='light')
    expect(root).to_have_attribute('data-crimson-core','cobalt')
    expect(root).to_have_attribute('data-crimson-core-motion-rate','30')
    if engine=='chromium':
        from datetime import datetime,timezone
        fixed = int(datetime(2026,10,30,17,59,55,tzinfo=timezone.utc).timestamp()*1000)
        def server_clock(route):
            reply=route.fetch()
            body=replace_server_clock(reply.text(),fixed)
            route.fulfill(response=reply,body=body)
        page.route('**/Dashboard',server_clock)
        cfg=defaults|dict(schedule='time',clockDay='07:00',clockNight='18:00',
                          profiles=saved['profiles'],dayProfile=b['id'])
        config.write_text(json.dumps(cfg))
        page.clock.install()
        page.goto(origin+'/Dashboard')
        expect(root).to_have_attribute('data-crimson-core','emerald')
        expect(root).to_have_attribute('data-crimson-core-motion-rate','15')
        page.evaluate("""() => {
            window.profileEvents=0;
            document.addEventListener('crimson-core:appearance', () => window.profileEvents++);
        }""")
        page.clock.fast_forward(7100)
        expect(root).to_have_attribute('data-crimson-core','crimson')
        expect(root).to_have_attribute('data-crimson-core-motion-rate','auto')
        expect(root).to_have_attribute('data-crimson-core-art','tower')
        page.clock.fast_forward(61000)
        assert page.evaluate('window.profileEvents') == 1
        # Cross the same boundary in a hidden tab. Neither the palette nor
        # the CSS artwork should change until the tab becomes visible again.
        page.reload()
        expect(root).to_have_attribute('data-crimson-core','emerald')
        page.evaluate("""() => {
            window.profileEvents=0;
            document.addEventListener('crimson-core:appearance', () => window.profileEvents++);
            Object.defineProperty(document,'hidden',{value:true,configurable:true});
            document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page.clock.fast_forward(7100)
        expect(root).to_have_attribute('data-crimson-core','emerald')
        assert page.evaluate('window.profileEvents') == 0
        page.evaluate("delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))")
        expect(root).to_have_attribute('data-crimson-core','crimson')
        assert page.evaluate('window.profileEvents') == 1
        page.clock.fast_forward(13 * 3600000)
        expect(root).to_have_attribute('data-crimson-core','emerald')
        assert page.evaluate('window.profileEvents') == 2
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
                if engine == 'chromium':
                    with host() as (origin,tmp):
                        check_dependencies(browser,origin,tmp)
                with host() as (origin,tmp):
                    check_backgrounds(browser,origin,tmp)
                    check_art_galleries(browser,origin,tmp)
                    check_store_gallery(browser,origin,tmp)
                    run(browser,engine,origin,tmp)
            finally:
                browser.close()
