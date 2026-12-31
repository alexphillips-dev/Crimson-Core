"""Dashboard tile paint follows host status changes without creating markup."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

SRC = Path(__file__).resolve().parents[1] / 'src'

HOST = """<!doctype html><html class="Theme--black Theme--nav-top" data-crimson-core="crimson">
<style>html{font-size:10px}.tile-header{display:flex;justify-content:space-between}
.tile-header-right-controls{display:flex;gap:8px}table{width:100%}</style>
<table class="dashboard"><tbody class="sortable" id="array_list">
<tr><td><span class="tile-header">
<span class="tile-header-left"><div class="section"><h3 class="tile-header-main">Array</h3>Usage</div></span>
<span class="tile-header-right"><span class="tile-header-right-controls">
<a href="#settings"><i class="fa fa-cog control">⚙</i></a>
<i class="fa control openclose" onclick="document.querySelector('.updated').hidden=!document.querySelector('.updated').hidden">⌃</i>
</span></span></span></td></tr>
<tr class="updated"><td><span class="w26">Disk 1</span><span class="w18"><i class="orb grey-orb"></i>Standby</span></td></tr>
</tbody><tbody id="vm_view"><tr><td>Virtual machines</td></tr>
<tr class="updated"><td><span class="outer solid vms stopped">
<span class="inner">VM<br><i class="fa fa-square stopped red-text"></i><span class="state">Stopped</span></span>
</span></td></tr></tbody>
<tbody><tr><td>Interface</td></tr><tr><td><span class="head_info">Inbound: <span id="inbound">36 MB/s</span></span>
<i class="view4 red-text">Inbound</i></td></tr></tbody>
<tbody class="dashboard-sortable"><tr><td class="stopgap"></td></tr></tbody></table></html>"""


def run(browser):
    page = browser.new_page(viewport=dict(width=380, height=620))
    try:
        page.set_content(HOST)
        if os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
            for name in ('default-color-palette', 'default-base', 'default-dynamix', 'black'):
                page.add_style_tag(path=Path(os.environ['CRIMSON_CORE_NATIVE_CSS']) / (name + '.css'))
        if os.environ.get('CRIMSON_CORE_WEBGUI_PLUGINS'):
            sheet = Path(os.environ['CRIMSON_CORE_WEBGUI_PLUGINS']) / 'dynamix/sheets/DashStats.css'
            if sheet.is_file():
                page.add_style_tag(path=sheet)
        for name in ('tokens', 'theme', 'views', 'views-dashboard'):
            page.add_style_tag(path=SRC / (name + '.css'))
        page.evaluate("""() => {
          window.cfg = document.documentElement.dataset;
          window.css = (q,p) => getComputedStyle(document.querySelector(q))[p];
          window.accent = () => css('#array_list td','boxShadow');
          window.tone = q => getComputedStyle(document.querySelector(q)).getPropertyValue('--cc-widget-alert').trim();
          window.orb = document.querySelector('.orb');
        }""")
        assert page.evaluate("accent().includes('3px 0px') && css('.stopgap','boxShadow')==='none'")
        for side, xy in [('top', '0px 3px'), ('bottom', '0px -3px'), ('none', '0px 0px'), ('left', '3px 0px')]:
            page.evaluate("s=>cfg.crimsonCoreWidgetLine=s", side)
            assert page.evaluate("xy=>accent().includes(xy+' 0px 0px inset')", xy), side
        assert page.evaluate("""() => {
          const base = css('#array_list td','backgroundImage');
          if (Array.from(document.querySelectorAll('tbody')).some(t=>getComputedStyle(t).getPropertyValue('--cc-widget-alert'))) return false;
          orb.className='orb yellow-orb';
          const warm = tone('#array_list');
          if (!warm || base===css('#array_list td','backgroundImage')) return false;
          orb.insertAdjacentHTML('afterend','<i class="orb red-orb"></i>');
          if (!tone('#array_list') || warm===tone('#array_list')) return false;
          document.querySelector('#vm_view .inner').insertAdjacentHTML('beforeend','<i class="fa fa-warning orange-text"></i>');
          if (tone('#vm_view')!==warm) return false;
          cfg.crimsonCoreWidgetAlerts=false;
          if (tone('#vm_view') || tone('#array_list') || base!==css('#array_list td','backgroundImage')) return false;
          cfg.crimsonCoreWidgetAlerts=true;
          document.querySelector('.updated').replaceChildren();
          return !tone('#array_list') && tone('#vm_view')===warm;
        }""")
        assert page.evaluate("""css('#inbound','fontWeight')==='600' && css('.head_info','color')!==css('#inbound','color')
          && document.querySelector('#inbound').textContent==='36 MB/s' && css('.dashboard-sortable','outlineStyle')==='dashed'""")
        page.keyboard.press('Tab')
        assert page.evaluate("document.activeElement.matches('a:focus-visible')")
        focused = page.evaluate("css('.fa-cog','backgroundColor')")
        page.locator('.openclose').hover()
        assert page.evaluate("css('.openclose','backgroundColor')") == focused
        page.locator('.openclose').click()
        assert page.evaluate("document.querySelector('.updated').hidden")
        page.locator('.tile-header-main').hover()
        assert page.evaluate("css('.tile-header-main','cursor')!=='grab'")
        page.evaluate("document.querySelector('table').classList.add('ui-sortable')")
        assert page.evaluate("css('.tile-header-main','cursor')==='grab'")
        page.emulate_media(forced_colors='active')
        assert page.evaluate("!tone('#vm_view') && accent()==='none'")
    finally:
        page.close()
    print('PASS  Dashboard accent placement, updated warning states and native controls')


if __name__ == '__main__':
    with sync_playwright() as pw:
        run(pw.chromium.launch())
