"""Check the two Community Applications layouts without invoking CA actions."""
from base64 import b64encode
import json
import os
import re
from pathlib import Path

from playwright.sync_api import expect


# Deliberately small markup fixtures. CA 2026.12.24 uses sibling ribbons,
# while 2026.12.24b nests several flags inside the card and the sidebar.
CARD_STYLES = ('enhanced', 'compact', 'glass', 'minimal', 'terminal', 'native')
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
<div class="installedCardBackground"><div class="installedCardText ca_center">RUNNING</div></div>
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


def check_menu_highlight(page, channel):
    """Measure the glyph area, including categories inserted after the menu."""
    menu = page.locator('.menuItems')
    original = menu.inner_html()
    if not os.getenv('CRIMSON_CORE_CA_CSS'):
        page.add_style_tag(content='li.caMenuItem{padding:0 0 5px;width:fit-content}.subCategory ul{padding-left:15px}')
    child = ('<ul class="caMenuItem">Docker</ul>' if channel == 'stable' else
             '<ul><li class="caMenuItem caHomeSectionItem">Recent</li></ul>')
    menu.evaluate("""(el,child)=>{
        el.closest('.mobileMenu').classList.add('menuShowing');
        el.classList.add('menuShowing');
        el.innerHTML='<ul class="caMenu"><li class="caMenuItem startupButton">Home</li>'+
          '<li class="subCategory">'+child+'</li></ul>'+
          '<span id="category_list"><ul class="caMenu"><li class="categoryMenu caMenuItem">AI</li></ul></span>';
    }""", child)
    # CA pulls the expanded submenu up into the bottom of the selected row.
    # Its indentation must not paint a second stripe across the highlight.
    submenu = menu.locator('.subCategory > ul')
    expect(submenu).to_have_css('border-inline-start-color', 'rgba(0, 0, 0, 0)')
    expect(submenu).to_have_css('border-inline-start-width', '1px')
    for item in menu.locator('.caMenuItem').all():
        rect = """el=>{
          const range=document.createRange();
          range.selectNodeContents(el);
          const box=el.getBoundingClientRect(), text=range.getBoundingClientRect();
          return [text.left, text.left-box.left, box.right-text.right];
        }"""
        before = item.evaluate(rect)
        item.evaluate("el=>el.classList.add('selectedMenu')")
        expect(item).to_have_css('box-shadow', re.compile(r'3px.*inset|inset.*3px'))
        for corner in ('top', 'bottom'):
            expect(item).to_have_css(f'border-{corner}-left-radius', '0px')
        active = item.evaluate(rect)
        assert active[0] == before[0] and active[1] >= 8 and active[2] >= -1, (channel, before, active)
        if item.evaluate("el=>el.classList.contains('startupButton')"):
            expanded = submenu.bounding_box()
            menu.locator('.subCategory').evaluate("el=>el.style.display='none'")
            expect(submenu).to_be_hidden()
            assert item.evaluate(rect) == active
            menu.locator('.subCategory').evaluate("el=>el.style.removeProperty('display')")
            expect(submenu).to_be_visible()
            assert submenu.bounding_box() == expanded
        item.evaluate("el=>el.classList.remove('selectedMenu')")
    menu.evaluate("""(el,html)=>{
        el.closest('.mobileMenu').classList.remove('menuShowing');
        el.classList.remove('menuShowing');
        el.innerHTML=html;
    }""", original)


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

    def check_native_alignment():
        # Chromium can serialize flex-end as flow-end. Check where the visible
        # action group actually sits, including the nested confirm wrapper.
        left, right = footer.evaluate("""el=>{
          const box=el.getBoundingClientRect();
          const buttons=Array.from(el.querySelectorAll('button'), b=>b.getBoundingClientRect())
            .filter(b=>b.width && b.height);
          return [Math.min(...buttons.map(b=>b.left))-box.left,
                  box.right-Math.max(...buttons.map(b=>b.right))];
        }""")
        # Firefox can round adjoining edges a few ten-thousandths of a pixel apart.
        assert -0.001 <= right < left - 1, (page.url, left, right)

    sheet.evaluate("el=>{el.dataset.hasCancelButton='true';el.querySelector('.cancel').hidden=false}")
    expect(sheet.locator('.cancel')).to_be_visible()
    check_native_alignment()
    sheet.evaluate("""el=>{
      el.dataset.hasCancelButton='false';
      el.querySelector('.cancel').hidden=true;
      el.querySelector('.nchan-state').remove();
    }""")
    expect(sheet.locator('.cancel')).to_be_hidden()
    check_native_alignment()
    sheet.evaluate('el=>el.remove()')


def check_badge_alignment(badge):
    """Compare the painted capitals with the icon. Centered line boxes can still look high."""
    png = b64encode(badge.screenshot(scale='css')).decode()
    centers = badge.evaluate("""async (el,png)=>{
      const img=new Image();
      img.src='data:image/png;base64,'+png;
      await img.decode();
      const canvas=document.createElement('canvas');
      canvas.width=img.width;
      canvas.height=img.height;
      const ctx=canvas.getContext('2d');
      ctx.drawImage(img,0,0);
      const pixels=ctx.getImageData(0,0,img.width,img.height).data;
      const middle=(left,right)=>{
        let top=img.height,bottom=-1;
        for(let y=1;y<img.height-1;y++) for(let x=left;x<right;x++) {
          const i=4*(y*img.width+x);
          if(Math.max(pixels[i],pixels[i+1],pixels[i+2])<145) continue;
          top=Math.min(top,y);
          bottom=Math.max(bottom,y);
        }
        if(bottom<top) throw Error('Missing badge content');
        return (top+bottom)/2;
      };
      const cuts=[2,Math.round(el.lastElementChild.getBoundingClientRect().left-el.getBoundingClientRect().left)-2];
      if(el.querySelector('.spotlightDate')) {
        const date=document.createRange();
        date.selectNodeContents(el.querySelector('.spotlightDate'));
        cuts.push(Math.round(date.getBoundingClientRect().left-el.getBoundingClientRect().left)-2);
      }
      cuts.push(img.width-3);
      return cuts.slice(1).map((end,i)=>middle(cuts[i],end));
    }""", png)
    assert max(centers) - min(centers) <= 1, (badge, centers)


