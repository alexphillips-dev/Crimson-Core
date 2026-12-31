"""Regression checks for browser work, independent of runner CPU speed."""
import json

from playwright.sync_api import expect


def check_performance(browser, origin, tmp):
    from browser import open_section

    file = tmp / 'config/settings.json'
    saved = file.read_bytes()
    cfg = json.loads(saved) | dict(enabled=True, animated=True, effects=True, art='tower',
                                   motion=True, reduce=False, integration=True, holidays=False,
                                   brightness=100, saturation=100, ambient='dust', surface='glass')
    p = browser.new_page(viewport=dict(width=1440, height=900), reduced_motion='no-preference')
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    try:
        file.write_text(json.dumps(cfg))
        # Capture the design at the end of head parsing, ahead of deferred scenes.
        p.add_init_script("""new MutationObserver(function(_,observer) {
          if (!document.body) return;
          observer.disconnect();
          window.firstDesign = getComputedStyle(document.documentElement)
            .getPropertyValue('--crimson-core-hsl-accent').trim();
        }).observe(document, {childList:true,subtree:true})""")
        p.goto(origin + '/Dashboard?crimson-core=off')
        assert not p.evaluate("""performance.getEntriesByType('resource').some(r =>
            new URL(r.name).pathname.startsWith('/plugins/crimson-core/'))""")
        p.goto(origin + '/Dashboard')
        check_startup(p)
        check_motion_rate(browser, origin, file, cfg)
        check_idle_motion(browser, origin, file, cfg)
        check_list_startup(browser, origin, tmp, file, cfg)
        assert p.evaluate('window.firstDesign')
        expect(p.locator('#header .crimson-core-live')).to_have_css('filter', 'none')
        assert p.evaluate("""()=>{
          const dust = getComputedStyle(document.body, '::before');
          return dust.position === 'fixed' && dust.pointerEvents === 'none' &&
            dust.animationName === 'crimson-core-drift' && getComputedStyle(document.body).animationName === 'none' &&
            document.getAnimations().some(a=>a.animationName==='crimson-core-drift' &&
              a.effect.getKeyframes().every(f=>f.transform && !f.backgroundPosition));
        }""")
        # Exercise native intermediate width writes on the same elements. An
        # additional CSS transition would trail the actual values on every tick.
        assert p.evaluate("""()=>{
          const container=document.querySelector('.content');
          for (const type of ['usage-disk sys','usage-bar']) {
            const meter=document.createElement('div');
            meter.className=type;
            // The portable fixture has no native stylesheet to size spans.
            meter.innerHTML='<span style="display:block"></span><span></span>';
            container.append(meter);
            const bar=meter.firstChild;
            for (const pct of [10,47,90,31]) {
              bar.style.width=pct+'%';
              const css=getComputedStyle(bar);
              if (css.transitionProperty.split(/, */).some(name=>['width','all'].includes(name)) ||
                  Math.abs(parseFloat(css.width)-parseFloat(getComputedStyle(meter).width)*pct/100)>1) return false;
            }
          }
          return true;
        }""")
        for art in ['tower', 'dial', 'orbit', 'reactor', 'horizon']:
            p.evaluate('art=>document.documentElement.dataset.crimsonCoreArt=art', art)
            layer = p.locator('#header .crimson-core-live')
            expect(layer).to_have_attribute('data-scene', art)
            assert layer.evaluate("""el=>{
              const anim=el.shadowRoot.getAnimations();
              return !el.shadowRoot.querySelector('.grid[vector-effect="non-scaling-stroke"]') &&
                anim.some(a=>['flow','spin','approach'].includes(a.animationName)) &&
                anim.every(a=>a.effect.getKeyframes().every(f=>!('strokeDashoffset' in f)));
            }"""), art
        p.emulate_media(reduced_motion='reduce')
        assert p.evaluate("getComputedStyle(document.body,'::before').animationName") == 'none'
        p.emulate_media(reduced_motion='no-preference')

        file.write_text(json.dumps(cfg | dict(animated=False)))
        p.goto(origin + '/Dashboard')
        expect(p.locator('script[src*="/scenes.js"]')).to_have_count(0)
        p.goto(origin + '/Settings/CrimsonCore')
        expect(p.locator('link[href*="/tokens.css"]')).to_have_count(1)
        expect(p.locator('script[src*="/scenes.js"]')).to_have_count(1)
        open_section(p, 'effects')
        p.locator('[name=animated]').check()
        expect(p.locator('.crimson-core-live')).to_have_count(2)
        await_preview_batch(p)
        check_login_edits(p)
        check_catalog_work(p, origin)
        assert not errors, errors
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  Native meter widths, early design, motion cost, asset selection and batched previews')


