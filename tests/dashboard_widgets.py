"""DashStats / Smoothie, GPU Statistics, Plus rail and Disk Location contracts."""
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'src'

# The stock DashStats load/usage spans float, have percentage caps and are
# populated by the host. Recreate the relevant constraints for offline CI.
FIXTURE = """<!DOCTYPE html>
<html class="Theme--white" data-crimson-core="crimson" data-crimson-core-linkgpu="true" data-fvplus-theme-name="Crimson Core">
<style>
html { font-size: 62.5% }
body { font-size: 14px; margin:0 }
table { width:100%; table-layout:fixed; border-collapse:collapse }
td { padding:3px 10px; height:2.4rem; white-space:nowrap }
.tile-header, .tile-header-left, .tile-header-right, .tile-header-right-controls, .tile-ctrl {
  display:flex; gap:1rem; align-items:start }
.tile-header-left { flex-wrap:wrap }
.tile-header-right { flex-shrink:0; flex-wrap:wrap-reverse }
.tile-header-main { font-size:1.6rem }
.w18,.w26,.w36,.w44,.w72 { float:left; overflow:hidden; text-overflow:ellipsis }
.w18 { min-width:18%; max-width:18% }
.w26 { min-width:26%; max-width:26% }
.w36 { min-width:36%; max-width:36% }
.w44 { min-width:44%; max-width:44% }
.w72 { min-width:72%; max-width:72% }
.tile-system-memory-charts { display:grid; gap:1rem; grid-template-columns:repeat(4,1fr) }
.tile-system-memory-charts .pie { height:92px; width:92px }
.outer { float:left }
.inner { width:143px }
.usage-disk.sys { position:relative; height:12px; margin:-1.4rem 20px 0 44px }
.load { width:38px; text-align:right; display:inline-block }
.fan { display:inline-block; width:36% }
.grid-container { display:grid }
.flex-container-layout_h > div,.flex-container-layout_v > div { display:flex; padding:5px; margin:1px }
.flex-container-layout_v > div { flex-direction:column }
.info span { display:none; position:fixed }
.info:hover span { display:block }
canvas { width:100% }
</style>
<table class="dashboard"><tbody><tr><td>
<span class="tile-header"><span class="tile-header-left"><i class="icon-cpu f32"></i>
<div class="section"><h3 class="tile-header-main">ProzessorleistungsanzeigeMitSehrLangemTitel</h3>
<span class="head_info" id="ups_model">LongUnbrokenPowerSupplyModelNumber</span></div></span>
<span class="tile-header-right"><span class="tile-ctrl"><span>⏻</span><span>☾</span><span>↻</span><span>⏼</span></span>
<span class="tile-header-right-controls">
<button onclick="window.clicked=true">⚙</button><button>±</button></span></span></span>
</td></tr><tr><td><span class="head_bar"><span class="cpu_ load">75%</span><div class="usage-disk sys"><span id="cpu_" style="width:75%"></span><span></span></div></span>
<span class="head_bar"><span class="sys0_ load">75%</span><div class="usage-disk sys"><span id="sys0_"></span><span></span></div></span></td></tr><tr><td><canvas id="cpuchart"></canvas></td></tr></tbody>
<tbody id="cores" style="display:none"><tr><td>
<span class="cpu0 load resize">4%</span><div class="usage-disk sys"><span id="cpu0"></span></div>
<span class="cpu16 load resize">0%</span><div class="usage-disk sys"><span id="cpu16"></span></div>
</td></tr></tbody>
<tbody id="array_list"><tr><td>Array</td></tr>
<tr class="header"><td><span class="w26">Device</span><span class="w18">Status</span>
 <span class="w18">Temp</span><span class="w18">SMART</span><span class="w18">Utilization</span></td></tr>
<tr class="updated"><td><span class="w26">Disk 1</span><span class="w18"><i class="orb grey-orb"></i>Standby</span>
 <span class="w18">35 °C</span><span class="w18"><span id="smart-disk1" title="Open menu"
 onclick="window.smart=true">✓</span><span id="text-disk1">healthy</span></span>
 <span class="w18"><span class="load">100%</span><div class="usage-disk sys">
 <span class="redbar" style="width:100%"></span><span></span></div></span></td></tr></tbody>
<tbody><tr><td>Shares</td></tr>
<tr class="share"><td><span class="w26"><a href="#share">VeryLongShareNameWithoutBreaks</a></span>
 <span class="w44">A_long_description_without_spaces</span><span class="w18">Private</span><span>2</span></td></tr>
<tr class="user"><td><span class="w26"><a href="#user">LongUserNameWithoutBreaks</a></span>
 <span class="w44">A test user</span><span class="w18">12</span><span>5</span></td></tr></tbody>
<tbody id="vm_view_usage"><tr><td>VM Usage</td></tr>
<tr class="useupdated"><td><span class="outer solid vmsuse started">
 <span id="vmusage-1" class="hand" onclick="window.vmMenu=true">VM</span><span class="inner">Test<br>Running</span>
 <br><br><span id="vmmetrics-gcpu-1">Guest 12%</span><br><span id="vmmetrics-hcpu-1">Host 9%</span>
 <br><span id="vmmetrics-mem-1">Loading...</span><br><span id="vmmetrics-disk-1">Rd 1MB/s</span>
 <br><span id="vmmetrics-net-1">Tx 1234MB/s</span></span></td></tr></tbody>
<tbody><tr><td>Memory</td></tr><tr><td><div class="tile-system-memory-body"><div>
 Usable memory</div><div class="tile-system-memory-charts"><div class="pie"></div><div class="pie"></div>
 <div class="pie"></div><div class="pie"></div></div></div></td></tr></tbody>
<tbody><tr><td><i class="view4 red-text">RX</i><i class="view4 orange-text">TX</i></td></tr>
<tr class="view4"><td><canvas id="netchart"></canvas></td></tr>
<tr><td><span class="fan">FAN 1</span><span class="fan">FAN 2</span><span>FAN 3</span><br>
<span class="fan" id="fan0">0 RPM</span><span class="fan" id="fan1">--</span><span id="fan2">12400 RPM</span></td></tr>
<tr><td><span class="gpu-clock0 load">12500 MHz</span><div class="usage-disk sys"></div></td></tr>
<tr><td class="fv-dashboard-layout-inline-container fv-dashboard-has-visible-quick-rail"
style="--fvplus-dashboard-rail-width:49px;--fvplus-dashboard-quick-rail-gutter:36px">Apps</td></tr></tbody>
<tbody id="tblDiskLocation" style="display:none"><tr><td><span class="tile-header">Tray</span></td></tr>
<tr><td><div class="dl-group-wrap" style="float:left"><div>Group</div>
<div class="grid-container" style="grid-template-columns:repeat(8,auto);justify-content: center"></div>
</div></td></tr></tbody></table></html>"""


