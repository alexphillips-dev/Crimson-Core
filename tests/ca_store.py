"""Check the two Community Applications layouts without invoking CA actions."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect


# Deliberately small markup fixtures. CA 2026.12.24 uses sibling ribbons,
# while 2026.12.24b nests several flags inside the card and the sidebar.
CATALOG = """
<div id="mobileMenu" class="mobileMenu">
  <div class="menuItems menuAdjust"><ul class="caMenu"><li class="caMenuItem selectedMenu">All</li></ul></div>
</div>
<div class="ca_display_area"><div class="mainArea menuAdjust"><div class="ca_templatesDisplay"></div></div></div>
"""
SEARCH = """
<div class="searchAreaHolder menuAdjust"><div class="searchArea"><div class="caSearchRowMain">
  <div id="searchFilter"><div class="caSearchModalTopRow">
    <div class="caDesktopSearchInline"><input type="text" id="caInlineSearchBox"></div>
    <div class="awesomplete"><input type="text" id="searchBox" class="ca_searchBoxHidden">
      <ul><li class="caButton" aria-selected="true"><mark>Test</mark> app</li></ul>
    </div>
  </div></div>
  <div class="caInlineStripWrap"><ul><li class="caButton" aria-selected="true"><mark>Test</mark> app</li></ul></div>
</div></div></div>
"""
FLAGS = """
<div class="installedCardBackground"><span class="installedCardText">RUNNING</span></div>
<div class="greenCardBackground"><span class="installedCardText">Template</span></div>
<div class="stoppedCardBackground"><span class="installedCardText">Stopped</span></div>
<div class="warningCardBackground"><span class="installedCardText">Warning</span></div>
"""
DRAWER = """
<div class="sidebar" role="dialog">
  <div class="popupActionsArea"><div class="popupActionsAreaInner"><div class="popupStickyActions">
    <div class="caButton actionsPopup actionsInstall"><span>Install</span></div>
    <div class="caButton actionsPopup actionsInstall caFeedPending"><span>Pending</span></div>
    <button class="caButton actionsInstall" disabled>Disabled</button>
    <div class="caButton actionsPopup actionsUninstall"><span>Remove</span></div>
  </div></div></div>
  <div class="sidenav sidenavShow"><div id="sidenavContent">
    <div class="sidebarFlagStack">%s</div>
    <div class="caButton pinPopup pinned">Pin</div>
    <svg class="caLiveGaugeSvg"><circle class="caLiveGaugeFace"/><text class="caLiveGaugeTitle">Usage</text></svg>
    <div class="ca_diffText ca_diffDel"><span class="ca_diffCharDel">old</span></div>
    <div class="ca_diffText ca_diffAdd"><span class="ca_diffCharAdd">new</span></div>
  </div></div>
