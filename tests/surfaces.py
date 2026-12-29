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
    '7.2.9': ('cpu-temp', '0', False),
    '7.3.6': ('cpu-temp0', '0', False),
    '7.4.1': ('cpu-temp0', '3', True),
    '7.4.2-rc.1.1': ('cpu-temp0', '3', True),
}


def native(cpu, rank, strip):
    state = '<div id="pluginProgressTitle" class="nchan-state nchan-done"><i class="fa fa-check"></i>Done</div>'
    legacy = ' - <span id="pluginProgressTitle">Finished</span>'
    return f"""
    <table id="db_box1" class="dashboard"><tbody id="tblDiskLocation"><tr><td>Tray</td></tr></tbody><tbody><tr><td>
      <span class="tile-header-left"><i class="icon-cpu f32"></i><h3 class="tile-header-main">CPU</h3></span>
      <span id="{cpu}">40</span><span id="inbound">100</span><span class="gpu-util">25%</span>
    </td></tr></tbody></table>
    <table class="unraid disk_status"><thead><tr><td>Device</td></tr></thead>
      <tbody id="array_devices"><tr><td>Disk 1</td></tr><tr><td>Disk 2</td></tr></tbody></table>
    <table id="docker_containers" class="tablesorter shift"><tbody id="docker_list"><tr class="sortable"><td class="ct-name">
      <span class="outer"><span class="inner"><span class="appname">Media</span>
      <i class="started"></i><span class="state">Running</span></span></span>
      <span class="docker_readmore">Metadata</span></td></tr>
      <tr class="sortable folder"><td class="folder-name">Folder<div class="folder-storage">
      <table><tbody><tr class="sortable"><td class="ct-name" style="font-weight:400">
        <span class="outer"><span class="inner"><span class="appname">Hidden member</span></span></span>
      </td></tr></tbody></table></div></td></tr>
      <tr class="sortable"><td class="ct-name">Container</td></tr></tbody></table>
    <table id="kvm_table" class="tablesorter four shift"><tbody id="kvm_list"><tr class="sortable" parent-id="0">
      <td class="vm-name"><span class="outer"><span class="inner"><a href="#">Guest</a></span></span></td>
      <td><span class="vmgraphics">Display</span></td></tr></tbody></table>
    <table id="plugin_table" class="unraid tablesorter plugins shift"><tbody id="plugin_list">
      <tr id="alpha"><td><span class="desc_readmore">Summary</span></td><td id="vid-alpha">2026</td>
      <td id="sid-alpha" data="{rank}"><span style="color:#267ca8"><i class="fa fa-refresh fa-spin"></i>
      Loading</span></td></tr></tbody></table>
    <div class="sweet-alert nchan"><h2>Update{'' if strip else legacy}</h2>{state if strip else ''}
      <pre id="swaltext">Messages</pre></div>
    <div id="displaybox">
      <nav class="tabs" role="tablist"><div class="tabs-container">
        <button role="tab" aria-selected="true">Shares</button><button role="tab" aria-selected="false">Disks</button>
      </div></nav>
      <div class="TableContainer"><table class="unraid share_status">
        <tbody id="shareslist"><tr><td><a href="/Shares/Share">Data</a></td><td>1 TB</td><td>12 GB</td></tr>
          <tr class="warning"><td>Outside</td><td>1 TB</td><td>12 GB</td></tr></tbody></table></div>
      <div class="TableContainer"><table class="unraid share_status">
        <tbody id="disk_list"><tr><td>Disk</td><td>2 TB</td><td>1 TB</td></tr></tbody></table></div>
      <div class="Panels">
        <div class="Panel"><a href="/Settings/Display"><span><i class="PanelIcon"></i></span>
          <div class="PanelText">Display Settings</div></a></div>
        <div class="user-list"><a class="info" href="/Users/UserEdit?name=root">
          <img class="picture" width="48" height="48"><br>root<span>Admin</span></a></div>
      </div>
    </div>
    <div class="upgrade_notice done">Completed<span class="bannerDismiss"></span></div>
    <div class="upgrade_notice alert">Error</div>
    <div class="ca_element_notice">Updates<span class="ca_PluginUpdateDismiss"></span></div>
    <p class="notice">Array stopped</p>
    <div class="sweet-alert"><pre id="swalbody">Changelog</pre></div>
    <div class="swal2-popup"><div class="swal2-title">Confirmation</div></div>
    <div class="ui-dialog"><span class="ui-dialog-title">Details</span></div>
    """


