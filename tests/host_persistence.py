"""Run paired browser writes against trusted local Unraid WebGUI 7.4.1 source.

See docs/HOST-SIMULATION.md. The host fixture runs on loopback. All mutations
go to PHP CLI processes in fresh temporary directories, never to a WebGUI.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import parse_qsl, urlsplit

from playwright.sync_api import expect, sync_playwright

from browser import host
from docker_native import rows
from folderview_matrix import SURFACES
from profiles_ui import seed


def between(source, start, end):
    offset = source.index(start)
    return source[offset:source.index(end, offset)]


def handlers(plugins, surface):
    """Extract the native callbacks alongside the matching persistence code."""
    docker = surface == 'Docker'
    owner = 'dynamix.' + ('docker' if docker else 'vm') + '.manager'
    root = plugins / owner
    page = (root / ('DockerContainers.page' if docker else 'VMMachines.page')).read_text()
    sort = between(page, 'function LockButton()' if docker else 'var sortableHelper =',
                   'function scheduleNextLoad(' if docker else 'function loadlist()')
    # The top-navigation branches only update the padlock glyph.
    sort = re.sub(r'<\?[^?]*\?>', '', sort)
    controls = between(page, "$('.autostart').switchButton(",
                       "if ($.cookie('docker_listview_mode')==" if docker else "$('div.spinner.fixed').hide(")
    script = """
    const cookies = {docker_listview_mode:'advanced'};
    $.cookie = (key, value) => value === undefined ? cookies[key] : cookies[key] = value;
    $.removeCookie = key => delete cookies[key];
    """ + sort + controls + '\nLockButton();'
    include = root / 'include'
    prefs = (include / 'UserPrefs.php').read_text()
    payload = {}
    if docker:
        header = between((include / 'DockerClient.php').read_text(), 'function var_split(', '\n}') + '\n}\n'
        header += "$autostart_file = 'autostart'; $user_prefs = 'order';\n"
        config = (include / 'UpdateConfig.php').read_text()
        payload['UpdateConfig.php'] = header + between(config, "switch ($_POST['action'])", "case 'templates':") + '}'
    else:
        header = "$user_prefs = 'order';\n"
        # Keep the VMajax autostart branch. Replace only its libvirt backend.
        action = between((include / 'VMajax.php').read_text(), "case 'domain-autostart':", "case 'domain-start':")
        payload['VMajax.php'] = """
        function requireLibvirt() {}
        $lv = new class {
            function domain_set_autostart($id, $value) {
                $map = json_decode(file_get_contents('domains'), true);
                if (!array_key_exists($id, $map)) throw new Exception('Unknown VM');
                $map[$id] = $value;
                return file_put_contents('domains', json_encode($map));
            }
            function domain_get_autostart($id) {
                return json_decode(file_get_contents('domains'), true)[$id];
            }
        };
        $domName = $_REQUEST['uuid'];
        switch ($_REQUEST['action']) {
        """ + action + '} echo json_encode($arrResponse);'
    payload['UserPrefs.php'] = header + between(prefs, "if (isset($_POST['reset']))", '?>')
    return script, {f'/plugins/{owner}/include/{name}': source for name, source in payload.items()}


def write(directory, source, request):
    # The browser never controls a script path or command line argument.
    body = r'$_REQUEST = $_POST = json_decode(stream_get_contents(STDIN),true,512,JSON_THROW_ON_ERROR);'
    cmd = ['php', '-n', '-d', 'open_basedir=.', '-d', 'display_errors=stderr',
           '-d', 'error_reporting=-1', '-r', body + source]
    result = subprocess.run(cmd, cwd=directory, text=True, input=json.dumps(request),
                            capture_output=True, timeout=5)
    assert not result.returncode and not result.stderr, result.stderr
    return result.stdout


def snapshot(directory):
    return {file.name: file.read_text() for file in directory.iterdir()}


def workload(directory, surface, markup, script):
    table, listing, _, _ = SURFACES[surface]
    names = [f'service-{i}' for i in range(4)]
    files = snapshot(directory)
    order = re.findall(r'^\d+="(.*?)"$', files.get('order', ''), re.M) or names
    assert sorted(order) == names
    if surface == 'Docker':
        # Native PHP-rendered controls, hydrated from the persisted state.
        saved = dict(line.partition(' ')[::2] for line in files['autostart'].splitlines())
        setup = """
        for (const row of document.querySelectorAll('#docker_list > tr')) {
          const input = row.querySelector('input.autostart');
          const name = input.getAttribute('container');
          input.checked = Object.hasOwn(saved, name);
          const wait = row.querySelector('input.wait');
          wait.value = saved[name] || '';
          wait.parentNode.style.display = input.checked ? '' : 'none';
          byName.set(name,row);
        }
        for (const name of order) document.getElementById('docker_list').append(byName.get(name));
        """
        script = f'const byName=new Map(),saved={json.dumps(saved)},order={json.dumps(order)};' + setup + script
    else:
        domains = json.loads(files['domains'])
        markup = ''
        for name in order:
            i = names.index(name)
            uuid = f'00000000-0000-4000-8000-{i:012d}'
            checked = 'checked' if domains[uuid] else ''
            markup += f"""<tr class="sortable" parent-id="{i}">
              <td class="vm-name"><span class="inner"><a href="#" onclick='return toggle_id("name-{i}")'>{name}</a></span></td>
              <td>Linux</td><td>2</td><td>4 GiB</td><td>Disk</td><td>VNC</td><td>Bridge</td>
              <td><input type="checkbox" class="autostart" uuid="{uuid}" {checked}></td></tr>
              <tr child-id="{i}" id="name-{i}" style="display:none"><td colspan="8">Details</td></tr>"""
    return f"""<link rel="stylesheet" href="/widgets.css">
      <div class="TableContainer"><table class="tablesorter" id="{table}">
      <tbody id="{listing}">{markup}</tbody></table></div>
      <script src="/widgets.js"></script><script>{script}</script>"""


def run(browser, origin, tmp, surface, markup, native, themed):
    script, actions = native
    docker = surface == 'Docker'
    directory = tmp / (surface + ('-theme' if themed else '-native'))
    directory.mkdir()
    ids = [f'00000000-0000-4000-8000-{i:012d}' for i in range(4)]
    if docker:
        (directory / 'autostart').write_text('service-1 9\nservice-3 11\n')
    else:
        (directory / 'domains').write_text(json.dumps(dict.fromkeys(ids, False) | {ids[3]: True}))
    table, listing, cell, _ = SURFACES[surface]
    errors, writes = [], []
    page = browser.new_page(viewport=dict(width=1650, height=900), reduced_motion='reduce', service_workers='block')
    page.set_default_timeout(5000)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda res: None if res.ok else errors.append((res.status, urlsplit(res.url).path)))

    def route(r):
        request = r.request
        path = urlsplit(request.url).path
        if request.url.startswith(origin + '/'):
            if request.method == 'GET':
                return r.continue_()
            if request.method == 'POST' and path in actions:
                data = dict(parse_qsl(request.post_data, keep_blank_values=True))
                response = write(directory, actions[path], data)
                writes.append((path, data, snapshot(directory)))
                return r.fulfill(body=response, content_type='application/json' if response else 'text/plain')
        errors.append(f'Unexpected {request.method} {path}')
        return r.abort()

    page.route('**/*', route)
    url = origin + '/' + surface + ('' if themed else '?crimson-core=off')
    target = page.locator('input.autostart[container="service-0"]' if docker else f'input[uuid="{ids[0]}"]')
    switch = target.locator('..').locator('.switch-button-background')
    wait = page.locator('input.wait[container="service-0"]')

    def visit():
        (tmp / 'workload.html').write_text(workload(directory, surface, markup, script))
        if page.url == url:
            page.reload()
        else:
            page.goto(url)
        assert page.locator('html[data-crimson-core]').count() == int(themed)
        expect(switch).to_be_visible()

    def posted(endpoint):
        return page.expect_response(lambda res: res.url.endswith('/' + endpoint + '.php') and res.ok)

    def verify_order():
        sequence = page.locator(f'#{listing} > tr.sortable .{cell} ' + ('.appname' if docker else 'a'))
        expect(sequence).to_have_text(['service-1', 'service-0', 'service-2', 'service-3'])
        if not docker:
            assert page.locator('#kvm_list > tr.sortable').evaluate_all(
                "rows => rows.every(r => r.nextElementSibling.getAttribute('child-id') === r.getAttribute('parent-id'))")

    try:
        visit()
        assert not writes and not target.is_checked()
        with posted('UpdateConfig' if docker else 'VMajax'):
            switch.click()
        expect(target).to_be_checked()
        if docker:
            assert snapshot(directory)['autostart'] == 'service-0\nservice-1 9\nservice-3 11\n'
            wait.fill('17')
            with posted('UpdateConfig'):
                wait.press('Tab')
            assert snapshot(directory)['autostart'] == 'service-0 17\nservice-1 9\nservice-3 11\n'
        else:
            assert json.loads(snapshot(directory)['domains']) == {uid: i in (0, 3) for i, uid in enumerate(ids)}
        # Drive jQuery UI's actual sortable, including its 100 ms mouse delay.
        cells = page.locator(f'#{table} > tbody > tr.sortable > td.{cell}')
        first, second = [cells.nth(i).bounding_box() for i in (0, 1)]
        x = first['x'] + 5
        page.mouse.move(x, first['y'] + first['height'] / 2)
        page.mouse.down()
        page.wait_for_timeout(130)
        page.mouse.move(x, second['y'] + second['height'] * .9, steps=12)
        with posted('UserPrefs'):
            page.mouse.up()
        verify_order()
        state = snapshot(directory)
        stride = 1 if docker else 2  # VM detail rows occupy every other slot.
        assert state['order'] == ''.join(f'{i * stride}="service-{n}"\n' for i, n in enumerate((1, 0, 2, 3)))
        if docker:
            assert state['autostart'] == 'service-1 9\nservice-0 17\nservice-3 11\n'
        visit()
        verify_order()
        expect(target).to_be_checked()
        if docker:
            expect(wait).to_have_value('17')
        with posted('UpdateConfig' if docker else 'VMajax'):
            switch.click()
        visit()
        verify_order()
        expect(target).not_to_be_checked()
        state = snapshot(directory)
        assert state['order'] == writes[-2][2]['order']
        if docker:
            assert state['autostart'] == 'service-1 9\nservice-3 11\n'
        else:
            assert json.loads(state['domains']) == {uid: i == 3 for i, uid in enumerate(ids)}
        assert len(writes) == (4 if docker else 3), writes
        assert not errors, errors
        return writes
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plugins', required=True, type=Path, help='Trusted Unraid webgui/emhttp/plugins')
    parser.add_argument('--plus', type=Path, help='Trusted FolderView Plus checkout with test dependencies')
    args = parser.parse_args()
    dyn = args.plugins / 'dynamix'
    with host() as (origin, tmp), sync_playwright() as pw:
        config, settings = seed(tmp)
        config.write_text(json.dumps(settings | dict(holidays=False, animated=False)))
        for name in ['default-color-palette', 'default-base', 'default-dynamix', 'themes/black']:
            source = dyn / 'styles' / (name + '.css')
            shutil.copyfile(source, tmp / source.name)
        widgets = (dyn / 'javascript/dynamix.js').read_text()
        jquery = between(widgets, '/*! jQuery v', '/* jQuery UI Touch Punch')
        (tmp / 'widgets.js').write_text(jquery + ';\n' + (dyn / 'javascript/jquery.switchbutton.js').read_text())
        styles = [dyn / 'styles/jquery.switchbutton.css', dyn / 'styles/jquery.ui.css',
                  args.plugins / 'dynamix.docker.manager/sheets/DockerContainers.css']
        (tmp / 'widgets.css').write_text('\n'.join(style.read_text() for style in styles))
        icon = Path('dynamix.docker.manager/images/tailscale.png')
        (tmp / 'plugins' / icon.parent).mkdir(parents=True)
        shutil.copyfile(args.plugins / icon, tmp / 'plugins' / icon)
        browser = pw.chromium.launch()
        try:
            for surface in SURFACES:
                markup = rows(args.plugins, 4) if surface == 'Docker' else ''
                native = handlers(args.plugins, surface)
                off, on = [run(browser, origin, tmp, surface, markup, native, enabled) for enabled in (False, True)]
                assert off == on, (surface, off, on)
                print(f'PASS {surface} native and themed writes, persisted state and reload ({len(on)} writes each)')
        finally:
            browser.close()
        if args.plus:
            helper = Path(__file__).resolve().with_name('plus_persistence.mjs')
            subprocess.run(['node', helper, origin], cwd=args.plus, check=True, timeout=150)


if __name__ == '__main__':
    main()
