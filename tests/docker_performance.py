"""Check Docker list rendering, independently of network and server latency.

By default reproduce the per-control DOM and style reads offline. For the actual
Unraid switch and readmore implementations pass --plugins /path/to/emhttp/plugins
--jquery /path/to/jquery.js --jquery-ui /path/to/jquery-ui.js (trusted local files).
"""
import argparse
import json
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright

from browser import host
from profiles_ui import seed


COUNT = 100
TABLE = """
<style>
.advanced { display:none }
.switch-button-background { display:inline-block; position:relative }
.switch-button-button { position:absolute }
</style>
<div class="TableContainer"><table id="docker_containers" class="tablesorter shift">
<thead><tr><th>Application</th><th>Version</th><th>Network</th><th>Container IP</th>
<th>Container Port</th><th>LAN IP:Port</th><th>Volume Mappings</th>
<th class="load advanced">CPU and memory</th><th class="nine">Autostart</th><th>Uptime</th></tr></thead>
<tbody id="docker_list" class="js-fill-available-height"></tbody></table></div>
"""


def row(i):
    # DockerContainers.php, Unraid 7.4.1. All names, paths and addresses are samples.
    key = f'{i+4096:012x}'
    return f"""
<tr class="sortable"><td class="ct-name"><i class="fa fa-arrows-v mover orange-text"></i>
<span class="outer"><span id="{key}" class="hand"><i class="icon-docker img"></i></span>
<span class="inner"><span class="appname"><a class="exec">service-{i}</a></span><br>
<i id="load-{key}" class="fa fa-play started green-text"></i><span class="state">started</span></span></span></td>
<td class="updatecolumn"><span class="green-text">up-to-date</span></td>
<td><span class="docker_readmore">bridge</span></td><td><span class="docker_readmore">192.0.2.{i}</span></td>
<td><span class="docker_readmore">8080:TCP</span></td><td><span class="docker_readmore">192.0.2.1:{8100+i}</span></td>
<td><span class="docker_readmore">/config → /data/service-{i}<br>/media → /data/media<br>/tmp → /data/tmp</span></td>
<td class="advanced"><span class="cpu-{key}">0%</span><div class="usage-disk mm"><span id="cpu-{key}"></span></div></td>
<td><input type="checkbox" id="{key}-auto" class="autostart" container="service-{i}" {'checked' if i%4 else ''}>
<span id="{key}-wait" style="display:none">wait<input class="wait" type="number" placeholder="0"></span></td>
<td>Up 3 days<div>Created 4 weeks ago</div></td></tr>"""


# DOM shape, label placement and sizing follow jquery.switchbutton.js. The widget
# interleaves writes and style reads per row, which a single final reflow misses.
RENDER = """([html, native]) => {
    const list = document.getElementById('docker_list');
    const start = performance.now();
    list.innerHTML = html;
    const inserted = performance.now();
    if (native) {
        $('.autostart').switchButton({labels_placement:'right',on_label:'On',off_label:'Off'});
    } else {
        for (const input of list.querySelectorAll('input.autostart')) {
            input.style.display = 'none';
            input.insertAdjacentHTML('afterend',
                '<div class="switch-button-background"><div class="switch-button-button"></div></div>' +
                '<span class="switch-button-label off">Off</span><span class="switch-button-label on">On</span>');
            const track = input.nextElementSibling;
            const knob = track.firstElementChild;
            const off = track.nextElementSibling;
            const on = off.nextElementSibling;
            for (const [node, width] of [[track, 25], [knob, 12]]) {
                getComputedStyle(node).boxSizing;
                node.style.width = width + 'px';
                getComputedStyle(node).boxSizing;
                node.style.height = '11px';
            }
            (input.checked ? off : on).style.display = 'none';
            track.classList.toggle('checked', input.checked);
            getComputedStyle(knob).left;
            knob.style.left = input.checked ? '12px' : '-1px';
        }
    }
    const controls = performance.now();
    if (native) $('.docker_readmore').readmore({maxHeight:32});
    list.offsetHeight;
    const finished = performance.now();
    for (const row of list.rows) {
        const input = row.querySelector('input.autostart');
        const track = row.querySelector('.switch-button-background');
        if (!track?.querySelector('.switch-button-button') || input.checked !== input.defaultChecked ||
            track.classList.contains('checked') !== input.checked)
            throw Error('Missing switch or incorrect autostart value at row ' + row.rowIndex);
    }
    return {switches: controls - inserted, total: finished - start};
}"""