def check_badges(page, origin):
    """Exercise dynamically rendered CA labels under each card style."""
    page.add_init_script("window._=key=>key==='RUNNING'?'En marche':key")
    page.set_viewport_size({'width': 1280, 'height': 820})
    page.goto(origin + '/Apps')
    load_css(page, 'beta', 'black')
    if not os.getenv('CRIMSON_CORE_CA_CSS'):
        page.add_style_tag(content="""
          .ca_holder { position:relative; width:380px; height:265px }
          .ca_applicationName { position:absolute; top:102px }
          .ca_displayIcon { width:80px; height:80px }
        """)
    flags = [
        ('beta', 'Update available', 80), ('installed', 'En marche', 10),
        ('warning', 'Deprecated', 60), ('green', 'Template', 0),
        ('warning', 'Incompatible', 60), ('official', 'Docker Official', 30),
        ('beta', 'Beta', 50), ('spotlight', 'Digitally Signed', 90)
    ]
    drawer = [('installed', 'Installed', 0), ('LTOfficial', 'Unraid Official', 40),
              ('stopped', 'Stopped', 20), ('beta', 'Unknown label', 100)]

    def render(entries):
        return ''.join(f'<div class="{kind}CardBackground"><div class="installedCardText ca_center">{label}</div></div>'
                       for kind, label, _ in entries)

    page.evaluate("""([card,drawer])=>document.body.innerHTML=`
      <div class="ca_templatesDisplay"><div class="ca_holder spotlightHome">
        <div class="cardFlagStack">${card}</div>
        <div class="ca_bottomLine ca_bottomLineSpotLight"><button>Details</button></div>
        <div class="ca_appPopup ca_backgroundClickable">
          <div class="ca_iconArea"><img class="ca_displayIcon" src="/plugins/crimson-core/crimson-core.png"></div>
          <div class="ca_applicationName ellipsis">A long application name with a second line</div>
        </div>
        <div class="homespotlightIconArea"><div><svg class="spotlightIcon" aria-label="Spotlight"></svg></div>
          <div class="spotlightDate">Nov 2026</div></div>
      </div></div>
      <div class="sidebarFlagStack">${drawer}</div>
      <div class="spotlightPopup"><div class="spotlightIconArea">
        <div><img class="spotlightIcon" alt="Spotlight"></div>
        <div class="spotlightDate spotlightDateSidebar">Oct 2026</div>
      </div><div class="spotlightInfoArea">Why we picked it</div></div>
      <div class="dockerCardBackground"><button>Similar</button></div>`""",
                  [render(flags), render(drawer)])
    expect(page.locator('[data-cc-status]')).to_have_count(5)
    if page.evaluate("CSS.supports('anchor-scope', '--cc-flags')"):
        expect(page.locator('.ca_holder > .cardFlagStack')).to_have_css('anchor-name', '--cc-flags')
    expect(page.locator('.dockerCardBackground')).to_have_css('pointer-events', 'auto')
    expect(page.locator('.dockerCardBackground')).not_to_have_css('position', 'absolute')
    expect(page.locator('.spotlightDate').first).to_have_text('Nov 2026')
    expect(page.locator('.installedCardText')).to_have_text([label for _, label, _ in flags + drawer])
    expect(page.locator('.cardFlagStack')).to_have_css('pointer-events', 'none')
    rows = page.locator('.cardFlagStack > *, .homespotlightIconArea, .sidebarFlagStack > *, .spotlightIconArea')
    for mode in CARD_STYLES:
        page.evaluate("s=>document.documentElement.dataset.crimsonCoreApps=s", mode)
        computed = rows.evaluate_all("""els=>els.map(el=>{
          const icon=getComputedStyle(el,'::before');
          return [icon.maskImage.includes('assets/badges.svg'),icon.maskPosition.split(' ').at(-1),
                  getComputedStyle(el).backdropFilter];
        })""")
        positions = [r for _, _, r in flags] + [70] + [r for _, _, r in drawer] + [70]
        assert computed == [[True, f'{row}%', 'none'] for row in positions], (mode, computed)
        assert page.locator('.ca_holder').evaluate("""card=>{
          const rect=s=>card.querySelector(s).getBoundingClientRect();
          const box=card.getBoundingClientRect(), flag=rect('.cardFlagStack');
          const spot=rect('.homespotlightIconArea'), name=rect('.ca_applicationName');
          const padding=parseFloat(getComputedStyle(card.querySelector('.ca_applicationName')).paddingTop);
          return flag.right<=box.right && flag.left>=rect('.ca_displayIcon').right &&
                 flag.bottom<=spot.top+1 && spot.bottom<=name.top+padding+1 &&
                 [...card.querySelectorAll('.installedCardText')].every(e=>e.scrollWidth<=e.clientWidth+1);
        }"""), mode
    page.locator('.ca_holder').evaluate("el=>el.onclick=()=>el.dataset.clicked='yes'")
    page.locator('.homespotlightIconArea').click()
    expect(page.locator('.ca_holder')).to_have_attribute('data-clicked', 'yes')
    assert page.evaluate("""()=>performance.getEntriesByType('resource')
      .filter(r=>new URL(r.name).pathname.endsWith('/assets/badges.svg')).length""")==1
    # Simulate CA replacing a virtualized result without any page navigation.
    page.locator('.cardFlagStack').evaluate("el=>el.innerHTML='<div class=betaCardBackground>' + "
                                           "'<span class=installedCardText>BETA</span></div>'")
    expect(page.locator('.cardFlagStack [data-cc-status="beta"]')).to_have_count(1)
    # Keep both wrappers alive. Exercise text replacement, character-data
    # edits, a translated status, replacement labels and cloned badges.
    beta = page.locator('.cardFlagStack .betaCardBackground')
    installed = page.locator('.sidebarFlagStack .installedCardBackground')

    def status(item, kind, row):
        expect(item).to_have_attribute('data-cc-status', kind)
        assert item.evaluate("e=>getComputedStyle(e,'::before').maskPosition.split(' ').at(-1)") == f'{row}%'

    beta.evaluate("e=>e.firstElementChild.textContent='Update available'")
    installed.evaluate("e=>e.firstElementChild.firstChild.data='En marche'")
    status(beta, 'update', 80)
    status(installed, 'running', 10)
    installed.evaluate("e=>e.innerHTML='<span class=installedCardText>Installed</span>'")
    status(installed, 'installed', 0)
    # A virtualized result may be empty for a frame between two products.
    installed.evaluate("e=>e.replaceChildren()")
    expect(installed).not_to_have_attribute('data-cc-status', 'installed')
    installed.evaluate("e=>e.innerHTML='<span class=installedCardText>Running</span>'")
    status(installed, 'running', 10)
    beta.evaluate("""e=>{
        const copy=e.cloneNode(true);
        copy.firstElementChild.textContent='Beta';
        e.replaceWith(copy);
    }""")
    status(beta, 'beta', 50)
    beta.evaluate("e=>e.firstElementChild.textContent='Unknown status'")
    status(beta, 'unknown', 100)
    # A single publisher badge above the monthly Spotlight, as on the home page.
    page.locator('.cardFlagStack').evaluate(
        '(el,html)=>el.innerHTML=html', render([('official', 'Docker Official', 30)]))
    for mode in CARD_STYLES:
        page.evaluate("s=>document.documentElement.dataset.crimsonCoreApps=s", mode)
        check_badge_alignment(page.locator('.officialCardBackground'))
        check_badge_alignment(page.locator('.homespotlightIconArea'))
        check_badge_alignment(page.locator('.sidebarFlagStack .LTOfficialCardBackground'))
        check_badge_alignment(page.locator('.spotlightPopup .spotlightIconArea'))
    # Verify the forced-colors gate independently of reduced motion and the
    # effects switch, with a positive hover control for each animated style.
    card = page.locator('.ca_holder')
    page.evaluate("""()=>Object.assign(document.documentElement.dataset,
                     {crimsonCoreEffects:'true',crimsonCoreReduce:'false'})""")
    for mode in ['enhanced', 'glass']:
        page.evaluate("s=>document.documentElement.dataset.crimsonCoreApps=s", mode)
        page.emulate_media(forced_colors='none', reduced_motion='no-preference')
        card.hover()
        expect(card).to_have_css('translate', '0px -2px')
        page.emulate_media(forced_colors='active', reduced_motion='no-preference')
        expect(card).to_have_css('translate', 'none')
        assert rows.first.evaluate("el=>getComputedStyle(el,'::before').maskImage") == 'none'
    page.emulate_media(forced_colors='none', reduced_motion='reduce')