COMPANIONS = """
<link rel="alternate" href="/plugins/crimson-core/apps.css">
<form id="crimson-core-settings"></form>
<div id="fv-settings-root"></div><div id="acp-app"></div><div id="impactguard-app"></div>
<details class="pct-plus" open><textarea class="pct-support-preview" readonly></textarea></details>
<div class="dvm-primary-threshold-scroll" tabindex="0"><table class="tablesorter" id="dvm-primary-thresholds">
  <tr><td><input type="text" class="narrow dvmlimit"></td></tr></table></div>
<div class="ca_holder"><span class="ca_applicationName">Item</span>
  <div class="installedCardBackground"><div class="installedCardText">Running</div></div></div>
<div id="asga-view"><div class="asga-grid"><div class="asga-tile">
  <div class="asga-tile-desc">Item</div><div class="asga-tile-btns">
    <span class="asga-btn asga-install asga-btn-off"><span class="asga-btn-label">Install</span></span>
  </div></div>
  <div class="asga-tile asga-ct ct-G"><div class="ct-btns">
    <span class="asga-btn asga-install ct-btn ct-go"><span class="asga-btn-label">Install</span></span>
  </div></div></div></div>
<table><tbody id="disk-table-body"></tbody></table>
<div id="excludedFoldersList"></div><div class="editing"><div id="itemEditor"></div></div>
<div id="pluginList"><table class="tablesorter"><tr><td><div class="ca-switch-button-background autoUpdatePlugin"></div></td></tr></table></div>
<table class="share_status small"><tbody id="bios"></tbody></table>
<table id="active_streams" class="share_status"></table>
<div class="autoheight"><div class="TableContainer"><table class="indexer tablesorter"></table></div></div>
<table><form id="s"><tr><td><p><input type="radio" name="drv_version" checked></p></td></tr></form></table>
<form name="compose_manager_settings"><input id="PROJECTS_FOLDER"></form>
<table class="unraid statusTable" id="connectionTable"></table>
<span id="flashbackuptext"></span><table class="unraid zfs_table disk_status" id="zfs_master"></table>
"""


def check_view_assets():
    """Exercise the hook's real page routing for native and mounted tasks."""
    routes = json.loads(subprocess.check_output(['php', '-r', r"""
        namespace CrimsonCore;
        require 'src/lib/Theme.php';
        $result = [];
        foreach ([
            'Dashboard', 'Main', 'Shares', 'Plugins', 'Docker', 'VMs', 'Settings', 'CustomTask',
            'CustomTask,DockerContainers,compose.manager', 'VMs,VMMachines', 'CustomTask,PluginsStale', 'AddContainer', 'AddVM', 'UpdateVM', 'Syslog', 'Processes', 'Diagnostics', 'Vars'
        ] as $route) {
            $result[$route] = runtimeAssets(DEFAULTS, false, false, explode(',', $route))[0];
        }
        $off = ['linkcompose'=>false,'linkts'=>false,'linkacp'=>false] + DEFAULTS;
        $pages = ['Docker','compose.manager','AppdataCleanupPlus','Tailscale'];
        $result['off'] = runtimeAssets($off, false, false, $pages)[0];
        $result['striped'] = runtimeAssets(['stripes'=>true] + $off, false, false, $pages)[0];
        $result['panel'] = runtimeAssets(DEFAULTS, false, true)[0];
        $result['scheduled'] = runtimeAssets(['schedule'=>'time'] + $off, false, false, $pages)[0];
        echo json_encode($result, JSON_THROW_ON_ERROR);
    """], cwd=ROOT))
    for route, view in {
        'Dashboard':'dashboard', 'Main':'devices', 'Shares':'devices', 'Plugins':'plugins',
        'Docker':'lists', 'VMs':'lists', 'Settings':None, 'CustomTask':None,
        'CustomTask,DockerContainers,compose.manager':'lists', 'VMs,VMMachines':'lists',
        'CustomTask,PluginsStale':'plugins', 'AddContainer':'editors', 'AddVM':'editors', 'UpdateVM':'editors',
        'Syslog':'tools','Processes':'tools','Diagnostics':'tools','Vars':'tools'
    }.items():
        styles = routes[route]
        assert 'views.css' in styles
        selected = [s for s in styles if s.startswith('views-')]
        assert selected == ([f'views-{view}.css'] if view else []), (route, styles)
        # Keep list routes within 22 KiB. Dense widgets and storage tables
        # get page-specific rules, still below the former shared 27 KB sheet.
        limit = {'dashboard':25, 'devices':24}.get(view, 22)
        size = sum((ROOT/'src'/s).stat().st_size for s in ['views.css', *selected])
        assert size <= limit * 1024, (route, size, limit)
    assert 'stripes.css' not in routes['off']
    assert all('stripes.css' in routes[r] for r in ['striped', 'scheduled', 'panel'])
    for sheet in ('integration-compose.css', 'integration-tables.css', 'integration-utilities.css'):
        assert sheet not in routes['off'] and sheet in routes['scheduled'], sheet