def check_motion_rate(browser, origin, file, cfg):
    """Check effective frame pacing, independent of the test machine's refresh rate."""
    from browser import SETTINGS, open_section

    p = browser.new_page(viewport=dict(width=1440, height=900), reduced_motion='no-preference')
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    try:
        base = cfg | dict(motionRate='auto', ambient='rain', ambientMotion=True, particles=True,
                          speed='normal', intensity='subtle', contrast=False, ambientOpacity=100)
        file.write_text(json.dumps(base))
        p.goto(origin + SETTINGS)
        layers = p.locator('.crimson-core-live')
        rate = p.locator('[name=motionRate]')
        def check(fps, rain):
            expect(layers).to_have_count(2)
            p.wait_for_function("""fps => [...document.querySelectorAll('.crimson-core-live')].every(el=>{
                const animations=el.shadowRoot.getAnimations();
                const particles=animations.filter(a=>a.effect.target.closest('.particles'));
                return el.dataset.rate===String(fps || 'full') && particles.length===(fps===15?1:2) &&
                  animations.every(a=>{
                    const t=a.effect.getTiming();
                    if (!fps) return a.playbackRate===1 && t.easing==='linear';
                    const target=particles.includes(a)?15:fps;
                    const steps=Math.round(target*t.duration/1000);
                    return t.easing==='steps('+steps+')' &&
                      Math.abs(steps*a.playbackRate*1000/t.duration-target)<.001;
                  });
            })""", arg=fps, timeout=5000)
            assert p.evaluate("getComputedStyle(document.body,'::before').animationTimingFunction") == rain

        check(30, 'steps(180)')
        p.set_viewport_size(dict(width=2560,height=1000))
        check(15, 'steps(180)')
        open_section(p,'effects')
        p.locator('[name=speed]').select_option('fast')
        check(15, 'steps(180)')
        open_section(p,'performance')
        rate.select_option('30')
        check(30, 'steps(360)')
        rate.select_option('full')
        check(0, 'linear')
        rate.select_option('15')
        p.set_viewport_size(dict(width=1440,height=900))
        check(15, 'steps(180)')
        open_section(p,'background')
        expect(p.locator('#crimson-core-sample')).to_be_hidden()
        p.locator('#cc-view').select_option('Dashboard')
        check(15, 'steps(180)')
        p.emulate_media(reduced_motion='reduce')
        expect(layers).to_have_count(0)
        p.emulate_media(reduced_motion='no-preference')
        check(15, 'steps(180)')
        assert not errors, errors
        print('PASS  Adaptive and manual artwork rates, particle layers, background and preview resume')
    finally:
        p.close()
        file.write_text(json.dumps(cfg))