def check_card_controls(page, channel):
    """Exercise displayCard's button order, sibling/stacked flags and multiselect."""
    beta = channel == 'beta'
    flags = '<div class="warningCardBackground"><span class="installedCardText">Warning</span></div>'
    markers = ('<span class="favCardBackground favCardBackgroundShow"></span>'
               '<span class="pinnedCard" title="Pinned"></span>')
    primary = ('<div class="caButton infoButton ca_appPopup">Afficher les détails</div>'
               '<div class="caButton infoButton infoButtonAction isInstalled ca_appPopup">Gérer l’application</div>'
               if beta else
               '<div class="caButton infoButton ca_appPopup">Info</div>'
               '<div class="caButton supportButton supportButtonCardContext">Support</div>'
               '<div class="caButton actionsButton actionsButtonContext">Acciones</div>')
    app_type = '<span class="appPlugin" title="Plugin"></span>'
    buttons = primary + (markers + app_type if beta else app_type + markers)
    buttons += '<input class="ca_multiselect" type="checkbox" data-type="plugin">'
    hub = ('<div class="caButton infoButton_docker ca_href">Docker Hub</div>'
           '<div class="caButton actionsButton similarSearch">Similar</div>'
           '<div class="caButton actionsButton">Install</div><span class="appDocker"></span>')
    markup = '<div class="ca_templatesDisplay">'
    for docker, actions in [(False, buttons), (True, hub)]:
        if docker:
            classes = 'ca_holder ca_dockerTemplate' if beta else 'dockerHubHolder spotlightHome'
        else:
            classes = 'ca_holder ca_appPopup ' + ('ca_appTemplate' if beta else 'spotlightHome')
        clickable = 'dockerCardBackground' if docker else 'ca_backgroundClickable'
        badge = '' if docker else flags
        if not beta:
            markup += '<div>' + badge
        markup += f'<div class="{classes}">'
        if beta and badge:
            markup += f'<div class="cardFlagStack">{badge}</div>'
        markup += f"""
          <div class="ca_bottomLine ca_bottomLineSpotLight">{actions}</div>
          <div class="ca_appPopup {clickable}">
            <div class="ca_iconArea"><img class="ca_displayIcon" src="/plugins/crimson-core/crimson-core.png"></div>
            <div class="ca_applicationName ellipsis">SharedMedia-{'server' * 20}</div>
            <div class="ca_author ellipsis">Bibliothèque multimédia 共有</div>
            {'' if beta else '<div class="cardCategory">Media</div>'}
          </div>
          <div class="cardDescription {clickable}"><div class="cardDesc">{'Sammlung 共有 ' * 30}</div></div>"""
        if not docker:
            markup += """<div class="homespotlightIconArea ca_center">
              <div><svg class="spotlightIcon" aria-label="Spotlight"></svg></div>
              <div class="spotlightDate">Nov 2026</div></div>"""
        markup += '</div>'
        if not beta:
            markup += '</div>'
    page.evaluate("""async html=>{
        document.body.innerHTML=html;
        document.documentElement.dataset.crimsonCoreLinkca='false';
        document.querySelectorAll('.caButton').forEach(b=>b.onclick=()=>b.dataset.hit='yes');
        await document.fonts.ready;
    }""", markup + '</div>')
    cards = page.locator('.ca_holder,.dockerHubHolder')
    geometry = "els=>els.map(e=>[e.offsetWidth,e.offsetHeight,getComputedStyle(e).contentVisibility])"
    original = cards.evaluate_all(geometry)
    page.evaluate("document.documentElement.dataset.crimsonCoreLinkca='true'")
    sizes = {}
    for mode in CARD_STYLES:
        page.evaluate("mode=>document.documentElement.dataset.crimsonCoreApps=mode", mode)
        assert cards.evaluate_all(geometry) == original, (channel, mode)
        sizes[mode] = cards.first.evaluate("""el=>['.ca_applicationName','.cardDesc'].map(
            s=>parseFloat(getComputedStyle(el.querySelector(s)).fontSize))""")
        for card in cards.all():
            result = card.evaluate("""el=>{
              const box=el.getBoundingClientRect(), rect=s=>el.querySelector(s).getBoundingClientRect();
              const title=rect('.ca_applicationName'), logo=rect('.ca_displayIcon'), author=rect('.ca_author');
              const description=rect('.cardDesc'), footer=rect('.ca_bottomLine');
              const controls=[...el.querySelectorAll('.caButton,.ca_multiselect')];
              const inside=controls.every(e=>{
                const r=e.getBoundingClientRect();
                return r.width>0 && r.height>0 && r.left>=box.left-1 && r.right<=box.right+1 &&
                    r.top>=box.top-1 && r.bottom<=box.bottom+1 &&
                    e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
              });
              const meta=[...el.querySelectorAll('.ca_author,.cardCategory')];
              return {header:title.left>=logo.right-1 && title.right<=box.right+1 &&
                             title.bottom<=author.top+1 && author.bottom<=description.top+1,
                      metadata:meta.every(e=>e.offsetHeight+1>=parseFloat(getComputedStyle(e).lineHeight)),
                      footer:description.bottom<=footer.top+1, controls:inside};
            }""")
            if mode == 'native':
                assert not result['footer'], (channel, mode, result)
            else:
                assert all(result.values()), (channel, mode, result)
    assert all(a < b for a, b in zip(sizes['compact'], sizes['enhanced'])), (channel, sizes)
    page.evaluate("document.documentElement.dataset.crimsonCoreApps='enhanced'")
    for action in page.locator('.caButton').all():
        action.click()
        expect(action).to_have_attribute('data-hit', 'yes')
    card = cards.first
    favorite = card.evaluate('e=>getComputedStyle(e).boxShadow')
    checkbox = page.locator('.ca_multiselect')
    checkbox.check()
    expect(checkbox).to_be_checked()
    expect(card).not_to_have_css('box-shadow', favorite)
    checkbox.uncheck()
    expect(checkbox).not_to_be_checked()
    expect(card).to_have_css('box-shadow', favorite)
    page.evaluate("document.documentElement.dataset.crimsonCoreContrast='true'")
    expect(card).to_have_css('background-image', 'none')
    assert card.evaluate("e=>getComputedStyle(e,'::before').display") == 'none'
    page.evaluate("document.documentElement.dataset.crimsonCoreContrast='false'")
    if beta:
        icon = card.locator('.ca_displayIcon')
        assert card.evaluate("""e=>getComputedStyle(e.querySelector('.infoButton'),'::before')
                                .maskImage.includes('/assets/badges.svg')""")
        page.evaluate("""()=>Object.assign(document.documentElement.dataset,
                         {crimsonCoreEffects:'true',crimsonCoreReduce:'false'})""")
        page.emulate_media(reduced_motion='no-preference')
        card.hover()
        expect(icon).to_have_css('scale', '1.04')
        for key, off in [('Effects', 'false'), ('Reduce', 'true'), ('Performance', 'light')]:
            before = page.evaluate("k=>document.documentElement.dataset['crimsonCore'+k]", key)
            page.evaluate("([k,v])=>document.documentElement.dataset['crimsonCore'+k]=v", [key, off])
            expect(card).to_have_css('translate', 'none')
            expect(icon).to_have_css('scale', 'none')
            page.evaluate("([k,v])=>document.documentElement.dataset['crimsonCore'+k]=v", [key, before])
        page.emulate_media(reduced_motion='reduce')
        expect(card).to_have_css('translate', 'none')
        expect(icon).to_have_css('scale', 'none')


