"""Small DOM contracts checked against published WebGUI and companion sources.

See docs/COMPANIONS.md for revisions. No network requests or plugin code.
"""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WEBGUI = {
    # DashStats.page CPU ids, ShowPlugins.php loading rank, nchan state strip
    '7.2.0': ('cpu-temp', '0', False),
    '7.3.6': ('cpu-temp0', '0', False),
    '7.4.1': ('cpu-temp0', '3', True),
}


def native(cpu, rank, strip):
    state = '<div id="pluginProgressTitle" class="nchan-state nchan-done"><i class="fa fa-check"></i>Done</div>'
    return f"""
    <table id="db_box1" class="dashboard"><tbody><tr><td>
      <span class="tile-header-left"><i class="icon-cpu f32"></i><h3 class="tile-header-main">CPU</h3></span>
      <span id="{cpu}">40</span><span id="inbound">100</span><span class="gpu-util">25%</span>
    </td></tr></tbody></table>
    <table class="unraid disk_status"><thead><tr><td>Device</td></tr></thead>
      <tbody id="array_devices"><tr><td>Disk 1</td></tr><tr><td>Disk 2</td></tr></tbody></table>
    <table id="docker_containers" class="tablesorter shift"><tbody id="docker_list"><tr class="sortable"><td class="ct-name">
      <span class="docker_readmore">Metadata</span></td></tr>
      <tr class="sortable folder"><td class="folder-name">Folder</td></tr>
      <tr class="sortable"><td class="ct-name">Container</td></tr></tbody></table>
    <table id="kvm_table" class="tablesorter four shift"><tbody id="kvm_list"><tr class="sortable" parent-id="0">
      <td class="vm-name">Guest</td><td><span class="vmgraphics">Display</span></td></tr></tbody></table>
    <table id="plugin_table" class="unraid tablesorter plugins shift"><tbody id="plugin_list">
      <tr id="alpha"><td><span class="desc_readmore">Summary</span></td><td id="vid-alpha">2026</td>
      <td id="sid-alpha" data="{rank}"><span style="color:#267ca8"><i class="fa fa-refresh fa-spin"></i>
      Loading</span></td></tr></tbody></table>
    <div class="sweet-alert {'nchan' if strip else ''}"><h2>Update</h2>{state if strip else ''}
      <pre id="swaltext">Messages</pre></div>
    """


COMPANIONS = """
<link rel="alternate" href="/plugins/crimson-core/apps.css">
<form id="crimson-core-settings"></form>
<div id="fv-settings-root"></div><div id="acp-app"></div><div id="impactguard-app"></div>
<details class="pct-plus" open><pre class="pct-support-preview"></pre></details>
<div id="dvm-primary-thresholds"><input type="number"></div>
<div class="ca_holder"><span class="ca_applicationName">Item</span>
  <div class="installedCardBackground"><div class="installedCardText">Running</div></div></div>
<div id="asga-view"><div class="asga-grid"><div class="asga-tile">
  <div class="asga-tile-desc">Item</div><div class="asga-tile-btns"></div></div></div></div>
<table><tbody id="disk-table-body"></tbody></table>
<div id="excludedFoldersList"></div><div class="editing"><div id="itemEditor"></div></div>
<div id="pluginList"><table class="tablesorter"><tr><td><div class="ca-switch-button-background autoUpdatePlugin"></div></td></tr></table></div>
<table class="share_status small"><tbody id="bios"></tbody></table>
<table id="active_streams" class="share_status"></table>
<div class="autoheight"><table class="indexer tablesorter"></table></div>
<table><form id="s"><tr><td><p><input type="radio" name="drv_version" checked></p></td></tr></form></table>
<form name="compose_manager_settings"><input id="PROJECTS_FOLDER"></form>
<table class="unraid statusTable" id="connectionTable"></table>
<span id="flashbackuptext"></span><table class="zfs_table" id="zfs_master"></table>
"""