def check_surfaces(browser):
    check_view_assets()
    defaults = json.loads(subprocess.check_output([
        'php', '-r', r"require 'src/lib/Integrations.php'; echo json_encode(\CrimsonCore\INTEGRATION_DEFAULTS);"
    ], cwd=ROOT))
    page = browser.new_page()
    try:
        for version, options in WEBGUI.items():
            page.set_content('<!doctype html><html data-crimson-core="crimson" data-crimson-core-apps="enhanced">'
                             '<body>' + native(*options) + (COMPANIONS if version == next(reversed(WEBGUI)) else '') + '</body></html>')
            # Native even-row tints exist before optional parent-only stripes.
            page.add_style_tag(content="""
              table.unraid tbody tr:nth-child(even) { background-color: var(--table-background-color) }
              table.tablesorter tbody tr:nth-child(even) { background-color: var(--dynamix-tablesorter-tbody-row-alt-bg-color) }
              .asga-ct { background-color: rgb(1, 2, 3) }
              .asga-ct .ct-btn { background-color: rgb(4, 5, 6) }
            """)
            for name in ('tokens', 'theme', 'views', 'views-dashboard', 'views-lists',
                         'views-devices', 'views-plugins', 'stripes', 'artwork', 'extras', 'integration',
                         'integration-dashboard', 'integration-tables', 'integration-compose',
                         'integration-utilities', 'integration-updates', 'apps'):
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
              css('#docker_list > tr:last-child','background-color') !== css('#docker_list .folder','background-color'),
              css('#docker_list .appname','font-weight') === '600',
              css('#docker_list .state','font-weight') === '600',
              css('#docker_list .folder-storage .appname','font-weight') === '400',
              css('#kvm_list .vm-name a','font-weight') === '600',
              ['#vid-alpha','.docker_readmore','.vmgraphics'].every(s => css(s,'font-variant-numeric')==='tabular-nums'),
              css('.desc_readmore','overflow-wrap') === 'anywhere',
              css('#sid-alpha span','color') !== 'rgb(38, 124, 168)',
              css('html','--crimson-core-api-version') === '1'
            ]""", options[0])
            assert all(result), (version, result)
            # FolderView 1–3 restore members without the sortable class.
            assert page.evaluate("""() => {
              const root = document.documentElement;
              const holder = document.querySelector('#docker_list .folder-storage tbody');
              const row = holder.firstElementChild;
              const vm = document.querySelector('#kvm_list > tr');
              row.className = vm.className = 'folder-element';
              const weight = r => getComputedStyle(r.querySelector('.appname,a')).fontWeight;
              for (const edition of ['1','2','3']) {
                root.dataset.ccFolderview = edition;
                if (weight(row) !== '400' || weight(vm) !== '600') return false;
                document.querySelector('#docker_list').append(row);
                if (weight(row) !== '600') return false;
                holder.append(row);
                if (weight(row) !== '400') return false;
              }
              delete root.dataset.ccFolderview;
              vm.className = row.className = 'sortable';
              return true;
            }"""), version
            page.locator('button[role="tab"]').first.focus()
            checks = page.evaluate("""strip => ({
              tabs: css('.tabs button','outline-offset') === '-3px' &&
                css('.tabs button','background-color') !== css('.tabs button:last-child','background-color'),
              panels: css('.Panel > a','align-content') === 'center' &&
                css('.user-list','border-radius')===css('.Panel','border-radius') &&
                css('.user-list .picture','object-fit') === 'contain',
              shares: ['#shareslist','#disk_list'].every(q=>css(q+' td:last-child','font-variant-numeric')==='tabular-nums') &&
                css('#shareslist .warning td','box-shadow').includes('inset'),
              notices: [['.upgrade_notice.done','success'],['.upgrade_notice.alert','danger'],['.ca_element_notice','warning']]
                .every(([q,k])=>css(q,'--crimson-core-notice')===css('html','--crimson-core-'+k)) &&
                css('p.notice','box-shadow').includes('inset'),
              task: !!document.querySelector('.nchan > #pluginProgressTitle.nchan-state') === strip &&
                css('#swaltext','tab-size')==='4',
              dialogs: ['#swalbody','.swal2-title','.ui-dialog-title'].every(q=>css(q,'overflow-wrap')==='anywhere')
            })""", options[2])
            assert all(checks.values()), (version, checks)
            assert page.evaluate("""() => {
              const row='#array_devices tr:last-child';
              const stripe=css(row,'background-color');
              attr('stripes',false);
              return stripe!==css(row,'background-color');
            }"""), version
        page.evaluate("""() => {
          window.ccChanges=0;
          window.fvChanges=0;
          window.addEventListener('folderviewplus:theme-change',()=>window.fvChanges++);
          window.addEventListener('crimson-core:theme-change',()=>window.ccChanges++);
          document.querySelector('#pluginProgressTitle').className='nchan-state nchan-error';
          document.querySelector('#sid-alpha').innerHTML='<input type="button" class="update" value="Update">';
        }""")
        page.add_script_tag(path=ROOT / 'src/integration.js')
        assert page.evaluate("css('#pluginProgressTitle','--cc-task')===css('html','--crimson-core-danger')")
        assert page.evaluate("window.ccChanges===1 && css('html','--input-text-color')!==''")
        page.evaluate("() => { document.documentElement.dataset.crimsonCore='violet'; attr('surface','glass'); }")
        assert page.evaluate("window.fvChanges") == 2  # declaration plus one palette/surface batch
        assert page.evaluate("css('.asga-ct','background-color')==='rgb(1, 2, 3)' && css('.ct-btn','background-color')==='rgb(4, 5, 6)'")
        assert page.evaluate("css('.asga-btn-off','background-image')==='none'")
        # Compare and release must not orphan the FolderView Plus registration.
        page.evaluate("""() => {
          document.querySelector('form').dataset.ccComparing='';
          document.documentElement.removeAttribute('data-crimson-core');
        }""")
        assert page.evaluate("!document.documentElement.hasAttribute('data-fvplus-theme-name') && window.fvChanges===3")
        page.evaluate("""() => {
          delete document.querySelector('form').dataset.ccComparing;
          document.documentElement.dataset.crimsonCore='crimson';
          // settings.js resets its previous draft and announces the restored appearance.
          document.dispatchEvent(new Event('crimson-core:appearance'));
        }""")
        assert page.evaluate("document.documentElement.dataset.fvplusThemeName==='Crimson Core' && window.fvChanges===4")
        switches = page.evaluate("""() => {
          const probes = {
            fv:['html','--input-text-color'], ca:['.ca_holder','background-image'],
            modern:['.asga-tile','background-image'], acp:['#acp-app','--acp-safe-text'],
            ig:['#impactguard-app','--ig-page'], pct:['.pct-support-preview','font-variant-numeric'],
            dvm:['#dvm-primary-thresholds input','font-variant-numeric'], ud:['#disk-table-body','background-color'],
            fcp:['#excludedFoldersList','box-shadow'], scripts:['#itemEditor','box-shadow'],
            updates:['#pluginList table','background-color'], temps:['#cpu-temp0','letter-spacing'],
            info:['table.small','background-color'], streams:['#active_streams','background-color'],
            files:['table.indexer','background-color'], gpu:['.gpu-util','letter-spacing'],
            nvidia:['td > p:has(input[name=drv_version])','box-shadow'], compose:['#PROJECTS_FOLDER','box-shadow'],
            ts:['#connectionTable','background-color'], connect:['#flashbackuptext','font-weight'],
            disklocation:['#tblDiskLocation','--cc-disk-map'],
            zfs:['#zfs_master','background-color']
          };
          const result={};
          for (const [name,probe] of Object.entries(probes)) {
            const key='link'+name;
            if (name === 'disklocation') attr(key,true);
            const before=css(...probe);
            attr(key,false);
            document.dispatchEvent(new Event('crimson-core:appearance'));
            result[key]=[before,css(...probe)];
            attr(key,true);
            document.dispatchEvent(new Event('crimson-core:appearance'));
            result[key].push(css(...probe));
          }
          return result;
        }""")
        # The page-gated companion styles have their own published DOM fixtures.
        from companions import switches as companion_switches
        assert set(switches) | set(companion_switches()) == {k for k in defaults if k.startswith('link')}
        for key, (on, off, restored) in switches.items():
            assert on != off and on == restored, (key, on, off, restored)
        assert page.evaluate("window.ccChanges") == 2 + 2 * len(switches)
        # Both Browse.page versions (direct table and newer scroll wrapper)
        # and both ZFS tables use the same styling with opt-out intact.
        assert page.evaluate("""() => {
          const files = document.querySelector('table.indexer'), zfs=document.querySelector('#zfs_master');
          const themed = el=>getComputedStyle(el).backgroundColor;
          const before = [themed(files),themed(zfs)];
          files.parentElement.replaceWith(files);
          zfs.classList.replace('zfs_table','zfs_snap_table');
          if (themed(files)!==before[0] || themed(zfs)!==before[1]) return false;
          attr('linkfiles',false); attr('linkzfs',false);
          return themed(files)!==before[0] && themed(zfs)!==before[1];
        }""")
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
