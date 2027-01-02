"""Isolated holiday samples cannot activate a theme or change the preferences."""
import json

from playwright.sync_api import expect, sync_playwright
from browser import ROOT, SETTINGS, host, open_section, no_overflow
from profiles_ui import seed


def check_clock(browser, origin, path, defaults):
    path.write_text(json.dumps(defaults | dict(holidays=True, animated=True, speed='fast',
                                               holidayMotion='dynamic', motionRate='15')))
    page = browser.new_page(viewport=dict(width=1650, height=810), timezone_id='Asia/Tokyo')
    page.set_extra_http_headers({'X-Fixture-Date':'2026-12-31T18:35:21Z'})
    page.goto(origin + '/Dashboard')
    face = page.locator('#header .clock-face')
    expect(face).to_be_attached()
    # Keep the client in a different zone. On wake the current time should be read
    # again even if the old animation had been running for less than one second.
    assert page.evaluate("""() => {
        ccHoliday.zone = 'America/New_York';
        ccHoliday.now = () => Date.parse('2026-12-31T18:35:21.500Z');
        document.dispatchEvent(new Event('crimson-core:motion'));
        return ccClockSeconds() === 5721.5;
    }""")
    for rate in ['15','30','full']:
        page.evaluate("""rate => {
            const root = document.documentElement;
            root.dataset.crimsonCoreMotionRate = rate;
            root.dataset.crimsonCoreSpeed = rate === '30' ? 'slow' : 'fast';
        }""", rate)
        assert face.evaluate("""face => {
            const hub = face.lastElementChild.getScreenCTM();
            const hands = [...face.querySelectorAll('.clock-hand')];
            if (hands.length !== 3) return false;
            return hands.every((g,i) => {
                const a = g.getAnimations()[0], period = [43200,3600,60][i];
                if (a.effect.getTiming().duration !== period*1000 ||
                    Math.abs(a.currentTime-5721500) > 1500) return false;
                a.pause();
                for (const time of [0,1,period/4,period/2,3*period/4,period-1,period,5721]) {
                    a.currentTime = time*1000+500;
                    const m = g.getScreenCTM(), angle = time*2*Math.PI/period;
                    const scale = Math.hypot(m.a,m.b);
                    if (Math.hypot(m.e-hub.e,m.f-hub.f) > .01 ||
                        Math.abs(m.a/scale-Math.cos(angle)) > .0001 ||
                        Math.abs(m.b/scale-Math.sin(angle)) > .0001) return false;
                }
                a.play();
                return true;
            });
        }"""), rate
    # Exercise the actual holiday stylesheet on every panorama. A wheel
    # with an asymmetric silhouette must rotate about its local axle too.
    assert page.evaluate("""ids => {
        const host = document.body.appendChild(document.createElement('div'));
        host.style.cssText = 'position:fixed;left:0;top:0;width:1320px;height:90px';
        const shadow = host.attachShadow({mode:'open'});
        const style = document.createElement('style');
        style.textContent = ccHoliday.styles();
        host.setAttribute('data-particles','');
        try {
            for (const id of ids) {
                shadow.innerHTML = ccHoliday.holidayArt(id).svg;
                shadow.prepend(style);
                // A malformed path can render a plausible partial drawing. Check
                // the entire path with the browser parser, including definitions.
                for (const p of shadow.querySelectorAll('path')) {
                    const d = p.getAttribute('d');
                    if (!CSS.supports('d', `path('${d}')`)) throw Error(id+' invalid path '+d);
                }
                for (const g of shadow.querySelectorAll('svg [class]:not(.particles,.clock-face)')) {
                    if (getComputedStyle(g).animationName === 'none') throw Error(id+' missing '+g.getAttribute('class'));
                }
                for (const g of shadow.querySelectorAll('.spin,.ring')) {
                    const a = g.getAnimations()[0];
                    a.pause();
                    const origin = g.parentElement.getScreenCTM();
                    for (const phase of [0,.25,.5,.75]) {
                        a.currentTime = a.effect.getTiming().duration*phase;
                        const m = g.getScreenCTM();
                        if (Math.hypot(m.e-origin.e,m.f-origin.f) > .01) throw Error(id+' axle moved');
                    }
                }
            }
            return true;
        } finally { host.remove(); }
    }""", list(json.loads((ROOT/'src/login-holidays.json').read_text())))
    page.emulate_media(reduced_motion='reduce')
    expect(face).to_have_count(0)
    page.close()


