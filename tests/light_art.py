"""Exercise light artwork on the installed WebGUI and Settings preview."""
import json
import os
import shutil
import sys
from base64 import b64encode

from playwright.sync_api import expect, sync_playwright
from browser import ART, MORE_ART, ROOT, SETTINGS, fresh_defaults, host, open_section


def check_art(browser, origin, tmp):
    path = tmp / 'config/settings.json'
    path.parent.mkdir(exist_ok=True)
    defaults = fresh_defaults() | dict(scheme='light', holidays=False, animated=False)
    page = browser.new_page(viewport=dict(width=1440, height=900))
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    header = page.locator('#header')
    root = page.locator('html')

    def load(route='/Dashboard', **values):
        path.write_text(json.dumps(defaults | values))
        page.goto(origin + route)
        expect(root).to_have_attribute('data-crimson-core-light', 'on')

    def check_gutters():
        assert header.evaluate("h=>getComputedStyle(h,'::after').pointerEvents") == 'none'
        # Rasterize both sides. A mask on the zoomed upload alone can shift the
        # safe region away from the controls, and a blanket tint hides the art.
        png = b64encode(header.screenshot()).decode()
        left, center, right = page.evaluate("""async png => {
          const image = new Image();
          image.src = 'data:image/png;base64,' + png;
          await image.decode();
          const canvas = document.createElement('canvas');
          canvas.width = 128;
          canvas.height = 20;
          const ctx = canvas.getContext('2d');
          ctx.drawImage(image, 0, 0, 128, 20);
          return [2, 60, 116].map(x => {
            const data = ctx.getImageData(x, 1, 8, 18).data;
            return data.reduce((s, v, i) => s + (i % 4 === 3 ? 0 : v), 0) / (8 * 18 * 3);
          });
        }""", png)
        assert min(left, right) > 180 and center < 164, (left, center, right)

    load()
    check_gutters()
    # The fixture header is empty, so insert a clickable native-style control.
    header.evaluate("""h => {
      const b = document.createElement('button');
      b.textContent = 'Server';
      b.style.cssText = 'position:absolute;right:10px;top:24px';
      b.onclick = () => b.dataset.clicked = 'yes';
      h.append(b);
    }""")
    button = header.locator('button')
    button.click()
    expect(button).to_have_attribute('data-clicked', 'yes')
    load(animated=True)
    expect(header.locator('.crimson-core-live')).to_have_attribute('data-scene', 'tower')
    check_gutters()
    page.emulate_media(reduced_motion='reduce')
    expect(header.locator('.crimson-core-live')).to_have_count(0)
    for art in ART[:-1] + MORE_ART:
        root.evaluate('(el, art) => el.dataset.crimsonCoreArt = art', art)
        assert header.evaluate("""h => {
          const s = getComputedStyle(h, '::before');
          return s.animationName === 'none' && s.backgroundImage.includes('.svg');
        }"""), art

    load(SETTINGS, ambient='grid')
    open_section(page, 'background')
    assert page.evaluate("""() => {
      const form = document.querySelector('#crimson-core-settings');
      const canvas = form.querySelector('.cc-background-canvas');
      const paint = el => {
        const s = getComputedStyle(el), b = getComputedStyle(el, '::before');
        return JSON.stringify([s.backgroundColor, s.backgroundImage, s.backgroundSize,
          b.content, b.maskImage, b.backgroundImage, b.animationName]);
      };
      for (const {value:ambient} of form.elements.ambient.options) {
        form.crimsonCoreEditor.apply({ambient});
        if (paint(canvas) !== paint(document.body)) throw Error('Background mismatch: ' + ambient);
        if (getComputedStyle(canvas, '::before').animationName !== 'none') throw Error(ambient);
      }
      return form.elements.ambient.length;
    }""") == 17

    shutil.copyfile(ROOT / 'src/crimson-core.png', tmp / 'banner.png')
    (tmp / 'banner-colors.json').write_text(json.dumps(dict(header='fedcba', background='123456')))
    load(art='none')
    expect(header).to_have_css('background-image', f'url("{origin}/banner.png?v=42")')
    expect(header).to_have_css('color', 'rgb(254, 220, 186)')
    assert header.evaluate("h=>getComputedStyle(h,'::after').backgroundImage") == 'none'
    page.set_extra_http_headers({'X-Fixture-Date': '2026-12-24T12:00:00-05:00'})
    load(art='none', holidays=True)
    expect(root).to_have_attribute('data-crimson-core-art', 'holiday-eve')
    check_gutters()

    shutil.copyfile(ROOT / 'src/crimson-core.png', path.parent / 'header.image')
    load(art='upload', zoom=175, imageMove=True, animated=True)
    assert 'picture.php' in header.evaluate("h=>getComputedStyle(h,'::before').backgroundImage")
    header.evaluate("h=>h.style.setProperty('--cc-upload','linear-gradient(black,black)')")
    # Clip the enlarged art horizontally without clipping dropdowns below it.
    header.evaluate("""h => {
      h.style.zIndex = 100;
      const b = document.createElement('button');
      b.textContent = 'Dropdown action';
      b.style.cssText = 'position:absolute;right:10px;top:calc(100% + 8px)';
      b.onclick = () => b.dataset.clicked = 'yes';
      h.append(b);
    }""")
    button.click()
    expect(button).to_have_attribute('data-clicked', 'yes')
    for width in (1440, 980, 390):
        page.set_viewport_size(dict(width=width, height=900))
        assert root.evaluate("el=>el.scrollWidth<=el.clientWidth"), width
        assert header.evaluate("h=>getComputedStyle(h,'::before').animationName") == 'none'
        if width > 850:
            check_gutters()
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for engine in sys.argv[1:] or ['chromium']:
            options = dict(executable_path=os.environ.get('CRIMSON_CORE_CHROMIUM')) if engine == 'chromium' else {}
            browser = getattr(pw, engine).launch(**options)
            try:
                with host() as (origin, tmp):
                    check_art(browser, origin, tmp)
                print('PASS', engine, 'light static and live art, backgrounds, native banner, holiday, upload')
            finally:
                browser.close()