def check_store_feedback(page, origin):
    """A drawer update and a Modern confirmation must retain separate states."""
    page.set_viewport_size(dict(width=320, height=620))
    page.goto(origin + '/Apps')
    load_css(page, 'beta', 'black')
    directory = os.getenv('CRIMSON_CORE_CA_CSS')
    if directory and (Path(directory)/'modern.css').is_file():
        page.add_style_tag(path=Path(directory)/'modern.css')
    else:
        page.add_style_tag(content='.asga-modal-actions{display:flex;gap:10px}.asga-modal{width:240px}')
    page.evaluate("""html=>document.body.innerHTML=html""", CATALOG + """
      <div class="ca_NoDockerAppsFound">No matching containers</div>
      <div class="sidenav"><div id="sidenavContent"><span class="popupTableRight">1234</span></div></div>
      <div class="popupStickyActions"><button class="caButton actionsUpdate">Update</button>
      <div class="caFeedPending">Downloading</div></div>
      <div class="asga-modal-ov"><div class="asga-modal"><div class="asga-modal-actions">
        <button class="asga-modal-btn asga-modal-cancel">Cancel</button>
        <button class="asga-modal-btn asga-modal-upd">Update this application</button>
      </div></div></div>""")
    update = page.locator('.actionsUpdate')
    modern = page.locator('.asga-modal-upd')
    expect(page.locator('.ca_NoDockerAppsFound')).to_have_css('border-top-style', 'dashed')
    expect(page.locator('.popupTableRight')).to_have_css('font-variant-numeric', 'tabular-nums')
    expect(page.locator('.asga-modal-actions')).to_have_css('flex-wrap', 'wrap')
    assert modern.evaluate('el=>el.scrollWidth<=el.clientWidth+1 && el.scrollHeight<=el.clientHeight+1')
    fill = modern.evaluate('e=>getComputedStyle(e).backgroundColor')
    expect(update).to_have_css('background-color', fill)
    notice = page.locator('.popupStickyActions > div.caFeedPending')
    expect(notice).to_have_css('opacity','1')
    notice.evaluate("e=>e.textContent='Download failed'")
    expect(notice).to_have_css('cursor','auto')
    expect(notice).to_have_css('overflow-wrap','anywhere')
    update.evaluate("e=>e.classList.add('caFeedPending')")
    expect(update).to_have_css('cursor', 'progress')
    expect(update).not_to_have_css('background-color', fill)
    page.evaluate("document.documentElement.dataset.crimsonCoreApps='native'")
    expect(page.locator('.asga-modal-actions')).to_have_css('flex-wrap', 'nowrap')
    expect(page.locator('.ca_NoDockerAppsFound')).not_to_have_css('border-top-style', 'dashed')