def check(browser, url, file=None):
    page = browser.new_page(viewport=dict(width=1480, height=920), reduced_motion='no-preference')
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda request: requests.append((request.method, request.url)))
    page.set_default_timeout(4500)
    original = file.read_bytes() if file else None
    page.goto(url)
    if file:
        assert not any('holiday-preview' in path for _, path in requests)
    open_section(page, 'holidays')
    panel = page.locator('#cc-holiday-preview')
    expect(panel).to_be_visible()
    regular = page.locator('#crimson-core-sample')
    expect(regular).to_be_visible()
    snapshot = """() => [document.getElementById('crimson-core-settings').crimsonCoreEditor.read(),
       document.documentElement.dataset.crimsonCore, document.documentElement.dataset.crimsonCoreArt,
       document.getElementById('crimson-core-sample').dataset.crimsonCore]"""
    before = page.evaluate(snapshot)
    def button(key):
        return panel.locator(f'[data-cc-hp="{key}"]')
    def preview(key):
        page.locator(f'[data-cc-event="{key}"] [data-cc-holiday-action=preview]').click()
    def picture():
        return frame.evaluate("""e=>e.querySelector('.cc-hp-panorama').shadowRoot.querySelector('svg')?.outerHTML
            || decodeURIComponent(e.querySelector('img').src)""")
    def login_requests():
        return [path for _,path in requests if '/assets/login-holidays/' in path]
    def check_frames(moving):
        if file and browser.browser_type.name == 'chromium':
            if frame.locator('img').is_visible():
                frame.locator('img').evaluate('el=>el.decode()')
            first = frame.screenshot()
            page.wait_for_timeout(420)
            assert (first != frame.screenshot()) == moving
    frame = panel.locator('.cc-hp-frame')
    layer = frame.locator('.cc-hp-panorama')
    page.wait_for_function("typeof globalThis.ccHoliday?.styles==='function'")
    page.evaluate("window.savedStyles=ccHoliday.styles; delete ccHoliday.styles")
    preview('christmas')
    expect(panel.locator('.cc-hp-heading')).to_contain_text('Christmas')
    expect(regular).not_to_be_visible()
    expect(panel.locator('.cc-hp-dashboard')).to_be_visible()
    expect(panel.locator('.cc-hp-colors span')).to_have_count(7)
    assert panel.locator('.cc-hp-sample').evaluate("s=>s.style.getPropertyValue('--hp-accent')") == '#55e195'
    assert 'Christmas' in picture() and not login_requests()
    expect(frame).not_to_have_attribute('data-moving', '')
    expect(frame.locator('img')).to_be_visible()
    page.evaluate("ccHoliday.styles=window.savedStyles; document.dispatchEvent(new Event('cc:holiday-styles'))")
    expect(frame).to_have_attribute('data-moving', '')
    expect(layer.locator('svg')).to_be_visible()
    assert layer.evaluate("el=>el.shadowRoot.getAnimations().length>0")
    check_frames(True)
    frame.evaluate("el=>el.style.transform='translateX(-5000px)'")
    expect(frame).not_to_have_attribute('data-moving','')
    expect(layer.locator('svg')).to_have_count(0)
    frame.evaluate("el=>el.style.removeProperty('transform')")
    expect(frame).to_have_attribute('data-moving','')
    button('pause').click()
    expect(frame).not_to_have_attribute('data-moving', '')
    expect(layer.locator('svg')).to_have_count(0)
    expect(frame.locator('img')).to_be_visible()
    check_frames(False)
    button('replay').click()
    expect(frame).to_have_attribute('data-moving', '')
    button('previous').click()
    expect(panel.locator('.cc-hp-heading')).to_contain_text('Christmas Eve')
    button('next').click()
    button('login').click()
    expect(panel.locator('.cc-hp-card')).to_be_visible()
    expect(panel.locator('input,form')).to_have_count(0)
    # Auto and fixed budgets use login.css's small sky layer. Only full
    # display rate plays the independent timelines in the large SVG.
    sky = frame.locator('.cc-hp-sky')
    def rate(value):
        page.evaluate("""v=>document.getElementById('crimson-core-settings').crimsonCoreEditor.apply({loginRate:v})""",value)
    def limited(fps):
        expect(sky).to_be_visible()
        page.wait_for_function("""fps => {
          const screen = document.querySelector('.cc-hp-sky').shadowRoot.querySelector('.cc-screen');
          const motion = getComputedStyle(screen,'::after');
          return motion.animationName === 'cc-login-fall' && motion.animationTimingFunction === 'steps(' + fps*4 + ')';
        }""",arg=fps)
        assert '<animate' not in picture()
    limited(30)
    # Full-rate stars use the resolved scene color, including chroma changes,
    # even when the calendar preview is showing a different date.
    for value in (50, before[0]['chroma']):
        page.evaluate("""v=>document.getElementById('crimson-core-settings').crimsonCoreEditor.apply({chroma:v})""",value)
        page.wait_for_function("""v=>{
          const el = document.querySelector('.cc-hp-sky').shadowRoot.querySelector('.cc-screen');
          const style = getComputedStyle(el);
          const accent = style.getPropertyValue('--cc-accent').trim();
          return accent === style.getPropertyValue('--hp-accent').trim() && (v!==50 || accent !== '#55e195');
        }""",arg=value)
    check_frames(True)
    page.set_viewport_size(dict(width=2560,height=1440))
    limited(15)
    rate('30')
    limited(30)
    page.set_viewport_size(dict(width=1480,height=920))
    rate('15')
    limited(15)
    button('pause').click()
    expect(sky).to_be_hidden()
    check_frames(False)
    button('replay').click()
    limited(15)
    rate('full')
    page.wait_for_function("""() => decodeURIComponent(document.querySelector('#cc-holiday-preview img').src)
        .includes('<animateTransform')""")
    expect(frame).to_have_attribute('data-moving', '')
    initial = picture()
    check_frames(True)
    button('replay').click()
    assert initial != picture() and '<animateTransform' in picture()
    button('pause').click()
    assert '<animate' not in picture()
    check_frames(False)
    button('replay').click()
    assert '<animate' in picture()
    assert len(login_requests()) == (1 if file else 0)
    button('header').click()
    button('login').click()
    assert len(login_requests()) == (1 if file else 0)
    page.emulate_media(reduced_motion='reduce')
    expect(button('replay')).to_be_disabled()
    expect(frame).not_to_have_attribute('data-moving', '')
    assert '<animate' not in picture()
    page.emulate_media(reduced_motion='no-preference')
    expect(frame).to_have_attribute('data-moving', '')
    page.evaluate("""() => {
      Object.defineProperty(document,'hidden',{configurable:true,value:true});
      document.dispatchEvent(new Event('visibilitychange'));
    }""")
    expect(frame).not_to_have_attribute('data-moving', '')
    assert '<animate' not in picture()
    page.evaluate("delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))")
    expect(frame).to_have_attribute('data-moving', '')
    for state in ('paused', 'running'):
        page.evaluate("""state=>{ document.documentElement.style.setProperty('--crimson-core-play',state);
            document.dispatchEvent(new Event('crimson-core:motion')); }""",state)
        assert ('<animate' in picture()) == (state == 'running')
    # Restore the independent login rate before checking for unrelated edits.
    rate(before[0]['loginRate'])
    limited(30)
    button('header').click()
    button('today').click()
    expect(regular).to_be_visible()
    if button('scheduled').is_enabled():
        button('scheduled').click()
        expect(page.locator('[data-previewed] input')).to_be_checked()
    page.locator('.cc-hm-calendar summary').click()
    year = page.locator('#cc-holiday-year')
    original_year = year.input_value()
    year.select_option(index=0)
    if int(year.input_value()) < int(original_year):
        expect(button('scheduled')).to_be_disabled()
    year.select_option(original_year)
    page.locator('.cc-hm-calendar summary').click()
    expect(regular).to_be_visible()
    preview('newyear')
    page.set_viewport_size(dict(width=375,height=790))
    panel.scroll_into_view_if_needed()
    no_overflow(page)
    assert panel.evaluate("e=>e.scrollWidth <= e.clientWidth + 1")
    if file:
        page.route('**/assets/login-holidays/newyear.svg*', lambda route: route.abort())
        button('login').click()
        expect(panel).to_contain_text('Artwork unavailable')
    assert before == page.evaluate(snapshot)
    open_section(page, 'overview')
    expect(panel).to_be_hidden()
    expect(regular).to_be_visible()
    expect(frame).not_to_have_attribute('data-moving', '')
    open_section(page, 'holidays')
    page.locator('[name=region]').select_option('fr')
    preview('bastille')
    button('header').click()
    assert 'Bastille' in picture()
    page.locator('[name=region]').select_option('us')
    expect(page.locator('[data-cc-event=king]')).to_have_count(1)
    expect(regular).to_be_visible()
    assert not any(method == 'POST' for method, _ in requests)
    if file:
        assert file.read_bytes() == original
    else:
        assert not any(path.startswith('http') for _,path in requests)
    assert not errors, errors
    page.close()


