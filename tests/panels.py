"""Native panel search, user identities and asynchronous VM detail links."""
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

SRC = Path(__file__).resolve().parents[1] / 'src'
INDEX = """
<div class="title">Unraid OS</div>
<div class="Panels">
 <div class="Panel"><a href="/Tools/HardwareProfile"><span><i class="favo"></i></span>
   <div class="PanelText">Profil matériel</div></a></div>
 <div class="Panel"><a href="/Tools/Diagnostics"><div class="PanelText">Diagnostics</div></a></div>
</div>
<div class="title">webGUI</div>
<div class="Panels"><div class="Panel"><a href="/Tools/Vars">
  <div class="PanelText">Vars</div></a></div></div>
<input id="other"><div id="editable" contenteditable="true"></div>
"""
USERS = """
<div class="title">Management Access</div>
<div class="Panels"><div class="user-list"><a class="info" href="/Users/UserEdit?name=root">
  <img class="picture" src="/webGui/images/user.png"><br>root<span>Administrator</span></a></div></div>
<div class="title">Shares Access</div>
<div class="Panels"><div class="user-list"><a href="/Users/UserEdit?name=alice">
  <img class="picture" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw=="><br>alice</a></div>
 <div class="user-list"><a href="/Users/UserEdit?name=alex-p">
  <img class="picture" src="data:image/png,broken"><br>alex-p</a></div>
</div>
<form action="/Users/UserAdd"><input type="submit" value="Add User"></form>
"""
VM = """
<tr parent-id="0"><td class="vm-name"><span class="outer"><span class="inner">
 <a href="#" onclick='return toggle_id("name-0")'>Work VM</a></span></span></td></tr>
<tr child-id="0" id="name-0" style="display:none"><td>Disks</td></tr>
"""


def show(page, area, markup, search=True):
    styles = ''.join((SRC / name).read_text() for name in ('tokens.css','theme.css','views.css','panels.css'))
    script = 'disclosures.js' if area == 'VMs' else 'panels.js'
    page.set_content(f"""<!doctype html><html data-crimson-core="crimson" data-crimson-core-panel-search="{str(search).lower()}">
      <head><base href="https://native.invalid/"><style>
      html {{font-size:62.5%}} .Panels {{display:grid; grid-template-columns:repeat(auto-fill,120px)}}
      .user-list a {{display:flex;flex-direction:column;align-items:center}} a.info span {{display:none}}
      {styles}</style></head><body><div id="displaybox"><div class="content">{markup}</div></div>
      <script data-cc-page="{area}">{(SRC / script).read_text()}</script></body></html>""")


def check(browser):
    page = browser.new_page(viewport={'width':320,'height':600})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.route('**/*', lambda route: route.abort())
    try:
        show(page, 'Tools', INDEX)
        page.keyboard.press('/')
        expect(page.locator('.cc-panel-search')).to_have_count(0)
        expect(page.locator('.Panel:visible')).to_have_count(3)
        expect(page.locator('.favo')).to_have_count(1)
        expect(page.locator('.Panel:visible a').last).to_have_attribute('href','/Tools/Vars')
        show(page, 'UserList', USERS + '<input id="other"><div id="editable" contenteditable="true"></div>')
        field = page.get_by_role('searchbox', name='Search users')
        page.keyboard.press('/')
        expect(field).to_be_focused()
        field.fill('alex shares')
        expect(page.get_by_role('status')).to_have_text('1 of 3')
        expect(page.locator('.user-list:visible a')).to_have_attribute('href','/Users/UserEdit?name=alex-p')
        field.fill('Administrator')
        expect(page.get_by_role('status')).to_have_text('No matches')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        field.press('Escape')
        expect(page.locator('.user-list:visible')).to_have_count(3)
        field.fill('alice')
        page.get_by_role('button', name='Clear').click()
        expect(field).to_be_focused()
        for other in ('#other','#editable'):
            page.locator(other).press('/')
            expect(page.locator(other)).to_be_focused()
        page.locator('#other').blur()
        page.keyboard.press('Control+/')
        expect(field).not_to_be_focused()
        for area, markup, state in [('Settings', INDEX, True), ('Tools', INDEX, False),
                                    ('Favorites', INDEX, True),
                                    ('Users', '<input type="search">' + USERS, True)]:
            show(page, area, markup, state)
            expect(page.locator('.cc-panel-search')).to_have_count(0)
        for search in (True,False):
            show(page, 'Users', USERS, search)
            expect(page.locator('.cc-initials')).to_have_text(['R','AP'])
            expect(page.locator('img.picture:visible')).to_have_count(1)
            expect(page.locator('.info > span')).to_have_text('Administrator')
            expect(page.get_by_role('link', name='root', exact=True)).to_be_visible()
            expect(page.locator('.info')).to_have_accessible_description('Administrator')
            field = page.get_by_role('searchbox')
            expect(field).to_have_count(int(search))
            if search:
                field.fill('Shares alice')
                expect(page.locator('.user-list:visible')).to_have_text('alice')
                expect(page.get_by_role('button', name='Add User')).to_be_visible()
        show(page, 'VMs', '<table><tbody id="kvm_list"></tbody></table>')
        page.evaluate("""() => {window.toggle_id = id => {
            const row=document.getElementById(id);
            if (row.style.display === 'none') row.style.display='';
            else setTimeout(()=>row.style.display='none',25);
            return false;
        }}""")
        rows = page.locator('#kvm_list')
        rows.evaluate('(el,rows)=>el.innerHTML=rows',VM)
        link = rows.locator('a')
        expect(link).to_have_attribute('aria-controls','name-0')
        expect(link).to_have_attribute('aria-expanded','false')
        link.press('Enter')
        expect(link).to_have_attribute('aria-expanded','true')
        link.click()
        expect(link).to_have_attribute('aria-expanded','false')
        rows.evaluate('(el,rows)=>el.innerHTML=rows',VM.replace('display:none',''))
        expect(link).to_have_attribute('aria-expanded','true')
        for markup in (VM.replace('parent-id', 'class="folder" parent-id'), VM.replace('toggle_id','editFolder'),
                       VM.replace('name-0','name-1',1),
                       VM.replace('<a ', '<a aria-controls="owned" ')):
            rows.evaluate('(el,rows)=>el.innerHTML=rows',markup)
            assert link.get_attribute('aria-expanded') is None
        assert not errors, errors
    finally:
        page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for engine in ('chromium','firefox','webkit'):
            browser = getattr(pw, engine).launch()
            try:
                check(browser)
                print('PASS', engine, 'index search, user portraits and native VM details')
            finally:
                browser.close()
