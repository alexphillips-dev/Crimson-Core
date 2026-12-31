r"""Compare Docker startup, list processing and rendering on loopback.

By default reproduce the per-control DOM and style reads offline. For the actual
7.4.1 row renderer, switches, tooltips and readmore pass --plugins /path/to/emhttp/plugins
--jquery /path/to/jquery.js --jquery-ui /path/to/jquery-ui.js (trusted local files).
Use --focus to repeat the 51-row Automatic workload in Basic and Advanced modes.
For a separate stress test of selectors affected by unrelated hidden siblings,
run from the repository root with trusted local jQuery and Unraid 7.4.1 files:

    python3 -B tests/docker_performance.py --stress \
        --plugins "$WEBGUI/emhttp/plugins" \
        --jquery "$JQUERY" --jquery-ui "$JQUERY_UI"
"""
import argparse
import json
import time
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright

from browser import host
import docker_native
from profiles_ui import seed


COUNTS = (25, 50, 51, 100, 200)
ENDPOINT = '/plugins/dynamix.docker.manager/include/DockerContainers.php'
CACHES = ('cold', 'warm')
# Relative to the same browser with the theme bypassed. The initial switch
# regression cost roughly 10x. Give navigation and frame scheduling more slack.
BUDGETS = {'startup': (3, 75), 'insertion': (3, 20), 'tooltips': (3, 20), 'switches': (2, 25),
           'view': (3, 20), 'readmore': (2, 25), 'sizing': (3, 25), 'processing': (2, 25),
           'rendering': (3, 50), 'total': (2, 50),
           # Allow initial design and header layout. An extra style flush for
           # each switch should fail even when the host CPU is very fast.
           'RecalcStyleCount': (1.04, 12), 'LayoutCount': (1.04, 12)}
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
OFFLINE_SWITCHES = """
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
"""

RENDER = """async (endpoint, native, beforePaint) => {
    const list = document.getElementById('docker_list');
    const fixed = new URLSearchParams(location.search).get('resize') === '1';
    const advanced = new URLSearchParams(location.search).get('advanced') === '1';
    const response = await fetch(endpoint, {cache:'no-store'});
    if (!response.ok) throw Error('Docker list failed');
    const html = await response.text();
    const start = performance.now();
    if (native) {
        if (list.rows.length) $('.TS_tooltip').tooltipster('destroy');
        $('#docker_list').html(html);
    } else list.innerHTML = html;
    const inserted = performance.now();
    if (native) nativeTooltips();
    const tips = performance.now();
    if (native) {
        $('.autostart').switchButton({labels_placement:'right',on_label:'On',off_label:'Off'});
    } else {
""" + OFFLINE_SWITCHES + """    }
    const controls = performance.now();
    if (advanced) {
        if (native) { $('.advanced').show(); $('.basic').hide(); }
        else for (const el of document.querySelectorAll('.advanced'))
            el.style.display = el.matches('td,th') ? 'table-cell' : 'block';
    }
    const presented = performance.now();
    if (native) nativeReadmore();
    const expanded = performance.now();
    if (native) $('input.autostart').each(function() {
        const wait = $('#'+this.id.replace('auto','wait'));
        if (advanced && this.checked) wait.show(); else wait.hide();
    });
    const sizing = performance.now();
    if (fixed) {
        // DockerContainers.page reads and writes cell widths one at a time.
        const table = list.closest('table');
        table.tHead.classList.remove('fixed');
        list.classList.remove('fixed');
        for (const cell of table.querySelectorAll('thead tr th,tbody tr td')) {
            if (native) $(cell).width($(cell).width());
            else cell.style.width = getComputedStyle(cell).width;
        }
        table.tHead.classList.add('fixed');
        list.classList.add('fixed');
    }
    list.offsetHeight;
    const finished = performance.now();
    // Two frame callbacks approximate the first rendering opportunity after
    // the synchronous list work. This is not a hardware paint measurement.
    await new Promise(done => requestAnimationFrame(() => { beforePaint?.(); requestAnimationFrame(done); }));
    const frame = performance.now();
    for (const row of list.rows) {
        const input = row.querySelector('input.autostart');
        const track = row.querySelector('.switch-button-background');
        if (!track?.querySelector('.switch-button-button') || input.checked !== input.defaultChecked ||
            track.classList.contains('checked') !== input.checked)
            throw Error('Missing switch or incorrect autostart value at row ' + row.rowIndex);
    }
    if ((getComputedStyle(list.querySelector('td.advanced')).display !== 'none') !== advanced)
        throw Error('Wrong Docker presentation mode');
    if (native && (!list.querySelector('.TS_tooltip.tooltipstered') ||
        list.querySelectorAll('.switch-button-background').length !== list.rows.length ||
        !list.querySelector('.readmore-js-section'))) throw Error('Missing native list widget');
    window.sample = {insertion: inserted - start, tooltips: native ? tips - inserted : 0,
        switches: controls - tips, view: presented - controls + sizing - expanded,
        readmore: native ? expanded - presented : 0, sizing: fixed ? finished - sizing : 0,
        processing: finished - start, rendering: frame - finished, total: frame - start};
}"""


