"""Docker AddContainer markup and events from CreateDocker.php (7.2.0 / 7.4.1)."""
from playwright.sync_api import expect, sync_playwright
from profiles_ui import seed
from browser import host

EDITOR = r"""
<style>
.flex-row { display:flex; flex-wrap:wrap; gap:10px; align-items:center }
.setting_input { width:400px; height:32px; border:0; border-bottom:1px solid }
.boxed { display:block; margin:6px 0 16px }
</style>
<form id="canvas">
<input name="contName" value="example">
<select name="contNetwork"><option>bridge</option><option>custom</option><option>br0</option><option>host</option></select>
<div id="configLocation"></div><div id="configLocationAdvanced"></div>
<span id="allocations_toggle" class="readmore_collapsed">
  <a onclick="toggleAllocations()">Show docker allocations</a>
</span>
<div id="dockerAllocations" style="display:none"></div>
<button type="submit">Apply</button>
</form>
<div id="dialogAddConfig"></div>
<script>
var drivers = {custom:'bridge', br0:'ipvlan'};
var Allocations = [
  {Name:'example',Port:'<span>bridge</span><span>host</span><span>8191</span>'},
  {Name:'media',Port:'<span>custom</span><span>10.0.0.2</span><span>8201, 8202, 8203, 8301</span>'},
  {Name:'isolated',Port:'<span>br0</span><span>10.0.0.11</span><span>8192</span>'},
  {Name:'worker',Port:'<span>host</span><span>::1</span><span>???</span>'}
];
function toggleAllocations() {
  const closing = allocations_toggle.classList.toggle('readmore_collapsed');
  dockerAllocations.style.display = closing ? 'none' : 'block';
}
document.addEventListener('DOMContentLoaded', () => {
  dockerAllocations.innerHTML = Allocations.map(({Name,Port}) =>
    '<dl><dt><span class="docker-allocation-dt">&nbsp;</span></dt>' +
    '<dd><span class="docker-allocation-row"><span>'+Name+'</span>'+Port+'</span></dd></dl>').join('');
});
var Settings = {Network:'bridge',Config:[{Type:'Port',Value:'8191',Mode:'tcp'}]};
function add(id, value, mode='tcp', type='Port', required=true) {
  const row = document.createElement('div');
  row.id = 'ConfigNum' + id;
  row.innerHTML = '<input type="hidden" name="confType[]" value="'+type+'">' +
    '<input type="hidden" name="confMode[]" value="'+mode+'">' +
    '<input type="hidden" name="confRequired[]" value="'+required+'">' +
    '<span class="flex-row">Port: <input type="text" class="setting_input" name="confValue[]" value="'+value+'">' +
    '<button type="button" onclick="editConfigPopup('+id+',false)">Edit</button>' +
    '<button type="button" onclick="this.closest(\'div\').remove()">Remove</button></span>' +
    '<span class="boxed">Container Port: 8191</span>';
  document.getElementById(id === 1 ? 'configLocation' : 'configLocationAdvanced').append(row);
}
function editConfigPopup(id) {
  document.querySelector('#dialogAddConfig').innerHTML =
    '<select name="Type"><option>Port</option><option>Path</option></select>' +
    '<div id="Value"><input type="text" name="Value"></div>' +
    '<select name="Mode"><option>tcp</option><option>udp</option></select>';
  document.querySelector('[name=Value]').value = document.querySelector('#ConfigNum'+id+' .setting_input').value;
}
if(location.pathname.startsWith('/Docker/')) {
  document.querySelector('form').insertAdjacentHTML('afterbegin','<input type="hidden" name="existingContainer" value="example">');
}
document.addEventListener('DOMContentLoaded', () => { add(1,'8191'); add(2,'8191','udp'); add(3,'8191','tcp','Variable'); });
</script>
"""


def fixture(tmp):
    (tmp/'container.html').write_text(EDITOR)
    lib = tmp/'plugins/crimson-core/lib/Ports.php'
    lib.write_text(lib.read_text().replace('/proc/net/', str(tmp) + '/'))
    for name, entries in [('tcp', [(8191,'0A'), (8192,'01')]), ('tcp6', [(8201,'0A')]),
                          ('udp', [(9000,'07'),(9001,'01')]), ('udp6', [(9002,'01')])]:
        address = '0' * (32 if name.endswith('6') else 8)
        (tmp/name).write_text(' sl local_address rem_address st\n' + ''.join(
            f'  {i}: {address}:{port:04X} {address}:0000 {state} 0\n'
            for i,(port,state) in enumerate(entries)))


