"""Interaction checks for native WebGUI controls and the scoped UI palette."""
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'src'

# Recreate the host's inline widths and classes. Only local handlers are used.
HOST = """
<!doctype html><html class="Theme--nav-top Theme--white" data-crimson-core="crimson">
<style>
:root {font-size:10px}
.Theme--white:root { --dynamix-jquery-ui-header-background: white }
body {margin:0;font-size:1.5rem}
.nav-tile {display:flex;overflow:auto;white-space:nowrap}
.nav-item a {padding:1rem;display:block}
.TableContainer {overflow-x:auto}
.TableContainer table {min-width:1000px}
table.tablesorter.plugins tr>td+td+td {width:9%;white-space:nowrap}
.sweet-alert,.ui-dialog,.swal2-popup {position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);
 width:90vw;max-height:95vh;padding:1rem;box-sizing:border-box}
.ui-dialog:not(.ui-dialog-content-full) .ui-dialog-content {max-height:70vh!important;overflow:auto}
.ui-dialog-buttonset button {white-space:nowrap;margin:10px}
.sa-button-container,.swal2-actions {display:flex}
.content--non-responsive {min-width:1200px}
#vmform table {table-layout:fixed;width:100%}
#vmform table tr td:nth-child(2) {width:800px}
.cpu-grid {display:grid;gap:10px}
.cpu-box {height:32px}
#vmform:not(:has(.inlineview:checked)) textarea.xml {display:none}
</style><body>
<div id="menu"><div class="nav-tile">
<div class="nav-item"><a href="/Dashboard">Dashboard</a></div>
<div class="nav-item"><a href="/Tools">A long translated Tools name</a></div>
<div class="nav-item active"><a href="/Plugins">Plugins</a></div></div></div>
<div class="unapi dark"><div data-theme="dark"></div></div>
<div class="dark" id="other"></div>
<ul class="dropdown-menu">
<li><a href="#safe">Settings</a></li>
<li class="divider"></li>
<li><a href="#danger"><i class="fa fa-trash"></i>Remove</a></li>
<li class="disabled"><a href="#disabled"><i class="fa fa-trash"></i>Disabled</a></li>
</ul>
<div class="TableContainer"><table class="unraid tablesorter plugins shift" id="plugin_table"><tbody id="plugin_list"><tr>
<td></td><td><span class="desc_readmore" style="display:block"><a href="#url"></a><pre></pre></span></td>
<td>Example</td>
<td id="vid-example">2026.12.27.02</td>
<td id="sid-example"><input class="update" type="button" value="Update"></td>
<td><input class="remove" type="button" value="Remove" onclick="this.dataset.hit=1"></td>
</tr></tbody></table></div>
<div class="TableContainer"><table class="tablesorter" id="docker_containers"><tbody id="docker_list">
<tr class="sortable"><td style="white-space:nowrap"><span class="docker_readmore">80 8080</span></td>
<td style="word-break:break-all"><span class="docker_readmore"></span></td></tr></tbody></table></div>
<div class="content--non-responsive"><form id="vmform"><input class="inlineview" type="checkbox">
<table><tr><td>Core allocation</td><td><div class="cpu-grid" style="grid-template-columns:repeat(8,minmax(150px,1fr))"></div></td>
<td><textarea class="xml" disabled>VM</textarea></td></tr><tr style="display:none"><td id="hidden">Advanced</td></tr></table>
</form></div>
<form onsubmit="return prepareConfig(this)"><dl><dt>Path</dt><dd><input class="setting_input" style="width:800px">
<label class="checkbox" id="cpu127">127<input type="checkbox"></label></dd></dl></form>
<section id="overlay"></section></body></html>
"""


