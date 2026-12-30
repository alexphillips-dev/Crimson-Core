"""Rendered settings checks on the installed fixture and the self-contained demo."""
import json

from playwright.sync_api import expect


WIDTHS = (320, 390, 768, 1024, 1366, 1536, 1920, 2560, 3440)


def check_shortcuts(page):
    from browser import open_section

    tabs = page.locator('[data-cc-go]').evaluate_all('els=>els.map(el=>el.dataset.ccGo)')
    links = page.locator('.cc-shortcuts button')
    targets = links.evaluate_all('els=>els.map(el=>el.dataset.ccLink)')
    assert sorted(targets) == sorted(key for key in tabs if key != 'overview')
    page.set_viewport_size(dict(width=1920, height=918))
    open_section(page, 'overview')
    search = page.locator('.cc-search input')
    search.fill('rotation')
    expect(page.locator('[data-cc-go=overview]')).to_be_hidden()
    expect(page.locator('[data-cc-section=header]')).to_be_visible()
    search.clear()
    form = page.locator('#crimson-core-settings')
    form.evaluate('f=>f.crimsonCoreEditor.apply({compact:!f.crimsonCoreEditor.read().compact})')
    draft = form.evaluate('f=>f.crimsonCoreEditor.read()')
    for key in targets:
        open_section(page, 'overview')
        link = page.locator('[data-cc-link='+key+']')
        expect(link).to_have_attribute('aria-controls', 'cc-section-'+key)
        if key == 'header':
            link.press('Enter')
        else:
            link.click()
        expect(page.locator('[role=tabpanel]:visible')).to_have_id('cc-section-'+key)
        expect(page.locator('#cc-label-'+key)).to_be_focused()
        expect(page.locator('#cc-jump')).to_have_value(key)
    page.set_viewport_size(dict(width=320, height=568))
    # Unraid's overflow container can scroll the sticky picker out of view.
    for overflow in ['visible', 'auto']:
        page.locator('.content').first.evaluate('(el, value)=>el.style.overflow=value', overflow)
        open_section(page, 'overview')
        page.locator('[data-cc-link=advanced]').click()
        title = page.locator('#cc-label-advanced')
        expect(title).to_be_in_viewport()
        assert title.bounding_box()['y'] >= page.locator('.cc-navigation').evaluate('el=>el.getBoundingClientRect().bottom')
    page.locator('.content').first.evaluate("el=>el.style.removeProperty('overflow')")
    assert form.evaluate('f=>f.crimsonCoreEditor.read()') == draft


def check_layout(page):
    from browser import FONTS, MORE_FONTS

    panel = page.locator('#crimson-core-settings')
    # Reproduce the native button rule even in the offline fixture.
    page.add_style_tag(content='button[data-compare-list] { white-space: nowrap; padding-inline: 15px; }')
    for width in WIDTHS:
        page.set_viewport_size(dict(width=width, height=900))
        issues = panel.evaluate("""async (form, fonts) => {
          const editor = form.crimsonCoreEditor;
          const issues = [];
          const check = (node, context) => {
            if (node.clientWidth && node.scrollWidth > node.clientWidth + 1)
              issues.push([context,node.id || node.className || node.tagName, node.scrollWidth-node.clientWidth]);
          };
          // Open nested controls and check for local clipping as well as page overflow.
          for (const tab of form.querySelectorAll('[data-cc-go]')) {
            const key = tab.dataset.ccGo;
            editor.goTo(key);
            const section = form.querySelector('[data-cc-section="'+key+'"]');
            for (const detail of section.querySelectorAll('details')) detail.open = true;
            check(document.documentElement, key);
            for (const node of form.querySelectorAll('.cc-navigation,.cc-editor,.cc-monitor,.cc-row,.cc-tools,button,label,section,fieldset'))
              check(node,key);
          }
          editor.goTo('typography');
          const view = form.querySelector('#cc-view');
          view.value = 'Dashboard';
          view.dispatchEvent(new Event('change'));
          const proof = form.querySelector('.cc-type-proof');
          const sample = form.querySelector('#crimson-core-sample');
          for (const font of fonts) {
            editor.apply({font, heading:'inherit', numbers:'inherit', code:font, size:'larger', weight:'bold'});
            const style = getComputedStyle(proof);
            const family = style.fontFamily;
            const faces = await document.fonts.load('18px ' + family);
            if (/^"(CC |Crimson Core )/.test(family) && !faces.length) issues.push([font,'missing font',family]);
            if (style.fontSize !== '18px' || style.fontWeight !== '700' ||
                getComputedStyle(sample).fontFamily !== family) issues.push([font,'preview mismatch']);
            for (const node of [proof, ...proof.children, ...sample.children]) check(node,font);
          }
          return issues;
        }""", MORE_FONTS + FONTS)
        assert not issues, (width, issues[:5])


