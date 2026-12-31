"""Exercise the actual comparison through both installed list routes on loopback.

The 53 rows, 24 folders and seven nested folders reproduce the *shape* of the
reported workload. Only synthetic data, host widgets and folder moves are used.
Use tests/folderview_perf.mjs for the separate production FolderView Plus run.
"""
import argparse
import json
from statistics import median

from playwright.sync_api import sync_playwright

from browser import host, open_section, SETTINGS
from docker_performance import ENDPOINT, OFFLINE_SWITCHES, TABLE, row
from folderview_matrix import SURFACES
from profiles_ui import seed

VM_ENDPOINT = '/plugins/dynamix.vm.manager/include/VMMachines.php'
MEMBERS, FOLDERS, NESTED = 53, 24, 7


def vm_rows(i):
    # VMMachines.php uses adjacent parent and detail rows. Only parents count.
    return f"""<tr class="sortable" parent-id="{i}">
        <td class="vm-name"><span class="inner"><a href="#">guest-{i}</a></span></td>
        <td>Linux</td><td>2</td><td>4 GiB</td><td>Disk</td><td>VNC</td><td>Bridge</td>
        <td><input type="checkbox" class="autostart" uuid="00000000-0000-4000-8000-{i:012d}"
                  {'checked' if i % 4 else ''}></td></tr>
        <tr child-id="{i}" style="display:none"><td colspan="8">Details</td></tr>"""


def setup(tmp, surface):
    """Mount the same nested fixture for paired timings and idle checks."""
    table, listing, cell, kind = SURFACES[surface]
    docker = surface == 'Docker'
    route = ENDPOINT if docker else VM_ENDPOINT
    endpoint = tmp / route.lstrip('/')
    endpoint.parent.mkdir(parents=True, exist_ok=True)
    endpoint.write_text(''.join((row if docker else vm_rows)(i) for i in range(MEMBERS)), encoding='utf-8')
    markup = TABLE if docker else f"""<div class="TableContainer"><table class="tablesorter" id="{table}">
      <tbody id="{listing}"></tbody></table></div>"""
    (tmp/'workload.html').write_text(markup + f"""
<style>
.folder-storage {{ display:none }}
.switch-button-background {{ display:inline-block; position:relative }}
.switch-button-button {{ position:absolute }}
</style>
<script>
const folderEvents = new EventTarget();
document.addEventListener('DOMContentLoaded', async () => {{
    const list = document.getElementById('{listing}');
    const response = await fetch('{route}', {{cache:'no-store'}});
    if (!response.ok) throw Error('List failed');
    list.innerHTML = await response.text();
    {OFFLINE_SWITCHES}
    // Give the timing observer the real insertion boundary before storage.
    queueMicrotask(() => {{
        const emit = edge => folderEvents.dispatchEvent(new Event('{kind}-'+edge+'-folders-creation'));
        emit('pre');
        const members = [...list.rows].filter(el=>el.matches('.sortable'));
        const folders = Array.from({{length:{FOLDERS}}},(_,i)=>{{
            const folder = list.insertRow();
            folder.className = 'folder sortable';
            folder.innerHTML = '<td class="{cell} folder-name"><button class="folder-appname">Group '+i+
                '</button></td><td><div class="folder-storage"></div></td>';
            return folder;
        }});
        const store = (i, ...rows) => folders[i].querySelector('.folder-storage').append(...rows);
        members.forEach((el,i)=>{{
            el.classList.add('folder-element');
            const detail = el.nextElementSibling;
            store(i % folders.length, el, ...(detail?.hasAttribute('child-id') ? [detail] : []));
        }});
        for (let i = 0; i < {NESTED}; ++i) {{
            const child = folders[folders.length-1-i];
            child.classList.add('fv-folder-is-child');
            store(i,child);
        }}
        emit('post');
        window.listReady = true;
    }});
}});
</script>""", encoding='utf-8')


# Report hardware-sensitive local targets separately from workload and
# measurement integrity. On an unloaded reference machine --strict also gates
# the median differences. Short fixtures can spend an entire interval in a
# single frame, so wall-clock targets must not make shared CI flaky.
BUDGETS = {
    'responseToFrameMs': (1.05, 0),
    'folderBuildMs': (1, 20),
    'forcedLayoutMs': (1, 30),
    'blockingMs': (1, 50),
}