def check_route(page):
    assert page.locator('html').get_attribute('data-crimson-core') == 'obsidian'
    assert page.locator('link[href*="/crimson-core/integration.css"]').count() == 1
    assert not page.locator('script[data-ports],link[href*="ports.css"]').count()
    # A selector gated on an absent editor can still force Chromium to check
    # the entire body while Unraid builds the list. Include nested @media rules.
    leaks = page.evaluate(r"""() => {
        const forbidden = /\.autoUpdate(?:Docker|Plugin)|(?:\bbody|\bhtml|:root):has\(|#(?:cc-background|crimson-core-login)-dialog/;
        return Array.from(document.styleSheets)
            .filter(sheet => sheet.href?.includes('/plugins/crimson-core/'))
            .flatMap(sheet => Array.from(sheet.cssRules, rule => rule.cssText.match(forbidden)?.[0]))
            .filter(Boolean);
    }""")
    assert not leaks, ('Unrelated or document-wide CSS on Docker/VM page', leaks)


def measure(page, client, url, count, theme, cache):
    page.goto(url)
    page.wait_for_function('window.sample || window.failure', timeout=60000)
    failure = page.evaluate('window.failure')
    assert not failure, failure
    counts = {entry['name']: entry['value'] for entry in client.send('Performance.getMetrics')['metrics']
              if entry['name'] in ('RecalcStyleCount', 'LayoutCount')}
    assert len(counts) == 2 and min(counts.values()) > 0, counts
    actual = page.locator('#docker_list > tr.sortable').count()
    assert actual == count, (actual, count, url)
    if theme:
        check_route(page)
        page.locator('#header .crimson-core-live').wait_for(state='attached')
    else:
        assert page.locator('html').get_attribute('data-crimson-core') is None
    page.evaluate('document.fonts.ready.then(() => true)')
    resources = page.evaluate("""() => performance.getEntriesByType('resource').map(r => ({
        path:new URL(r.name).pathname, start:r.startTime, transfer:r.transferSize, size:r.encodedBodySize
    }))""")
    requests = [r for r in resources if r['path'] == ENDPOINT]
    assert len(requests) == 1, requests
    assets = [r for r in resources if r['path'].startswith('/plugins/crimson-core/')]
    paths = [r['path'].removeprefix('/plugins/crimson-core/') for r in assets]
    transfers = [path for path, r in zip(paths, assets) if r['transfer']]
    size = sum(r['transfer'] for r in assets)
    if theme:
        # CSS fallback and live artwork may both resolve an SVG. A second
        # network transfer or a duplicate stylesheet/script is a regression.
        assert {'assets/relay.svg', 'assets/relay-wide.svg', 'integration.css'} <= set(paths), assets
        assert 'apps.js' not in paths and 'timing.js' not in paths
        scene = assets[paths.index('scenes.js')]
        assert scene['start'] >= requests[0]['start'], (scene, requests)
        assert all(r['size'] for r in assets), assets
        assert all(paths.count(path) == 1 for path in paths if path.endswith(('.js', '.css'))), paths
        assert sorted(transfers) == (sorted(set(paths)) if cache == 'cold' else []), (cache, assets)
        assert len(assets) <= 16 and size <= 180 * 1024, assets
    else:
        assert not assets, assets
    return dict(page.evaluate('window.sample'), **counts, startup=requests[0]['start'],
                entries=len(paths), transfers=len(transfers), transferred=size)