def check_idle_motion(browser, origin, file, cfg):
    """Exercise both startup bundles and the independent login SVG timeline."""
    from browser import SETTINGS, open_section

    p = browser.new_page(viewport=dict(width=1440, height=900), reduced_motion='no-preference')
    p.clock.install()
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    try:
        file.write_text(json.dumps(cfg | dict(idleMotion='60', loginMotion=True, loginArt='tower', motionRate='full', loginRate='follow')))
        p.goto(origin + '/Dashboard')
        layer = p.locator('#header .crimson-core-live')
        expect(layer).to_have_attribute('data-scene', 'tower')
        p.evaluate("""() => {
          window.changes = 0;
          document.addEventListener('crimson-core:motion', () => changes++);
        }""")
        def verify(state):
            expect(layer.locator('.corona')).to_have_css('animation-play-state', state)
            assert p.evaluate("getComputedStyle(document.body,'::before').animationPlayState") == state
            assert layer.evaluate('(el,s)=>el.shadowRoot.getAnimations().every(a=>a.playState===s)', state)

        p.clock.fast_forward(40000)
        p.mouse.move(90, 60)
        p.clock.fast_forward(30000)
        verify('running')
        p.evaluate("""() => {
          document.dispatchEvent(new Event('crimson-core:appearance'));
          document.dispatchEvent(new PointerEvent('pointermove'));
        }""")
        p.clock.fast_forward(31000)
        verify('paused')
        p.clock.fast_forward(90000)
        assert p.evaluate('changes') == 1
        p.keyboard.press('Shift')
        verify('running')
        p.clock.fast_forward(61000)
        verify('paused')
        p.mouse.wheel(0, 1)
        verify('running')
        p.evaluate("""() => {
          Object.defineProperty(document,'hidden',{configurable:true,value:true});
          document.dispatchEvent(new Event('visibilitychange'));
        }""")
        p.mouse.move(95, 65)
        verify('paused')
        p.clock.fast_forward(61000)
        p.evaluate("delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))")
        verify('running')
        p.clock.fast_forward(61000)
        p.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
        verify('running')

        p.goto(origin + SETTINGS)
        open_section(p, 'performance')
        timeout = p.locator('[name=idleMotion]')
        timeout.select_option('30')
        open_section(p, 'login')
        preview = p.locator('#crimson-core-login-preview[data-scene]')
        expect(preview).to_be_visible()
        image = "el=>decodeURIComponent(el.shadowRoot.querySelector('.cc-screen').style.getPropertyValue('--cc-image'))"
        moving = preview.evaluate(image)
        assert '<animate' in moving
        p.clock.fast_forward(31000)
        still = preview.evaluate(image)
        assert 'animation:none!important' in still and '<animate' not in still
        p.mouse.move(120, 75)
        assert preview.evaluate(image) == moving
        open_section(p, 'performance')
        timeout.select_option('off')
        expect(p.locator('html')).to_have_attribute('data-crimson-core-idle-motion', 'off')
        p.clock.fast_forward(1000000)
        assert p.evaluate("document.documentElement.style.getPropertyValue('--crimson-core-play')") != 'paused'
        assert not errors, errors
        print('PASS  Foreground idle pause, activity, visibility, login preview and Never')
    finally:
        p.close()
        file.write_text(json.dumps(cfg))


def check_startup(p):
    # Measure decoded JavaScript independently of compression and runner speed.
    sizes = p.evaluate("""performance.getEntriesByType('resource').filter(r =>
      new URL(r.name).pathname.startsWith('/plugins/crimson-core/') && r.initiatorType==='script'
    ).map(r=>r.decodedBodySize)""")
    assert len(sizes) == 4 and min(sizes) > 0 and sum(sizes) <= 64 * 1024, sizes
    print(f'PASS  Dashboard loaded {len(sizes)} plugin scripts, {sum(sizes)} decoded bytes')


def check_list_startup(browser, origin, tmp, file, cfg):
    """Real hook and startup scripts. Drive FolderView's event contract without AJAX."""
    page = browser.new_page(viewport=dict(width=1440, height=900), reduced_motion='no-preference')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    workload = tmp / 'workload.html'
    backup = workload.read_bytes() if workload.exists() else None
    # The clock face must not introduce an Intl lookup on the startup path.
    page.set_extra_http_headers({'X-Fixture-Date':'2026-12-31T12:34:56Z'})
    try:
        page.add_init_script("""
          window.clockReads=0;
          Intl.DateTimeFormat=new Proxy(Intl.DateTimeFormat, {
            construct(target,args) {
              if (document.currentScript?.id==='crimson-core-start') clockReads++;
              return Reflect.construct(target,args);
            }
          });
        """)
        for task, table, cell, signal in [('Docker','docker_list','ct-name','docker'),
                                           ('VMs','kvm_list','vm-name','vm')]:
            file.write_text(json.dumps(cfg | dict(holidays=True, schedule='off', rotation='off', linkfv=True)))
            workload.write_text(f"""<table><tbody id="{table}"><tr><td class="{cell}"></td></tr></tbody></table>
              <script>
                window.FolderViewPlusThemeResolver = {{}};
                const folderEvents = new EventTarget();
                window.repaints=0;
                window.addEventListener('crimson-core:theme-change',()=>repaints++);
              </script>""")
            page.goto(origin + '/' + task)
            expect(page.locator('html')).to_have_attribute('data-fvplus-theme-name', 'Crimson Core')
            page.evaluate('new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(done))))')
            assert page.evaluate('clockReads===0 && repaints===0')
            assert not page.locator('script[src*="/scenes.js"]').count()
            page.evaluate("""event=>{
                Object.defineProperty(document,'hidden',{configurable:true,value:true});
                document.dispatchEvent(new Event('visibilitychange'));
                folderEvents.dispatchEvent(new Event(event));
                folderEvents.dispatchEvent(new Event(event));
            }""", signal + '-post-folders-creation')
            page.wait_for_function('repaints===1')
            expect(page.locator('script[src*="/scenes.js"]')).to_have_count(0)
            page.evaluate("""() => {
                delete document.hidden;
                document.dispatchEvent(new Event('visibilitychange'));
                document.dispatchEvent(new Event('visibilitychange'));
            }""")
            expect(page.locator('#header .crimson-core-live')).to_have_count(1)
            expect(page.locator('script[src*="/scenes.js"][fetchpriority=low]')).to_have_count(1)
            assert page.evaluate("repaints===1 && !performance.getEntriesByName('crimson-core:art-ready').length")
        # A loaded but inactive FolderView must not strand startup work.
        page.reload()
        expect(page.locator('#header .crimson-core-live')).to_have_count(1, timeout=4000)
        assert page.evaluate('repaints===1')
        assert not errors, errors
    finally:
        page.close()
        file.write_text(json.dumps(cfg))
        if backup is None:
            workload.unlink(missing_ok=True)
        else:
            workload.write_bytes(backup)