</div>
""" % FLAGS


def load_css(page, channel, base):
    directory = os.getenv('CRIMSON_CORE_CA_CSS')
    if directory:
        names = ['community.applications.colors', 'community.applications']
        if channel == 'beta':
            names.append('community.applications.overrides')
        names.append('community.applications.responsive')
        if channel == 'stable':
            names.append(base)
        for name in names:
            page.add_style_tag(content=(Path(directory) / channel / (name + '.css')).read_text())
    else:
        page.add_style_tag(content="""
          .ca_display_area { position: fixed; inset: 180px 0 40px; }
          .ca_holder { position: relative; width: 340px; height: 240px; }
          .cardFlagStack { display: flex; position: absolute; right: 8px; top: 8px; pointer-events: none }
          .sidebarFlagStack { display: flex }
          .sidenavShow { position: fixed; top: 0; right: 0; z-index: 1000; }
          .popupActionsArea { position: fixed; bottom: 0; right: 0; z-index: 1001; }
          .caFeedPending { opacity: .75 }
        """)


def check_pane_focus(page):
    """CA focuses its scroll containers on mouseenter, including after a key press."""
    if not os.getenv('CRIMSON_CORE_CA_CSS'):
        page.add_style_tag(content="""
          .mainArea:focus-visible, .menuItems:focus-visible, .sidenav:focus-visible { outline: none }
        """)
    page.keyboard.press('Tab')
    for name, tag in [('.menuItems', 'a'), ('.mainArea', 'input'), ('.sidenav', 'button')]:
        pane = page.locator(name)
        pane.evaluate("""el=>{
          el.tabIndex=-1;
          el.focus({preventScroll:true});
        }""")
        expect(pane).to_be_focused()
        assert pane.evaluate("el=>el.matches(':focus-visible')"), name
        expect(pane).to_have_css('outline-style', 'none')
        pane.evaluate("""(el,tag)=>{
          const control=document.createElement(tag);
          if (tag==='a') control.href='#details';
          control.textContent='Details';
          el.prepend(control);
        }""", tag)
        page.keyboard.press('Tab')
        control = pane.locator(tag).first
        expect(control).to_be_focused()
        expect(control).to_have_css('outline-style', 'solid')
        control.evaluate('el=>el.remove()')


def check_dismiss(page):
    """Unraid reuses one SweetAlert sheet for live tasks and confirmation prompts."""
    if not os.getenv('CRIMSON_CORE_NATIVE_CSS'):
        page.add_style_tag(content="""
          .sweet-alert.nchan { width: 90vw }
          .sweet-alert.nchan :is(.sa-button-container,.sa-confirm-button-container) {
            display: flex; justify-content: flex-end;
          }
          .sweet-alert.nchan[data-has-confirm-button=false] .sa-button-container { display: none }
          .sweet-alert.nchan button.confirm { color: var(--white, white) !important }
        """)
    if not os.getenv('CRIMSON_CORE_CA_CSS'):
        page.add_style_tag(content=".ca_done_override .sweet-alert.nchan button.confirm {display:none !important}")
    page.evaluate("""()=>document.body.insertAdjacentHTML('beforeend', `
      <div class="sweet-alert nchan" data-has-confirm-button="false" data-has-cancel-button="false">
        <h2>Update Plugin</h2><div class="nchan-state nchan-running"></div><p>Task log</p>
        <div class="sa-button-container"><div class="sa-confirm-button-container">
          <button class="confirm">Dismiss</button></div><button class="cancel" hidden>Cancel</button>
        </div>
      </div>`)""")
    sheet = page.locator('.sweet-alert.nchan')
    button = sheet.locator('button.confirm')
    footer = sheet.locator('.sa-button-container')
    expect(footer).to_be_hidden()
    for state in ['done', 'error']:
        sheet.evaluate("""(el,state)=>{
          el.dataset.hasConfirmButton='true';
          el.querySelector('.nchan-state').className='nchan-state nchan-'+state;
        }""", state)
        expect(button).to_be_visible()
        expect(footer).to_have_css('justify-content', 'center')
        assert button.evaluate("""el=>{
          const middle = node => {const b=node.getBoundingClientRect();return b.x+b.width/2};
          return Math.abs(middle(el)-middle(el.closest('.sweet-alert'))) < 0.5 &&
            getComputedStyle(el).color===getComputedStyle(document.documentElement).backgroundColor;
        }"""), (page.url, state)
    if '/Apps' in page.url:
        page.evaluate("document.body.classList.add('ca_done_override')")
        expect(button).to_be_hidden()
        page.evaluate("document.body.classList.remove('ca_done_override')")
    button.evaluate("el=>el.onclick=()=>el.dataset.clicked='yes'")
    button.click()
    expect(button).to_have_attribute('data-clicked', 'yes')
    sheet.evaluate("el=>{el.dataset.hasCancelButton='true';el.querySelector('.cancel').hidden=false}")
    expect(footer).to_have_css('justify-content', 'flex-end')
    sheet.evaluate("el=>{el.dataset.hasCancelButton='false';el.querySelector('.nchan-state').remove()}")
    expect(footer).to_have_css('justify-content', 'flex-end')
    sheet.evaluate('el=>el.remove()')


def check_ca_store(browser, origin, tmp):
    file = tmp / 'config' / 'settings.json'
    saved = file.read_bytes()
    config = json.loads(saved) | dict(enabled=True, integration=True, holidays=False,
                                      palette='violet', apps='enhanced', effects=False)
    p = browser.new_page(reduced_motion='reduce')
    p.set_default_timeout(3500)

    def color(name):
        return p.evaluate("""name=>{
          const el=document.createElement('span');
          el.style.color='var(--crimson-core-'+name+')';
          document.body.append(el);
          const value=getComputedStyle(el).color;
          el.remove();
          return value;
        }""", name)

    try:
        file.write_text(json.dumps(config))
        store_css = 'link[href*="/apps.css"]'
        for path in ['/Dashboard?name=Apps', '/Settings/CrimsonCore', '/Plugins']:
            p.goto(origin + path)
            expect(p.locator(store_css)).to_have_count(0)
            expect(p.locator('head link[href*="/integration.css"]')).to_have_count(1)
            if path == '/Plugins':
                check_dismiss(p)
        for channel, base, width in [('stable', 'black', 1440), ('beta', 'white', 1440), ('beta', 'azure', 375)]:
            p.set_viewport_size({'width': width, 'height': 850})
            p.goto(origin + ('/Apps/' if channel == 'stable' else '/Apps') + '?base=' + base)
            expect(p.locator('head ' + store_css)).to_have_count(1)
            load_css(p, channel, base)
            check_dismiss(p)
            p.evaluate("html=>document.body.insertAdjacentHTML('beforeend',html)",
                       CATALOG + (SEARCH if channel == 'beta' else ''))
            # The catalog arrives after the shell. No theme-specific render hook.
            grid = p.locator('.ca_templatesDisplay')
            if channel == 'stable':
                grid.evaluate("""el=>el.innerHTML='<div class="ca_holder"></div>' +
                  '<div class="installedCardBackground"><span class="installedCardText">Installed</span></div>'""")
                expect(p.locator('.installedCardText')).to_have_css('transform', 'none')
                continue
            grid.evaluate("""(el,flags)=>el.innerHTML='<div class="ca_holder"><div class="cardFlagStack">'+
              flags+'</div><div class="ca_bottomLine"><div class="caButton infoButton">Info</div></div></div>'""", FLAGS)
            assert p.evaluate("""()=>{
              const sheet=document.querySelector('link[href*="/apps.css"]');
              const layout=()=>['.ca_display_area','.menuItems','.ca_holder','.cardFlagStack'].map(selector=>{
                const s=getComputedStyle(document.querySelector(selector));
                return [s.position,s.top,s.left,s.width,s.height,s.zIndex,s.pointerEvents];
              });
              sheet.disabled=true;
              const original=layout();
              sheet.disabled=false;
              return JSON.stringify(original)===JSON.stringify(layout());
            }"""), (base, 'CA layout changed')
            expect(p.locator('.selectedMenu')).to_have_css('color', color('soft'))
            if width < 768:
                p.evaluate("document.body.classList.add('ca_searchModalOpen')")
                field = p.locator('#searchBox')
                suggestions = '#searchFilter'
            else:
                field = p.locator('#caInlineSearchBox')
                suggestions = '.caInlineStripWrap'
            field.fill('Test')
            expect(field).to_have_value('Test')
            chip = p.locator(suggestions + ' [aria-selected=true]')
            expect(chip).to_be_visible()
            expect(chip).to_have_css('background-color', color('soft'))
            expect(chip.locator('mark')).to_have_css('color', color('bg'))
            p.evaluate("document.body.classList.remove('ca_searchModalOpen')")
            p.evaluate("html=>document.body.insertAdjacentHTML('beforeend',html)", DRAWER)
            for kind, token in [('installed', 'success'), ('green', 'success'),
                                ('stopped', 'warning'), ('warning', 'danger')]:
                flags = p.locator('.' + kind + 'CardBackground')
                expect(flags).to_have_count(2)
                for flag in flags.all():
                    expect(flag).to_have_css('color', color(token))
                    expect(flag).not_to_have_css('background-color', 'rgba(0, 0, 0, 0)')
            expect(p.locator('.pinPopup.pinned')).to_have_css('background-color', color('soft'))
            expect(p.locator('.caLiveGaugeFace')).to_have_css('fill', color('bg'))
            expect(p.locator('.caLiveGaugeTitle')).to_have_css('fill', color('text'))
            expect(p.locator('.ca_diffCharDel')).to_have_css('background-color', color('danger'))
            expect(p.locator('.ca_diffCharAdd')).to_have_css('background-color', color('success'))
            remove = p.locator('.actionsUninstall')
            expect(remove).to_have_css('background-color', color('danger'))
            expect(remove).to_have_css('color', color('bg'))
            expect(p.locator('.actionsInstall').first).not_to_have_css('background-image', 'none')
            for inactive in p.locator('.caFeedPending, .actionsInstall:disabled').all():
                expect(inactive).to_have_css('background-image', 'none')
                expect(inactive).to_have_css('color', color('muted'))
            remove.evaluate("el=>el.onclick=()=>el.dataset.clicked='yes'")
            remove.locator('span').click()
            expect(remove).to_have_attribute('data-clicked', 'yes')
            p.evaluate("""() => document.body.insertAdjacentHTML('beforeend',
              '<div class="sweet-alert ca_sweetalert_open"><div class="sa-button-container">' +
              '<button class="confirm">OK</button></div></div>')""")
            confirm = p.locator('.ca_sweetalert_open button.confirm:enabled')
            expect(confirm).to_have_css('color', color('bg'))
            gradient = confirm.evaluate('el => getComputedStyle(el).backgroundImage')
            assert 'linear-gradient' in gradient and color('accent') in gradient, gradient

            if width >= 768:
                check_pane_focus(p)

        file.write_text(json.dumps(config | {'integration': False}))
        p.set_viewport_size({'width': 1440, 'height': 850})
        p.goto(origin + '/Apps')
        load_css(p, 'beta', 'black')
        p.evaluate("html=>document.body.insertAdjacentHTML('beforeend',html)", CATALOG + SEARCH + DRAWER)
        expect(p.locator(store_css)).to_have_count(0)
        check_pane_focus(p)
        expect(p.locator('.actionsUninstall')).not_to_have_css('background-color', color('danger'))
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  Plugins and CA task dismissal, CA pane focus, stable ribbons, beta stacks, desktop and mobile search, drawer actions and integration opt-out')