def compare(samples, label):
    failures = []
    for cache in CACHES:
        timings = []
        for key, (factor, slack) in BUDGETS.items():
            baseline, themed = [median(r[key] for r in samples[cache][mode]) for mode in (False, True)]
            timings.append(f'{key} {baseline:.1f}/{themed:.1f}')
            if themed > factor * baseline + slack:
                failures.append((label, cache, key, baseline, themed))
        resource = samples[cache][True][-1]
        print(label, cache, *timings, f"entries {resource['entries']}, transfers {resource['transfers']}, "
              f"{resource['transferred']} B", flush=True)
    return failures


def rendering_matrix(page, client, origin, config, defaults):
    """Trace synthetic list visits separately so tracing never biases the timing gate."""
    phases = ('UpdateLayoutTree', 'Layout', 'Paint')
    events = []
    def collect(batch):
        # Keep only durations. Trace payloads can contain URLs and DOM details.
        events.extend((e['name'], e['dur']) for e in batch['value']
                      if e.get('name') in phases and e.get('ph') == 'X' and 'dur' in e)
    client.on('Tracing.dataCollected', collect)
    for name, patch in [
        ('basic', dict(animated=False, ambient='off', reduce=True)),
        ('grid', dict(holidays=True, surface='terminal')),
        ('map', dict(ambient='terrain', surface='glass')),
        ('contrast', dict(contrast=True, ambient='circuit')),
    ]:
        config.write_text(json.dumps(defaults | patch))
        client.send('Network.clearBrowserCache')
        for cache in CACHES:
            events.clear()
            done = []
            client.once('Tracing.tracingComplete', lambda _: done.append(True))
            client.send('Tracing.start', {'categories':'devtools.timeline','transferMode':'ReportEvents'})
            try:
                page.goto(origin + '/Docker')
                page.wait_for_function('window.sample || window.failure')
                assert not page.evaluate('window.failure')
                if patch.get('animated', True):
                    page.locator('#header .crimson-core-live').wait_for(state='attached')
                page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
            finally:
                client.send('Tracing.end')
            deadline = time.monotonic() + 10
            while not done and time.monotonic() < deadline:
                page.wait_for_timeout(20)
            totals = {key: round(sum(d for event,d in events if event == key)/1000, 2) for key in phases}
            assert done and all(totals.values()), (name, cache, totals)
            assets = page.evaluate("""() => performance.getEntriesByType('resource')
                .filter(r=>new URL(r.name).pathname.startsWith('/plugins/crimson-core/'))
                .map(r=>[new URL(r.name).pathname.split('/').pop(),r.transferSize])""")
            paths = [key for key,_ in assets]
            assert sorted(k for k in paths if k.startswith('views')) == ['views-lists.css','views.css']
            assert [k for k in paths if k.startswith('texture-')] == (['texture-terrain.svg'] if name=='map' else [])
            assert ('scenes.js' in paths) == (name!='basic')
            if cache == 'warm':
                assert not any(size for _,size in assets), assets
            print('Docker rendering (ms)', name, cache, totals)
    client.remove_listener('Tracing.dataCollected', collect)


