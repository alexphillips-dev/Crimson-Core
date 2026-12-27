"""Check installed light surfaces, including in-place changes with a fixed palette."""
import json
import os
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

from browser import host
from ca_store import CATALOG, FLAGS, SEARCH, load_css
from folderview_matrix import SURFACES
from profiles_ui import seed


# Resolve color-mix() and alpha in the browser, including the chip's actual
# tinted background. Compare pairs, independent of the palette generation code.
READABLE = """pairs => {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 1;
  const ctx = canvas.getContext('2d', {willReadFrequently:true});
  function luminance(color, base = 'white') {
    if (!CSS.supports('color', color)) throw Error('Invalid color: ' + color);
    ctx.fillStyle = base; ctx.fillRect(0,0,1,1);
    ctx.fillStyle = color; ctx.fillRect(0,0,1,1);
    const [r,g,b] = Array.from(ctx.getImageData(0,0,1,1).data, c => {
      c /= 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
    });
    return .2126*r + .7152*g + .0722*b + .05;
  }
  const failures = [];
  for (const [selector, fg='color', bg='background-color'] of pairs) {
    const nodes = document.querySelectorAll(selector);
    if (!nodes.length) throw Error('Missing ' + selector);
    for (const node of nodes) {
      const style = getComputedStyle(node);
      const a = style.getPropertyValue(fg), b = style.getPropertyValue(bg);
      const ratio = luminance(a,b) / luminance(b);
      if (Math.max(ratio,1/ratio) < 4.5) failures.push([selector,node.className,a,b]);
    }
  }
  return failures;
}"""


def readable(page, *pairs):
    failures = page.evaluate(READABLE, pairs)
    assert not failures, failures


