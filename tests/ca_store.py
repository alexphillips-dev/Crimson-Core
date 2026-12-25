"""Check the two Community Applications layouts without invoking CA actions."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect


# Deliberately small markup fixtures. CA 2026.12.24 uses sibling ribbons,
# while 2026.12.24b nests several flags inside the card and the sidebar.
CATALOG = """
<div class="menuItems menuAdjust"><ul class="caMenu"><li class="caMenuItem selectedMenu">All</li></ul></div>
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
        for path in ['/Dashboard?name=Apps', '/Settings/CrimsonCore']:
            p.goto(origin + path)
            expect(p.locator(store_css)).to_have_count(0)
            expect(p.locator('head link[href*="/integration.css"]')).to_have_count(1)
        for channel, base, width in [('stable', 'black', 1440), ('beta', 'white', 1440), ('beta', 'azure', 375)]:
            p.set_viewport_size({'width': width, 'height': 850})
            p.goto(origin + ('/Apps/' if channel == 'stable' else '/Apps') + '?base=' + base)
            expect(p.locator('head ' + store_css)).to_have_count(1)
            load_css(p, channel, base)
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

        file.write_text(json.dumps(config | {'integration': False}))
        p.goto(origin + '/Apps')
        p.evaluate("html=>document.body.insertAdjacentHTML('beforeend',html)", CATALOG + SEARCH + DRAWER)
        expect(p.locator(store_css)).to_have_count(0)
        expect(p.locator('.actionsUninstall')).not_to_have_css('background-color', color('danger'))
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  CA stable ribbons, beta stacks, desktop and mobile search, drawer actions and integration opt-out')
