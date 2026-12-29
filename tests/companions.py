"""Offline checks for the catalog, switch isolation and actual server rendering."""
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser import ROOT, SETTINGS, fresh_defaults, host, open_section, submit


def switches():
    groups = {}
    for name in ('monitor', 'storage', 'companions'):
        data = json.loads((Path(__file__).parent / (name + '_fixtures.json')).read_text())
        assert not set(data).intersection(groups)
        groups.update(data)
    assert len(groups) == 31
    return groups


def check_styles(browser):
    data = switches()
    page = browser.new_page()
    try:
        page.set_content('<!doctype html><html data-crimson-core="crimson" data-cc-folderview="pro"><body>'
                         + ''.join(row['html'] for row in data.values()) + '</body></html>')
        for sheet in ('tokens', 'theme', 'views', 'views-dashboard', 'integration-dashboard',
                      'integration-companions', 'integration-storage', 'integration-monitor'):
            page.add_style_tag(path=ROOT / 'src' / (sheet + '.css'))
        for light in (False, True):
            bad = page.evaluate("""([fixtures, light]) => {
              const root = document.documentElement;
              root.toggleAttribute('data-crimson-core-light', light);
              const keys = Object.keys(fixtures);
              const set = (k,v) => root.setAttribute('data-crimson-core-'+k,v);
              const read = () => keys.map(k => {
                const {selector,property} = fixtures[k];
                return getComputedStyle(document.querySelector(selector)).getPropertyValue(property);
              });
              keys.forEach(k=>set(k,true));
              const baseline = read();
              return keys.filter((k,i)=>{
                set(k,false);
                const off = read();
                set(k,true);
                return off.some((v,j)=>(baseline[j]!==v)!==(i===j)) ||
                       read().some((v,j)=>baseline[j]!==v);
              });
            }""", [data, light])
            assert not bad, (light, bad)
    finally:
        page.close()


def check_panel(browser, origin, tmp):
    path = tmp/'config/settings.json'
    path.parent.mkdir(exist_ok=True)
    registry = tmp/'registry'
    registry.mkdir(exist_ok=True)
    for slug, author in [('compose.manager','dcflachs'), ('appdata.backup','Commifreak'),
                         ('zfs.master','chodeus'), ('disklocation','Ole')]:
        (tmp/'plugins'/slug).mkdir()
        name = 'disklocation-master' if slug == 'disklocation' else slug
        (registry/(name+'.plg')).write_text(
            '<?xml version="1.0"?><!ENTITY version "2026.12.19"><!ENTITY author "' + author +
            '"><PLUGIN author="&author;" version="&version;" launch="https://invalid.example"/>')
    (tmp/'plugins/streamviewer').mkdir()
    (tmp/'plugins/streamviewer/StreamViewer.page').touch()
    (tmp/'plugins/streamviewer/StreamViewerSettings.page').touch()
    defaults = fresh_defaults()
    old = subprocess.check_output(['php', '-r',
        r"require 'src/lib/Theme.php'; echo json_encode(array_diff_key(\CrimsonCore\DEFAULTS,\CrimsonCore\NEW_INTEGRATIONS));"], cwd=ROOT)
    path.write_text(json.dumps(json.loads(old) | dict(linkcompose=False, linkgpu=False)))
    page = browser.new_page(viewport={'width':1400, 'height':860})
    page.set_default_timeout(5000)
    try:
        page.goto(origin+SETTINGS)
        open_section(page, 'integrations')
        rows = page.locator('[data-cc-plugin]')
        expect(rows).to_have_count(50)
        expect(page.locator('[data-cc-installed]')).to_have_count(6)
        expect(page.locator('[data-cc-attention]')).to_have_count(2)
        expect(page.locator('[data-cc-plugin="linkab"]')).to_contain_text('2026.12.19')
        expect(page.locator('[data-cc-plugin="linkcompose"] a')).to_have_attribute('href','/Settings/compose.manager')
        expect(page.locator('[data-cc-plugin="linkzfs"] a')).to_have_attribute('href','/Settings/ZFSMasterSettings')
        expect(page.locator('[name=linkcompose]')).not_to_be_checked()
        expect(page.locator('[name=linkab]')).to_be_checked()
        page.locator('[data-cc-filter=attention]').click()
        expect(page.locator('[data-cc-plugin]:not([hidden])')).to_have_count(2)
        page.locator('[data-cc-filter=installed]').click()
        expect(page.locator('[data-cc-plugin]:not([hidden])')).to_have_count(6)
        page.locator('#cc-enable-installed').click()
        expect(page.locator('[name=linkcompose]')).to_be_checked()
        expect(page.locator('[name=linkdisklocation]')).to_be_checked()
        expect(page.locator('[name=linkgpu]')).not_to_be_checked()
        page.locator('#cc-undo').click()
        expect(page.locator('[name=linkcompose]')).not_to_be_checked()
        page.locator('#cc-reset-plugins').click()
        expect(page.locator('[name=linkgpu]')).to_be_checked()
        expect(page.locator('[name=linkdisklocation]')).not_to_be_checked()
        page.locator('[data-cc-filter=all]').click()
        page.locator('[data-cc-plugin="linkab"] label').first.click()
        expect(page.locator('[name=linkab]')).not_to_be_checked()
        group = page.locator('details[data-cc-group]:has([name=linkab])')
        group.locator('summary').click()
        expect(group).not_to_have_attribute('open', '')
        submit(page, 'save')
        open_section(page, 'integrations')
        assert json.loads(path.read_text()) == defaults | dict(linkab=False)
        assert not group.evaluate('el=>el.open')
        expect(page.locator('#crimson-core-health')).to_contain_text('4 of 6 enabled')
        for width in (320, 768, 1400):
            page.set_viewport_size(dict(width=width,height=800))
            assert page.locator('#cc-integration-options').evaluate('e=>e.scrollWidth<=e.clientWidth+1'), width
        # An empty runtime directory left over after removal must not add traffic.
        sheet = page.locator('link[href*="integration-companions.css"]')
        page.goto(origin+'/Docker')
        expect(sheet).to_have_count(0)
        (tmp/'plugins/compose.manager/Compose.page').touch()
        page.reload()
        expect(sheet).to_have_count(1)
        page.goto(origin+'/Dashboard')
        expect(page.locator('html')).to_have_attribute('data-crimson-core-linksv', 'true')
        expect(page.locator('link[href*="integration-monitor.css"]')).to_have_count(1)
        assert page.locator('html').get_attribute('data-crimson-core-linkusb') is None
        for override in (dict(linksv=False),dict(integration=False)):
            path.write_text(json.dumps(defaults | override))
            page.reload()
            expect(page.locator('link[href*="integration-monitor.css"]')).to_have_count(0)
    finally:
        page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            check_styles(browser)
            with host() as args:
                check_panel(browser, *args)
        finally:
            browser.close()
    print('PASS 50 integration controls, registered versions, upgrades, filters, undo, save, isolation and layout')
