"""Exercise visual login integration on a disposable host. Never submit a login."""
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from playwright.sync_api import expect

from visual_regressions import compare_screenshot

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = """<section id="login" class="shadow">
<div class="logo angle"><div class="wordmark">UNRAID</div></div>
<div class="content"><h1>unraid-server</h1><h2>Media server</h2>
<div class="case"><span class="case-1u-disks"></span></div>
<div class="form"><form action="/login" method="POST">
<p><input name="username" type="text" placeholder="Username" required>
<input name="password" type="password" placeholder="Password" required></p>
<p><button class="button button--small" type="submit">Login</button></p>
<p class="error" id="error">Please wait <span id="countdown">15 seconds</span></p>
</form><unraid-sso-button><button>Login With Unraid.net</button></unraid-sso-button></div>
<a href="#recovery">Password recovery</a></div></section>"""


def check_scene_motion(browser):
    # Test the actual compiled backgrounds without the page's drifting sky.
    # A changing overlay must not hide a frozen illustration.
    sources = json.loads(subprocess.check_output(['php', '-r', r'''
        namespace CrimsonCore;
        require 'src/lib/Login.php';
        $start = new \DateTimeImmutable('2033-01-01');
        foreach (CHOICES['loginArt'] as $id => $_) {
            if ($id !== 'upload') $styles[$id] = loginCss(['loginArt'=>$id, 'loginRate'=>'full'] + DEFAULTS, $start);
        }
        require 'tests/artwork_dates.php';
        foreach (artworkDates() as $id => [$cfg,$day]) $styles[$id] = loginCss(['loginRate'=>'full'] + $cfg, $day);
        foreach ($styles as $id => $css) {
            preg_match_all('~base64,([a-zA-Z0-9+/=]+)~', $css, $images);
            $pairs[$id] = $images[1];
        }
        echo json_encode($pairs);
    '''], cwd=ROOT))
    assert len(sources) == 73
    p = browser.new_page(viewport={'width': 2560, 'height': 1152})
    try:
        for name, (moving, still) in sources.items():
            active = base64.b64decode(moving)
            assert b'<animateTransform' in active or b'@keyframes' in active, name
            static = base64.b64decode(still)
            assert b'<animate' not in static and b'animation:none!important' in static, name
        for mode in (0, 1):
            p.set_content('<style>body{margin:0}div{float:left;width:256px;height:144px}</style>' +
                          ''.join(f'<div style="background:url(data:image/svg+xml;base64,{pair[mode]}) center/cover"></div>'
                                  for pair in sources.values()))
            p.wait_for_timeout(180)
            if mode:
                still = p.screenshot()
                p.wait_for_timeout(300)
                assert p.screenshot() == still, 'Reduced-motion backgrounds moved'
            else:
                # Compare all tiles in two frames. Separate screenshots per scene
                # made the animation interval depend on the size of the catalog.
                before = base64.b64encode(p.screenshot()).decode()
                p.wait_for_timeout(570)
                after = base64.b64encode(p.screenshot()).decode()
                changed = p.evaluate("""async frames => {
                  const arrays = await Promise.all(frames.map(async png => {
                    const image = new Image();
                    image.src = 'data:image/png;base64,' + png;
                    await image.decode();
                    const canvas = document.createElement('canvas');
                    canvas.width = image.width; canvas.height = image.height;
                    const ctx = canvas.getContext('2d');
                    ctx.drawImage(image,0,0);
                    return new Uint32Array(ctx.getImageData(0,0,image.width,image.height).data.buffer);
                  }));
                  const changes = Array(80).fill(0);
                  for (let i=0;i<arrays[0].length;i++) if (arrays[0][i] !== arrays[1][i])
                    changes[Math.floor(i/(144*2560))*10+Math.floor((i%2560)/256)]++;
                  return changes;
                }""",[before,after])
                for i, name in enumerate(sources):
                    assert changed[i], f'Frozen login scene: {name}'
    finally:
        p.close()
    print('PASS  Motion and static alternatives for all 16 login scenes and all 57 holiday designs')