def check_store_geometry(page, origin):
    """Exercise the Narrow and Modern geometry contracts without loading plugin scripts.

    Snapshot references: CA master 8e8e110, next cae89b5 and Modern e0aac8b.
    CRIMSON_CORE_CA_CSS substitutes actual package styles for the offline metrics.
    """
    directory = os.getenv('CRIMSON_CORE_CA_CSS')
    shots = os.getenv('CRIMSON_CORE_CA_SHOTS')
    if shots:
        Path(shots).mkdir(parents=True, exist_ok=True)
    page.set_viewport_size({'width': 1024, 'height': 740})
    for channel in ('stable', 'beta', 'modern'):
        page.goto(origin + '/Apps')
        if channel == 'modern':
            native = Path(directory) / 'modern.css' if directory else None
            page.add_style_tag(content=native.read_text() if native and native.exists() else """
              .asga-tile-desc { display:-webkit-box; -webkit-box-orient:vertical;
                -webkit-line-clamp:3; overflow:hidden; line-height:1.5 }
              .asga-pager { display:flex; flex-wrap:wrap; gap:6px }
            """)
            markup = """<div id="asga-view"><div class="asga-grid" style="--asga-cols:1;width:340px">
              <div class="asga-tile"><div class="asga-tile-name">Media</div>
              <div class="asga-tile-desc"></div><div class="asga-tile-btns">Install</div></div>
              <div class="asga-tile asga-ct"><div class="asga-tile-desc"></div></div>
              </div><div id="asga-pager" class="asga-pager"></div></div>"""
        else:
            if directory:
                load_css(page, channel, 'black')
            else:
                page.add_style_tag(content="""
                  .ca_holder,.dockerHubHolder { width:36rem; height:24rem; overflow:hidden; position:relative;
                    padding:1.25rem .625rem 1.25rem 1.25rem; font-size:1.2rem }
                  .ca_bottomLine {position:relative; top:15rem; height:2rem}
                  .caButton {display:inline-block}
                  .ca_iconArea {height:6.4rem; margin-top:-2rem}
                  .ca_displayIcon {width:8rem;height:8rem}
                  .ca_backgroundClickable {height:18.5rem}
                  .cardDescription { position:relative; top:.5rem; overflow:hidden; max-height:6.5rem }
                  .cardDesc { max-height:7rem; line-height:1.5rem }
                  .cardDesc::after {content:"..."}
                  .pageNumber {margin:0 1rem}
                """)
            check_card_controls(page, channel)
            markup = """<div class="ca_holder spotlightHome">
              <div class="ca_bottomLine ca_bottomLineSpotLight"><div class="caButton infoButton">Details</div>
              <div class="caButton actionsButton">Install</div></div>
              <div class="ca_appPopup ca_backgroundClickable"><div class="ca_iconArea"></div>
              <div class="ca_applicationName ellipsis">Media library</div>
              <div class="ca_author ellipsis">Local repository</div></div>
              <div class="cardDescription ca_backgroundClickable"><div class="cardDesc"></div></div></div>"""
            if channel == 'stable':
                markup += """<div class="navigationSection"><div class="navigationArea ca_center">
                  <span class="pageNavigation">Displaying 1–25</span><br><div class="pageNavigation"></div></div></div>"""
            else:
                # Beta uses the virtual list, with no legacy page bar.
                markup += '<div class="caSearchRowMain"></div>'
        page.evaluate('html=>document.body.innerHTML=html', markup)
        page.evaluate('document.fonts.ready')
        if channel != 'modern':
            card = page.locator('.ca_holder')
            desc = card.locator('.cardDesc')
            page.evaluate("document.documentElement.dataset.crimsonCoreLinkca='false'")
            geometry = card.evaluate("e=>[e.offsetWidth,e.offsetHeight,getComputedStyle(e).contentVisibility]")
            page.evaluate("document.documentElement.dataset.crimsonCoreLinkca='true'")
            for index, mode in enumerate(CARD_STYLES):
                family = ('monospace', 'serif', 'sans-serif')[index % 3]
                page.evaluate('mode=>document.documentElement.dataset.crimsonCoreApps=mode', mode)
                for text, lines in [('Short description', 1), ('Descripción muy larga 共有 ' * 40, 3),
                                    ('x' * 500, 3)]:
                    layout = desc.evaluate("""(e,args)=>{
                      e.style.fontFamily=args[0]; e.textContent=args[1];
                      const box=e.getBoundingClientRect(), card=e.closest('.ca_holder').getBoundingClientRect();
                      return [box.height/parseFloat(getComputedStyle(e).lineHeight), card.bottom-box.bottom,
                              getComputedStyle(e,'::after').content, e.scrollWidth <= e.clientWidth+1];
                    }""", [family, text])
                    assert abs(layout[0] - lines) < .05 and layout[1] >= 5 and layout[2:] == ['none', True], (
                        channel, mode, layout)
                assert card.evaluate("e=>[e.offsetWidth,e.offsetHeight,getComputedStyle(e).contentVisibility]") == geometry
            desc.evaluate("e=>e.textContent='Media library description. '.repeat(30)")
            if shots:
                card.screenshot(path=str(Path(shots) / (channel + '-card.png')))
        else:
            tile = page.locator('.asga-tile:not(.asga-ct) > .asga-tile-desc')
            tile.evaluate("el=>el.textContent='x'.repeat(500)")
            custom = page.locator('.asga-ct > .asga-tile-desc')
            baseline = custom.evaluate("e=>getComputedStyle(e).webkitLineClamp")
            for mode in CARD_STYLES:
                lines = '2' if mode == 'compact' else '3'
                page.evaluate("mode=>document.documentElement.dataset.crimsonCoreApps=mode", mode)
                expect(tile).to_have_css('-webkit-line-clamp', lines)
                assert tile.evaluate("""(e,n)=>{
                  const css=getComputedStyle(e), padding=parseFloat(css.paddingTop)+parseFloat(css.paddingBottom);
                  return e.scrollWidth<=e.clientWidth+1 && Math.abs(e.clientHeight-padding-n*parseFloat(css.lineHeight))<=1;
                }""", int(lines))
                assert custom.evaluate("e=>getComputedStyle(e).webkitLineClamp") == baseline
        if channel == 'beta':
            continue
        pager = page.locator('div.pageNavigation, #asga-pager')
        pager.evaluate("""el=>{
          const modern=el.id==='asga-pager';
          el.style.width='280px';
          for (let n=0;n<=14;n++) {
            const a=document.createElement(!modern && [0,7,14].includes(n)?'span':'a');
            a.className=modern?'asga-page'+(n===7?' asga-page-cur':''):
              'pageNumber '+({0:'pageLeft',7:'pageSelected',14:'pageRight'}[n]||'');
            a.textContent=n===0?(modern?'‹':''):n===14?(modern?'›':''):String(95+n);
            a.onclick=()=>el.dataset.clicked=String(n);
            el.append(a);
          }
        }""")
        assert pager.evaluate("""e=>e.scrollWidth<=e.clientWidth+1 &&
          e.firstChild.offsetTop < e.lastChild.offsetTop &&
          [...e.children].every(c=>c.offsetHeight>=32 && c.offsetWidth>=32)""")
        for n in [0, 14]:
            pager.locator(':scope > *').nth(n).click()
            expect(pager).to_have_attribute('data-clicked', str(n))
        # Both providers can emit bare anchors. Simulate a host that supplies
        # keyboard stops to ensure the theme keeps focus indicators visible.
        pager.evaluate('e=>{e.children[1].tabIndex=0;e.children[2].tabIndex=0;e.children[1].focus()}')
        page.keyboard.press('Tab')
        current = pager.locator(':scope > *').nth(2)
        expect(current).to_be_focused()
        expect(current).to_have_css('outline-style', 'solid')
        if shots:
            pager.screenshot(path=str(Path(shots) / (channel + '-pager.png')))