def run(browser):
    page = browser.new_page(viewport={'width': 360, 'height': 530})
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    try:
        page.set_content(HOST)
        for sheet in ('tokens', 'theme', 'views', 'views-plugins', 'views-lists', 'views-editors'):
            page.add_style_tag(path=SRC / (sheet + '.css'))
        page.add_script_tag(path=SRC / 'appearance-base.js')
        page.evaluate("""() => {
            window.css = (q,k) => getComputedStyle(document.querySelector(q)).getPropertyValue(k).trim();
            document.querySelector('.cpu-grid').innerHTML = '<div class="cpu-box">CPU</div>'.repeat(64);
            document.querySelector('.desc_readmore a').textContent = 'https://example.test/' + 'x'.repeat(400);
            document.querySelector('.desc_readmore pre').textContent = 'unbroken'.repeat(120);
            document.querySelector('#docker_list td:last-child span').textContent = '/mnt/' + 'archive'.repeat(100);
            dispatchEvent(new PageTransitionEvent('pageshow'));
        }""")
        assert page.evaluate("""()=>{
          const row=document.querySelector('.nav-tile'), tab=row.querySelector('.active');
          const revealed=row.scrollLeft>0 && tab.getBoundingClientRect().right<=innerWidth+1 && scrollY===0;
          row.scrollLeft=0;
          dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));
          return revealed && row.scrollLeft===0;
        }""")
        for palette in ('crimson', 'violet'):
            values = page.evaluate("""palette=>{
                document.documentElement.dataset.crimsonCore=palette;
                const accent=css('html','--crimson-core-accent');
                const shades=[50,100,200,300,400,500,600,700,800,900,950];
                return [
                  css('html','--dynamix-jquery-ui-header-background')===css('html','--crimson-core-raised'),
                  css('html','--dynamix-tooltipster-sidetip-arrow-border-color')===css('html','--crimson-core-soft'),
                  css('.unapi','--ui-color-primary-500')===accent,
                  shades.every(n=>css('[data-theme]','--ui-color-primary-'+n) &&
                    css('[data-theme]','--ui-color-primary-'+n)===css('.unapi','--color-primary-'+n) &&
                    css('.unapi','--ui-color-neutral-'+n)),
                  !css('#other','--ui-color-primary-500')
                ];
            }""", palette)
            assert all(values), (palette, values)
        danger = page.locator('[href="#danger"]')
        danger.focus()
        assert danger.evaluate("e=>getComputedStyle(e).textDecorationLine==='underline'")
        page.locator('[href="#disabled"]').hover()
        assert page.evaluate("css('.disabled a','cursor')==='not-allowed'")
        assert page.evaluate("""()=>['.setting_input','#vmform','.cpu-grid','.desc_readmore'].every(q=>{
            const el=document.querySelector(q);return el.scrollWidth <= el.clientWidth+1;
        }) && document.body.scrollWidth<=innerWidth &&
            css('#docker_list td:first-child span','white-space')==='nowrap' &&
            [...document.querySelectorAll('.TableContainer')].every(t=>t.scrollWidth<=1001)""")
        assert not page.locator('textarea.xml').is_visible()
        page.locator('.inlineview').check()
        assert page.locator('textarea.xml').is_visible() and not page.locator('#hidden').is_visible()
        page.locator('#cpu127').click()
        assert page.locator('#cpu127 input').is_checked()
        page.locator('.update').focus()
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        assert page.locator('.remove').get_attribute('data-hit') == '1'
        page.locator('.remove').click()
        assert page.evaluate("document.querySelector('.TableContainer').scrollLeft>0 && !scrollX")
        if page.evaluate("CSS.supports('container-type','scroll-state')"):
            page.wait_for_function("""()=>getComputedStyle(document.querySelector('.TableContainer'),'::before')
                .getPropertyValue('--cc-left-edge').trim()!==''""", timeout=3000)
            page.locator('.TableContainer').first.evaluate('e=>e.scrollLeft=e.scrollWidth')
            page.wait_for_function("""()=>getComputedStyle(document.querySelector('.TableContainer'),'::before')
                .getPropertyValue('--cc-right-edge').trim()===''""", timeout=3000)
        page.set_viewport_size({'width': 480, 'height': 300})
        for kind, body, actions in [
            ('sweet-alert', '<p><pre id="swalbody"></pre></p>', 'sa-button-container'),
            ('ui-dialog', '<div class="ui-dialog-content"></div>', 'ui-dialog-buttonpane'),
            ('swal2-popup', '<div class="swal2-html-container"></div>', 'swal2-actions')
        ]:
            page.evaluate("""([kind,body,actions])=>{
              const html='<button>Long translated cancellation</button><button id="ok">Confirm</button>';
              const wrap=kind==='ui-dialog'?'<div class="ui-dialog-buttonset">'+html+'</div>':html;
              document.querySelector('#overlay').innerHTML='<div class="'+kind+'"><h2>Update</h2>'+body+
                '<div class="'+actions+'">'+wrap+'</div></div>';
              document.querySelector('#swalbody,.ui-dialog-content,.swal2-html-container').textContent='long'.repeat(1500);
            }""", [kind, body, actions])
            assert page.evaluate("""()=>{
                const box=document.querySelector('#overlay>div').getBoundingClientRect();
                const body=document.querySelector('#swalbody,.ui-dialog-content,.swal2-html-container');
                const ok=document.querySelector('#ok').getBoundingClientRect();
                return box.top>=0 && box.bottom<=innerHeight && box.right<=innerWidth &&
                  body.scrollHeight>body.clientHeight && ok.bottom<=box.bottom && ok.right<=box.right;
            }"""), kind
            page.locator('#ok').click(trial=True)
        for klass in ('sweet-alert nchan', 'sweet-alert acp-delete-modal', 'ui-dialog ui-dialog-content-full'):
            page.evaluate("""klass=>document.querySelector('#overlay').innerHTML=
                '<div class="'+klass+'"><p>native</p></div>'""", klass)
            assert page.evaluate("css('#overlay p','max-height')==='none'"), klass
        assert not errors, errors
    finally:
        page.close()
    print('PASS  Native widget colors, task reveal, editor wrapping, plugin actions and short dialogs')