# All mutations are confined to the loopback benchmark. Capture paint work
# before restoring it at the first frame, including the extra style flush.
def widget_probe(page, client, url, runs):
    print(url.split('?')[1], runs, 'refreshes per variant')
    variants = ('normal', 'paint-late', 'no-scroll-cue')
    measurements = {key: [] for key in variants}
    for cycle in range(runs + 1):
        for key in (variants if cycle % 2 else reversed(variants)):
            page.goto(url)
            page.wait_for_function('window.sample || window.failure')
            assert not page.evaluate('window.failure')
            page.evaluate('document.fonts.ready')
            page.wait_for_function("!jQuery(':animated').length")
            page.evaluate("""variant => {
              window.deferred = [];
              const sheet = [...document.styleSheets].find(s=>s.href?.includes('/crimson-core/views-lists.css'));
              function strip(rules) {
                for (const rule of rules) {
                  if (rule.cssRules) strip(rule.cssRules);
                  if (!rule.style) continue;
                  for (const prop of ['box-shadow','background-color','color','border-radius']) {
                    const value = rule.style.getPropertyValue(prop);
                    if (!value) continue;
                    deferred.push(() => rule.style.setProperty(prop,value));
                    rule.style.removeProperty(prop);
                  }
                }
              }
              if (variant === 'paint-late') {
                strip(sheet.cssRules);
                if (!deferred.length) throw Error('No paint rules found');
              }
              if (variant === 'no-scroll-cue') {
                const style = document.createElement('style');
                style.textContent = '.TableContainer{container-type:normal!important}.TableContainer::before{content:none!important}';
                document.head.append(style);
              }
              window.geometry = () => [...document.querySelectorAll('#docker_list > tr')].map(row =>
                [row.offsetTop,row.offsetWidth,row.offsetHeight]);
              void document.body.offsetHeight;
            }""", key)
            before = page.evaluate("geometry()")
            initial = perf(client)
            page.evaluate('(' + RENDER + ')("' + ENDPOINT + """",true,() => {
              const initial = JSON.stringify(geometry());
              deferred.forEach(apply => apply());
              window.stableGeometry = initial === JSON.stringify(geometry());
            })""")
            sample = page.evaluate('window.sample')
            costs = perf(client)
            assert page.evaluate('window.stableGeometry')
            page.wait_for_function("!jQuery(':animated').length")
            assert before == page.evaluate('geometry()'), key
            assert page.evaluate("""[...document.querySelectorAll('#docker_list .docker_readmore')].every(
                el => getComputedStyle(el).fontVariantNumeric === 'tabular-nums')""")
            section = page.locator('.readmore-js-section').first
            height = section.bounding_box()['height']
            toggle = page.locator('.readmore-js-toggle').first
            toggle.click()
            page.wait_for_function("!jQuery(':animated').length")
            assert section.bounding_box()['height'] > height
            toggle.click()
            page.wait_for_function("!jQuery(':animated').length")
            assert section.bounding_box()['height'] == height
            if cycle:
                measurements[key].append([sample['switches'], sample['readmore'], sample['total'],
                                          *[1000 * (b-a) for a,b in zip(initial,costs)]])
    for key, series in measurements.items():
        print(key, 'switches, readmore, total, style, layout (ms)', [round(median(v),2) for v in zip(*series)])


def perf(client):
    stats = {r['name']:r['value'] for r in client.send('Performance.getMetrics')['metrics']}
    return stats['RecalcStyleDuration'], stats['LayoutDuration']

