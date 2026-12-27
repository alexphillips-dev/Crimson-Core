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
.w26,.w36,.w72 { float:left; overflow:hidden; text-overflow:ellipsis }
.w26 { min-width:26%; max-width:26% }
.w36 { min-width:36%; max-width:36% }
.w72 { min-width:72%; max-width:72% }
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
</td></tr><tr><td><canvas id="cpuchart"></canvas></td></tr></tbody>
<tbody id="cores" style="display:none"></tbody>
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


def check_dashboard_widgets(browser):
    page = browser.new_page(viewport={'width': 900, 'height': 800})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    try:
        page.set_content(FIXTURE)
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
        assert page.evaluate("""stroke(cpuchart)==='#ff343e' && stroke(netchart)!==stroke(netchart,1)
            && cpuchart.options.labels.fillStyle==='#cfaeaa' && cpuchart.options.interpolation==='linear'
            && color('.red-text')==='rgb(255, 52, 62)' && color('.orange-text')==='rgb(137, 207, 255)'""")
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
        for width in (220, 375, 768, 900):
            page.set_viewport_size({'width': width, 'height': 800})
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
