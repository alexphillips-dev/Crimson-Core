"""Regression checks for browser work, independent of runner CPU speed."""
import json

from playwright.sync_api import expect


def check_performance(browser, origin, tmp):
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
        p.goto(origin + '/Dashboard')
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
        p.locator('[name=animated]').check()
        expect(p.locator('.crimson-core-live')).to_have_count(2)
        await_preview_batch(p)
        assert not errors, errors
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  Native meter widths, early design, motion cost, asset selection and batched previews')


def await_preview_batch(p):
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