def run(browser, origin, tmp, args):
    file, cfg = seed(tmp)
    cfg.update(palette='obsidian', art='relay', holidays=True, integration=True, linkupdates=True, ambient='grid',
               surface='terminal', font='mono', linkfv=True, stripes=False)
    file.write_text(json.dumps(cfg))
    (tmp / 'cache-assets').touch()
    page = browser.new_page(viewport={'width': 1920, 'height': 911})
    # Match the ordinary day with Holidays enabled from the captured workload.
    page.set_extra_http_headers({'X-Fixture-Date': '2026-12-26 12:00'})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(origin + '/VMs')
    check_route(page)
    client = page.context.new_cdp_session(page)
    client.send('Network.enable')
    client.send('Performance.enable')
    endpoint = tmp / ENDPOINT.lstrip('/')
    endpoint.parent.mkdir(parents=True, exist_ok=True)
    endpoint.write_text("<?php readfile(__DIR__ . '/rows.html');")
    assets = docker_native.prepare(tmp, args) if args.plugins else TABLE
    render = f'({RENDER})("{ENDPOINT}", {json.dumps(bool(args.plugins))}).catch(e => window.failure = String(e))'
    script = f'<script>document.addEventListener("DOMContentLoaded", () => {render})</script>'
    # A large hidden subtree outside the list amplifies the cost of selectors
    # such as body:has(...). This is synthetic stress, not a model of user data.
    ballast = ''
    if args.stress:
        ballast = '<div hidden>' + '<div><span><a title="hover">Example</a></span></div>' * 20000 + '</div>'
        print('Stress mode: 60,000 unrelated hidden descendants')
    (tmp / 'workload.html').write_text(assets + ballast + script, encoding='utf-8')
    print('Docker', 'native widgets' if args.plugins else 'offline switch layout', 'bypass/theme (ms)')

    def populate(count):
        html = docker_native.rows(args.plugins, count) if args.plugins else ''.join(row(i) for i in range(count))
        endpoint.with_name('rows.html').write_text(html, encoding='utf-8')

    if args.profile_widgets:
        populate(53)
        for advanced in (0, 1):
            widget_probe(page, client, f'{origin}/Docker?resize=0&advanced={advanced}', args.profile_widgets)
        assert not errors, errors
        page.close()
        return

    focused = args.focus or args.stress
    for index, count in enumerate((51,) if focused else COUNTS):
        populate(count)
        for fixed, advanced in ([(0, 0), (0, 1)] if count == 51 else [(0, 0), (1, 0)]):
            label = f"{count} {'fixed' if fixed else 'auto'} {'advanced' if advanced else 'basic'}"
            samples = {cache: {False: [], True: []} for cache in CACHES}
            # Repeat the 51- and 100-row scenarios and confirm timing outliers
            # with three paired runs. Structural and resource checks fail at once.
            repeat = count in (51, 100) and not fixed
            for cycle in range(3):
                first = bool((index + fixed + cycle) % 2)
                for theme in (first, not first):
                    client.send('Network.clearBrowserCache')
                    for cache in CACHES:
                        url = f'{origin}/Docker?resize={fixed}&advanced={advanced}&cache={cache}' + ('' if theme else '&crimson-core=off')
                        samples[cache][theme].append(measure(page, client, url, count, theme, cache))
                        if args.plugins and index == 0 and cycle == 0:
                            # Outside the timed interval. No POST handler is registered.
                            page.locator('.switch-button-background').first.click()
                            assert page.locator('input.autostart').first.is_checked()
                        assert not errors, errors
                if cycle == 1 or (cycle == 0 and repeat):
                    continue
                failures = compare(samples, label)
                if not failures:
                    break
            assert not failures, failures
    if not focused:
        populate(100)
        rendering_matrix(page, client, origin, file, cfg)
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile-widgets', type=int, metavar='N',
                        help='Compare N native refreshes per styling strategy in Basic and Advanced')
    parser.add_argument('--focus', action='store_true', help='Run just the 51-row comparison')
    parser.add_argument('--stress', action='store_true', help='Run 51 rows with 60,000 hidden sibling descendants')
    for option in ('--plugins', '--jquery', '--jquery-ui'):
        parser.add_argument(option, type=Path)
    args = parser.parse_args()
    paths = (args.plugins, args.jquery, args.jquery_ui)
    if args.profile_widgets is not None and (not all(paths) or args.profile_widgets < 1):
        parser.error('--profile-widgets requires a positive count and all native paths')
    if any(paths) and not all(paths):
        parser.error('Pass --plugins, --jquery and --jquery-ui together')
    with host() as (origin, tmp), sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            run(browser, origin, tmp, args)
        finally:
            browser.close()