def check_contrast(page, name):
    ratios = page.evaluate(r"""() => {
      const rgb = color => color.match(/\d+/g).slice(0,3).map(Number);
      function luminance(color) {
        return rgb(color).reduce((sum,n,i) => {
          const s = n / 255;
          return sum + [.2126,.7152,.0722][i] * (s <= .04045 ? s/12.92 : ((s+.055)/1.055)**2.4);
        },0);
      }
      const ratios = {};
      for (const selector of ['#crimson-core-settings','#crimson-core-state','.cc-swatches small',
           '#crimson-core-feedback','#cc-section-overview .cc-heading a','.crimson-core-ok','.crimson-core-check',
           '[data-cc-go][aria-selected=true]','#crimson-core-settings button[value=save]']) {
        let node = document.querySelector(selector);
        const foreground = luminance(getComputedStyle(node).color);
        while (getComputedStyle(node).backgroundColor === 'rgba(0, 0, 0, 0)') node = node.parentElement;
        const background = luminance(getComputedStyle(node).backgroundColor);
        ratios[selector] = (Math.max(foreground,background)+.05)/(Math.min(foreground,background)+.05);
      }
      return ratios;
    }""")
    assert min(ratios.values()) >= 4.5, (name, {key:v for key,v in ratios.items() if v < 4.5})


def check_colors(page):
    from browser import PALETTE_OPTIONS

    form = page.locator('#crimson-core-settings')
    for name in PALETTE_OPTIONS:
        form.evaluate("(node,palette)=>node.crimsonCoreEditor.apply({palette,custom:'#000002'})", name)
        expect(form).to_have_attribute('data-crimson-core', name)
        check_contrast(page, name)

    dates = ['2026-' + day for day in (
        '01-01','01-19','02-14','02-16','03-17','04-05','05-10','05-25','06-19','06-21',
        '07-04','09-07','10-12','10-31','11-11','11-26','12-24','12-25','12-31')]
    dates += ['2022-06-19','2026-07-01','2026-01-26']
    from browser import ROOT
    expected = {row['id'] for row in json.loads((ROOT/'calendars/core.json').read_text('utf8'))} | {'joint'}
    page.evaluate("data=>Object.assign(window.ccCalendars,data)", {
        region:json.loads((ROOT/f'src/calendars/{region}.json').read_text('utf8')) for region in ('us','au','ca')})
    seen = set()
    for date in dates:
        region = {'2026-07-01':'ca','2026-01-26':'au'}.get(date, 'us')
        page.clock.set_fixed_time(date + 'T12:00:00Z')
        form.evaluate("""(form,region)=>{
          form.crimsonCoreEditor.apply({holidays:true,region});
          window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));
        }""", region)
        # The first date can require the on-demand panorama bundle.
        page.wait_for_function("() => !!window.ccPanorama")
        name = form.get_attribute('data-crimson-core')
        assert name.startswith('holiday-'), (date, name)
        seen.add(name.removeprefix('holiday-'))
        check_contrast(page, name)
    assert seen == expected, (seen ^ expected)


def check_dependencies(page):
    from browser import ROOT, open_section

    form = page.locator('#crimson-core-settings')
    open_section(page, 'effects')
    page.get_by_text('Artwork and effects', exact=True).click()
    for section, parent, child, active, inactive in [
        ('effects','glow','strength',True,False),
        ('effects','animated','speed',True,False),
        ('background','ambient','ambientOpacity','grid','off'),
        ('background','ambient','ambientMotion','dust','grid'),
        ('header','rotation','rotateLogin','hour','session'),
        ('header','art','presentation','tower','none'),
        ('integrations','integration','apps',True,False),
        ('login','login','loginArt',True,False),
    ]:
        open_section(page, section)
        field = form.locator(f'[name={child}]')
        value = field.input_value()
        apply = '(form,patch)=>form.crimsonCoreEditor.apply(patch)'
        form.evaluate(apply, {parent:inactive})
        expect(field).to_be_disabled()
        if child == 'loginArt':
            # An independent profile/device refresh must respect the login toggle.
            page.evaluate("document.dispatchEvent(new Event('crimson-core:appearance'))")
            expect(field).to_be_disabled()
        expect(page.locator('#' + field.get_attribute('aria-describedby'))).to_be_visible()
        form.evaluate(apply, {parent:active})
        expect(field).to_be_enabled()
        assert field.input_value() == value
    open_section(page, 'header')
    upload = form.locator('.cc-upload[data-slot=header]')
    upload.locator('summary').click()
    upload.locator('input[type=file]').set_input_files(ROOT/'src/crimson-core.png')
    pending = []
    page.route('**/save.php', lambda route: pending.append(route))
    with page.expect_request('**/save.php'):
        upload.locator('[data-upload]').click()
    expect(form.locator('[value=save]')).to_be_disabled()
    expect(form.locator('[type=reset]')).to_be_disabled()
    form.evaluate('form => form.requestSubmit()')
    expect(form.locator('#crimson-core-feedback')).to_contain_text('Updating image')
    pending.pop().fulfill(status=422, json={'ok':False,'message':'Test image rejected'})
    status = upload.locator('[role=status]')
    expect(status).to_have_text('Test image rejected')
    expect(form.locator('[value=save]')).to_be_enabled()
    expect(form.locator('[type=reset]')).to_be_enabled()
    assert not pending
    # Keep real fetch and AbortController behavior. Trigger only the upload
    # deadline without advancing all of the other clocks in the editor.
    page.evaluate("""() => {
      const schedule = window.setTimeout;
      window.setTimeout = (fn, ms, ...args) => {
        if (ms === 30000) window.uploadDeadline = fn;
        return schedule(fn, ms, ...args);
      };
    }""")
    def start(action='upload'):
        with page.expect_request('**/save.php'):
            upload.locator(f'[data-{action}]').click()
        expect(form.locator('[value=restore]')).to_be_disabled()
        return pending.pop()
    for method in ['cancel', 'timeout', 'invalid']:
        route = start()
        if method == 'invalid':
            route.fulfill(json={'ok':True, 'message':'Uploaded', 'imageRevision':'invalid'})
        else:
            if method == 'cancel':
                upload.get_by_role('button', name='Cancel upload').click()
            else:
                page.evaluate('window.uploadDeadline()')
            expect(status).to_contain_text('unconfirmed')
            route.abort()
        expect(status).to_contain_text('unconfirmed')
        expect(upload.locator('[data-clear]')).to_be_disabled()
        expect(form.locator('[name=art]')).to_have_value('tower')
        for button in ['[value=save]', '[type=reset]', '[value=restore]']:
            expect(form.locator(button)).to_be_enabled()
    rev = '1'*64
    start().fulfill(json={'ok':True, 'message':'Uploaded', 'imageRevision':rev})
    expect(form.locator('[name=art]')).to_have_value('upload')
    for revision in [rev, '']:
        remove = start('clear')
        assert rev.encode() in remove.request.post_data_buffer
        remove.fulfill(json={'ok':True, 'message':'Removed', 'imageRevision':revision})
        if revision:
            expect(status).to_contain_text('unconfirmed')
            expect(form.locator('[name=art]')).to_have_value('upload')
    expect(form.locator('[name=art]')).to_have_value('tower')
    expect(upload.locator('[data-clear]')).to_be_disabled()