def check_light_surfaces(browser, origin, tmp):
    config, defaults = seed(tmp)
    settings = defaults | dict(scheme='system', holidays=False, animated=False)
    config.write_text(json.dumps(settings))
    page = browser.new_page(color_scheme='light')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    root = page.locator('html')
    work = tmp / 'workload.html'
    try:
        # The stock Smoothie label color differs by native theme. First
        # exercise the fallback, then simulate a chart becoming available.
        for base in ('white', 'azure', 'gray', 'black'):
            page.goto(origin + '/Dashboard?base=' + base)
            expect(root).to_have_css('color-scheme', 'light')
            page.locator('table.dashboard td').first.evaluate("""td => {
              td.insertAdjacentHTML('beforeend', '<canvas id="cpuchart"></canvas>');
              window.cpuchart = {options:{grid:{},labels:{}},seriesSet:[{options:{}}]};
            }""")
            assert page.locator('#cpuchart').evaluate("""(el, black) => {
              const sample = document.createElement('div');
              sample.style.color = 'var(--crimson-core-' + (black ? 'text':'bg') + ')';
              el.parentNode.append(sample);
              return getComputedStyle(el).backgroundColor === getComputedStyle(sample).color;
            }""", base == 'black'), base
        readable(page, ('body',), ('#header', '--color-header-text-secondary', '--crimson-core-bg'))
        expect(root).to_have_attribute('data-fvplus-theme-name', 'Crimson Core')
        page.evaluate("""() => {
          window.signals = 0;
          addEventListener('folderviewplus:theme-change', () => signals++);
        }""")
        for i, scheme in enumerate(('dark', 'light'), start=1):
            page.emulate_media(color_scheme=scheme)
            expect(root).to_have_css('color-scheme', scheme)
            expect(page.locator('#cpuchart.cc-chart')).to_have_count(1)
            assert page.evaluate("""i => {
              const css = getComputedStyle(document.documentElement);
              const read = name => css.getPropertyValue('--' + name).trim();
              return signals === i && read('input-text-color') === read('crimson-core-text')
                && cpuchart.options.labels.fillStyle === read('crimson-core-muted')
                && cpuchart.seriesSet[0].options.strokeStyle === read('crimson-core-accent');
            }""", i), scheme

        for version, surface in zip(('', '2', '3'), ('Docker', 'VMs', 'Docker')):
            table, listing, cell, kind = SURFACES[surface]
            work.write_text(f'<script type="text/plain" src="/plugins/folder.view{version}/scripts/{kind}.js"></script>'
                            f'<table id="{table}"><thead><tr><th>Name</th></tr></thead><tbody id="{listing}">'
                            f'<tr class="sortable"><td class="{cell}">Example</td></tr></tbody></table>')
            page.goto(origin + '/' + surface)
            expect(root).to_have_attribute('data-cc-folderview', version or '1')
            readable(page, ('th',), ('html', '--folder-view' + version + '-graph-cpu', '--crimson-core-bg'),
                     ('html', '--folder-view' + version + '-graph-mem', '--crimson-core-bg'))

        page.goto(origin + '/Plugins')
        page.locator('.content').evaluate("""el => el.innerHTML = `
          <table id="plugin_table"><tbody id="plugin_list"><tr>
          <td id="sid-example"><input type="button" class="update" value="Update"></td></tr></tbody></table>
          <div class="unapi dark"><div data-theme="dark"></div></div>`""")
        readable(page, ('input.update',), ('.unapi [data-theme]', '--ui-text', '--ui-bg'),
                 ('.unapi [data-theme]', '--ui-color-neutral-50', '--ui-color-neutral-950'))

        work.write_text('<div id="acp-app"></div><div id="impactguard-app"></div>')
        page.goto(origin + '/Settings/AppdataCleanupPlus')
        for selector in ('#acp-app', '#impactguard-app'):
            expect(page.locator(selector)).to_have_css('color-scheme', 'light')
        readable(page, *(('#acp-app', '--acp-' + kind + '-text', '--background-color')
                         for kind in ('purge', 'template', 'zfs')),
                 *(('#impactguard-app', '--ig-' + state, '--ig-' + state + '-surface')
                   for state in ('success', 'warning', 'danger')))
        root.evaluate("el => el.dataset.crimsonCoreLinkig = 'false'")
        assert not page.locator('#impactguard-app').evaluate("el => getComputedStyle(el).getPropertyValue('--ig-page')")

        for layout in ('stable', 'beta'):
            page.goto(origin + '/Apps')
            load_css(page, layout, 'black')
            flags = FLAGS + ''.join(f'<div class="{kind}CardBackground"><span class="installedCardText">{label}</span></div>'
                                    for kind, label in [('LTOfficial', 'Official'), ('spotlight', 'Signed'), ('beta', 'BETA')])
            spot = '<div class="homespotlightIconArea"><div class="spotlightDate">Dec 2026</div></div>'
            markup = (flags + '<div class="ca_holder">' if layout == 'stable'
                      else '<div class="ca_holder"><div class="cardFlagStack">' + flags + '</div>')
            page.locator('.content').evaluate('(el, markup) => el.innerHTML = markup',
                                              CATALOG + (SEARCH if layout == 'beta' else ''))
            page.locator('.ca_templatesDisplay').evaluate('(el, markup) => el.innerHTML = markup', markup + spot + '</div>')
            expect(page.locator('[data-cc-status="beta"]')).to_have_count(1)
            readable(page, ('div:has(> .installedCardText)',), ('.homespotlightIconArea',))
        page.goto(origin + '/Apps')
        directory = os.getenv('CRIMSON_CORE_CA_CSS')
        modern = Path(directory) / 'modern.css' if directory else None
        page.add_style_tag(content=modern.read_text() if modern and modern.exists() else
                           'body.dark .asga-sortsel, body.dark .asga-settings-select { color-scheme:dark }')
        page.evaluate("""() => {
          document.body.classList.add('dark', 'asga-active');
          document.querySelector('.content').innerHTML = '<div id="asga-view"><select class="asga-sortsel"></select>'
            + '<select class="asga-settings-select"></select></div>';
        }""")
        for selector in ('.asga-sortsel', '.asga-settings-select'):
            expect(page.locator(selector)).to_have_css('color-scheme', 'light')
        root.evaluate("el => el.dataset.crimsonCoreLinkmodern = 'false'")
        expect(page.locator('.asga-sortsel')).to_have_css('color-scheme', 'dark')
        assert not errors, errors
    finally:
        page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for engine in sys.argv[1:] or ['chromium', 'firefox', 'webkit']:
            browser = getattr(pw, engine).launch()
            try:
                with host() as (origin, tmp):
                    check_light_surfaces(browser, origin, tmp)
                print('PASS', engine, 'light native, charts, folders, companion panels and store badges')
            finally:
                browser.close()
