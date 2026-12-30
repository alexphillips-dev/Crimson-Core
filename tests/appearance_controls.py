"""Test browser-local overrides, font selection, recovery and native geometry."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from browser import ROOT, SETTINGS, fresh_defaults, host, open_section, submit
from sidebar import MENU_PAGE, install_menu


def settings(browser, origin, tmp):
    cfg = tmp / 'config/settings.json'
    cfg.parent.mkdir(exist_ok=True)
    cfg.write_text(json.dumps(fresh_defaults() | dict(holidays=False)))
    initial = cfg.read_bytes()
    context = browser.new_context(color_scheme='dark', viewport=dict(width=1440,height=900))
    page = context.new_page()
    page.set_default_timeout(6000)
    errors, remote = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda r: remote.append(r.url) if r.url.startswith('http') and not r.url.startswith(origin + '/') else None)
    page.route(MENU_PAGE, install_menu)
    peer = page.context.new_page()
    peer.route(MENU_PAGE, install_menu)
    peer.goto(origin + '/Dashboard')
    expect(peer.locator('script[src*="/light.js"]')).to_have_count(0)
    page.goto(origin + SETTINGS)
    open_section(page, 'colors')
    quick = page.locator('#cc-quick')
    mode = page.locator('#cc-quick-mode select')
    expect(mode).to_have_count(0)
    quick.check()
    expect(mode).to_have_value('saved')
    mode.select_option('light')
    root = page.locator('html')
    expect(root).to_have_attribute('data-crimson-core-light', 'on')
    expect(page.locator('button[value=save]')).to_be_disabled()
    peer_mode = peer.locator('#cc-quick-mode select')
    peer.bring_to_front()
    expect(peer_mode).to_have_value('light')
    expect(peer.locator('html')).to_have_attribute('data-crimson-core-light','on')
    peer_mode.select_option('dark')
    page.bring_to_front()
    expect(mode).to_have_value('dark')
    expect(root).not_to_have_attribute('data-crimson-core-light','on')
    named = page.locator('#cc-palette-label')
    bands = """el=>['border','accent','soft'].map(k=>getComputedStyle(el.parentElement)
        .getPropertyValue('--crimson-core-'+k).trim())"""
    defaults = json.loads(initial)
    expected = [defaults['palette'+k] for k in ('Border','Accent','Soft')]
    assert named.evaluate(bands) == expected
    mode.select_option('light')
    assert named.evaluate(bands) == expected
    mode.select_option('dark')
    assert named.evaluate(bands) == expected
    mode.select_option('light')
    page.locator('#cc-compare').click()
    expect(mode).to_have_count(0)
    page.locator('#cc-compare').click()
    expect(mode).to_have_value('light')
    page.goto(origin + SETTINGS + '?crimson-core=off')
    expect(page.locator('#crimson-core-settings')).to_be_visible()
    expect(page.locator('html[data-crimson-core],#cc-quick-mode')).to_have_count(0)
    cfg.write_text(json.dumps(fresh_defaults() | dict(enabled=False)))
    page.goto(origin + SETTINGS)
    expect(page.locator('#crimson-core-settings')).to_be_visible()
    expect(page.locator('html[data-crimson-core],#cc-quick-mode')).to_have_count(0)
    cfg.write_bytes(initial)
    page.goto(origin + '/Dashboard')
    expect(root).to_have_attribute('data-crimson-core-light', 'on')
    mode.select_option('system')
    expect(root).not_to_have_attribute('data-crimson-core-light', 'on')
    page.emulate_media(color_scheme='light')
    expect(root).to_have_attribute('data-crimson-core-light', 'on')
    mode.select_option('saved')
    expect(root).not_to_have_attribute('data-crimson-core-light', 'on')
    assert cfg.read_bytes() == initial
    # The host controls titles. No new heading, summary or server statistics.
    expect(page.locator('#displaybox > :is(header,h1,h2,.title), #displaybox > .content > :is(header,h1,h2,.title)')).to_have_count(0)
    expect(page.locator('.tp-heading,.tp-summary,.cc-summary,#cc-dashboard-summary')).to_have_count(0)
    page.goto(origin + SETTINGS)
    open_section(page, 'colors')
    quick.uncheck()
    expect(mode).to_have_count(0)
    peer.bring_to_front()
    expect(peer_mode).to_have_count(0)
    peer.close()
    page.bring_to_front()
    open_section(page, 'typography')
    family = page.locator('[name=deviceFont]')
    family.fill('Missing Family 8263')
    page.locator('[name=font]').select_option('device')
    expect(page.locator('#cc-device-note')).to_contain_text('fallback')
    sample = page.locator('#crimson-core-sample')
    assert 'Missing Family 8263' in sample.evaluate('el => getComputedStyle(el).fontFamily')
    page.locator('.cc-row:has(select[name=font]) .cc-gallery-button').click()
    preview = page.locator('dialog button').filter(has_text='Device font').locator('span').first
    assert 'Missing Family 8263' in preview.evaluate('el => getComputedStyle(el).fontFamily')
    page.keyboard.press('Escape')
    submit(page,'save')
    saved = json.loads(cfg.read_text())
    assert saved['deviceFont'] == 'Missing Family 8263' and saved['font'] == 'device'
    assert saved['scheme'] == 'dark'
    open_section(page, 'advanced')
    page.locator('#cc-issue summary').click()
    page.locator('[data-report-action=preview]').click()
    content = page.locator('#cc-issue pre')
    expect(content).to_be_visible()
    assert 'Missing Family' not in content.text_content()
    assert json.loads(content.text_content())['settings']['font'] == 'device'
    links = page.locator('#cc-issue a').evaluate_all('items => items.map(a=>a.href)')
    templates = {f.name for f in (ROOT/'.github/ISSUE_TEMPLATE').glob('*.yml') if f.name != 'config.yml'}
    assert {urlsplit(link).query for link in links} == {'template='+name for name in templates}
    assert all(link.startswith('https://github.com/alexphillips-dev/Crimson-Core/issues/new?template=') for link in links)
    page.goto(origin + '/Dashboard?crimson-core=off')
    expect(page.locator('html[data-crimson-core],#cc-quick-mode')).to_have_count(0)
    assert not errors and not remote, (errors,remote)
    context.close()


def editor_columns(browser, plugins):
    """Measure actual glyph positions against Ace's cursor columns with the host font loaded."""
    webgui = Path(plugins)/'dynamix'
    page = browser.new_page(viewport=dict(width=1280,height=640))
    page.route('**/*', lambda route: route.abort())
    page.route('**/webGui/styles/bitstream.woff*',
               lambda r: r.fulfill(path=webgui/'styles/bitstream.woff',content_type='font/woff'))
    page.route('http://fixture.test/Browse', lambda r: r.fulfill(content_type='text/html',body="""
        <html data-crimson-core="crimson"><body><div id="dfm_editor" style="width:1000px;height:400px">
        </div></body></html>"""))
    page.goto('http://fixture.test/Browse')
    for sheet in ('styles/default-fonts.css','styles/default-base.css','sheets/Browse.css'):
        page.add_style_tag(path=webgui/sheet)
    for sheet in ('tokens.css','theme.css','views.css'):
        page.add_style_tag(path=ROOT/'src'/sheet)
    page.add_script_tag(path=webgui/'javascript/ace/ace.js')
    drift = page.evaluate("""async () => {
        await document.fonts.load('13px bitstream');
        const editor = ace.edit('dfm_editor');
        editor.setOptions({fontFamily:'bitstream',fontSize:13,showPrintMargin:false});
        editor.session.setValue('WWW iii abc def === => 1234 fl ff '.repeat(3));
        await document.fonts.ready;
        editor.renderer.updateFontSize();
        editor.resize(true);
        await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
        const line = document.querySelector('#dfm_editor .ace_text-layer .ace_line');
        const origin = line.getBoundingClientRect().left;
        const nodes = document.createTreeWalker(line,NodeFilter.SHOW_TEXT);
        let node, column=0, worst=0;
        while ((node=nodes.nextNode())) {
          for(let i=0;i<node.length;i++,column++){
            const range = new Range();
            range.setStart(node,i);
            range.setEnd(node,i+1);
            const x=range.getBoundingClientRect().left-origin;
            worst=Math.max(worst, Math.abs(x-column*editor.renderer.characterWidth));
          }
        }
        return {column,worst};
    }""")
    assert drift['column'] >= 90 and drift['worst'] <= 1, drift
    print('PASS native Ace editor columns',drift)
    page.close()