def retry_and_colors(browser, origin, path, defaults):
    path.write_text(json.dumps(defaults | dict(holidays=True,scheme='system',palette='cobalt')))
    p = browser.new_page(viewport=dict(width=1440,height=900),color_scheme='light')
    errors = []
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.route('**/holiday-preview.js*',lambda r:r.abort(),times=1)
    p.set_extra_http_headers({'X-Fixture-Date':'2026-12-25T12:00:00+00:00'})
    p.goto(origin+SETTINGS)
    open_section(p,'holidays')
    button = p.locator('[data-cc-event=christmas] button[data-cc-holiday-action=preview]')
    expect(button).to_be_visible()
    expect(p.locator('#cc-holiday-preview')).to_have_count(0)
    open_section(p,'overview')
    open_section(p,'holidays')
    expect(p.locator('#cc-holiday-preview')).to_be_visible()
    button.click()
    expect(p.locator('.cc-hp-dashboard')).to_be_visible()
    # Compare to the live editor while the same holiday is active. The
    # preview must follow system preferences even while the date stays put.
    def compare(selector, color):
        expect(p.locator(selector)).to_have_css('background-color',color)
        assert p.evaluate("""() => {
          const live = getComputedStyle(document.querySelector('#crimson-core-sample'));
          const view = getComputedStyle(document.querySelector('.cc-hp-sample'));
          return ['bg','panel','raised','border','accent','soft','text'].every(key =>
            live.getPropertyValue('--crimson-core-'+key).trim() === view.getPropertyValue('--hp-'+key).trim());
        }""")
    compare('.cc-hp-dashboard','rgb(255, 255, 255)')
    p.locator('[data-cc-hp=login]').click()
    compare('.cc-hp-card','rgb(255, 255, 255)')
    p.emulate_media(color_scheme='dark')
    compare('.cc-hp-card','rgb(4, 31, 28)')
    p.emulate_media(color_scheme='light')
    compare('.cc-hp-card','rgb(255, 255, 255)')
    expect(p.locator('[value=save]')).to_be_disabled()
    # An invisible header has neither a live panorama nor a visible still.
    # Login keeps its own dim and motion controls, even in holiday previews.
    def opacity(value):
        p.evaluate("opacity=>document.querySelector('#crimson-core-settings').crimsonCoreEditor.apply({opacity})",value)
    layer = p.locator('.cc-hp-panorama')
    image = p.locator('.cc-hp-frame img')
    dim = image.evaluate('el=>getComputedStyle(el).opacity')
    opacity(0)
    expect(image).to_have_css('opacity',dim)
    p.locator('[data-cc-hp=header]').click()
    expect(p.locator('[data-cc-hp=pause]')).to_be_disabled()
    expect(layer.locator('svg')).to_have_count(0)
    expect(image).to_have_css('opacity','0')
    opacity(40)
    expect(layer.locator('svg')).to_be_visible()
    expect(layer).to_have_css('opacity','0.4')
    p.locator('[data-cc-hp=pause]').click()
    expect(image).to_have_css('opacity','0.4')
    assert not errors, errors
    p.close()


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin,tmp):
        browser = pw.chromium.launch()
        path, defaults = seed(tmp)
        path.write_text(json.dumps(defaults | dict(holidays=False,holidaySkip='christmas')))
        check(browser, origin + SETTINGS, path)
        check(browser, (ROOT/'Crimson-Core-Preview.html').as_uri()+'#settings')
        retry_and_colors(browser,origin,path,defaults)
        check_clock(browser,origin,path,defaults)
        browser.close()
    print('PASS installed and offline holiday previews, motion, fallback, isolation and mobile')