def check_offline_actions(page):
    from browser import ROOT, open_section

    compare = page.locator('#cc-compare')
    compare.click()
    search = page.locator('.cc-search input')
    search.fill('rotation')
    search.press('Escape')
    expect(search).to_have_value('')
    expect(compare).to_have_attribute('aria-pressed', 'true')
    page.keyboard.press('Escape')
    expect(compare).to_have_attribute('aria-pressed', 'false')
    compare.click()
    page.locator('[value=restore]').click()
    expect(page.locator('#dashboard')).to_be_visible()
    expect(page.locator('html[data-crimson-core]')).to_have_count(0)
    expect(page.locator('#crimson-core-state')).to_have_text('Native preview')
    page.evaluate("location.hash='settings'")
    page.locator('#crimson-core-settings [type=reset]').click()
    expect(page.locator('html[data-crimson-core]')).to_have_count(1)
    page.evaluate("""() => {
      window.blockedImages = [];
      document.addEventListener('securitypolicyviolation', e => {
        if (e.violatedDirective === 'img-src') window.blockedImages.push(e.blockedURI);
      });
    }""")
    for slot,field,default in [('header','art','tower'), ('login','loginArt','tower'), ('background','ambient','off')]:
        open_section(page, slot)
        group = page.locator(f'.cc-upload[data-slot={slot}]')
        expect(group).to_have_js_property('open', slot == 'background')
        if slot != 'background':
            group.locator('summary').click()
        group.locator('input').set_input_files(ROOT/'src/crimson-core.png')
        group.locator('[data-upload]').click()
        expect(page.locator(f'[name={field}]')).to_have_value('upload')
        assert page.evaluate("""async slot => {
          const image = new Image();
          const property = slot === 'background' ? '--cc-background-upload' : '--cc-upload';
          image.src = slot === 'login' ? document.getElementById('crimson-core-settings').ccLoginUrl :
            document.documentElement.style.getPropertyValue(property).slice(5,-2);
          await image.decode();
          return image.naturalWidth > 0;
        }""", slot)
        group.locator('[data-clear]').click()
        expect(page.locator(f'[name={field}]')).to_have_value(default)
    assert not page.evaluate('window.blockedImages')


def check_editor_matrix(browser, origin, tmp):
    from browser import ROOT, SETTINGS, fresh_defaults

    config = tmp/'config/settings.json'
    saved = config.read_bytes()
    page = browser.new_page(reduced_motion='reduce', timezone_id='UTC')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    try:
        config.write_text(json.dumps(fresh_defaults()))
        page.goto(origin + SETTINGS)
        check_dependencies(page)
        page.reload()
        check_shortcuts(page)
        check_layout(page)
        page.goto((ROOT/'Crimson-Core-Preview.html').as_uri() + '#settings')
        expect(page.locator('#crimson-core-settings')).to_be_visible()
        check_offline_actions(page)
        page.reload()
        check_colors(page)
        assert not errors, errors
    finally:
        page.close()
        config.write_bytes(saved)
    print('PASS  Editor dependencies, upload interlock, nine widths, 15 typefaces and palette contrast')
