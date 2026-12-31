"""Dashboard tile paint follows host status changes without creating markup."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

SRC = Path(__file__).resolve().parents[1] / 'src'

HOST = """<!doctype html><html class="Theme--black Theme--nav-top" data-crimson-core="crimson">
<style>html{font-size:10px}.tile-header{display:flex;justify-content:space-between}
.tile-header-left{display:flex;flex-wrap:wrap;gap:10px}.tile-header-right{flex-shrink:0}
.tile-header-right-controls{display:flex;gap:8px}table{width:100%;table-layout:fixed}</style>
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


# DashStats wraps the section and icon as a flex pair. IPMI supplies a plain
# title, two trailing breaks, and an optional sensor value inside the chart row.
def short_headers(page):
    page.evaluate("""() => {
      const table = document.querySelector('table.dashboard');
      const example = document.querySelector('#array_list tr');
      for (const [id,icon,html] of [
        ['devs_list','disc','<h3 class="tile-header-main">Unassigned</h3><span></span><br>'],
        ['tblIPMIDash','notifications','IPMI<br><span><i class="ups fa fa-line-chart">↗</i><span id="ipmi-temp"></span></span><br><br>']
      ]) {
        const section = table.createTBody();
        section.id = id;
        const row = example.cloneNode(true);
        row.querySelector('.tile-header-left').innerHTML =
          '<i class="icon-'+icon+' f32" style="width:32px;height:32px">◎</i><div class="section">'+html+'</div>';
        section.append(row);
        if (id === 'devs_list') section.append(document.querySelector('#array_list .updated').cloneNode(true));
      }
    }""")
    for width in (620, 270):
        page.set_viewport_size(dict(width=width, height=620))
        for tile in ('devs_list', 'tblIPMIDash'):
            metrics = page.locator('#'+tile+' td').first.evaluate("""el => {
              const rect = q => el.querySelector(q).getBoundingClientRect();
              const icon=rect('.f32'), label=rect('.section'), controls=rect('.tile-header-right');
              return [Math.abs((icon.top+icon.bottom-label.top-label.bottom)/2),
                      label.left-icon.right, controls.left-label.right, label.height,el.offsetHeight];
            }""")
            assert metrics[0] <= 1 and min(metrics[1:3]) >= 0 and metrics[3] <= 32 and metrics[4] <= 60, (tile,width,metrics)
    page.set_viewport_size(dict(width=380,height=620))
    assert page.evaluate("css('#devs_list .w18','backgroundColor')==='rgba(0, 0, 0, 0)'")
    reading = page.locator('#ipmi-temp')
    assert not page.locator('#tblIPMIDash .fa-line-chart').is_visible()
    reading.evaluate("el=>el.textContent='38 °C'")
    assert reading.is_visible() and page.locator('#tblIPMIDash .fa-line-chart').is_visible()
    assert page.locator('#tblIPMIDash .section').inner_text().startswith('IPMI')
    page.evaluate("cfg.crimsonCoreWidgeticons='false'")
    assert not page.locator('#devs_list .f32').is_visible()
    assert not page.locator('#tblIPMIDash .f32').is_visible()
    assert reading.is_visible()
    assert page.locator('#devs_list .control').first.is_visible()
    page.evaluate("delete cfg.crimsonCoreWidgeticons; document.querySelectorAll('#devs_list,#tblIPMIDash').forEach(el=>el.remove())")


def pool_alerts(page):
    # update_2 can report an active drive with a degraded or failed pool member.
    page.evaluate("""() => {
      const pool = document.querySelector('table.dashboard').createTBody();
      pool.id = 'pool_list0';
      pool.append(document.querySelector('#array_list tr').cloneNode(true));
      pool.insertAdjacentHTML('beforeend', '<tr class="updated"><td><span class="w26">Cache</span>'
        + '<span class="w18"><i class="orb green-orb"></i>active<br>'
        + '<span><i class="fa fa-circle orb grey-orb middle"></i>UNKNOWN</span></span>'
        + '<span class="w18"><span><i class="orb red-orb"></i></span></span></td></tr>');
    }""")
    member = page.locator('#pool_list0 .middle')
    primary = page.locator('#pool_list0 .w26 + .w18 > .orb')
    for drive, level, token in [('green','yellow','warning'), ('green','red','danger'),
                                ('red','yellow','danger'), ('yellow','red','danger'),
                                ('green','green',''), ('green','grey','')]:
        primary.evaluate("(e,v)=>e.className='orb '+v+'-orb'",drive)
        member.evaluate("(e,v)=>e.className='fa fa-circle orb '+v+'-orb middle'",level)
        assert page.evaluate("""token => tone('#pool_list0') === (token ?
          getComputedStyle(document.documentElement).getPropertyValue('--crimson-core-'+token).trim() : '')""", token),(drive,level)
    page.evaluate("""() => {
      document.querySelector('#pool_list0 .middle').classList.replace('grey-orb','red-orb');
      cfg.crimsonCoreWidgetAlerts=false;
    }""")
    assert page.evaluate("!tone('#pool_list0')")
    page.evaluate("delete cfg.crimsonCoreWidgetAlerts; document.querySelector('#pool_list0').remove()")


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
        short_headers(page)
        pool_alerts(page)
        for side, xy in [('top', '0px 3px'), ('bottom', '0px -3px'), ('none', '0px 0px'), ('left', '3px 0px')]:
            page.evaluate("s=>cfg.crimsonCoreWidgetLine=s", side)
            assert page.evaluate("xy=>accent().includes(xy+' 0px 0px inset')", xy), side
        assert page.evaluate("""() => {
          const base = css('#array_list td','backgroundColor');
          if (css('#array_list td','backgroundImage')!=='none') return false;
          if (Array.from(document.querySelectorAll('tbody')).some(t=>getComputedStyle(t).getPropertyValue('--cc-widget-alert'))) return false;
          orb.className='orb yellow-orb';
          const warm = tone('#array_list');
          if (!warm || base===css('#array_list td','backgroundColor') || css('#array_list td','backgroundImage')!=='none') return false;
          orb.insertAdjacentHTML('afterend','<i class="orb red-orb"></i>');
          if (!tone('#array_list') || warm===tone('#array_list')) return false;
          document.querySelector('#vm_view .inner').insertAdjacentHTML('beforeend','<i class="fa fa-warning orange-text"></i>');
          if (tone('#vm_view')!==warm) return false;
          cfg.crimsonCoreWidgetAlerts=false;
          if (tone('#vm_view') || tone('#array_list') || base!==css('#array_list td','backgroundColor')) return false;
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