# Match the two nested network selectors and GPU Statistics' numbered panels.
# The latter uses a bare text title, trailing breaks and a nonbreaking space
# between a nested vendor/driver pair and the device name.
PANELS = FIXTURE.split('</style>')[0] + """
table.dashboard { table-layout:auto }
.flex,.network-selects { display:flex;align-items:center;gap:1rem }
.network-selects,.network-type { flex:1 1 auto;width:100% }
.network-interface { flex:none }
.network-selects>* { min-width:0 }
.f32 { width:32px;height:32px }
.control { width:22px;height:18px }
.usage-disk>span:first-child { display:block }
</style><table class="dashboard">
<tbody><tr><td><span class="tile-header"><span class="tile-header-left"><i class="icon-ethernet f32"></i>
<div class="section"><span class="flex"><h3 class="tile-header-main">Interface</h3>
<span class="head_gap flex network-selects"><i class="ups fa fa-angle-double-right"></i>
<select class="network-select network-interface" name="port_select"><option>eth0</option><option>bond0</option></select>
<select class="network-select network-type" name="enter_view"><option>General info</option><option>Network traffic</option></select>
</span><br></span><span class="flex"><span class="head_info">Inbound: <span id="inbound">439.1 Kbps</span></span>
<span>Outbound: <span id="outbound">13.1 Mbps</span></span><br></span></div></span>
<span class="tile-header-right"><span class="tile-header-right-controls"><i class="fa fa-fw fa-cog control"></i>
<i class="fa fa-fw fa-chevron-up control"></i></span></span></span></td></tr></tbody>
<tbody id="tblGPUDash2"><tr><td><span class="tile-header"><span class="tile-header-left"><i class="icon-hardware f32"></i>
<div class="section">GPU<br><span class="vfio_notinuse2"><i class="ups fa fa-line-chart"></i> Load: <span class="gpu-util2">0%</span>
<span class="vfio_notinuse2"> Temperature: <span class="gpu-temp2">56.84 °C</span></span>
<span class="vfio_notinuse2"> Processes: <span class="gpu-sessions2">1</span></span></span><br><br></div></span>
<span class="tile-header-right"><span class="tile-header-right-controls"><i class="fa fa-fw fa-cog control"></i>
<i class="fa fa-fw fa-chevron-up control"></i></span></span></span></td></tr>
<tr class="header"><td><span class="w18">Vendor</span><span class="w18">Driver</span><span class="w44">Device</span></td></tr>
<tr class="updated"><td><span><span class="gpu-vendor2 w18">NVIDIA</span><span class="gpu-driver2 w18">NVIDIA</span></span>&nbsp;<span class="gpu-name2 w18">GeForce RTX 3070 Ti</span></td></tr>
<tr class="nopcie2"><td><span class="w36">PCI Bus Utilization</span><span id="gpu-pciegen2">PCIe Gen (Max): 3 (3)</span><span id="gpu-pciewidth2">Lanes (Max): 16 (16)</span></td></tr>
<tr class="vfio_notinuse2"><td><span class="w36">Load - Memory</span><span class="w26"><span class="gpu-util2 load">0%</span><div class="usage-disk sys"><span class="gpu-utilbar2" style="width:0%"></span><span></span></div></span><span class="w26"><span class="gpu-memutil2 load">5%</span><div class="usage-disk sys"><span style="width:5%"></span><span></span></div></span></td></tr>
<tr class="vfio_notinuse2"><td><span class="w36">GPU - Memory (MHz)</span><span class="w26"><span class="gpu-clock2 load">1770</span><div class="usage-disk sys"><span style="width:85%"></span><span></span></div></span><span class="w26"><span class="gpu-memclock2 load">9251</span><div class="usage-disk sys"><span style="width:95%"></span><span></span></div></span></td></tr>
<tr class="vfio_notinuse2"><td colspan="2"><span class="w36">Power State - Throttling</span><span class="w44">State:<span class="gpu-perfstate2">P2</span> &emsp; Throttle: No</span></td></tr>
<tr class="vfio_inuse2" hidden><td>GPU in use in a VM</td></tr></tbody></table></html>"""