def check_explorer(page, first):
    box = page.locator('#dockerAllocations')
    toggle = page.locator('#allocations_toggle a')
    query = box.get_by_role('searchbox')
    sort = box.get_by_role('combobox')
    status = box.get_by_role('status')
    rows = box.locator('.docker-allocation-row:visible')
    expect(box.locator('input')).to_have_count(0)
    before = page.evaluate("Array.from(new FormData(canvas))")
    toggle.press('Enter')
    expect(toggle).to_have_attribute('aria-expanded', 'true')
    expect(status).to_have_text('4 of 4')
    expect(rows.nth(1)).to_contain_text('8201–8203')
    expect(rows.last).to_contain_text('???')
    requests = []
    page.on('request', lambda request: requests.append(request.url) if request.resource_type in ('fetch','xhr','document') else None)
    for text, expected in [('8202','media'),('10.0.0.11','isolated'),('EXAMPLE bridge','example'),
                           ('::1','worker'),('8203-8210','media'),('custom 8301','media')]:
        query.fill(text)
        expect(rows).to_have_count(1)
        expect(rows).to_contain_text(expected)
        expect(status).to_have_text('1 of 4')
    query.fill('no-match')
    query.press('Enter')
    expect(status).to_have_text('0 of 4')
    query.press('Escape')
    expect(rows).to_have_count(4)
    assert page.evaluate("Array.from(new FormData(canvas))") == before
    assert not requests, requests
    sort.select_option('name')
    expect(rows.nth(1)).to_contain_text('isolated')
    sort.select_option('ports')
    expect(rows.first).to_contain_text('example')
    box.get_by_role('button').click()
    expect(rows.first).to_contain_text('media')
    expect(rows.last).to_contain_text('worker')
    sort.select_option('address')
    sort.select_option('net')
    expect(rows.first).to_contain_text('isolated')
    sort.select_option('')
    expect(rows.first).to_contain_text('example')
    expect(box.locator('.cc-overlap')).to_have_count(0)
    first.fill('8202')
    expect(box.locator('.cc-overlap')).to_have_text('8201–8203')
    toggle.press('Space')
    expect(box).to_be_hidden()
    first.fill('8191')
    toggle.click()
    expect(box.locator('.cc-overlap')).to_have_count(0)
    expect(query).to_have_count(1)
    page.set_viewport_size(dict(width=360, height=640))
    assert box.evaluate('b=>b.scrollWidth<=b.clientWidth && b.getBoundingClientRect().right<=innerWidth')
    page.set_viewport_size(dict(width=1280, height=720))
    toggle.click()