def check_search_layout(page, origin):
    """Desktop CA uses a sticky stable bar or a fixed beta row with inline suggestions."""
    for channel, base in [('stable', 'black'), ('beta', 'black'), ('beta', 'gray')]:
        page.set_viewport_size(dict(width=1440, height=840))
        page.goto(origin + '/Apps?base=' + base)
        load_css(page, channel, base)
        if not os.getenv('CRIMSON_CORE_CA_CSS'):
            page.add_style_tag(content="""
              .searchAreaHolder {position:fixed; inset:160px 0 auto; --search-area-card-inset:18rem}
              .searchArea,.caSearchRowMain,.caSearchRowButtons,.caDesktopSearchInline {display:flex;gap:.5rem}
              .searchArea {align-items:center}
              .caSearchRowButtons {margin-left:auto}
              .caSearchRowMain {flex:1}
              #searchFilter {display:flex}
              #searchFilter .caDesktopSearchInline .awesomplete {display:inline-flex;flex:0 1 auto;min-width:0}
              #searchFilter #caInlineSearchBox {width:20ch}
              .ca_hide {display:none}
              #searchBox {width:300px;box-sizing:border-box}
              .menuItems {width:140px;position:fixed;top:calc(160px + var(--ca-menu-top-offset,4rem))}
              ul.caMenu {margin:0;padding:0;list-style:none}
            """)
        controls = """<div id="searchFilter"><input type="text" id="searchBox"><span class="searchSubmit">Go</span></div>
            <div id="maxPerPage" class="caButton">25</div>"""
        menu = ''
        if channel == 'beta':
            controls = """<div class="caSearchRowMain"><div id="searchFilter"><div class="caSearchModalTopRow">
              <div class="caDesktopSearchInline"><span class="caInlineSearchIcon">?</span>
                <div class="awesomplete"><input type="text" id="caInlineSearchBox"></div>
                <span class="caInlineSearchClear ca_hide" role="button" tabindex="0" aria-label="Clear search"><i>×</i></span>
              </div></div></div>
              <div class="caInlineStripWrap"><ul hidden></ul></div></div>
              <div class="caSearchRowEnd"></div><div class="caSearchRowButtons">
                <div class="caButton caCreditsInfo">Info</div><div class="caButton caSettingsGear">Settings</div></div>"""
            menu = """<div id="mobileMenu" class="mobileMenu"><div class="menuItems menuAdjust"><ul class="caMenu">
              <li class="caMenuLogo ca_center caMenuLogoReload" role="button"><div class="caLogoIcon">CA</div></li>
              <li class="ca_center"><a href="#issues">Beta CA - report issues</a></li>
              <li class="caMenuItem caInstallUpdate ca_hide"></li><li class="startupButton caMenuItem">Home</li>
              </ul></div></div>"""
        page.evaluate("html => document.body.insertAdjacentHTML('beforeend',html)",
                      '<div class="searchAreaHolder"><div class="searchArea">' + controls +
                      '</div></div><div class="ca_display_area">' + menu + '</div>')
        field = page.locator('#searchBox' if channel == 'stable' else '.caDesktopSearchInline')
        for width in (1440, 1100):
            page.set_viewport_size(dict(width=width, height=840))
            holder = page.locator('.searchAreaHolder').bounding_box()
            box = field.bounding_box()
            middle = holder['x'] + holder['width']/2
            if base == 'black' and channel == 'beta':
                middle -= holder['x']/2  # CA leaves a gutter on the left only.
            assert abs(box['x'] + box['width']/2 - middle) <= 2, (channel, base, width, box, holder)
        if channel == 'stable':
            continue
        logo = page.locator('.caMenuLogo')
        link = page.locator('.caMenuLogo + li a')
        home = page.locator('.startupButton')
        logo.click(trial=True)
        link.click(trial=True)
        assert logo.bounding_box()['y'] < holder['y'] + 12
        assert link.bounding_box()['y'] + link.bounding_box()['height'] + 7 <= home.bounding_box()['y']
        query = page.locator('#caInlineSearchBox')
        clear = page.locator('.caInlineSearchClear')
        expect(clear).to_be_hidden()
        query.fill('server')
        clear.evaluate("e => e.classList.remove('ca_hide')")
        page.locator('.caInlineStripWrap ul').evaluate("""ul => {
          ul.hidden = false; ul.innerHTML = '<li class="caButton">Test server</li>'.repeat(20);
        }""")
        for width in (1920, 1536, 1440, 1025, 768):
            page.set_viewport_size(dict(width=width, height=840))
            box, text, button = field.bounding_box(), query.bounding_box(), clear.bounding_box()
            assert abs(box['x'] + box['width'] - button['x'] - button['width']) < .5, (width, box, button)
            assert -.5 <= button['x'] - text['x'] - text['width'] <= 12, (width, text, button)
            assert button['width'] >= 24 and button['height'] >= 24, (width, button)
            glyph = clear.locator('i').bounding_box()
            assert 8 <= box['x'] + box['width'] - glyph['x'] - glyph['width']/2 <= 18
            assert abs(box['y'] + box['height']/2 - glyph['y'] - glyph['height']/2) <= 1
            clear.click(trial=True)
            assert page.evaluate("""()=> {
              const [input, chips, tools] = ['.caDesktopSearchInline','.caInlineStripWrap','.caSearchRowButtons']
                .map(s=>document.querySelector(s).getBoundingClientRect());
              return input.right <= chips.left && chips.width > 0 && chips.right <= tools.left &&
                tools.right <= innerWidth + 1;
            }"""), (base, width)
        # The clear target must stay pinned even if the autocomplete wrapper
        # stops growing and the surrounding stylesheet resets flex margins.
        page.set_viewport_size(dict(width=1536, height=840))
        query.fill('server' * 15)
        field.locator('.awesomplete').evaluate("el => el.style.maxWidth = '20ch'")
        clear.evaluate("el => el.style.margin = '0'")
        assert clear.evaluate("""el => {
          const bar = el.closest('.caDesktopSearchInline').getBoundingClientRect();
          const x = bar.right - 14, y = bar.top + bar.height/2;
          return el.contains(document.elementFromPoint(x, y));
        }""")
        clear.evaluate("el => el.classList.add('ca_hide')")
        expect(clear).to_be_hidden()