def check_gradient(page, name):
    # Sample the rendered foreground and both CSS gradient stops, including
    # intermediate colors where two individually legible hues can lose contrast.
    contrast = page.locator('#login .button').evaluate(r"""button => {
        const style = getComputedStyle(button);
        const colors = style.backgroundImage.match(/(?:rgba?|color)\([^()]+\)/g);
        if (!colors || colors.length !== 2) throw Error(style.backgroundImage);
        const ctx = document.createElement('canvas').getContext('2d');
        const ramp = ctx.createLinearGradient(.5,0,20.5,0);
        colors.forEach((color,i)=>ramp.addColorStop(i,color));
        ctx.fillStyle = ramp;
        ctx.fillRect(0,0,21,1);
        ctx.fillStyle = style.color;
        ctx.fillRect(21,0,1,1);
        const pixels = ctx.getImageData(0,0,22,1).data;
        function lum(i) {
            return [.2126,.7152,.0722].reduce((sum,w,k)=>{
                const c=pixels[i*4+k]/255;
                return sum+w*(c<=.04045?c/12.92:((c+.055)/1.055)**2.4);
            },0)+.05;
        }
        return Math.min(...Array.from({length:21},(_,i)=>lum(i)/lum(21)));
    }""")
    assert contrast >= 4.5, (name,contrast)


def check_adaptive_login(browser):
    """Every preset and holiday has visible compositor motion over a single still scene."""
    scenes = json.loads(subprocess.check_output(['php', '-r', r'''
        namespace CrimsonCore;
        require 'src/lib/Login.php';
        $start = new \DateTimeImmutable('2033-01-01');
        foreach (CHOICES['loginArt'] as $art => $_) {
            if ($art !== 'upload') $scenes[$art] = loginCss(['loginArt'=>$art] + DEFAULTS, $start);
        }
        require 'tests/artwork_dates.php';
        foreach (artworkDates() as $id => [$cfg, $day]) $scenes[$id] = loginCss($cfg, $day);
        echo json_encode($scenes);
    '''], cwd=ROOT))
    assert len(scenes) == 73
    holidays = {path.stem for path in (ROOT / 'src/assets/login-holidays').glob('*.svg')}
    assert len(holidays) == 57 and holidays <= scenes.keys()
    page = browser.new_page(viewport=dict(width=1100, height=680), reduced_motion='no-preference')
    try:
        for name, css in scenes.items():
            assert css.count('data:image/svg+xml;base64,') == (2 if name == 'countdown' else 1), name
            if name == 'countdown':
                active, fallback = [base64.b64decode(data) for data in re.findall('base64,([a-zA-Z0-9+/=]+)', css)]
                assert b'data-tick=""' in active and b'<animate' not in active
                assert b'data-tick=""' not in fallback and b'<animate' not in fallback
            assert css.count('--cc-focus:') == 1 and f'--cc-path-{name}:' in css, name
            assert '[data-art-key' not in css and css.count('--cc-path-') == 2, name
            page.set_content('<!doctype html><style>' + css + '</style>' + SAMPLE)
            check_gradient(page, name)
            if name in ('countdown','newyear','king','oktoberfest'):
                # Test both sides and a portrait crop against the scene coordinates.
                targets = {'countdown':(1747,308), 'newyear':(1330,880), 'king':(1300,840), 'oktoberfest':(1572,430)}
                focus = json.loads((ROOT/'scripts/artwork/holiday-login/focus.json').read_text())[name]
                for width, height in ((1100,680),(390,844),(2240,960)):
                    page.set_viewport_size(dict(width=width,height=height))
                    scale = max(width/1920, height*(.39 if width==390 else 1)/1080)
                    target_x,target_y = targets[name]
                    x = width*focus[0]/1920 + (target_x-focus[0])*scale
                    y = target_y*scale if width==390 else height*focus[1]/1080+(target_y-focus[1])*scale
                    for side in (1,-1):
                        actual = page.evaluate('''flip => {
                          document.body.style.setProperty('--cc-flip',String(flip));
                          const css=getComputedStyle(document.body,'::after');
                          return [parseFloat(css.left)+parseFloat(css.width)/2,parseFloat(css.top)+parseFloat(css.height)/2];
                        }''',side)
                        assert abs(actual[0]-(x if side==1 else width-x))<1 and abs(actual[1]-y)<1, (name,width,x,y,actual)
                page.set_viewport_size(dict(width=1100,height=680))
                page.evaluate("document.body.style.removeProperty('--cc-flip')")
            if name in holidays:
                # A generic drifting star field also passes a motion comparison.
                # Verify that the holiday-specific texture and path resolved.
                assert page.evaluate("""() => {
                    const sky = getComputedStyle(document.body, '::after');
                    return sky.backgroundImage !== 'none' && sky.animationName.startsWith('cc-login-')
                        && sky.animationName !== 'cc-login-drift' && sky.animationTimingFunction === 'steps(120)';
                }"""), name
            def frame(time):
                page.evaluate("""async time => {
                  const layers = document.getAnimations().filter(a => a.animationName.startsWith('cc-act-'));
                  if (layers.length !== 4) throw Error('Missing scene motion layers');
                  for (const a of document.getAnimations()) {
                    a.pause();
                    a.currentTime = layers.includes(a) ? time : 0;
                    await a.ready;
                  }
                }""", time)
                return page.screenshot()
            assert frame(250) != frame(3250), name
    finally:
        page.close()
    print('PASS  All 73 adaptive login scenes move with only local effects and capped clock hands')