def check_login_edits(p):
    """Independent header edits must leave the open login preview and its status alone."""
    from browser import open_section

    # Make edits while Effects is active. Undo them from the shared toolbar
    # while viewing Login, where the brightness slider is no longer visible.
    slider = p.locator('[name=brightness]')
    expect(slider).to_be_visible()
    for value in range(60, 90):
        slider.fill(str(value))
    open_section(p, 'login')
    expect(p.locator('#cc-undo')).to_be_visible()
    expect(p.locator('[name=loginDim]')).to_be_visible()
    expand = p.locator('#crimson-core-login-expand')
    expect(expand).to_be_enabled()
    p.wait_for_function("document.getElementById('crimson-core-login-preview').dataset.scene")
    counts = p.evaluate("""async () => {
      const counts = {reads:0, writes:0, captions:0};
      const sample = document.getElementById('crimson-core-sample');
      const screen = document.getElementById('crimson-core-login-preview').shadowRoot.querySelector('.cc-screen');
      const original = CSSStyleDeclaration.prototype.setProperty;
      const computed = window.getComputedStyle;
      const observer = new MutationObserver(records => counts.captions += records.length);
      observer.observe(document.getElementById('crimson-core-login-caption'), {childList:true});
      CSSStyleDeclaration.prototype.setProperty = function(key,...args) {
        if (this===screen.style) counts.writes++;
        return original.call(this,key,...args);
      };
      window.getComputedStyle = function(el,...args) {
        if (el===sample) counts.reads++;
        return computed.call(this,el,...args);
      };
      try {
        const undo = document.getElementById('cc-undo');
        const editor = document.getElementById('crimson-core-settings').crimsonCoreEditor;
        for (let i=89; i>=60; i--) {
          if (undo.disabled || editor.read().brightness !== i) throw Error('Missing brightness edit ' + i);
          undo.click();
          await new Promise(r=>requestAnimationFrame(r));
        }
        if (editor.read().brightness === 60) throw Error('Last brightness edit was not undone');
        return counts;
      } finally {
        CSSStyleDeclaration.prototype.setProperty = original;
        window.getComputedStyle = computed;
        observer.disconnect();
      }
    }""")
    assert counts == dict(reads=0, writes=0, captions=0), counts
    # A relevant edit must still update in place. Also verify a hide/show
    # cycle can restore an unchanged image after the tab suspended it.
    assert p.evaluate("""async () => {
      const view = document.getElementById('crimson-core-login-preview');
      const style = view.shadowRoot.querySelector('.cc-screen').style;
      const image = () => style.getPropertyValue('--cc-image');
      const before = image();
      const slider = document.querySelector('[name=loginDim]');
      slider.value = slider.value==='40' ? '41' : '40';
      slider.dispatchEvent(new Event('change',{bubbles:true}));
      if (!before || style.getPropertyValue('--cc-dim') !== slider.value+'%') return false;
      const decode = HTMLImageElement.prototype.decode;
      let calls = 0;
      HTMLImageElement.prototype.decode = function() { calls++; return decode.call(this); };
      try {
        Object.defineProperty(document,'hidden',{configurable:true,value:true});
        document.dispatchEvent(new Event('visibilitychange'));
        const hidden = !image() && !view.dataset.scene;
        delete document.hidden;
        document.dispatchEvent(new Event('visibilitychange'));
        const restored = image()===before && !!view.dataset.scene;
        await new Promise(r=>requestAnimationFrame(r));
        return hidden && restored && image()===before && calls===0;
      } finally {
        delete document.hidden;
        HTMLImageElement.prototype.decode = decode;
      }
    }""")
    print('PASS  30 unrelated edits caused no login style reads, writes or status changes')