def check_rail_and_overlays(browser, origin, file):
    """Use the actual Crimson navigation and current CA shell boundaries."""
    page = browser.new_page(viewport=dict(width=1440, height=840), reduced_motion='reduce')
    page.set_default_timeout(3500)
    page.context.add_cookies([dict(name='cc_nav', value='sidebar', url=origin)])
    stable = """
      <div class="searchAreaHolder"><div class="searchArea"><div id="searchFilter">
        <input id="searchBox" type="text"><span class="searchSubmit">Go</span>
      </div></div></div>
      <div class="ca_display_area"><div class="mainArea">
        <div class="navigationSection navigationSectionShift"><div class="navigationArea">
          <span class="pageNavigation">Displaying 1–25</span><div class="pageNavigation">
            <a class="pageNumber" href="#next">2</a></div></div></div>
        <div class="multi_installDiv" style="display:block"><button>Install selected</button></div>
      </div></div>
      <ul class="caMenu"><li class="caMenuItem showCredits">Credits</li></ul>
      <div id="alternateView" style="display:none">
        <div class="caButton alternateViewClose">Close</div>
        <div class="alternateViewContent"><pre style="width:1200px;height:1600px">Long log</pre></div>
      </div>
      <script>
        document.getElementById('menu').after(document.querySelector('.searchAreaHolder'));
        const panel=document.getElementById('alternateView');
        document.querySelector('.showCredits').onclick=()=>panel.style.display='block';
        document.querySelector('.alternateViewClose').onclick=()=>panel.style.display='none';
        document.body.addEventListener('keydown',event=>{
          if(event.key==='Escape' && !event.defaultPrevented) panel.style.display='none';
        });
      </script>"""
    beta = SEARCH.replace('<div class="caInlineStripWrap">', """
        <div class="ca_displayCount"><span>1 - 25 of 1350</span> —
          <span class="caShowAllResults" role="button" tabindex="0">ALL RESULTS</span></div>
        <div class="caInlineStripWrap">""")
    beta += CATALOG + """
      <button class="caCreditsInfo">Details</button>
      <div class="sidebar" role="dialog">
        <div class="popupCloseArea"><span class="popUpClose caButton">Close</span></div>
        <div class="sidenav sidenavHide" tabindex="-1"><div id="sidenavContent"></div></div>
      </div>
      <script>
        const drawer=document.querySelector('.sidenav');
        document.querySelector('.caCreditsInfo').onclick=()=>{
          drawer.className='sidenav sidenavShow';drawer.focus({preventScroll:true});
        };
        document.querySelector('.popUpClose').onclick=()=>drawer.className='sidenav sidenavHide';
      </script>"""

    def fixture(route):
        response = route.fetch()
        route.fulfill(response=response, body=response.text().replace('</body>', markup + '</body>'))

    page.route('**/Apps?base=*', fixture)

    def load_store(channel):
        page.set_viewport_size(dict(width=1440, height=840))
        page.goto(origin + '/Apps?base=black')
        load_css(page, channel, 'black')
        if not os.getenv('CRIMSON_CORE_CA_CSS'):
            page.add_style_tag(content="""
              .navigationSection,.multi_installDiv {position:fixed;bottom:0;width:100%;left:0}
              .navigationSectionShift {bottom:5rem}
              #alternateView {position:fixed;z-index:4000}
              .searchAreaHolder {position:fixed;inset:150px 0 auto;--search-area-left:1rem}
              #menu + .searchAreaHolder {position:sticky}
              .searchArea,.caSearchRowMain,.caDesktopSearchInline {display:flex;gap:.5rem}
              .caSearchModalTopRow > .awesomplete {display:none}
              .menuItems {position:fixed;top:200px;width:140px;z-index:2}
              .mainArea {position:absolute;left:185px;right:0}
            """)

    saved = file.read_bytes()
    try:
        for channel, markup in [('stable', stable), ('beta', beta)]:
            # Sidebar offsets belong to navigation even with native store styling.
            # Exercise both the absent apps.css case and the Modern-only stylesheet.
            for overrides in [dict(integration=False), dict(linkca=False, linkmodern=True)]:
                file.write_text(json.dumps(json.loads(saved) | overrides))
                load_store(channel)
                expect(page.locator('script[src*="/apps.js"]')).to_have_count(0)
                expect(page.locator('link[href*="/apps.css"]')).to_have_count(int('linkmodern' in overrides))
                target = page.locator('.multi_installDiv button' if channel == 'stable' else '.menuItems .caMenuItem')
                for width in (1440, 1100):
                    page.set_viewport_size(dict(width=width, height=840))
                    for _ in range(2):
                        edge = page.locator('#cc-nav-drawer').bounding_box()['width']
                        assert target.bounding_box()['x'] >= edge - 1, (channel, overrides, width, edge)
                        target.click(trial=True)
                        page.locator('#cc-nav-toggle').click()
            file.write_bytes(saved)
            load_store(channel)
            rail = page.locator('#cc-nav-drawer')
            for width in (1440, 1100):
                page.set_viewport_size(dict(width=width, height=840))
                for _ in range(2):
                    edge = rail.bounding_box()['width']
                    if channel == 'stable':
                        pager = page.locator('.navigationSection').bounding_box()
                        multi = page.locator('.multi_installDiv').bounding_box()
                        assert pager['y'] + pager['height'] <= multi['y'] + 1
                        for item in [pager, multi, page.locator('.searchAreaHolder').bounding_box()]:
                            assert item['x'] >= edge - 1 and item['x']+item['width'] <= width+1, item
                    else:
                        menu = page.locator('.menuItems').bounding_box()
                        grid = page.locator('.mainArea').bounding_box()
                        box = page.locator('.caDesktopSearchInline').bounding_box()
                        assert menu['x'] >= edge - 1 and grid['x'] >= menu['x'] + menu['width'] - 1
                        assert abs(box['x'] + box['width']/2 - (width + edge)/2) <= 2, (box, width, edge)
                        expect(page.locator('.caShowAllResults')).to_be_in_viewport()
                    page.locator('#cc-nav-toggle').click()
            if channel == 'stable':
                page.set_viewport_size(dict(width=375, height=530))
                trigger = page.locator('.showCredits')
                panel = page.locator('#alternateView')
                close = panel.locator('.alternateViewClose')
                for key in ('Escape', 'Space', 'backdrop'):
                    trigger.press('Enter')
                    expect(close).to_be_focused()
                    panel.evaluate('el=>el.scrollTop=800')
                    expect(close).to_be_in_viewport()
                    assert panel.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
                    if key == 'backdrop':
                        panel.click(position=dict(x=3,y=100))
                    else:
                        page.keyboard.press(key)
                    expect(panel).to_be_hidden()
                    expect(trigger).to_be_focused()
            else:
                opener = page.locator('.caCreditsInfo')
                opener.press('Enter')
                expect(page.locator('.sidenav')).to_be_focused()
                page.keyboard.press('Escape')
                # If CA declines to dismiss a drawer (e.g. settings), we must respect that.
                expect(page.locator('.sidenav')).to_be_focused()
                page.locator('.popUpClose').press('Enter')
                expect(opener).to_be_focused()
                page.evaluate("document.documentElement.classList.replace('Theme--nav-top','Theme--sidebar')")
                for width in (920, 390):
                    page.set_viewport_size(dict(width=width, height=700))
                    expect(page.locator('#cc-nav-toggle')).to_be_visible()
                    if width == 920:
                        assert page.locator('.ca_display_area').bounding_box()['x'] >= rail.bounding_box()['width'] - 1
                page.evaluate("""() => {
                  document.documentElement.dataset.crimsonCoreLinkca='false';
                  document.dispatchEvent(new Event('crimson-core:appearance'));
                }""")
                assert page.locator('.popUpClose').get_attribute('tabindex') is None
    finally:
        file.write_bytes(saved)
        page.close()