def check_idle_login(browser):
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'login.image').write_bytes((ROOT / 'src/crimson-core.png').read_bytes())
        scenes = json.loads(subprocess.check_output(['php', '-r', r'''
            namespace CrimsonCore;
            require 'src/lib/Login.php';
            $date = new \DateTimeImmutable('2026-12-25');
            $holiday = ['holidays'=>true] + DEFAULTS;
            foreach (['off', '30', '60', '900'] as $seconds) {
                $settings = ['loginIdle'=>$seconds] + DEFAULTS;
                $css = loginCss($settings,$date);
                if (loginRenderKey($settings,$date,$argv[1]) === loginRenderKey(DEFAULTS,$date,$argv[1])
                    || ($seconds === 'off' ? str_contains($css,'cc-login-rest')
                        : !str_contains($css,"cc-login-rest 0s {$seconds}s forwards"))) exit(1);
            }
            foreach ([['loginMotion'=>false]+DEFAULTS, ['reduce'=>true]+DEFAULTS, ['holidayMotion'=>'still']+$holiday] as $cfg) {
                if (str_contains(loginCss($cfg,$date),'cc-login-rest')) exit(2);
            }
            foreach (['full','15','30'] as $rate) {
                if (loginRenderKey(['loginRate'=>$rate]+DEFAULTS,$date,$argv[1]) === loginRenderKey(DEFAULTS,$date,$argv[1])) exit(3);
            }
            echo json_encode([
                'tower'=>loginCss(DEFAULTS,$date),
                'holiday'=>loginCss($holiday,$date),
                'full'=>loginCss(['loginRate'=>'full']+DEFAULTS,$date),
                '15'=>loginCss(['loginRate'=>'15']+DEFAULTS,$date),
                '30'=>loginCss(['loginRate'=>'30']+DEFAULTS,$date),
                'upload'=>loginCss(['loginArt'=>'upload','imageMove'=>true]+DEFAULTS,$date,$argv[1]),
                'full-upload'=>loginCss(['loginArt'=>'upload','imageMove'=>true,'loginRate'=>'full']+DEFAULTS,$date,$argv[1]),
                'fixed-upload'=>loginCss(['loginArt'=>'upload','imageMove'=>false]+DEFAULTS,$date,$argv[1])
            ]);
        ''', tmp], cwd=ROOT))
    p = browser.new_page(viewport={'width': 800, 'height': 480}, reduced_motion='no-preference')
    try:
        for name, css in scenes.items():
            images = re.findall('base64,([a-zA-Z0-9+/=]+)', css)
            assert len(images) == (2 if name == 'full' else 1)
            if 'upload' not in name and name != 'full':
                assert b'<animate' not in base64.b64decode(images[0])
            # Accelerate only the delay in the compiled native stylesheet.
            css = css.replace('cc-login-rest 0s 300s forwards', 'cc-login-rest 0s 1s forwards')
            p.set_content('<!doctype html><style>' + css + '</style>' + SAMPLE)
            state = """([image, moving, pan]) => {
                const scene = getComputedStyle(document.body, '::before');
                return scene.backgroundImage.includes(image)
                    && scene.animationName === (pan ? 'cc-upload-pan' : 'none')
                    && (getComputedStyle(document.body, '::after').content !== 'none') === moving;
            }"""
            moving = [images[0], True, name in ('upload','full-upload')]
            assert p.evaluate(state, moving), name
            layers = 'document.getAnimations().filter(a=>a.animationName.startsWith("cc-act-")).length'
            assert p.evaluate(layers) == (0 if 'upload' in name else 2 if name == '15' else 4), name
            timing = "()=>getComputedStyle(document.body,'::after').animationTimingFunction"
            assert p.evaluate(timing) == ('ease-in-out' if name.startswith('full') else
                                         'steps(60)' if name == '15' else 'steps(120)'), name
            if name in ('tower','30'):
                p.set_viewport_size(dict(width=2560,height=700))
                assert p.evaluate(timing) == ('steps(60)' if name=='tower' else 'steps(120)')
                p.wait_for_function('()=>'+layers+'==='+('2' if name=='tower' else '4'))
                p.set_viewport_size(dict(width=800,height=480))
            if name == 'upload':
                assert p.evaluate("getComputedStyle(document.body,'::before').animationTimingFunction") == 'steps(660)'
            if name == 'full-upload':
                assert p.evaluate("getComputedStyle(document.body,'::before').animationTimingFunction") == 'ease-in-out'
            p.wait_for_function(state, arg=[images[-1], False, False], timeout=5000)
            p.wait_for_function('()=>!'+layers)
            p.wait_for_timeout(100)
            frame = p.screenshot()
            p.wait_for_timeout(200)
            assert p.screenshot() == frame, name
            p.mouse.click(4, 4)
            assert p.evaluate(state, moving), name
    finally:
        p.close()
    print('PASS  Native login settles and wakes on press for scenes, holidays and uploads')


