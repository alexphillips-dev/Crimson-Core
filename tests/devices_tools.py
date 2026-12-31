"""Native device_list, parity_list and Tools fragments, without server actions."""
import json
from playwright.sync_api import expect


MAIN = """
<table class="unraid disk_status"><tbody id="array_devices">
 <tr><td><a class="info"><i class="orb green-orb" id="dev-disk1">●</i><span>Spin down</span></a>
 <a href="#drive">Disk 1</a></td><td class="desc">Sample disk</td><td>2 W / 31 °C</td>
 <td><span class="diskio">2 MB/s</span></td><td><span class="diskio">0</span></td>
 <td><a class="info"><i class="fa-exclamation-triangle orange-text"></i><span>Read errors</span></a>1</td></tr>
 <tr class="warn"><td>Disk 2</td><td class="desc">Offline</td><td>*</td><td><span class="diskio"></span></td></tr>
 </tbody></table>
<form name="arrayOps"><table class="ArrayOperation-Table array_status"><tbody>
 <tr><td>Checking</td><td><span class="buttons-spaced"><input type="button" id="pauseButton" value="Pause">
 <input type="button" id="cancelButton" value="Cancel" disabled></span></td><td id="cancelText">Pause or cancel</td></tr>
 <tr><td></td><td><input type="button" onclick="parityHistory()" value="History"></td><td>Last check</td></tr>
 <tr><td>Position</td><td id="line2">4 TB (50.0 %)</td><td></td></tr>
 </tbody></table></form>
<form name="mover_schedule"><table class="ArrayOperation-Table array_status noshift"><tbody>
 <tr id="moverrow0" hidden><td></td><td><span id="movertitle0">File</span></td><td id="moverline0"></td></tr>
 <tr id="moverrow2" hidden><td></td><td id="movertitle2">Progress</td><td><span id="moverline2"></span></td></tr>
 </tbody></table></form>
<form name="shutdownOps"><table class="ArrayOperation-Table array_status noshift"><tbody>
 <tr><td></td><td><span class="buttons-spaced"><input type="button" name="shutdown" value="Shutdown"></span></td>
 <td>Power off</td></tr></tbody></table></form>
<div class="title ud"><span class="left">Disks / Remote Shares / Historical Unassigned Devices</span>
 <span class="right ud"><a href="#settings">Settings</a></span><span class="right ud">Refresh</span></div>
"""


