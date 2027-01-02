"""Exercise the compiled sign-in layer policy and its matching editor controls."""
import json
import subprocess
from playwright.sync_api import sync_playwright, expect
from browser import ROOT, SETTINGS, host, open_section
from profiles_ui import seed
from login_ui import SAMPLE


def compiled():
    return json.loads(subprocess.check_output(['php', '-r', r'''
        namespace CrimsonCore;
        require 'src/lib/Login.php';
        $today = new \DateTimeImmutable('2031-12-25');
        $cases = [
            'standard'=>[], 'holiday'=>['holidays'=>true],
            'linked'=>['loginRate'=>'follow','motionRate'=>'15'],
            'manual'=>['loginRate'=>'30','motionRate'=>'15'],
            'quiet'=>['loginIntensity'=>'subtle','loginRate'=>'full'],
            'no-weather'=>['loginParticles'=>false],
            'energy'=>['loginIntensity'=>'maximum'],
            'seasonal'=>['holidays'=>true,'loginIntensity'=>'still','loginHoliday'=>'dynamic'],
            'off'=>['loginMotion'=>false], 'still'=>['loginIntensity'=>'still'],
            'holiday-off'=>['holidays'=>true,'loginHoliday'=>'still'],
            'master-off'=>['holidays'=>true,'loginHoliday'=>'maximum','holidayMotion'=>'still'],
            'reduce'=>['reduce'=>true,'loginRate'=>'full'],
        ];
        $layers = ['loginEnvironment','loginLighting','loginReflections','loginEvents'];
        foreach ($layers as $i=>$key) $cases["omit$i"]=[$key=>false];
        foreach ($cases as $id=>$case) {
            $cfg=$case + DEFAULTS;
            $out[$id]=loginCss($cfg,$today);
            if (str_contains($out[$id], '/*act-') || str_contains($out[$id], '/*track-'))
                throw new \RuntimeException('Inactive effects leaked into login');
        }
        echo json_encode($out);
    '''], cwd=ROOT))


READ = """root=>{
  const css = getComputedStyle(root);
  const items = [['#login','::after'],['.content','::before'],['.content','::after'],['.logo','::before']];
  const enabled = items.map(([selector,pseudo])=>{
    const s=getComputedStyle(root.querySelector(selector),pseudo);
    if (s.content==='none' || s.content==='normal') return false;
    if (s.pointerEvents!=='none' || s.backgroundImage==='none' || !s.animationName.startsWith('cc-act-')
        || !parseFloat(s.width) || !parseFloat(s.height)) throw Error(selector+' '+pseudo+' is broken');
    return true;
  });
  return [enabled, getComputedStyle(root,'::after').content==='""', css.getPropertyValue('--cc-tempo').trim()];
}"""


def native(page, cases):
    for name, css in cases.items():
        page.set_content('<!doctype html><style>' + css + '</style>' + SAMPLE)
        expected = [True]*4
        if name in ('off','still','holiday-off','master-off','reduce'):
            expected = [False]*4
        elif name == 'quiet':
            expected = [True,False,False,False]
        elif name == 'linked':
            expected = [True,True,False,False]
        elif name.startswith('omit'):
            expected[int(name[-1])] = False
        enabled, sky, tempo = page.locator('body').evaluate(READ)
        assert enabled == expected, (name,enabled)
        assert sky == (any(expected) and name != 'no-weather'), name
        if name in ('energy','seasonal','quiet'):
            assert float(tempo) == {'energy':.65,'seasonal':.8,'quiet':1.35}[name]
        if name == 'standard':
            page.set_viewport_size(dict(width=390, height=530))
            assert page.locator('body').evaluate(READ)[0] == [True,True,False,False]
            page.evaluate('window.scrollTo(0,100)')
            assert page.evaluate("""()=>['::before','::after'].every(p=>getComputedStyle(document.body,p).position==='fixed')
              && getComputedStyle(document.querySelector('#login'),'::after').position==='fixed'""")
            page.set_viewport_size(dict(width=1440,height=900))
            page.emulate_media(reduced_motion='reduce')
            assert not page.evaluate('document.getAnimations().length')
            page.emulate_media(reduced_motion='no-preference')
            page.locator('[name=username]').click()
            expect(page.locator('[name=username]')).to_be_focused()


def preview(page, origin):
    # A successful response can contain a truncated stylesheet. Neither
    # report an active scene nor pin the bad response on the next open.
    page.route('**/login.css*', lambda route: route.fulfill(content_type='text/css',
               body='/*login-vars*/@media all /*login-light*/{.cc-screen[data-light]{}'))
    page.goto(origin+SETTINGS)
    open_section(page,'login')
    expect(page.locator('#crimson-core-login-caption')).to_contain_text('Preview unavailable')
    expect(page.locator('#crimson-core-login-expand')).to_be_disabled()
    expect(page.locator('#crimson-core-login-preview[data-scene]')).to_have_count(0)
    page.unroute('**/login.css*')
    open_section(page, 'header')
    open_section(page, 'login')
    screen = page.locator('#crimson-core-login-preview[data-scene] .cc-screen')
    expect(screen).to_be_visible()
    def verify(count):
        page.wait_for_function("""count=>{
          const screen=document.querySelector('#crimson-core-login-preview').shadowRoot.querySelector('.cc-screen');
          return screen.getAnimations({subtree:true}).filter(a=>a.animationName.startsWith('cc-act-')).length===count;
        }""",arg=count)
    verify(4)
    page.locator('[name=loginRate]').select_option('15')
    verify(2)
    page.locator('[name=loginIntensity]').select_option('subtle')
    verify(1)
    page.locator('[name=loginRate]').select_option('auto')
    page.locator('[name=loginIntensity]').select_option('cinematic')
    verify(4)
    for key in ('loginLighting','loginReflections','loginEvents','loginEnvironment'):
        field = page.locator('[name='+key+']')
        field.uncheck()
        verify(3)
        field.locator('xpath=ancestor::div[contains(@class,"cc-row")]').locator('button.cc-reset').click()
        verify(4)
    page.locator('[name=loginIntensity]').select_option('still')
    verify(0)


if __name__ == '__main__':
    cases = compiled()
    with sync_playwright() as pw, host() as (origin,tmp):
        path, defaults = seed(tmp)
        path.write_text(json.dumps(defaults | dict(holidays=False,login=True)))
        for name in ['chromium','firefox','webkit']:
            browser = getattr(pw,name).launch()
            page = browser.new_page(reduced_motion='no-preference', viewport=dict(width=1440,height=900))
            page.set_default_timeout(8000)
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            native(page,cases)
            preview(page,origin)
            assert not errors, errors
            browser.close()
            print('PASS',name,'login motion options, seasonal precedence, preview resets and mobile limits')