def check_surfaces(browser):
    defaults = json.loads(subprocess.check_output([
        'php', '-r', r"require 'src/lib/Integrations.php'; echo json_encode(\CrimsonCore\INTEGRATION_DEFAULTS);"
    ], cwd=ROOT))
    page = browser.new_page()
    try:
        for version, options in WEBGUI.items():
            page.set_content('<!doctype html><html data-crimson-core="crimson" data-crimson-core-apps="enhanced">'
                             '<body>' + native(*options) + (COMPANIONS if options[2] else '') + '</body></html>')
            # Native even-row tints exist before optional parent-only stripes.
            page.add_style_tag(content="""
              table.unraid tbody tr:nth-child(even) { background-color: var(--table-background-color) }
              table.tablesorter tbody tr:nth-child(even) { background-color: var(--dynamix-tablesorter-tbody-row-alt-bg-color) }
            """)
            for name in ('tokens', 'theme', 'views', 'artwork', 'extras', 'integration', 'apps'):
                page.add_style_tag(path=ROOT / 'src' / (name + '.css'))
            page.evaluate("""defaults => {
              window.attr = (k,v) => document.documentElement.setAttribute('data-crimson-core-'+k,v);
              window.css = (q,k) => getComputedStyle(document.querySelector(q)).getPropertyValue(k).trim();
              for (const [k,v] of Object.entries(defaults)) attr(k,v);
              attr('widgeticons',false); attr('widgetgap','tight'); attr('stripes',true); attr('corners','round');
            }""", defaults)
            page.mouse.move(1, 1)
            result = page.evaluate("""cpu => [
              css('#'+cpu,'letter-spacing') !== 'normal',
              css('.icon-cpu','display') === 'none',
              css('#db_box1 td','padding-top') === '5px',
              css('#db_box1 tbody','border-radius') === '16px',
              css('.disk_status thead td','box-shadow').includes('inset'),
              css('#array_devices tr:last-child','background-color') !== css('#array_devices tr:first-child','background-color'),
              css('#docker_list tr:last-child','background-color') !== css('#docker_list .folder','background-color'),
              ['#vid-alpha','.docker_readmore','.vmgraphics'].every(s => css(s,'font-variant-numeric')==='tabular-nums'),
              css('.desc_readmore','overflow-wrap') === 'anywhere',
              css('#sid-alpha span','color') !== 'rgb(38, 124, 168)',
              css('html','--crimson-core-api-version') === '1'
            ]""", options[0])
            assert all(result), (version, result)
            assert page.evaluate("""() => {
              const row='#array_devices tr:last-child';
              const stripe=css(row,'background-color');
              attr('stripes',false);
              return stripe!==css(row,'background-color');
            }"""), version
        page.evaluate("""() => {
          window.ccChanges=0;
          window.addEventListener('crimson-core:theme-change',()=>window.ccChanges++);
          document.querySelector('#pluginProgressTitle').className='nchan-state nchan-error';
          document.querySelector('#sid-alpha').innerHTML='<input type="button" class="update" value="Update">';
        }""")
        page.add_script_tag(path=ROOT / 'src/integration.js')
        assert page.evaluate("css('#pluginProgressTitle','--cc-task')===css('html','--crimson-core-danger')")
        assert page.evaluate("window.ccChanges===1 && css('html','--input-text-color')!==''")
        # Compare and release must not orphan the FolderView Plus registration.
        page.evaluate("""() => {
          document.querySelector('form').dataset.ccComparing='';
          document.documentElement.removeAttribute('data-crimson-core');
        }""")
        page.evaluate("""() => {
          delete document.querySelector('form').dataset.ccComparing;
          document.documentElement.dataset.crimsonCore='crimson';
        }""")
        switches = page.evaluate("""() => {
          const probes = {
            fv:['html','--input-text-color'], ca:['.ca_holder','background-image'],
            modern:['.asga-tile','background-image'], acp:['#acp-app','--acp-safe-text'],
            ig:['#impactguard-app','--ig-page'], pct:['.pct-support-preview','background-color'],
            dvm:['#dvm-primary-thresholds input','font-variant-numeric'], ud:['#disk-table-body','background-color'],
            fcp:['#excludedFoldersList','box-shadow'], scripts:['#itemEditor','box-shadow'],
            updates:['#pluginList table','background-color'], temps:['#cpu-temp0','letter-spacing'],
            info:['table.small','background-color'], streams:['#active_streams','background-color'],
            files:['table.indexer','background-color'], gpu:['.gpu-util','letter-spacing'],
            nvidia:['td > p:has(input[name=drv_version])','box-shadow'], compose:['#PROJECTS_FOLDER','box-shadow'],
            ts:['#connectionTable','background-color'], connect:['#flashbackuptext','font-weight'],
            zfs:['#zfs_master','background-color']
          };
          const result={};
          for (const [name,probe] of Object.entries(probes)) {
            const key='link'+name, before=css(...probe);
            attr(key,false);
            document.dispatchEvent(new Event('crimson-core:appearance'));
            result[key]=[before,css(...probe)];
            attr(key,true);
            document.dispatchEvent(new Event('crimson-core:appearance'));
            result[key].push(css(...probe));
          }
          return result;
        }""")
        assert set(switches) == {k for k in defaults if k.startswith('link')}
        for key, (on, off, restored) in switches.items():
            assert on != off and on == restored, (key, on, off, restored)
        assert page.evaluate("window.ccChanges") == 1 + 2 * len(switches)
        page.evaluate("attr('apps','compact')")
        assert page.evaluate("css('.asga-tile-btns','padding-bottom')") == '8px'
        assert page.evaluate("css('.ca_applicationName','font-size')===1.65*parseFloat(css('html','font-size'))+'px'")
        page.evaluate("""() => {
          attr('contrast',true); attr('apps','glass'); attr('surface','glass'); attr('glow','on');
          attr('ambient','rain'); attr('reduce',false);
        }""")
        assert page.evaluate("css('html','--crimson-core-foreground')==='#fff'")
        assert page.evaluate("css('html','--crimson-core-glow')==='0 0 transparent'")
        assert page.evaluate("getComputedStyle(document.body,'::before').content==='none'")
        assert page.evaluate("css('.asga-tile','background-image')==='none' && css('.ca_holder','background-image')==='none'")
        for width in (375, 768):
            page.set_viewport_size({'width': width, 'height': 800})
            assert page.evaluate("parseFloat(css('.update','min-height'))===4*parseFloat(css('html','font-size'))")
        print('PASS  WebGUI markup', ', '.join(WEBGUI), 'and', len(switches), 'companion switches')
    finally:
        page.close()


if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        check_surfaces(chromium)
        chromium.close()