def geometry(browser):
    page = browser.new_page()
    page.set_content("""<html data-crimson-core="crimson"><body>
      <style>.sweet-alert.nchan {display:flex;flex-direction:column;position:fixed;top:0;left:0;width:95vw;height:60rem}
      .nchan>p {flex:1 1 auto;min-height:0;overflow:auto}</style>
      <div class="sweet-alert nchan" data-has-confirm-button="true" data-has-cancel-button="false">
      <h2>Plugin</h2><div class="nchan-state nchan-done">Done</div><p>""" + 'log<br>'*300 + """</p>
      <div class="sa-button-container"><button class="confirm">Dismiss</button></div></div>
      <div id="dfm_editor" class="ace_editor" style="font-family:bitstream">iiiiiiii</div>
      <div id="other" class="ace_editor" style="font-family:custom">editor</div></body></html>""")
    for style in ('tokens','theme','views'):
        page.add_style_tag(path=ROOT/'src'/(style+'.css'))
    for width,height in [(390,700),(810,355),(360,540)]:
        page.set_viewport_size(dict(width=width,height=height))
        box = page.locator('.confirm').bounding_box()
        assert 0 <= box['y'] and box['y'] + box['height'] <= height, box
    assert 'monospace' in page.locator('#dfm_editor').evaluate('el=>getComputedStyle(el).fontFamily')
    expect(page.locator('#other')).to_have_css('font-family','custom')
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin,tmp):
        for engine in (pw.chromium, pw.firefox, pw.webkit):
            browser = engine.launch()
            settings(browser,origin,tmp)
            geometry(browser)
            if plugins := os.getenv('CRIMSON_CORE_WEBGUI_PLUGINS'):
                editor_columns(browser,plugins)
            browser.close()
            print('PASS',engine.name,'browser preferences, local typeface, private issue preview and dialog bounds')