def evaluate(samples):
    result = {}
    for key, (factor, slack) in BUDGETS.items():
        native, theme = [[s[key] for s in samples[mode]] for mode in ('native', 'theme')]
        paired = [b - a for a, b in zip(native, theme)]
        limit = factor * median(native) + slack
        result[key] = dict(native=median(native), theme=median(theme), delta=median(theme)-median(native),
                           paired=paired, limit=round(limit, 2), withinBudget=median(theme) <= limit)
    return result


def verify_budgets():
    # Lock both exact thresholds and the first millisecond over each one.
    base = dict.fromkeys(BUDGETS, 100)
    limit = dict(responseToFrameMs=105, folderBuildMs=120, forcedLayoutMs=130, blockingMs=150)
    over = {k: v + 1 for k, v in limit.items()}
    for values, expected in [([base, limit, over], True), ([over, base, over], False)]:
        result = evaluate(dict(native=[base]*3, theme=values))
        assert all(v['withinBudget'] == expected for v in result.values()), result


def compare(page, tmp, origin, surface, runs):
    setup(tmp, surface)
    samples = {'native': [], 'theme': []}
    for _ in range(runs):
        page.goto(origin + SETTINGS)
        page.evaluate("s=>sessionStorage.removeItem('cc-compare-'+s)", surface)
        open_section(page, 'advanced')
        page.get_by_text('Compare ' + surface, exact=True).click()
        page.wait_for_url(origin + SETTINGS + '#cc-timings-' + surface, timeout=40000)
        data = page.evaluate("s=>JSON.parse(sessionStorage.getItem('cc-compare-'+s))", surface)
        for mode in samples:
            assert len(data[mode]) == 3
            for s in data[mode]:
                assert s['context'] == data['native'][0]['context']
                assert (s['rowCount'], s['collapsedRowCount'], s['visibleRowCount'],
                        s['folderCount'], s['nestedFolderCount']) == (MEMBERS, MEMBERS, 0, FOLDERS, NESTED)
                assert s['folderReadyMs'] >= s['folderStartMs'] and 'folderFrameMs' in s
                assert abs(s['responseToFrameMs'] - s['processingMs'] - s['frameMs']) <= 1
                assert 0 <= s['blockingMs'] <= s['observationEndMs']
                total = s['beforeResponseLayoutMs'] + s['processingLayoutMs'] + s['afterInsertionLayoutMs']
                assert 0 <= s['forcedLayoutMs'] and abs(s['forcedLayoutMs'] - total) <= 1
                assert ('appearanceUs' in s) == (mode == 'theme')
            samples[mode].extend(data[mode])
    results = evaluate(samples)
    print(surface, '53 collapsed members, 24 folders, 7 nested, ms', json.dumps(results), flush=True)
    return [surface + ' ' + key for key, row in results.items() if not row['withinBudget']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=int, default=1, help='Six-visit runs per surface')
    parser.add_argument('--strict', action='store_true', help='Enforce wall-clock budgets on a quiet reference host')
    args = parser.parse_args()
    if args.runs < 1:
        parser.error('--runs must be positive')
    verify_budgets()
    with host() as (origin, tmp), sync_playwright() as pw:
        config, defaults = seed(tmp)
        config.write_text(json.dumps(defaults | dict(performance='custom', palette='obsidian', art='ghost', ambient='grid',
                              surface='terminal', holidays=True, stripes=False, motion=False)))
        (tmp/'cache-assets').touch()
        browser = pw.chromium.launch()
        try:
            page = browser.new_page(viewport=dict(width=1920, height=911))
            page.set_extra_http_headers({'X-Fixture-Date': '2026-12-26 12:00'})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            misses = []
            for surface in SURFACES:
                misses.extend(compare(page, tmp, origin, surface, args.runs))
            assert not errors, errors
            if misses:
                print('Above local targets:', ', '.join(misses))
                if args.strict:
                    raise SystemExit(1)
        finally:
            browser.close()


if __name__ == '__main__':
    main()
