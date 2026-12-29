"""Exercise the shared appearance mode in the installed Settings page."""
import json
import os
import sys

from playwright.sync_api import expect, sync_playwright
from browser import SETTINGS, fresh_defaults, host, open_section, submit


def check_editor(browser, origin, tmp):
    config = tmp / 'config/settings.json'
    config.parent.mkdir(exist_ok=True)
    config.write_text(json.dumps(fresh_defaults() | dict(holidays=False)))
    page = browser.new_page(color_scheme='dark', viewport=dict(width=1440, height=920))
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(origin + SETTINGS)
    open_section(page, 'colors')
    mode = page.locator('[name=scheme]')
    start = page.locator('[name=lightStart]')
    end = page.locator('[name=darkStart]')
    save = page.locator('button[value=save]')
    sample = page.locator('#crimson-core-sample')
    form = page.locator('#crimson-core-settings')
    light = 'data-crimson-core-light'
    expect(mode).to_have_value('dark')
    expect(start).to_be_hidden()
    expect(end).to_be_disabled()
    expect(save).to_be_disabled()
    mode.select_option('light')
    expect(save).to_be_enabled()
    for node in (page.locator('html'), form, sample):
        expect(node).to_have_attribute(light, 'on')
    expect(form).to_have_css('color-scheme', 'light')
    expect(page.locator('#cc-contrast')).to_contain_text('Pass')
    swatches = page.locator('.crimson-core-choice label[data-crimson-core]')
    expect(swatches).to_have_count(11)
    for label in swatches.all():
        assert label.evaluate(r"""e => {
          const style = getComputedStyle(e);
          const lum = c => c.match(/\d+/g).slice(0,3).map(v=>Number(v)/255).reduce((sum,x,i)=>
            sum + [.2126,.7152,.0722][i]*(x<=.04045?x/12.92:((x+.055)/1.055)**2.4),.05);
          return lum(style.backgroundColor) / lum(style.color) >= 4.5;
        }"""), label.inner_text()
    page.locator('#cc-undo').click()
    expect(mode).to_have_value('dark')
    expect(form).to_have_css('color-scheme', 'dark')
    expect(save).to_be_disabled()
    page.locator('#cc-redo').click()
    page.locator('#cc-compare').click()
    assert page.locator('html').get_attribute(light) is None
    expect(sample).to_have_attribute(light, 'on')
    mode.select_option('system')
    expect(form).to_have_css('color-scheme', 'dark')
    page.emulate_media(color_scheme='light')
    expect(form).to_have_css('color-scheme', 'light')
    assert page.locator('html').get_attribute(light) is None
    page.locator('#cc-compare').click()
    expect(page.locator('html')).to_have_attribute(light, 'on')

    open_section(page, 'background')
    page.locator('.cc-row:has([name=ambient]) .cc-gallery-button').click()
    for choice in ('carbon', 'shade', 'stars'):
        tile = page.locator(f'[data-choice={choice}] .cc-card-image')
        expect(tile).not_to_have_css('background-image', 'none')
        expect(tile).to_have_css('background-color', page.locator('body').evaluate("e=>getComputedStyle(e).backgroundColor"))
    page.locator('#cc-gallery-close').click()
    open_section(page, 'colors')
    mode.select_option('time')
    expect(start).to_be_visible()
    expect(end).to_be_enabled()
    start.fill('19:00')
    assert not end.evaluate('e=>e.validity.valid')
    open_section(page, 'overview')
    save.click()
    expect(end).to_be_visible()
    end.fill('')
    assert not end.evaluate('e=>e.validity.valid')
    mode.select_option('dark')
    expect(end).to_have_value('19:00')
    expect(end).to_be_disabled()
    mode.select_option('time')
    end.fill('05:30')
    assert end.evaluate('e=>e.validity.valid')
    expect(sample).to_have_attribute('data-crimson-core-light-start', '19:00')
    expect(sample).to_have_attribute('data-crimson-core-dark-start', '05:30')
    open_section(page, 'profiles')
    expect(page.locator('[name=schedule]')).to_have_value('off')
    expect(page.locator('[name=clockDay]')).to_have_value('07:00')
    page.locator('[data-preset=cobalt]').click()
    page.locator('#cc-name').fill('Night shift')
    page.locator('#cc-capture').click()
    submit(page, 'save')
    saved = json.loads(config.read_text())
    assert (saved['scheme'], saved['lightStart'], saved['darkStart']) == ('time', '19:00', '05:30')
    values = json.loads(saved['profiles'])[0]['values']
    assert values['palette'] == 'cobalt' and not {'scheme','lightStart','darkStart'}.intersection(values)
    open_section(page, 'colors')
    expect(mode).to_have_value('time')
    expect(end).to_have_value('05:30')
    page.set_viewport_size(dict(width=360, height=780))
    assert form.evaluate("f=>f.scrollWidth<=f.clientWidth+1")
    page.locator('[data-cc-reset-section=colors]').click()
    expect(mode).to_have_value('dark')
    expect(start).to_be_disabled()
    page.locator('button[type=reset]').click()
    expect(mode).to_have_value('time')
    expect(start).to_be_enabled()
    expect(save).to_be_disabled()
    # A conflicting plugin installed in another tab must remove both markers
    # from the WebGUI while leaving the unsaved draft visible in the panel.
    mode.select_option('light')
    conflict = tmp / 'registry/Aurora-Theme.plg'
    conflict.parent.mkdir(exist_ok=True)
    conflict.symlink_to(config)
    try:
        save.click()
        expect(page.locator('#crimson-core-conflict')).to_be_visible()
        assert page.locator('html').get_attribute(light) is None
        expect(sample).to_have_attribute(light, 'on')
    finally:
        conflict.unlink()
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin, tmp):
        for engine in sys.argv[1:] or ['chromium']:
            options = dict(executable_path=os.environ.get('CRIMSON_CORE_CHROMIUM')) if engine == 'chromium' else {}
            browser = getattr(pw, engine).launch(**options)
            try:
                check_editor(browser, origin, tmp)
                print('PASS', engine, 'light editor, profile isolation, time validation, save and reset')
            finally:
                browser.close()