def check_panels(page):
    page.set_content(PANELS)
    for name in ('tokens', 'theme', 'views', 'views-dashboard', 'integration-dashboard'):
        page.add_style_tag(path=SRC / (name + '.css'))
    for width in (960, 620, 380, 270, 220):
        page.set_viewport_size(dict(width=width, height=900))
        issues = page.evaluate("""() => {
          const rect = q => document.querySelector(q).getBoundingClientRect();
          const errors = [];
          const title = rect('h3');
          if (title.height > 21) errors.push('split interface title');
          const port = rect('.network-interface'), view = rect('.network-type');
          const gap = Math.min(port.top, view.top) - title.bottom;
          if (gap < 3 || gap > 8) errors.push('interface heading gap: ' + gap);
          if (innerWidth >= 600 && Math.abs(view.top - port.top) > 1) errors.push('stacked selectors');
          if (rect('#inbound').top < Math.max(port.bottom, view.bottom)) errors.push('overlapping traffic');
          for (const el of document.querySelectorAll('select,.section,.w36,.w44,.w26,.w18,[id^=gpu-pcie]')) {
            const r = el.getBoundingClientRect(), controls = el.closest('td').querySelector('.tile-header-right');
            if (el.scrollWidth > el.clientWidth + 1 || r.right > (controls ? controls.getBoundingClientRect().left : innerWidth))
              errors.push(el.className || el.id);
          }
          for (const meter of document.querySelectorAll('.usage-disk')) {
            const r = meter.getBoundingClientRect();
            if (r.top < meter.previousElementSibling.getBoundingClientRect().bottom || r.width < 50 || r.height !== parseFloat(getComputedStyle(meter).getPropertyValue('--cc-dashboard-meter-size')))
              errors.push('overlapping or inconsistent GPU meters');
          }
          if (Math.abs(rect('.header .w44').left-rect('.gpu-name2').left)>1) errors.push('unaligned device');
          if (rect('td[colspan] .w44').left <= rect('td[colspan] .w36').right &&
              rect('td[colspan] .w44').top < rect('td[colspan] .w36').bottom) errors.push('throttling collision');
          return errors;
        }""")
        assert not issues, (width, issues)
    page.evaluate("document.documentElement.dataset.crimsonCoreWidgeticons='false'")
    assert not page.locator('#tblGPUDash2 .f32').is_visible()
    assert page.locator('#tblGPUDash2 .control').first.is_visible()
    page.locator('.network-interface').select_option('bond0')
    page.locator('.network-type').select_option('Network traffic')
    assert page.evaluate("""() => {
      const fill = document.querySelector('.gpu-utilbar2');
      fill.style.width = '75%';
      return Math.abs(fill.offsetWidth - .75*fill.parentNode.offsetWidth) < 1;
    }""")
    page.evaluate("document.querySelectorAll('.vfio_notinuse2').forEach(e=>e.style.display='none')")
    assert not page.locator('.usage-disk').first.is_visible()
    assert not page.locator('.gpu-temp2').is_visible()
    page.locator('.vfio_inuse2').evaluate("row=>row.hidden=false")
    assert page.locator('.vfio_inuse2').is_visible()
    page.evaluate("document.documentElement.dataset.crimsonCoreLinkgpu='false'")
    assert page.locator('.header td').evaluate("e=>getComputedStyle(e).display") == 'table-cell'