def check_catalog_work(p, origin):
    """A pre-rendered CA catalog is discovered once, even when insertion events arrive later."""
    p.add_init_script("""(() => {
      const stats = window.badgeStats = {observe:0, callbacks:0, visits:0, signals:0};
      const select = Element.prototype.querySelector;
      Element.prototype.querySelector = function(selector) {
        if (selector===':scope > .installedCardText') stats.visits++;
        return select.call(this,selector);
      };
      window.MutationObserver = class extends MutationObserver {
        constructor(callback) {
          super((records,observer) => {
            if (observer.badges) stats.callbacks++;
            callback(records,observer);
          });
        }
        observe(el,opts) {
          if (el.classList?.contains('installedCardBackground')) {
            stats.observe++;
            this.badges = true;
          }
          return super.observe(el,opts);
        }
      };
      document.addEventListener('animationstart',e => {
        if (e.animationName==='cc-ca-label') stats.signals++;
      });
      document.addEventListener('readystatechange',() => {
        if (document.readyState!=='interactive') return;
        document.querySelector('.content').innerHTML = '<div class="ca_templatesDisplay">' +
          ('<div class="ca_holder"><div class="cardFlagStack"><div class="installedCardBackground">' +
           '<span class="installedCardText">RUNNING</span></div></div></div>').repeat(180) + '</div>';
      });
    })()""")
    p.goto(origin + '/Apps')
    expect(p.locator('[data-cc-status=running]')).to_have_count(180)
    p.wait_for_function("badgeStats.signals>=180", timeout=5000)
    before = p.evaluate("window.badgeStats")
    assert before == dict(observe=180, callbacks=0, visits=180, signals=180), before
    p.evaluate("""() => {
      for (const label of document.querySelectorAll('.installedCardText')) {
        for (let j=0; j<10; j++) label.textContent = j%2 ? 'Installed' : 'Running';
      }
    }""")
    expect(p.locator('[data-cc-status=installed]')).to_have_count(180)
    after = p.evaluate("window.badgeStats")
    # Text-only updates reuse their live label references without a second scan.
    assert after == dict(observe=180, callbacks=1, visits=180, signals=180), after
    # Virtualized lists can detach a wrapper, edit the label, then reinsert it.
    p.evaluate("""async () => {
      const badge = document.querySelector('.installedCardBackground');
      const parent = badge.parentElement;
      badge.remove();
      badge.firstElementChild.textContent = 'Running';
      await new Promise(r=>requestAnimationFrame(r));
      parent.append(badge);
    }""")
    expect(p.locator('[data-cc-status=running]')).to_have_count(1)
    assert p.evaluate('badgeStats.observe') == 180
    print('PASS  180 cached badges, 180 registrations, 1 callback for 1,800 text updates')


def await_preview_batch(p):
    from browser import open_section

    open_section(p, 'effects')
    slider = p.locator('[name=brightness]')
    if not slider.is_visible():
        p.get_by_text('Artwork and effects', exact=True).click()
    expect(slider).to_be_visible()
    result = p.evaluate("""async()=>{
      const slider=document.querySelector('[name=brightness]');
      const host=document.querySelector('#header .crimson-core-live');
      const design=document.getElementById('crimson-core-design');
      const events={appearance:0,calendar:0,head:0,palette:0};
      for(const key of ['appearance','calendar'])
        document.addEventListener('crimson-core:'+key,()=>events[key]++,{once:false});
      const observer=new MutationObserver(records=>events.head+=records.length);
      observer.observe(design,{childList:true,subtree:true});
      const original=CSSStyleDeclaration.prototype.setProperty;
      CSSStyleDeclaration.prototype.setProperty=function(key,...values){
        if(key.startsWith('--crimson-core-hsl-'))events.palette++;
        return original.call(this,key,...values);
      };
      try {
        for(let v=60;v<=89;v++){
          slider.value=v;
          slider.dispatchEvent(new Event('input',{bubbles:true}));
        }
        await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
        return [events,host===document.querySelector('#header .crimson-core-live'),
                getComputedStyle(host).filter,slider.nextElementSibling.value];
      } finally {
        CSSStyleDeclaration.prototype.setProperty=original;
        observer.disconnect();
      }
    }""")
    assert result == [dict(appearance=1, calendar=0, head=0, palette=0), True,
                      'brightness(0.89) saturate(1)', '89%'], result
