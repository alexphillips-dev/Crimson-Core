"""Native control paint, keyboard operation and third-party boundaries."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

SRC = Path(__file__).resolve().parents[1] / 'src'
HOST = """<!doctype html>
<html class="Theme--nav-top Theme--black" data-crimson-core="crimson"><body>
<form><input type="text" placeholder="Name" required>
<select><option>One</option><option>Two</option></select>
<input type="checkbox"><input type="radio">
<input type="submit" value="Apply"><input type="button" class="remove" value="Remove">
<input type="button" disabled value="Cancel"></form>
<div class="switch-button-background" style="width:25px;height:11px">
<div class="switch-button-button" style="left:12px"></div></div>
<div class="ca-switch-button-background"></div>
<div class="unapi"><button class="danger" style="--button-border:0">Native</button></div>
<div class="tooltipster-sidetip"><div class="tooltipster-box">
<div class="tooltipster-content">LongTranslatedTooltip</div></div></div>
<div class="ui-dialog"><div class="ui-dialog-titlebar">Title</div></div>
<div class="upgrade_notice done">Success</div><div class="upgrade_notice alert">Failure</div>
<ul class="dropdown-context"><li><a href="#open">Open</a></li>
<li class="disabled"><a href="#skip">Skip</a></li></ul>
<textarea style="height:3rem;overflow:scroll"></textarea>
<span id="probe"></span></body></html>"""


def run(browser):
    page = browser.new_page(viewport=dict(width=1060, height=760))
    try:
        page.set_content(HOST)
        if os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
            for name in ('default-color-palette', 'default-base', 'default-dynamix', 'black'):
                page.add_style_tag(path=Path(os.environ['CRIMSON_CORE_NATIVE_CSS']) / (name + '.css'))
        if os.environ.get('CRIMSON_CORE_WEBGUI_PLUGINS'):
            switch = Path(os.environ['CRIMSON_CORE_WEBGUI_PLUGINS']) / 'dynamix/styles/jquery.switchbutton.css'
            if switch.is_file():
                page.add_style_tag(path=switch)
        for name in ('tokens', 'theme', 'views'):
            page.add_style_tag(path=SRC / (name + '.css'))
        page.evaluate("""() => {
          window.css = (q, prop, pseudo) => getComputedStyle(document.querySelector(q),pseudo)[prop];
          window.ink = key => {
            document.querySelector('#probe').style.color='var(--crimson-core-'+key+')';
            return css('#probe','color');
          };
        }""")
        for palette in ('crimson', 'violet'):
            page.evaluate("p=>document.documentElement.dataset.crimsonCore=p", palette)
            field = page.locator('[type=text]')
            field.focus()
            assert page.evaluate("""() => css('input','borderBottomColor')===ink('soft') &&
              css('input','color','::placeholder')===ink('muted')""")
            field.evaluate("el=>el.setAttribute('aria-invalid','true')")
            assert page.evaluate("css('input','borderBottomColor')===ink('danger')")
            field.evaluate("el=>el.removeAttribute('aria-invalid')")
            page.keyboard.press('Tab')
            assert page.evaluate("css('select','outlineStyle')==='solid' && css('select','borderBottomColor')===ink('soft')")
            page.keyboard.press('ArrowDown')
            expect(page.locator('select')).to_have_value('Two')
            page.keyboard.press('Tab')
            page.keyboard.press('Space')
            expect(page.locator('[type=checkbox]')).to_be_checked()
            page.keyboard.press('Space')
            checks = page.evaluate("""() => {
              const track = document.querySelector('.switch-button-background');
              track.classList.remove('checked');
              const off = getComputedStyle(track).backgroundColor;
              track.classList.add('checked');
              return {
                toggles: off===ink('raised') && getComputedStyle(track).backgroundColor===ink('soft') &&
                  getComputedStyle(track).width==='25px' && css('.switch-button-button','left')==='12px',
                external: css('.ca-switch-button-background','backgroundColor')!==ink('raised') &&
                  css('.unapi button','color')!==ink('danger'),
                choices: ['checkbox','radio'].every(t=>css('[type='+t+']','accentColor')===ink('soft')),
                buttons: css('[type=submit]','backgroundImage')!=='none' && css('.remove','color')===ink('danger') &&
                  css(':disabled','borderBottomStyle')==='dashed',
                tooltip: css('.tooltipster-content','overflowWrap')==='anywhere',
                title: css('.ui-dialog-titlebar','boxShadow').includes('inset'),
                notice: css('.done','backgroundColor')!==css('.alert','backgroundColor')
              };
            }""")
            assert all(checks.values()), checks
        page.locator('[type=submit]').click()
        expect(page.locator('input:user-invalid')).to_be_focused()
        assert page.evaluate("css('input:user-invalid','borderBottomColor')===ink('danger')")
        for link, enabled in (('open', True), ('skip', False)):
            page.locator(f'[href="#{link}"]').focus()
            assert page.evaluate("css('a:focus','boxShadow').includes('inset')") == enabled
        page.locator('textarea').hover()
        assert page.evaluate("css('textarea','scrollbarColor').startsWith(ink('soft'))")
        page.emulate_media(forced_colors='active')
        assert page.evaluate("css('textarea','scrollbarColor')==='auto'")
    finally:
        page.close()
    print('PASS  Native control states, legacy switches, tooltips, menus and notifications')


if __name__ == '__main__':
    with sync_playwright() as pw:
        run(pw.chromium.launch())