def check_store_eye(browser, origin):
    page = browser.new_page(viewport=dict(width=1460, height=840), reduced_motion='no-preference')
    page.set_default_timeout(3500)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.clock.install()
    try:
        page.goto(origin + '/Apps')
        load_css(page, 'beta', 'black')
        if not os.getenv('CRIMSON_CORE_CA_CSS'):
            page.add_style_tag(content='.menuItems {position:fixed; top:160px; width:14rem; z-index:2}')
        page.evaluate("""html => {
          Math.random = () => .1;
          document.body.insertAdjacentHTML('beforeend', html);
          const menu = document.querySelector('#mobileMenu .caMenu');
          menu.insertAdjacentHTML('afterbegin', '<li class="caMenuLogo caMenuLogoReload" role="button" tabindex="0" aria-label="Reload page"><div class="caLogoIcon"></div></li>');
          window.reloads = 0;
          menu.firstElementChild.onclick = () => window.reloads++;
        }""", CATALOG + SEARCH + '<div class="caLogoIcon" id="other-logo"></div>')
        eye = page.locator('.cc-ca-eye')
        expect(eye).to_be_visible()
        expect(eye).to_have_count(1)
        expect(eye).to_have_attribute('aria-hidden', 'true')
        expect(page.locator('#other-logo svg')).to_have_count(0)
        page.get_by_role('button', name='Reload page').click()
        assert page.evaluate('reloads') == 1
        # Observe actual Web Animations, including the short-lived black/red overlay.
        def gestures():
            return eye.evaluate("""e => e.getAnimations({subtree:true})
              .map(a => a.effect.target.getAttribute('class')).sort()""")

        for roll, expected in [(.1, ['cc-gaze']), (.7, ['cc-lids']),
                               (.1, ['cc-demon','cc-lids','cc-orbit']), (.9, ['cc-gaze','cc-orbit'])]:
            page.evaluate('r => Math.random = () => r', roll)
            page.clock.fast_forward(10000)
            assert gestures() == expected, (roll, gestures())
            eye.evaluate('e=>e.getAnimations({subtree:true}).forEach(a=>a.finish())')
        page.evaluate("""() => {
          document.documentElement.style.setProperty('--crimson-core-play','paused');
          document.dispatchEvent(new Event('crimson-core:motion'));
        }""")
        page.clock.fast_forward(15000)
        assert not gestures()
        page.evaluate("""() => {
          document.documentElement.style.setProperty('--crimson-core-play','running');
          document.dispatchEvent(new Event('crimson-core:motion'));
        }""")
        page.clock.fast_forward(3000)
        assert gestures()
        page.locator('.menuItems').evaluate("e=>e.style.transform='translateY(-200vh)'")
        page.wait_for_function("!document.querySelector('.cc-ca-eye').getAnimations({subtree:true}).length")
        page.clock.fast_forward(15000)
        assert not gestures()
        page.locator('.menuItems').evaluate("e=>e.style.transform=''")
        expect(eye).to_be_in_viewport()
        page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))')
        page.clock.fast_forward(3000)
        assert gestures()
        page.emulate_media(reduced_motion='reduce')
        expect(eye).to_be_visible()
        page.wait_for_function("!document.querySelector('.cc-ca-eye').getAnimations({subtree:true}).length")
        page.clock.fast_forward(15000)
        assert not gestures()
        for state in ('false', 'true', 'true'):
            page.evaluate("""value => {
              document.documentElement.dataset.crimsonCoreLinkca = value;
              document.dispatchEvent(new Event('crimson-core:appearance'));
            }""", state)
            expect(eye).to_have_count(int(state == 'true'))
        assert not errors, errors
    finally:
        page.context.close()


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
        file.write_text(json.dumps(config | dict(effects=True, idleMotion='off', reduce=False)))
        check_store_eye(browser, origin)
        file.write_text(json.dumps(config))
        check_search_layout(p, origin)
        check_rail_and_overlays(browser, origin, file)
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
            check_menu_highlight(p, channel)
            # The catalog arrives after the shell. No theme-specific render hook.
            grid = p.locator('.ca_templatesDisplay')
            if channel == 'stable':
                grid.evaluate("""el=>el.innerHTML='<div><div class="installedCardBackground">' +
                  '<span class="installedCardText">Installed</span></div><div class="ca_holder"></div></div>'""")
                expect(p.locator('.installedCardBackground')).to_have_css('position', 'absolute')
                expect(p.locator('.installedCardText')).to_have_css('transform', 'none')
                check_badge_alignment(p.locator('.installedCardBackground'))
                continue
            grid.evaluate("""(el,flags)=>el.innerHTML='<div class="ca_holder"><div class="cardFlagStack">'+
              flags+'</div><div class="ca_bottomLine"><div class="caButton infoButton">Info</div></div></div>'""", FLAGS)
            if p.evaluate("CSS.supports('anchor-scope', '--cc-flags')"):
                expect(grid.locator('.cardFlagStack')).to_have_css('anchor-name', 'none')
            assert p.evaluate("""()=>{
              const sheet=document.querySelector('link[href*="/apps.css"]');
              // Badge dimensions intentionally change. Keep CA's containing
              // blocks, card footprint and virtual scroll measurements intact.
              const layout=()=>['.ca_display_area','.menuItems','.ca_holder'].map(selector=>{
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
                                ('warning', 'danger')]:
                flags = p.locator('.' + kind + 'CardBackground')
                expect(flags).to_have_count(2)
                for flag in flags.all():
                    expect(flag).to_have_css('color', color(token))
                    expect(flag).not_to_have_css('background-color', 'rgba(0, 0, 0, 0)')
            for stopped in p.locator('.stoppedCardBackground').all():
                expect(stopped).to_have_css('color', color('stopped'))
                expect(stopped).not_to_have_css('color', color('danger'))
            expect(p.locator('.pinPopup.pinned')).to_have_css('background-color', color('soft'))
            p.locator('.pinPopup.pinned').evaluate("el=>el.classList.add('caFeedPending')")
            expect(p.locator('.pinPopup.pinned')).to_have_css('color', color('muted'))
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

        check_store_feedback(p, origin)
        check_store_geometry(p, origin)
        check_badges(p, origin)
        file.write_text(json.dumps(config | {'integration': False}))
        p.set_viewport_size({'width': 1440, 'height': 850})
        p.goto(origin + '/Apps')
        load_css(p, 'beta', 'black')
        p.evaluate("html=>document.body.insertAdjacentHTML('beforeend',html)", CATALOG + SEARCH + DRAWER)
        expect(p.locator(store_css)).to_have_count(0)
        expect(p.locator('[data-cc-status]')).to_have_count(0)
        assert p.locator('.sidebarFlagStack > div').first.evaluate(
            "el=>getComputedStyle(el,'::before').maskImage") == 'none'
        check_pane_focus(p)
        expect(p.locator('.actionsUninstall')).not_to_have_css('background-color', color('danger'))
    finally:
        p.close()
        file.write_bytes(saved)
    print('PASS  Plugins and CA task dismissal, CA pane focus, badges, stable and beta cards, Modern layouts, pagination, search, drawer actions and integration opt-out')