def check_dashboard_widgets(browser):
    page = browser.new_page(viewport={'width': 900, 'height': 800})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    try:
        check_panels(page)
        page.set_viewport_size(dict(width=900, height=800))
        page.set_content(FIXTURE)
        before = page.locator('table.dashboard > tbody > tr:first-child').count()
        for name in ('tokens', 'views-dashboard', 'integration-dashboard'):
            page.add_style_tag(path=SRC / (name + '.css'))
        page.evaluate("""() => {
          const plot = count => ({
            options:{grid:{strokeStyle:'gray'},labels:{fillStyle:'black'},interpolation:'linear'},
            seriesSet:Array.from({length:count}, () => ({options:{strokeStyle:'orange',lineWidth:1}})),
            render(){throw Error('Unexpected redraw')}, start(){throw Error('Unexpected restart')}
          });
          window.cpuchart = plot(1);
          window.netchart = plot(2);
          window.original = JSON.stringify([cpuchart,netchart]);
          window.root = document.documentElement;
          window.color = selector => getComputedStyle(document.querySelector(selector)).color;
          window.stroke = (p,i=0) => p.seriesSet[i].options.strokeStyle;
        }""")
        page.add_script_tag(path=SRC / 'dashboard.js')
        assert page.locator('table.dashboard > tbody > tr:first-child').count() == before
        assert not page.locator('body > :not(table,script,style)').count()
        page.evaluate("""() => {
          const list = document.getElementById('array_list');
          const pool = list.cloneNode(true);
          pool.id='pool_list0';
          pool.querySelector('.updated').innerHTML=pool.querySelector('.updated').innerHTML
            .replaceAll('disk1', 'cache').replace('grey-orb','red-orb').replace('Standby','Faulted');
          list.after(pool);
          document.getElementById('vmmetrics-mem-1').innerHTML='<span>Mem 3.7 GB / 8 GB</span>';
        }""")
        page.locator('#smart-disk1').click()
        page.locator('#vmusage-1').click()
        assert page.evaluate("""window.smart && window.vmMenu
          && ['#array_list','#pool_list0'].every(q =>
            getComputedStyle(document.querySelector(q+' .orb').parentNode).backgroundColor==='rgba(0, 0, 0, 0)')
          && getComputedStyle(document.querySelector('#pool_list0 .orb').parentNode).boxShadow !== 'none'
          && document.querySelectorAll('#vm_view_usage [id^=vmmetrics-]').length===5""")
        assert page.evaluate("""stroke(cpuchart)==='#ff343e' && stroke(netchart)!==stroke(netchart,1)
            && cpuchart.options.labels.fillStyle==='#cfaeaa' && cpuchart.options.interpolation==='linear'
            && color('.red-text')==='rgb(255, 52, 62)' && color('.orange-text')==='rgb(137, 207, 255)'""")
        page.evaluate("""() => {
          Object.assign(root.dataset, {crimsonCoreGraph:'gradient',crimsonCoreCpuWarm:'76',crimsonCoreRamHot:'75'});
          window.reading = q => document.querySelector(q).dataset.ccMeter;
        }""")
        assert page.evaluate("""stroke(netchart)==='#53dcff' && stroke(netchart,1)==='#65eca1'
          && cpuchart.seriesSet[0].options.fillStyle instanceof CanvasGradient
          && reading('.cpu_')==='cpu' && reading('.sys0_')==='hot' && !reading('#array_list .load')
          && ['cpu_', 'cpu0', 'cpu16'].every(key => color('.'+key)==='rgb(107, 227, 164)'
            && getComputedStyle(document.getElementById(key)).backgroundColor===color('.'+key))""")
        page.evaluate("""() => {
          document.querySelector('.cpu_').textContent='76%';
          document.querySelector('.sys0_').textContent='N/A';
        }""")
        assert page.evaluate("reading('.cpu_')==='warm' && color('.cpu_')==='rgb(255, 205, 105)' && !reading('.sys0_')")
        page.evaluate("document.querySelector('.cpu16').textContent='90%'")
        assert page.evaluate("reading('.cpu16')==='hot' && color('.cpu16')==='rgb(255, 99, 94)'")
        page.evaluate("document.querySelector('.cpu16').textContent='2%'")
        assert page.evaluate("color('.cpu16')==='rgb(107, 227, 164)'")
        page.evaluate("root.dataset.crimsonCoreWidgetAlerts='false'")
        assert page.evaluate("!reading('.cpu_')")
        page.evaluate("root.dataset.crimsonCoreWidgetAlerts='true'")
        assert page.evaluate("reading('.cpu_')==='warm'")
        page.evaluate("root.dataset.crimsonCoreGraph='minimal'")
        assert page.evaluate("!cpuchart.seriesSet[0].options.fillStyle && cpuchart.options.grid.strokeStyle==='transparent'")
        page.evaluate("root.dataset.crimsonCoreGraph='mono'")
        assert page.evaluate("stroke(netchart)===stroke(cpuchart) && stroke(netchart,1)!==stroke(netchart)")
        page.evaluate("root.dataset.crimsonCoreGraph='classic'")
        page.evaluate("root.dataset.crimsonCore='cobalt'")
        assert page.evaluate("stroke(cpuchart)==='#549aff' && stroke(netchart,1)==='#ffcd69'")
        page.evaluate("""() => {
          root.style.setProperty('--crimson-core-accent','#24bea9');
          document.dispatchEvent(new Event('crimson-core:calendar'));
        }""")
        assert page.evaluate("stroke(cpuchart)==='#24bea9'")
        page.emulate_media(forced_colors='active')
        page.wait_for_function("JSON.stringify([cpuchart,netchart])===original")
        page.emulate_media(forced_colors='none')
        page.wait_for_function("stroke(cpuchart)==='#24bea9'")
        page.evaluate("delete root.dataset.crimsonCore")
        assert page.evaluate("JSON.stringify([cpuchart,netchart])===original && !document.querySelector('.cc-chart')")
        page.evaluate("""() => {
          Object.freeze(cpuchart.options.labels);
          root.dataset.crimsonCore='crimson';
        }""")
        assert page.evaluate("cpuchart.options.grid.strokeStyle==='gray' && stroke(netchart)==='#24bea9'")
        assert page.evaluate("root.dataset.ccChartError === 'cpuchart'")
        page.evaluate("""() => {
          const core = n => '<span class="dashboard w36"><span class="cpu'+n+' load resize">100%</span>'
            +'<div class="usage-disk sys"><span id="cpu'+n+'" style="width:64%"></span><span></span></div></span>';
          cores.innerHTML = Array.from({length:128}, (_,n) => '<tr class="cpu_open"><td><span class="w26">CPU '
            +n+' (P) - HT '+(n+128)+'</span>'+core(n)+core(n+128)+'</td></tr>').join('');
          window.bay = n => '<div style="order:'+n+'"><div class="flex-container-layout_'+(n%2?'v':'h')+'">'
            +'<div id="bg4-'+n+'" style="background-color:'+(n%2?'#ffffff':'#111111')+';width:65px;height:45px">'
            +'<div class="flex-container-start"><a class="info" href="#tray"><i>●</i><span>SMART</span></a></div>'
            +'<div class="flex-container-end"><b>'+n+'</b></div></div></div></div>';
          document.querySelector('.grid-container').innerHTML=Array.from({length:8}, (_,n)=>bay(n)).join('');
        }""")
        assert not page.locator('[data-cc-bay]').count()
        page.evaluate("""() => {
          root.dataset.crimsonCoreLinkdisklocation='true';
          cores.style.display=tblDiskLocation.style.display='';
        }""")
        assert page.evaluate("""color('#bg4-0 b')==='rgb(255, 255, 255)' && color('#bg4-1 b')==='rgb(0, 0, 0)'
          && getComputedStyle(document.querySelector('#bg4-1')).flexDirection==='column'
          && getComputedStyle(document.querySelector('.fv-dashboard-has-visible-quick-rail')).paddingRight==='55px'""")
        page.evaluate("""() => {
          document.getElementById('bg4-1').style.backgroundColor='black';
          document.querySelector('.grid-container').insertAdjacentHTML('beforeend',bay(8));
        }""")
        assert page.evaluate("color('#bg4-1 b')==='rgb(255, 255, 255)' && document.querySelectorAll('[data-cc-bay]').length===9")
        for width in (220, 360, 390, 430, 768, 900):
            page.set_viewport_size({'width': width, 'height': 800})
            assert page.evaluate("""() => {
              const rect = e => e.getBoundingClientRect();
              const boxes = [...document.querySelectorAll('tr.updated .usage-disk')];
              const guest=rect(document.getElementById('vmmetrics-gcpu-1'));
              const host=rect(document.getElementById('vmmetrics-hcpu-1'));
              const mem=rect(document.getElementById('vmmetrics-mem-1'));
              const fields = 'tr.updated td > span,tr.header td > span,tr.share td > span,'
                + 'tr.user td > span, .vmsuse > span, .tile-system-memory-charts';
              return boxes.length===2 && boxes.every(bar=>rect(bar).width>=16 &&
                rect(bar).top>=rect(bar.previousElementSibling).bottom &&
                rect(bar).right<=rect(bar.parentNode).right+.5) &&
                [...document.querySelectorAll(fields)].every(e=>e.scrollWidth<=e.clientWidth+1) &&
                guest.right<=host.left && guest.top===host.top && mem.top>=host.bottom;
            }"""), width
            assert page.evaluate("""() => {
              const grid = document.querySelector('.dl-group-wrap');
              const rect = e => e.getBoundingClientRect();
              const first = rect(document.getElementById('bg4-0'));
              const gpu = document.querySelector('.gpu-clock0');
              return document.documentElement.scrollWidth <= innerWidth + 1 &&
                first.x >= 0 && rect(grid).right <= innerWidth + 1 &&
                rect(gpu).bottom <= rect(gpu.nextElementSibling).top &&
                Array.from(document.querySelectorAll('#cores .usage-disk')).every(e =>
                  rect(e).width > 0 && rect(e).x >= rect(e.previousElementSibling).right) &&
                Array.from(document.querySelectorAll('#cores .w26, .tile-header-main, .tile-ctrl, #fan2')).every(e =>
                  e.scrollWidth <= e.clientWidth + 1);
            }"""), width
            page.locator('button').first.click()
            assert page.evaluate('window.clicked')
            page.evaluate('window.clicked=false')
        assert page.locator('#cores .usage-disk').count() == 256
        assert page.locator('#fan0').inner_text() == '0 RPM' and page.locator('#fan1').inner_text() == '--'
        assert page.evaluate("fan0.dataset.ccFan==='zero' && fan1.dataset.ccFan==='missing' && !fan2.dataset.ccFan")
        page.evaluate("() => { fan0.innerHTML='5231 RPM'; fan1.innerHTML='0 RPM'; }")
        assert page.evaluate("!fan0.dataset.ccFan && fan1.dataset.ccFan==='zero'")
        page.evaluate("root.dataset.crimsonCoreLinkdisklocation='false'")
        assert not page.locator('[data-cc-bay]').count()
        page.evaluate("root.dataset.crimsonCoreLinkfv='false'")
        assert page.evaluate("getComputedStyle(document.querySelector('.fv-dashboard-has-visible-quick-rail')).paddingRight!=='55px'")
        assert not errors, errors
        print('PASS  Dashboard series restore, 256 cores, narrow headers, fan/GPU metrics and Disk Location')
    finally:
        page.close()


if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        check_dashboard_widgets(chromium)
        chromium.close()