def check_devices_tools(browser, origin, tmp):
    file = tmp / 'config' / 'settings.json'
    saved = file.read_bytes()
    page = browser.new_page(reduced_motion='reduce')
    page.set_default_timeout(3000)
    tools = page.locator('head link[href*="/views-tools.css"]')

    def render(path, markup):
        page.goto(origin + path)
        page.locator('#displaybox > .content').evaluate('(node,html)=>node.innerHTML=html', markup)

    try:
        file.write_text(json.dumps(json.loads(saved) | dict(
            enabled=True, integration=True, linkud=True, holidays=False, palette='emerald')))
        render('/Main', MAIN)
        if not page.locator('link[href="/default-base.css"]').count():
            page.add_style_tag(content="""
              .title.ud {display:flex}
              .array_status {table-layout:fixed;width:100%}
              .usage-disk {position:relative;height:1.8rem}
              .usage-disk > span:first-child {position:absolute;left:0;height:1.8rem}
            """)
        expect(tools).to_have_count(0)
        expect(page.locator('#array_devices .info').first).not_to_have_css('margin-inline-end', '0px')
        expect(page.locator('#array_devices tr:first-child td:last-child')).to_have_css('font-weight', '700')
        temp = page.locator('#array_devices tr:first-child td.desc + td')
        expect(temp).to_have_css('background-color', 'rgba(0, 0, 0, 0)')
        expect(temp.locator('[data-cc-temperature]')).to_have_text('31 °C')
        expect(page.locator('#array_devices tr.warn td.desc + td')).to_have_css('background-color', 'rgba(0, 0, 0, 0)')
        for reading in ['2 W / 31 °C', '95 °F', '*']:
            temp.evaluate('(el,v)=>el.textContent=v', reading)
            assert temp.text_content() == reading
        expect(page.locator('#line2')).to_have_css('font-variant-numeric', 'tabular-nums')
        for surface in ('classic', 'terminal', 'modern', 'glass'):
            assert page.evaluate("""surface=>{
              document.documentElement.dataset.crimsonCoreSurface=surface;
              const tables=[...document.querySelectorAll('form .ArrayOperation-Table')];
              const edges=tables.map(e=>getComputedStyle(e).borderInlineStartWidth);
              return tables.length===3 && edges.every(w=>(w==='3px')===(surface!=='classic'))
                && document.querySelector('#line2').closest('form').name==='arrayOps';
            }""", surface), surface
        expect(page.locator('#cancelButton')).to_be_disabled()
        page.locator('#pauseButton').evaluate("e=>e.onclick=()=>e.value='Resume'")
        page.locator('#pauseButton').click()
        expect(page.locator('#pauseButton')).to_have_value('Resume')
        expect(page.locator('#moverrow2')).to_be_hidden()
        page.evaluate("""()=>{
          document.querySelectorAll('[id^="moverrow"]').forEach(e=>e.hidden=false);
          document.querySelector('#moverline0').textContent='/mnt/user/'+'a'.repeat(300);
          document.querySelector('#moverline2').innerHTML='<div class="usage-disk" style="width:50%">'+
           '<span class="greenbar" style="width:37%"></span><span>37%</span></div>';
        }""")
        expect(page.locator('#moverline0')).to_have_css('overflow-wrap', 'anywhere')
        assert page.locator('.greenbar').evaluate("""e=>Math.abs(
            e.getBoundingClientRect().width / e.parentNode.getBoundingClientRect().width - .37) < .02""")
        page.evaluate("document.querySelector('#moverrow2').hidden=true")
        expect(page.locator('#moverrow2')).to_be_hidden()
        page.set_viewport_size({'width': 360, 'height': 650})
        page.add_style_tag(content='.ArrayOperation-Table tr {display:flex}')
        expect(page.locator('#moverrow2')).to_be_hidden()
        page.evaluate("document.querySelector('#moverrow2').hidden=false")
        expect(page.locator('#moverrow2')).to_be_visible()
        # ArrayDevices, CacheDevices and BootDevice all size ten columns
        # from the same fixed header before Nchan supplies the rows.
        page.add_style_tag(content="""
          .TableContainer {overflow-x:auto}
          .TableContainer table.disk_status {table-layout:fixed;width:100%;min-width:1000px}
          table.disk_status td {overflow:hidden;white-space:nowrap}
          table.disk_status td:nth-child(n+4) {width:7%;text-align:right}
        """)
        assert page.evaluate("""()=>{
          const container=document.createElement('div');
          container.className='TableContainer';
          container.innerHTML='<table class="unraid disk_status"><thead><tr>'
            +'<td></td>'.repeat(8)+'<td>Used</td><td>Free</td></tr></thead>'
            +'<tbody id="pool_device0"></tbody></table>';
          document.body.append(container);
          const pool=container.querySelector('tbody');
          pool.innerHTML='<tr class="tr_last">'+'<td></td>'.repeat(8)+
            ['17,98 TB','128.9 TB'].map(value=>'<td><div class="usage-disk"><span style="width:58%"></span>'
              +'<span>'+value+'</span></div></td>').join('')+'</tr>';
          const values=[...pool.querySelectorAll('.usage-disk > span:last-child')];
          return values.length===2 && values.every(value=>{
            const text=document.createRange();
            text.selectNodeContents(value);
            const edge=text.getBoundingClientRect(), cell=value.closest('td').getBoundingClientRect();
            return edge.left>=cell.left-.5 && edge.right<=cell.right+.5;
          });
        }""")
        expect(page.locator('.title.ud')).to_have_css('flex-wrap', 'wrap')
        assert page.locator('.title.ud').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        page.evaluate("document.documentElement.dataset.crimsonCoreLinkud='false'")
        expect(page.locator('.title.ud')).not_to_have_css('flex-wrap', 'wrap')

        output = '<pre class="js-fill-available-height up">  12:23:15    ' + 'a' * 400 + '</pre>'
        for route in ['Processes', 'Vars', 'Syslog']:
            render('/Tools/' + route, '<div class="js-syslog-controls"></div>' + output if route == 'Syslog' else output)
            expect(tools).to_have_count(1)
            assert page.locator('pre.up').evaluate("""e=>e.scrollWidth>e.clientWidth &&
              getComputedStyle(e).whiteSpace==='pre' && e.innerText.startsWith('  12:23:15    ')""")
        assert page.evaluate("""()=>{
          const controls=document.querySelector('.js-syslog-controls'), log=document.querySelector('pre.up');
          return ['error','warn','system','array','login'].every(type=>{
            const label=document.createElement('span'), row=document.createElement('span');
            label.className=type+' label'; row.className=type; controls.append(label); log.append(row);
            const styled=getComputedStyle(label).boxShadow!=='none' &&
                         getComputedStyle(label).color===getComputedStyle(row).color;
            row.className='-'+type; row.style.display='none';
            return styled && getComputedStyle(row).display==='none' &&
                !getComputedStyle(row).getPropertyValue('--cc-log');
          });
        }""")
        render('/Tools/Diagnostics', '<p class="warning">Review</p><pre class="pre"><ul>'
               '<li><em>Configuration</em><br>Configuration files</li><li><em>SMART</em></li></ul></pre>'
               '<div><label><input id="anonymize" type="checkbox" checked> Anonymize diagnostics</label></div>')
        expect(tools).to_have_count(1)
        expect(page.locator('pre.pre')).to_have_css('border-inline-start-width', '3px')
        expect(page.locator('#anonymize')).to_be_checked()
        expect(page.locator('pre.pre ul')).to_have_css('display', 'grid')
        expect(page.locator('p.warning')).to_have_css('border-inline-start-width','3px')
    finally:
        page.close()
        file.write_bytes(saved)
    print('PASS  Device readings, parity and mover state, UD controls, Tools output, syslog and diagnostics')
