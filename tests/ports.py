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
<button type="submit">Apply</button>
</form>
<div id="dialogAddConfig"></div>
<script>
var drivers = {custom:'bridge', br0:'ipvlan'};
var Allocations = [
  {Name:'example',Port:'<span>bridge</span><span>host</span><span>8191</span>'},
  {Name:'media',Port:'<span>custom</span><span>host</span><span>8201, 8202</span>'},
  {Name:'isolated',Port:'<span>br0</span><span>private</span><span>8192</span>'}
];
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
                          ('udp', [(9000,'07')]), ('udp6', [])]:
        address = '0' * (32 if name.endswith('6') else 8)
        (tmp/name).write_text(' sl local_address rem_address st\n' + ''.join(
            f'  {i}: {address}:{port:04X} {address}:0000 {state} 0\n'
            for i,(port,state) in enumerate(entries)))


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
    state(1, 'ok')
    state(2, 'ok')
    expect(page.locator('#ConfigNum3 .cc-port')).to_have_count(0)
    expect(first).to_have_accessible_description('TCP · No conflict detected when the editor opened.')
    for invalid in ['', '65536', '0', '90-80', 'abc', '5-65536']:
        first.fill(invalid)
        state(1, 'bad')
    first.fill('8192')
    state(1, 'ok')
    expect(page.locator('#ConfigNum1 .cc-port-note')).to_have_css('position', 'absolute')
    page.locator('#ConfigNum1 button').first.click()
    state(0, 'ok')
    popup = page.locator('#dialogAddConfig')
    value = popup.locator('[name=Value]')
    value.fill('8201')
    state(0, 'bad')
    popup.locator('[name=Mode]').select_option('udp')
    state(0, 'review')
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
    page.goto(origin + '/Apps/AddContainer')
    state(1, 'bad')
    page.locator('[name=contName]').fill('media')
    first.fill('8201')
    state(1, 'bad')
    (tmp/'tcp').write_text('unreadable')
    page.reload()
    first.fill('4444')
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
