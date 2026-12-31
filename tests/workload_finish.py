"""Native DockerContainers.php and VMMachines.php state and ownership checks."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

SRC = Path(__file__).resolve().parents[1] / 'src'

HOST = """<!doctype html><html class="Theme--black Theme--nav-top" data-crimson-core="crimson"><body>
<table id="docker_containers" class="tablesorter"><tbody id="docker_list">
<tr class="sortable" id="service"><td class="ct-name" style="width:220px;padding:8px">
<span class="outer"><span class="hand" onclick="window.menu=true"><img class="img" alt="Icon"></span>
<span class="inner"><span class="appname">Database</span><br>
<i id="load-a" class="fa fa-play started green-text"></i><span class="state">Started<br>Compose Stack: demo</span>
</span></span></td><td class="updatecolumn"><a class="exec" onclick="updateContainer('Database')"><span>
<i class="fa fa-cloud-download fa-fw"></i>Apply update</span></a></td>
<td style="white-space:nowrap"><span class="docker_readmore">bridge<br>proxy</span></td>
<td style="white-space:nowrap"><span class="docker_readmore">192.0.2.1</span></td>
<td style="white-space:nowrap"><span class="docker_readmore">80:TCP</span></td>
<td style="white-space:nowrap"><span class="docker_readmore">192.0.2.2:8080</span></td>
<td style="word-break:break-all"><span class="docker_readmore">/etc<i class="fa fa-long-arrow-left"></i>/conf<br>
/var<i class="fa fa-arrows-h"></i>/data</span></td>
<td class="advanced" style="display:table-cell"><span class="cpu-a">35%</span>
<div class="usage-disk mm"><span id="cpu-a" style="width:35%"></span><span></span></div>
<br><span class="mem-a">40 / 100 MB</span></td><td><input class="autostart" type="checkbox"></td></tr>
<tr class="folder sortable fv-parent-expanded"><td class="ct-name folder-name">
<div class="folder-name-sub" style="padding-left:40px">Storage</div></td>
<td class="folder-preview"><div class="folder-storage" hidden><table><tbody></tbody></table></div></td></tr>
</tbody></table>
<table id="kvm_table" class="tablesorter"><tbody id="kvm_list">
<tr class="sortable" parent-id="0"><td class="vm-name"><span class="outer">
<span class="hand"><i class="img icon-linux"></i></span>
<span class="inner"><a href="#" aria-controls="name-0" aria-expanded="false" onclick="return toggle_id('name-0')">Guest</a><br>
<i class="fa fa-pause paused orange-text"></i><span class="state">Paused</span></span></span></td>
<td>VM</td><td><a class="vcpu-123">2</a></td><td>2 GB</td><td><span class="state">1 disk</span></td>
<td><span class="vmgraphics">VNC</span></td></tr>
<tr child-id="0" id="name-0" hidden><td colspan="8"><table class="domdisk"><tbody>
<tr><td>10 GB</td></tr></tbody></table></td></tr>
</tbody></table></body></html>"""


def run(browser):
    page = browser.new_page(viewport=dict(width=1440, height=660))
    try:
        page.set_content(HOST)
        if os.environ.get('CRIMSON_CORE_NATIVE_CSS'):
            for name in ('default-color-palette', 'default-base', 'default-dynamix', 'black'):
                page.add_style_tag(path=Path(os.environ['CRIMSON_CORE_NATIVE_CSS']) / (name + '.css'))
        if os.environ.get('CRIMSON_CORE_WEBGUI_PLUGINS'):
            for plugin, name in [('docker', 'DockerContainers'), ('vm', 'VMMachines')]:
                path = Path(os.environ['CRIMSON_CORE_WEBGUI_PLUGINS']) / f'dynamix.{plugin}.manager/sheets/{name}.css'
                if path.is_file():
                    page.add_style_tag(path=path)
        for name in ('tokens', 'theme', 'views', 'views-lists'):
            page.add_style_tag(path=SRC / (name + '.css'))
        page.evaluate("""() => {
          window.css = (q,k) => getComputedStyle(document.querySelector(q))[k];
          window.cfg = document.documentElement.dataset;
          window.updateContainer = name => window.updated=name;
          window.toggle_id = id => { document.getElementById(id).hidden=false; return false; };
        }""")
        icon = page.locator('#load-a')
        state = page.locator('#service .state')
        for classes, color in [('started', 'success'), ('paused', 'warning'), ('stopped', 'danger'),
                               ('restarting', 'info'), ('started fa-refresh fa-spin', 'info')]:
            icon.evaluate('(i,c)=>i.className="fa "+c', classes)
            assert state.evaluate("""(e,token)=>{
              const probe=document.createElement('b');
              probe.style.color='var(--crimson-core-'+token+')';
              document.body.append(probe);
              const ok=getComputedStyle(e).color===getComputedStyle(probe).color;
              probe.remove();
              return ok && e.innerText.includes('Compose Stack: demo');
            }""", color), classes
        assert page.evaluate("""() => {
          const plate = () => css('img.img','boxShadow')!=='none';
          const label = () => css('.updatecolumn + td span','boxShadow')!=='none';
          if(!plate() || !label() || css('i.img','width')!=='32px') return false;
          cfg.crimsonCoreWorkloadIcons=false;
          if(plate() || !label()) return false;
          cfg.crimsonCoreNetworkLabels=false;
          cfg.crimsonCoreWorkloadIcons=true;
          return !label() && plate() && css('.updatecolumn + td','whiteSpace')==='nowrap' &&
            css('#service td:nth-child(5) span','color')!==css('#service td:nth-child(6) span','color') &&
            css('.fa-arrows-h','color')!==css('.fa-long-arrow-left','color') &&
            css('.mem-a','fontVariantNumeric')==='tabular-nums' && css('.usage-disk','height')==='4px' &&
            document.querySelector('#cpu-a').style.width==='35%' &&
            css('.vcpu-123','fontVariantNumeric')==='tabular-nums' &&
            css('.vm-name .state','backgroundColor')!==css('#kvm_list td:nth-child(5) .state','backgroundColor');
        }""")
        # Basic/Advanced mode only changes display. Keep the host's
        # measured width, values and classes across repeated switches.
        for hidden in (True, False, True, False):
            page.locator('#service td.advanced').evaluate(
                "(cell, hide) => cell.style.display=hide?'none':'table-cell'", hidden)
            assert page.evaluate("""() => css('.cpu-a','fontWeight')==='600' &&
                css('.mem-a','fontVariantNumeric')==='tabular-nums' &&
                css('.vcpu-123','fontWeight')==='600' &&
                document.getElementById('cpu-a').style.width==='35%'""")
        page.locator('img.img').click()
        page.locator('.updatecolumn a').click()
        page.locator('.autostart').check()
        page.locator('.vm-name a').click()
        assert page.evaluate("window.menu && updated==='Database' && !document.getElementById('name-0').hidden")
        assert page.evaluate("""() => {
          const list=document.querySelector('#docker_list'), storage=document.querySelector('.folder-storage tbody');
          const row=document.querySelector('#service');
          row.className='folder-element';
          row.cells[0].style.paddingLeft='30px';
          cfg.crimsonCoreLinkfv=true;
          for(const edition of ['1','2','3','plus']) {
            if(edition==='plus') { delete cfg.ccFolderview; cfg.fvplusThemeName='Crimson Core'; }
            else cfg.ccFolderview=edition;
            list.append(row);
            if(css('#service .ct-name','boxShadow')==='none' || css('#service .ct-name','paddingLeft')!=='30px' ||
                css('.folder-name-sub','paddingLeft')!=='40px' || css('#service img','boxShadow')!=='none') return false;
            storage.append(row);
            if(css('#service .ct-name','boxShadow')!=='none') return false;
          }
          list.append(row);
          cfg.crimsonCoreLinkfv=false;
          if(css('#service .ct-name','boxShadow')!=='none') return false;
          // An independent Pro install can have the legacy/Plus adapter off.
          delete cfg.fvplusThemeName;
          cfg.ccFolderview='pro';
          cfg.crimsonCoreLinkfvpro=true;
          if(css('#service .ct-name','boxShadow')==='none') return false;
          cfg.crimsonCoreLinkfv=true;
          cfg.crimsonCoreLinkfvpro=false;
          return css('#service .ct-name','boxShadow')==='none' && row.querySelector('input').checked;
        }""")
        page.evaluate("document.querySelector('#service').className='sortable'")
        page.emulate_media(forced_colors='active')
        assert page.evaluate("css('img.img','boxShadow')==='none'")
    finally:
        page.close()
    print('PASS  Docker and VM labels, native controls, meter widths and FolderView ownership')


if __name__ == '__main__':
    with sync_playwright() as pw:
        run(pw.chromium.launch())