def add_native(page, args):
    dyn = args.plugins / 'dynamix'
    page.add_style_tag(path=dyn / 'styles/jquery.switchbutton.css')
    page.add_style_tag(path=args.plugins / 'dynamix.docker.manager/sheets/DockerContainers.css')
    for path in [args.jquery, args.jquery_ui, dyn / 'javascript/jquery.switchbutton.js']:
        page.add_script_tag(path=path)
    # Load only the standalone plugin. The rest of dynamix.js needs a real host.
    source = (dyn / 'javascript/dynamix.js').read_text().splitlines()
    widget = next((line for line in source if 'plugin_' in line and 'readmore' in line and ')(jQuery)' in line), None)
    assert widget, 'Expected Unraid 7.4.1 readmore implementation in dynamix.js'
    page.add_script_tag(content=widget)


def check_route(page):
    assert page.locator('html').get_attribute('data-crimson-core') == 'obsidian'
    assert page.locator('link[href*="/crimson-core/integration.css"]').count() == 1
    assert not page.locator('script[data-ports],link[href*="ports.css"]').count()
    assert not page.evaluate("""() => Array.from(document.styleSheets).some(sheet =>
        Array.from(sheet.cssRules).some(rule => /\\.autoUpdate(?:Docker|Plugin)/.test(rule.cssText)))"""), \
        'Auto Update Applications rules leaked into a workload page'


def run(browser, origin, tmp, args):
    file, cfg = seed(tmp)
    cfg.update(palette='obsidian', art='relay', holidays=False, integration=True, linkupdates=True, ambient='grid')
    file.write_text(json.dumps(cfg))
    page = browser.new_page(viewport={'width': 1920, 'height': 911})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(origin + '/VMs')
    check_route(page)
    (tmp / 'workload.html').write_text(TABLE)
    rows = ''.join(row(i) for i in range(COUNT))
    samples = {'bypass': [], 'theme': []}
    # Pair runs on this machine and reverse order to reduce cache and scheduling bias.
    for cycle in range(6):
        for mode in (samples if cycle % 2 else reversed(samples)):
            page.goto(origin + '/Docker' + ('?crimson-core=off' if mode == 'bypass' else ''))
            if mode == 'theme':
                check_route(page)
            else:
                assert page.locator('html').get_attribute('data-crimson-core') is None
            if args.plugins:
                add_native(page, args)
            page.evaluate('document.fonts.ready.then(() => true)')
            result = page.evaluate(RENDER, [rows, bool(args.plugins)])
            assert page.locator('#docker_list > tr.sortable').count() == COUNT
            if args.plugins and cycle == 0:
                # Check a real click outside the measured interval. The fixture
                # never registers Unraid's POST handler or writes any settings.
                page.locator('.switch-button-background').first.click()
                assert page.locator('input.autostart').first.is_checked()
            if cycle:
                samples[mode].append(result)
    assert not errors, errors
    page.close()
    print('Docker rows', COUNT, 'native widget' if args.plugins else 'offline switch layout')
    for key in ['switches', 'total']:
        baseline, themed = [median(r[key] for r in values) for values in samples.values()]
        print(key, f'bypass {baseline:.1f} ms, themed {themed:.1f} ms')
        # The original cascading style regression multiplied startup cost by
        # roughly ten. Allow jitter on shared workers and very fast baselines.
        assert themed < 4 * baseline + 25, (key, samples)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('--plugins', '--jquery', '--jquery-ui'):
        parser.add_argument(option, type=Path)
    args = parser.parse_args()
    if any(vars(args).values()) and not all(vars(args).values()):
        parser.error('Pass --plugins, --jquery and --jquery-ui together')
    with host() as (origin, tmp), sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            run(browser, origin, tmp, args)
        finally:
            browser.close()