def run(browser, origin, tmp):
    seed(tmp)
    fixture(tmp)
    # Keep unrelated banner motion out of layout checks on software-rendered WebKit.
    page = browser.new_page(reduced_motion='reduce')
    page.set_default_timeout(15000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(origin + '/Docker/AddContainer')
    page.evaluate("document.fonts.ready.then(() => true)")
    first = page.locator('#ConfigNum1 .setting_input')
    def state(row, expected):
        selector = '#dialogAddConfig' if not row else '#ConfigNum' + str(row)
        expect(page.locator(selector + ' .cc-port')).to_have_attribute('data-state', expected)
    # The bridge allocation also covers stopped containers. A listening
    # service on this port may have no relation to the container being edited.
    state(1, 'review')
    state(2, 'ok')
    udp = page.locator('#ConfigNum2 .setting_input')
    for port in ('9001', '9002'):
        udp.fill(port)
        state(2, 'bad')
        expect(udp).to_have_accessible_description(f'UDP port {port} is in use.')
    udp.fill('8191')
    state(2, 'ok')
    expect(page.locator('#ConfigNum3 .cc-port')).to_have_count(0)
    check_explorer(page, first)
    expect(first).to_have_accessible_description('TCP port 8191 is in use. Check whether this container owns it.')
    assert first.get_attribute('aria-invalid') is None
    first.fill('8191-8201')
    state(1, 'bad')
    expect(page.locator('#ConfigNum1 .cc-port-note')).to_contain_text('8201')
    for invalid in ['', '65536', '0', '90-80', 'abc', '5-65536']:
        first.fill(invalid)
        state(1, 'bad')
        expect(first).to_have_attribute('aria-invalid','true')
    first.fill('8192')
    state(1, 'ok')
    assert first.get_attribute('aria-invalid') is None
    expect(page.locator('#ConfigNum1 .cc-port-note')).to_have_css('position', 'absolute')
    page.locator('#ConfigNum1 button').first.click()
    state(0, 'ok')
    popup = page.locator('#dialogAddConfig')
    value = popup.locator('[name=Value]')
    value.fill('8201')
    state(0, 'bad')
    # The allocation lists only a number. TCP is bound but its owner is unknown.
    expect(value).to_have_accessible_description(
        'TCP port 8201 is in use. media lists this number, but ownership is unknown.')
    popup.locator('[name=Mode]').select_option('udp')
    state(0, 'review')
    expect(value).to_have_accessible_description(
        'Port 8201 is mapped by media. Check its protocol and running state.')
    popup.locator('[name=Type]').select_option('Path')
    expect(popup.locator('.cc-port')).to_have_count(0)
    popup.locator('[name=Type]').select_option('Port')
    value.fill('9000')
    state(0, 'bad')
    page.evaluate("document.querySelector('#dialogAddConfig').replaceChildren()")
    # Unraid uses config.html(newConf) if the display mode is unchanged.
    page.evaluate("""() => {
        add(6,'8300');
        const inner = document.querySelector('#ConfigNum6');
        inner.id = 'ConfigNum1';
        document.querySelector('#ConfigNum1').replaceChildren(inner);
    }""")
    state(1, 'ok')
    expect(first).to_have_value('8300')
    first.fill('8200-8210')
    state(1, 'bad')
    expect(page.locator('#ConfigNum1 .cc-port-note')).to_contain_text('media')
    page.wait_for_function("""() => {
        const input = document.querySelector('#ConfigNum1 .setting_input');
        return getComputedStyle(input).borderBottomColor === getComputedStyle(input.nextElementSibling).backgroundColor;
    }""")
    expect(first).to_be_focused()
    expect(page.locator('button[type=submit]')).to_be_enabled()
    assert page.evaluate("new FormData(document.querySelector('form')).getAll('confValue[]')") == ['8200-8210','8191','8191']
    network = page.locator('[name=contNetwork]')
    network.select_option('br0')
    state(1, 'local')
    network.select_option('custom')
    state(1, 'bad')
    first.fill('8202')
    state(1, 'review')
    first.fill('8500-8505')
    page.evaluate("add(4,'8505-8508')")
    state(1, 'bad')
    state(4, 'bad')
    page.locator('#ConfigNum4 button').last.click()
    state(1, 'ok')
    page.evaluate("add(5,'','tcp','Port',false)")
    state(5, '')
    optional = page.locator('#ConfigNum5 .setting_input')
    optional.press_sequentially('65535')
    expect(optional).to_have_value('65535')
    state(5, 'ok')
    # Host mode supplies no proof that this container owns the listener.
    host_editor = EDITOR.replace("Network:'bridge'", "Network:'host'").replace(
        '<span>bridge</span><span>host</span><span>8191', '<span>host</span><span>host</span><span>???'
    ).replace('<option>host</option>', '<option selected>host</option>')
    (tmp/'container.html').write_text(host_editor)
    page.reload()
    state(1, 'review')
    expect(first).to_have_accessible_description('TCP port 8191 is in use. Check whether this container owns it.')
    assert first.get_attribute('aria-invalid') is None
    state(2, 'ok')  # Same port, UDP has no listener.
    network.select_option('bridge')
    state(1, 'review')
    first.fill('8191-8201')
    state(1, 'bad')  # An uncertain first listener must not hide a later conflict.
    expect(page.locator('#ConfigNum1 .cc-port-note')).to_contain_text('8201')
    first.fill('8192')
    state(1, 'ok')
    (tmp/'container.html').write_text(EDITOR)
    page.goto(origin + '/Apps/AddContainer')
    state(1, 'bad')
    assert first.get_attribute('aria-invalid') is None
    page.locator('[name=contName]').fill('media')
    first.fill('8201')
    state(1, 'bad')
    (tmp/'tcp').write_text('unreadable')
    page.reload()
    first.fill('4444')
    state(1, 'review')
    (tmp/'container.html').write_text(EDITOR.replace('8201, 8202, 8203, 8301', '8201, unavailable'))
    page.reload()
    page.locator('#allocations_toggle a').click()
    expect(page.locator('#dockerAllocations .cc-allocations')).to_have_count(0)
    expect(page.locator('#dockerAllocations')).to_contain_text('unavailable')
    first.fill('8201')
    state(1, 'review')
    for path in ['/Dashboard', '/Docker/AddContainer?crimson-core=off']:
        page.goto(origin + path)
        expect(page.locator('script[data-ports], .cc-port, link[href*="ports.css"]')).to_have_count(0)
    assert not errors, errors
    print('PASS Docker port feedback', browser.browser_type.name)
    page.close()


if __name__ == '__main__':
    with host() as (origin, tmp), sync_playwright() as pw:
        for engine in (pw.chromium, pw.firefox, pw.webkit):
            browser = engine.launch()
            try:
                run(browser, origin, tmp)
            finally:
                browser.close()
