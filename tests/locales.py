"""Check the installed editor across languages, including safe fallback."""
import json
import re
import sys

from playwright.sync_api import expect, sync_playwright
from browser import BASIC, ROOT, SAVE, SETTINGS, host, open_section, submit
from profiles_ui import seed

sys.path.insert(0, str(ROOT / 'scripts'))
import build


def catalog(file):
    def unique(pairs):
        data = dict(pairs)
        assert len(data) == len(pairs), file
        return data

    data = json.loads(file.read_text(encoding='utf8'), object_pairs_hook=unique)
    for key, text in data.items():
        assert isinstance(text, str) and text.strip(), (file, key)
        assert sorted(re.findall(r'{\w+}', key)) == sorted(re.findall(r'{\w+}', text)), (file, key)
    return data


def audit():
    root = ROOT / 'src/lang'
    keys = {}
    for group in build.CATALOGS:
        a, b = [catalog(root / locale / (group + '.json')) for locale in build.LANGUAGES]
        assert a.keys() == b.keys(), (group, a.keys() ^ b.keys())
        keys[group] = set(a)
    # Literal lookups must exist in the dictionary sent to that page. Dynamic
    # labels, plugin names and user values are exercised through the editor.
    for path in [*(ROOT / 'src/lib').glob('*.php'), *(ROOT / 'src').glob('*.js')]:
        if path.suffix == '.php':
            call, group = 'tr', 'panel'
        else:
            call = 't'
            group = {'ports':'ports', 'panels':'panels', 'apps':'apps', 'compare':'timing',
                     'timing':'timing'}.get(path.stem, 'editor')
        source = path.read_text(encoding='utf8')
        literals = set(re.findall(r"\b" + call + r"\('([^']+)'\s*[,)]", source))
        assert literals <= keys[group], (path, group, literals - keys[group])
    print('PASS translation keys, duplicate detection and named substitutions')


def editor(browser, origin, tmp, locale, lang):
    path, cfg = seed(tmp)
    (tmp / 'locale').write_text(locale)
    folder = tmp / 'plugins/crimson-core/lang' / lang
    labels = catalog(folder / 'panel.json')
    strings = catalog(folder / 'editor.json')
    page = browser.new_page(viewport=dict(width=1440, height=900))
    errors = []
    requests = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda r: requests.append(r.url))
    page.set_default_timeout(5000)
    page.goto(origin + SETTINGS)
    form = page.locator('#crimson-core-settings')
    expect(form).to_have_attribute('lang', lang)
    expect(page.locator('#cc-label-overview')).to_have_text(labels['Overview'])
    expect(page.locator('#cc-view option[value=Login]')).to_have_text(labels['Login'])
    expect(page.locator('.cc-search input')).to_have_attribute('placeholder', labels['Search'])
    assert not any('/login-preview.js' in url for url in requests)
    assert json.loads(page.locator('script[data-strings]').get_attribute('data-strings')) == strings
    assert page.evaluate('window.crimsonCoreText("Not in dictionary {test}", {test:123})') == 'Not in dictionary 123'
    search = page.locator('.cc-search input')
    for word in ('Typography', 'tipografia' if lang == 'es' else '字体'):
        search.fill(word)
        expect(page.locator('#cc-section-typography')).to_be_visible()
        search.fill('')
    search.fill('Glow intensity')
    expect(page.locator('input[name=strength]')).to_be_visible()
    search.fill('')
    open_section(page, 'overview')
    page.locator('#cc-view').select_option('Docker')
    expect(page.locator('#crimson-core-sample')).to_contain_text(strings['Running'])
    page.locator('#cc-view').select_option('Login')
    page.locator('#crimson-core-login-preview[data-scene]').wait_for()
    page.locator('#cc-view').select_option('Dashboard')
    assert sum('/login-preview.js' in url for url in requests) == 1
    for width in [320, 390, 1024, 1440]:
        page.set_viewport_size(dict(width=width, height=860))
        for section in ['overview', 'layout', 'typography', 'advanced']:
            open_section(page, section)
            assert form.evaluate('f=>f.scrollWidth<=f.clientWidth+1'), (locale, width, section)
    expect(page.locator('#cc-section-advanced')).to_contain_text(labels['Theme health'])
    open_section(page, 'overview')
    page.locator('input[name=palette][value=violet]').check()
    count = strings['{count} setting differs from defaults. Use ↺ to reset.'].format(count=1)
    expect(page.locator('#cc-deviations')).to_have_text(count)
    open_section(page, 'layout')
    page.locator('input[name=compact]').check()
    open_section(page, 'overview')
    count = strings['{count} settings differ from defaults. Use ↺ to reset.'].format(count=2)
    expect(page.locator('#cc-deviations')).to_have_text(count)
    submit(page, 'save')
    assert json.loads(path.read_text()) == cfg | {'compact': True, 'palette': 'violet'}
    response = page.request.post(origin + SAVE, form=BASIC | dict(action='invalid'))
    assert response.status == 400 and response.json()['message'] == labels['Unknown action.']
    path.write_text(json.dumps(cfg | dict(holidays=True)))
    notice = strings['{holiday} is active today. Turn off Holidays to edit your usual palette and artwork.']
    for day, name in [('2026-12-25', labels['Christmas Day']),
                      ('2033-06-19', strings['Juneteenth and Father’s Day'])]:
        page.set_extra_http_headers({'X-Fixture-Date': day + 'T12:00:00+00:00'})
        page.reload()
        expect(page.locator('#crimson-core-holiday-status')).to_have_text(notice.format(holiday=name))
    page.set_extra_http_headers({})
    path.write_text(json.dumps(cfg | {'compact': True, 'palette': 'violet'}))
    (tmp / 'locale').write_text('../../invalid')
    page.reload()
    expect(form).to_have_attribute('lang', 'en')
    expect(page.locator('script[data-strings]')).to_have_count(0)
    expect(page.locator('#cc-label-overview')).to_have_text('Overview')
    expect(page.locator('input[name=palette][value=violet]')).to_be_checked()
    assert not errors, errors
    page.close()


def fallback(browser, origin, tmp):
    folder = tmp / 'plugins/crimson-core/lang/es'
    (tmp / 'locale').write_text('es_ES')
    panel = folder / 'panel.json'
    labels = catalog(panel)
    labels['Overview'] = '<b>Resumen</b>'
    del labels['Save changes']
    panel.write_text(json.dumps(labels))
    (folder / 'editor.json').write_text('{')
    page = browser.new_page()
    page.goto(origin + SETTINGS)
    expect(page.locator('#cc-label-overview')).to_have_text('<b>Resumen</b>')
    expect(page.locator('#cc-label-overview b')).to_have_count(0)
    expect(page.locator('button[value=save]')).to_have_text('Save changes')
    panel.unlink()
    page.reload()
    expect(page.locator('#cc-label-overview')).to_have_text('Overview')
    page.close()


if __name__ == '__main__':
    audit()
    with sync_playwright() as pw:
        for engine in ('chromium', 'firefox', 'webkit'):
            browser = getattr(pw, engine).launch()
            try:
                with host() as (origin, tmp):
                    for locale, lang in [('es_ES', 'es'), ('zh_CN', 'zh-CN')]:
                        editor(browser, origin, tmp, locale, lang)
                    fallback(browser, origin, tmp)
                    print('PASS', engine, 'language selection, fallback, search, counts, previews and persistence')
            finally:
                browser.close()
