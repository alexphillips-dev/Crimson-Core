"""Translated native enhancements and page-scoped dictionaries in the installed hook."""
import json

from playwright.sync_api import expect, sync_playwright

from browser import host
from panels import USERS
from ports import fixture
from profiles_ui import seed


def check(browser, origin, tmp, locale, folder, opening):
    (tmp / 'locale').write_text(locale)
    page = browser.new_page(viewport=dict(width=360, height=750), reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def visit(path, group):
        page.goto(origin + path)
        expect(page.locator('#crimson-core-start')).to_have_attribute('data-opening', opening)
        scripts = page.locator('script[src*="/locale.js"]')
        expect(scripts).to_have_count(int(bool(group)))
        if group:
            source = tmp / 'plugins/crimson-core/lang' / folder / (group + '.json')
            strings = json.loads(source.read_text(encoding='utf8'))
            assert json.loads(scripts.get_attribute('data-strings')) == strings
            return strings

    try:
        visit('/Settings', None)
        expect(page.locator('.cc-panel-search, script[src*="/panels.js"]')).to_have_count(0)
        for route, name in [('/Tools', 'Search tools'), ('/Users', 'Search users')]:
            strings = visit(route, 'panels')
            field = page.get_by_role('searchbox', name=strings[name])
            field.fill('no-such-result')
            expect(page.locator('.cc-panel-search [role=status]')).to_have_text(strings['No matches'])
            page.get_by_role('button', name=strings['Clear'], exact=True).click()
            expect(field).to_be_focused()
            expect(field).to_have_value('')

        strings = visit('/Apps', 'apps')
        # Use CA's original label nodes and dates, including a reused badge.
        page.evaluate("""running => {
          document.querySelector('.content').innerHTML = `
            <div class="installedCardBackground"><span class="installedCardText"></span></div>
            <div class="homespotlightIconArea"><div class="spotlightDate">Nov 2026</div></div>`;
          document.querySelector('.installedCardText').textContent = running;
        }""", strings['RUNNING'])
        badge = page.locator('.installedCardBackground')
        expect(badge).to_have_attribute('data-cc-status', 'running')
        expect(badge).to_have_text(strings['RUNNING'])
        badge.locator('span').evaluate('(el, text) => el.textContent = text', strings['INSTALLED'])
        expect(badge).to_have_attribute('data-cc-status', 'installed')
        date = page.locator('.spotlightDate')
        expect(date).to_have_text('Nov 2026')
        assert date.evaluate("el => getComputedStyle(el, '::before').content") == '"' + strings['Spotlight'] + '"'

        strings = visit('/Docker/AddContainer', 'ports')
        page.locator('#ConfigNum1 input[name="confValue[]"]').fill('8201')
        message = strings['{protocol} port {port} is in use. {name} lists this number, but ownership is unknown.']
        expect(page.locator('#ConfigNum1 .cc-port-note')).to_have_text(message.format(protocol='TCP', port=8201, name='media'))
        page.locator('#allocations_toggle a').click()
        field = page.get_by_role('searchbox', name=strings['Filter Docker allocations'])
        field.fill('8203')
        count = page.locator('#dockerAllocations [role=status]')
        expect(count).to_have_text(strings['{shown} of {total}'].format(shown=1, total=4))
        page.get_by_role('combobox', name=strings['Sort allocations by']).select_option('net')
        expect(page.locator('#dockerAllocations dl:visible')).to_contain_text('media')
        assert not errors, errors
    finally:
        page.close()


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin, tmp):
        seed(tmp)
        fixture(tmp)
        (tmp / 'workload.html').write_text(USERS, encoding='utf8')
        for engine in ('chromium', 'firefox', 'webkit'):
            browser = getattr(pw, engine).launch()
            try:
                for locale, folder, opening in [('es_ES', 'es', 'Abriendo'), ('zh_CN', 'zh-CN', '正在打开')]:
                    check(browser, origin, tmp, locale, folder, opening)
                    print('PASS', engine, locale, 'native panel search, CA badges, Docker controls and dictionary scope')
            finally:
                browser.close()