def check_preview_suspension(p):
    # Embedded SVG timelines and the CSS sky are independent animation sources.
    state = """mode => {
        const screen = document.getElementById('crimson-core-login-preview').shadowRoot.querySelector('.cc-screen');
        const image = decodeURIComponent(screen.style.getPropertyValue('--cc-image'));
        const sky = getComputedStyle(screen, '::after').content !== 'none';
        if (mode === 'hidden') return !image && !sky;
        if (mode === 'still') return image.includes('animation:none!important') && !image.includes('<animate') && !sky;
        return image.includes('<animateTransform') && sky;
    }"""
    p.wait_for_function(state, arg='moving')
    p.locator('[aria-label="Browse Login artwork"]').click()
    p.wait_for_function(state, arg='still')
    p.keyboard.press('Escape')
    p.wait_for_function(state, arg='moving')
    p.evaluate("""() => {
      Object.defineProperty(document, 'hidden', {configurable:true, value:true});
      document.dispatchEvent(new Event('visibilitychange'));
    }""")
    p.wait_for_function(state, arg='hidden')
    p.evaluate("delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))")
    p.wait_for_function(state, arg='moving')


def check_login(browser, origin, tmp, submit, shots=False):
    from browser import open_section

    check_scene_motion(browser)
    check_adaptive_login(browser)
    check_idle_login(browser)
    config = tmp / 'config/settings.json'
    original = config.read_bytes()
    initial = json.loads(original) | dict(enabled=True, palette='crimson', holidays=False, login=False,
                                          reduce=False, motionRate='full', loginRate='follow')
    config.write_text(json.dumps(initial))
    styles = tmp / 'plugins/dynamix/styles'
    styles.mkdir(parents=True, exist_ok=True)
    template = styles.parent / 'include/.login.php'
    template.parent.mkdir(exist_ok=True)
    cases = styles / 'default-cases.css'
    base = '/* case styles */\n'
    native = os.environ.get('CRIMSON_CORE_NATIVE_LOGIN')
    native_css = '#login{width:500px}.form{width:65%}.case{float:right}body{margin:0}'
    if native:
        upstream = Path(native).read_text()
        native_css = upstream.split('<style>', 1)[1].split('</style>', 1)[0]
        native_css = re.sub(
            r"<\?= \$isDarkTheme \? '(.*?)' : '.*?' \?>", r'\1', native_css)
        assert '<?' not in native_css
        base = (Path(native).parents[1] / 'styles/default-cases.css').read_text()
        template.write_text(upstream)
    else:
        template.write_text('/webGui/styles/default-cases.css\n' + SAMPLE)
    cases.write_text(base)
    p = browser.new_page(viewport={'width': 1440, 'height': 810})
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    screen = p.locator('#crimson-core-login-preview')
    pick = p.locator('[name=loginArt]')

    def render(markup=SAMPLE):
        p.set_content('<!doctype html><style>' + native_css + '\n' + cases.read_text() +
                      '</style><body>' + markup + '</body>')

    def calendar(day):
        subprocess.run(['php', '-r', r'require $argv[1]; \CrimsonCore\syncLogin($argv[2], [], false, new DateTimeImmutable($argv[3]));',
                        tmp / 'plugins/crimson-core/lib/Login.php', config.parent, day], check=True)
        return base64.b64decode(re.search('base64,([a-zA-Z0-9+/=]+)', cases.read_text())[1]).decode()

    try:
        # Nonempty HTTP 200 responses can be truncated or malformed XML.
        url = '**/assets/login-tower.svg*'
        for broken in ['<svg xmlns="http://www.w3.org/2000/svg">', '<svg xmlns="http://www.w3.org/2000/svg"><g></svg>']:
            p.route(url, lambda route: route.fulfill(status=200, body=broken))
            p.goto(origin + '/Settings/CrimsonCore')
            open_section(p, 'login')
            expect(p.locator('#crimson-core-login-caption')).to_contain_text('Preview unavailable')
            expect(p.locator('#crimson-core-login-expand')).to_be_disabled()
            assert screen.get_attribute('data-scene') is None
            p.locator('[name=login]').check()
            expect(p.locator('#crimson-core-login-caption')).to_contain_text('Preview unavailable')
            p.unroute(url)
            pick.select_option('orbit')
            expect(screen).to_have_attribute('data-scene', 'orbit')
            expect(p.locator('#crimson-core-login-expand')).to_be_enabled()
            pick.select_option('tower')
            expect(screen).to_have_attribute('data-scene', 'tower')
        p.goto(origin + '/Settings/CrimsonCore')
        open_section(p, 'login')
        expect(p.locator('[name=login]')).not_to_be_checked()
        expect(screen).to_have_attribute('data-scene', 'tower')
        p.locator('[name=login]').check()
        check_preview_suspension(p)
        assert pick.locator('option').count() == 17
        for scene in ['reactor', 'relay', 'orbit', 'horizon', 'dial', 'tower']:
            pick.select_option(scene)
            expect(screen).to_have_attribute('data-scene', scene)
        p.locator('#crimson-core-login-expand').click()
        expect(p.locator('#crimson-core-login-dialog')).to_be_visible()
        p.keyboard.press('Escape')
        expect(p.locator('#crimson-core-login-dialog')).to_be_hidden()
        submit(p, 'save')
        assert cases.read_text().startswith(base) and 'crimson-core:login:start' in cases.read_text()
        assert (config.parent / 'login.cron').is_file()
        render()
        assert p.locator('body').evaluate("b=>getComputedStyle(b,'::before').backgroundImage.includes('data:image/svg+xml')")
        p.emulate_media(reduced_motion='reduce')
        p.wait_for_timeout(180)
        crop = dict(x=730, y=45, width=550, height=680)
        still = p.screenshot(clip=crop)
        p.wait_for_timeout(240)
        assert p.screenshot(clip=crop) == still
        p.emulate_media(reduced_motion='no-preference')
        p.wait_for_timeout(180)
        moving = p.screenshot(clip=crop)
        p.wait_for_timeout(240)
        assert p.screenshot(clip=crop) != moving
        # Exercise actual server-side correction for dark custom colors.
        for color in ['#020202','#0000ff','#ff0000','#00bb33','#fafafa']:
            css = subprocess.check_output(['php','-r',r'''
                namespace CrimsonCore;
                require 'src/lib/Login.php';
                echo loginCss(['palette'=>'custom','custom'=>$argv[1]] + DEFAULTS, new \DateTimeImmutable());
            ''',color],text=True,cwd=ROOT)
            p.set_content('<!doctype html><style>' + native_css + css + '</style>' + SAMPLE)
            check_gradient(p, color)
        # A native status element may start empty and receive a localized error later.
        render(SAMPLE.replace('type="text"', 'type="email"'))
        email = p.locator('input[type=email]')
        expect(email).to_have_css('box-sizing', 'border-box')
        assert email.bounding_box()['height'] >= 50
        email.focus()
        expect(email).to_have_css('outline-style','solid')
        assert p.locator('.logo').evaluate('''e=>{
            const s=getComputedStyle(e,'::after');
            return s.transformOrigin === '12px 12px' && s.position === 'static';
        }''')
        p.locator('#error').evaluate("e=>e.replaceChildren()")
        expect(p.locator('#error')).to_be_hidden()
        p.locator('#error').evaluate("e=>e.textContent='Invalid'.repeat(40)")
        expect(p.locator('#error')).to_be_visible()
        assert p.locator('#error').evaluate('e=>e.scrollWidth<=e.clientWidth')
        p.locator('.button').evaluate("e=>{e.disabled=true;e.textContent='Login '.repeat(25)}")
        assert p.locator('.button').evaluate('e=>e.scrollHeight<=e.clientHeight')
        # Only an exact login structure is themed. Other forms and authenticated pages stay native.
        render(SAMPLE.replace('action="/login"', 'action="/setup"'))
        assert p.locator('body').evaluate("b=>getComputedStyle(b,'::before').content") == 'none'
        render()
        for width, height in [(1440,810),(768,1024),(844,390),(667,375),(375,667),(320,480)]:
            p.set_viewport_size(dict(width=width, height=height))
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            for selector in ['[name=username]', '[name=password]', '.button', '#countdown',
                             'unraid-sso-button button', 'a[href="#recovery"]']:
                target = p.locator(selector)
                expect(target).to_be_visible()
                target.scroll_into_view_if_needed()
                assert target.evaluate("""e=>{let b=e.getBoundingClientRect();
                    return e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}"""), (width, selector)
        p.set_viewport_size(dict(width=1440, height=810))
        config.write_text(json.dumps(initial | dict(login=True, loginArt='orbit', loginLayout='right',
                                                    loginMotion=False, holidays=True, palette='violet')))
        saved = config.read_bytes()
        for day, name in [('2026-12-24','Christmas Eve'), ('2026-12-25','Christmas Day'), ('2026-12-26','Deep orbit')]:
            svg = calendar(day)
            assert name.lower() in svg.lower() and 'animation:none!important' in svg and '<animate' not in svg
            render()
            assert p.locator('#login').bounding_box()['x'] > 720
            assert config.read_bytes() == saved
        # The portrait focal point is off-centre. Mirroring it must still
        # cover the whole viewport and leave the native form scrollable.
        p.set_viewport_size(dict(width=375, height=812))
        assert p.evaluate("""() => {
            const s = getComputedStyle(document.body, '::before');
            const m = new DOMMatrix(s.transform);
            const left = parseFloat(s.transformOrigin) * (1 - m.a) + m.e + m.a * parseFloat(s.width);
            return m.a === -1 && Math.abs(left) < 1 && document.documentElement.scrollWidth === innerWidth;
        }""")
        p.set_viewport_size(dict(width=1440, height=810))
        p.goto(origin + '/Settings/CrimsonCore')
        submit(p, 'restore')
        assert cases.read_text() == base and not (config.parent / 'login.cron').exists()
        p.clock.set_fixed_time('2026-12-25T12:00:00Z')
        p.goto((ROOT / 'Crimson-Core-Preview.html').as_uri() + '#settings')
        open_section(p, 'login')
        expect(screen).to_have_attribute('data-scene', 'tower')
        expect(screen.locator('input,form')).to_have_count(0)
        p.emulate_media(reduced_motion='reduce')
        p.locator('#crimson-core-login-expand').click()
        compare_screenshot(p, 'login', screen.screenshot(), shots)
        p.keyboard.press('Escape')
        pick.select_option('dial')
        open_section(p, 'holidays')
        p.locator('[name=holidays]').check()
        open_section(p, 'login')
        expect(screen).to_have_attribute('data-scene', 'holiday-christmas')
        expect(pick).to_be_disabled()
        p.emulate_media(reduced_motion='no-preference')
        timeline = """() => decodeURIComponent(document.querySelector('#crimson-core-login-preview')
            .shadowRoot.querySelector('.cc-screen').style.getPropertyValue('--cc-image')).includes('<animateTransform')"""
        assert not p.evaluate(timeline)
        assert screen.evaluate("""el=>getComputedStyle(el.shadowRoot.querySelector('.cc-screen'),'::after')
            .animationName""") == 'cc-login-fall'
        open_section(p, 'performance')
        p.locator('[name=motionRate]').select_option('full')
        open_section(p, 'login')
        assert not p.evaluate(timeline)
        p.locator('[name=loginRate]').select_option('full')
        p.wait_for_function(timeline)
        p.locator('[name=loginMotion]').uncheck()
        p.wait_for_function('() => !(' + timeline + ')()')
        p.locator('[name=loginMotion]').check()
        p.wait_for_function(timeline)
        open_section(p, 'holidays')
        p.locator('[name=holidays]').uncheck()
        open_section(p, 'login')
        expect(screen).to_have_attribute('data-scene', 'dial')
        expect(pick).to_be_enabled()
        assert not errors, errors
    finally:
        p.close()
        config.write_bytes(original)
    print('PASS  Login preview, six designs, native controls, layout isolation, holiday override and recovery')
