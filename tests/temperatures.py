"""Unraid device_list, update_2, UD and dashboard sensor fragments."""
import json
import re
from playwright.sync_api import expect, sync_playwright
from browser import SETTINGS, ROOT, host, open_section, submit
from profiles_ui import seed

NUMBER = '[data-cc-temperature]'


def drive(slot, reading, name, table='array_devices'):
    return f"""<table class="unraid disk_status"><tbody id="{table}"><tr>
      <td><a href="/Main/Device?name={slot}">{slot}</a></td><td class="desc">Drive</td>
      <td id="{name}">{reading}</td><td><span class="diskio">30</span></td></tr></tbody></table>"""


MAIN = (drive('disk1', '2,2 W / 31 °C', 'disk') + drive('cache', '118 °F', 'pool', 'pool_device0')
        + drive('flash', '*', 'boot', 'boot_device') + drive('dev1', '37 °C', 'open', 'open_devices')
        + drive('other', '40 °C', 'other', 'third_party') + """
<div id="usb_devices_list"><table><tbody id="disk-table-body">
<tr class="toggle-disk"><td><a href="/Main/New?name=dev1">UD</a></td><td></td>
<td class="mount">Mount</td><td id="ud">49 °C</td></tr></tbody></table></div>""")

DASH = """<table class="dashboard"><tbody id="array_list">
<tr class="updated"><td><span class="w26"><a href="?name=disk1">Disk</a></span><span class="w18">OK</span>
<span id="board-drive" class="w18"><span class="orange-text">32 °C</span> / <span class="green">2.32 W</span></span>
<span class="w18">SMART</span></td></tr></tbody></table>
<span id="cpu-temp0">65 °C</span><span id="mb-temp"><i></i>Board: 36,5°C</span>
<span class="gpu-temp0">82C</span><span class="gpu-tempmax">99°C</span>
<div id="copyright"><span id="temp"><span><i class="fa-thermometer-0"></i>50°C</span>
<span><i class="fa-thermometer-0"></i>62°C</span><span><i class="fa-flag-o"></i>1200</span></span></div>"""


def install(page, origin, route, html):
    page.goto(origin + route)
    page.locator('#displaybox > .content').evaluate('(el,html)=>el.innerHTML=html', html)


def run(browser, origin, tmp):
    file, config = seed(tmp)
    (tmp/'temperature-drives.json').write_text(json.dumps([
        dict(name='disk1', hotTemp=40, maxTemp=50, serial='private'),
        dict(name='cache', rotational=0, hotTemp=48, maxTemp=60),
        dict(name='dev1', rotational=0)]))
    page = browser.new_page()
    page.set_default_timeout(4000)
    errors = []
    page.on('pageerror', lambda e:errors.append(str(e)))
    install(page, origin, '/Main', MAIN)
    assert 'private' not in page.locator('script[data-thermal]').get_attribute('data-thermal')
    def reading(host):
        return page.locator(host+' '+NUMBER)
    def state(host, value):
        expect(reading(host)).to_have_attribute('data-cc-temperature', value)
    state('#disk','normal')
    expect(page.locator('#disk')).to_have_css('background-color','rgba(0, 0, 0, 0)')
    assert page.locator('#disk').text_content() == '2,2 W / 31 °C'
    assert reading('#disk').text_content() == '31 °C'
    state('#pool','normal')
    state('#boot','idle')
    state('#open','normal')
    state('#ud','normal')
    expect(reading('#other')).to_have_count(0)
    if browser.browser_type.name == 'chromium':
        page.emulate_media(forced_colors='active')
        expect(page.locator(NUMBER)).to_have_count(0)
        assert page.locator('#disk').text_content() == '2,2 W / 31 °C'
        page.emulate_media(forced_colors='none')
        state('#disk','normal')
    before = reading('#disk').element_handle()
    assert page.evaluate("""async first=>{
        for(let i=0;i<200;i++) document.querySelector('.diskio').textContent=i;
        await new Promise(requestAnimationFrame);
        return first.isConnected;
    }""", before)
    # Strictly above native limits. Warn, then turn critical, then spin down.
    for temp, status in [('40 °C','normal'),('41 °C','warning'),('51 °C','critical'),('*','idle')]:
        page.locator('#disk').evaluate('(el,v)=>el.textContent=v', temp)
        state('#disk',status)
        if status == 'critical':
            expect(reading('#disk')).to_have_css('font-weight','800')
            expect(reading('#disk')).not_to_have_css('text-shadow','none')
    page.locator('#pool').evaluate("el=>el.textContent='120 °F'")
    state('#pool','warning')
    page.locator('#array_devices').evaluate("""el=>el.innerHTML='<tr><td>x</td><td>y</td><td id="hot">58°C</td></tr>'+
      '<tr class="tr_last"><td>x</td><td>y</td><td>39°C</td></tr>'""")
    state('#hot','critical')
    expect(reading('.tr_last')).to_have_count(0)
    page.evaluate("document.documentElement.removeAttribute('data-crimson-core')")
    expect(page.locator(NUMBER)).to_have_count(0)
    assert page.locator('#pool').text_content() == '120 °F'
    install(page, origin, '/Dashboard', DASH)
    state('#board-drive','warning')
    expect(page.locator('#board-drive .green')).to_have_text('2.32 W')
    state('#cpu-temp0','normal')
    state('#mb-temp','normal')
    expect(page.locator('#mb-temp i')).to_have_count(1)
    state('.gpu-temp0','warning')
    expect(reading('.gpu-tempmax')).to_have_count(0)
    expect(reading('#temp')).to_have_count(2)
    page.locator('.gpu-temp0').evaluate("el=>el.innerHTML='194 °F'")
    state('.gpu-temp0','warning')  # 194 °F is exactly 90 °C.
    page.locator('.gpu-temp0').evaluate("el=>el.innerHTML='196 °F'")
    state('.gpu-temp0','critical')
    page.locator('#temp').evaluate('e=>e.outerHTML=e.outerHTML')
    expect(reading('#temp')).to_have_count(2)
    page.evaluate("document.documentElement.dataset.crimsonCoreLinkgpu='false'")
    expect(reading('.gpu-temp0')).to_have_count(0)
    state('#cpu-temp0','normal')
    page.evaluate("document.documentElement.dataset.crimsonCoreLinkgpu='true'")
    state('.gpu-temp0','critical')
    # DashStats rounds to whole Celsius first, even when displaying Fahrenheit.
    file.write_text(json.dumps(config | dict(tempLimits='custom', cpuWarn=70, cpuCrit=81)))
    install(page, origin, '/Dashboard', DASH + '<span id="cpu-temp">178 °F</span>')
    for degrees, status in [(70,'normal'), (71,'warning'), (81,'warning'), (82,'critical')]:
        for unit, value in [('C',degrees), ('F',round(degrees*9/5)+32)]:
            page.locator('#cpu-temp0').evaluate('(el,v)=>el.textContent=v', f'{value} °{unit}')
            state('#cpu-temp0',status)
            color = reading('#cpu-temp0').evaluate('el=>getComputedStyle(el).color')
            if unit == 'C':
                reference = color
            else:
                assert color == reference, (value, color, reference)
    # The system temperature plugin is independent of the indexed core sensors.
    state('#cpu-temp','critical')
    page.locator('#cpu-temp').evaluate("el=>el.textContent='177.9 °F'")
    state('#cpu-temp','critical')
    # update_2 adds a second, nested member health light for Btrfs and ZFS.
    # It can be grey even when the drive is active and over our custom limit.
    file.write_text(json.dumps(config | dict(tempLimits='custom', hddWarn=29, hddCrit=34, capEnabled=False)))
    install(page, origin, '/Dashboard', """<table class="dashboard"><tbody id="pool_list0">
      <tr class="updated"><td><span class="w26"><a href="?name=pool">Pool</a></span>
      <span class="w18"><i class="orb green-orb"></i>active<br><span><i class="orb grey-orb"></i>UNKNOWN</span></span>
      <span id="member" class="w18"><span class="green-text">35 °C</span></span>
      <span class="w18">SMART</span><span class="w18">-</span></td></tr></tbody></table>""")
    state('#member','critical')
    lights = page.locator('#pool_list0 .orb')
    lights.last.evaluate("el=>el.className='orb green-orb'")
    state('#member','critical')
    lights.first.evaluate("el=>el.className='orb grey-orb'")
    state('#member','idle')
    page.locator('#member > span').evaluate("el=>el.className='orange-text'")
    state('#member','warning')
    page.locator('#member > span').evaluate("el=>el.className='red-text'")
    state('#member','critical')
    file.write_text(json.dumps(config | dict(integration=False, scheme='light')))
    install(page, origin, '/Dashboard', DASH)
    state('#cpu-temp0','normal')
    expect(reading('.gpu-temp0')).to_have_count(0)
    expect(reading('#mb-temp')).to_have_count(0)
    assert reading('#cpu-temp0').evaluate('''el=>{
        const s=getComputedStyle(el);
        return s.color===s.getPropertyValue('--cc-tl').replaceAll(',',', ');
    }''')
    install(page,origin,'/Main',MAIN)
    state('#disk','normal')
    expect(reading('#ud')).to_have_count(0)
    for off in [dict(tempEnabled=False),dict(tempStyle='native')]:
        file.write_text(json.dumps(config | off))
        install(page, origin, '/Main', MAIN)
        expect(page.locator(NUMBER)).to_have_count(0)
        file.write_text(json.dumps(config | off | dict(capEnabled=False)))
        install(page, origin, '/Main', MAIN)
        expect(page.locator('script[data-thermal],link[href*="temperatures.css"],'+NUMBER)).to_have_count(0)
    file.write_text(json.dumps(config))
    page.goto(origin+SETTINGS)
    expect(page.locator('script[src*="temperatures.js"]')).to_have_count(0)
    open_section(page,'colors')
    preview = reading('#cc-temp-preview')
    expect(preview).to_have_count(7)
    assert len(set(preview.evaluate_all('els=>els.map(e=>getComputedStyle(e).color)'))) == 7
    def aligned():
        edges = page.locator('#cc-temps select').evaluate_all('els=>els.map(e=>e.getBoundingClientRect().right)')
        assert max(edges)-min(edges)<1,edges
    aligned()
    for sensor, critical in [('cpu',91),('gpu',91),('board',71),('ssd',71),('hdd',57)]:
        page.select_option('#cc-temp-sensor',sensor)
        expect(preview.last).to_contain_text(str(critical))
        expect(preview.last).to_have_attribute('data-cc-temperature','critical')
    for style in ['native','status','accent','spectrum']:
        page.select_option('[name=tempStyle]',style)
        expect(preview).to_have_count(0 if style=='native' else 7)
    page.select_option('[name=tempLimits]','custom')
    page.locator('[name=tempBlend]').evaluate('el=>el.click()')
    page.select_option('[name=tempStyle]','status')
    expect(page.locator('.cc-row:has([name=tempBlend])')).to_be_hidden()
    page.select_option('[name=tempStyle]','spectrum')
    aligned()
    for name,value in [('hddWarn','29'),('hddCrit','34'),('ssdWarn','40')]:
        el = page.locator('[name='+name+']')
        el.fill(value)
        el.press('Tab')
    for name in ['tempMute','tempGlow','tempBold']:
        page.locator('[name='+name+']').evaluate('el=>el.click()')
    submit(page, 'save')
    saved = json.loads(file.read_text())
    assert saved['tempLimits']=='custom' and saved['hddCrit']==34 and not saved['tempBold']
    install(page,origin,'/Main',MAIN)
    state('#disk','warning')
    state('#pool','warning')
    state('#open','normal')
    expect(reading('#disk')).to_have_css('text-shadow','none')
    expect(reading('#disk')).not_to_have_class(re.compile(r'\bcc-temp-mute\b'))
    page.goto((ROOT/'Crimson-Core-Preview.html').as_uri()+'#settings')
    open_section(page,'colors')
    expect(preview).to_have_count(7)
    page.set_viewport_size(dict(width=360,height=820))
    page.select_option('[name=tempLimits]','custom')
    aligned()
    assert page.locator('#cc-temps').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
    assert not errors,errors
    page.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for engine in ['chromium','firefox','webkit']:
            with host() as (origin,tmp):
                browser = getattr(pw,engine).launch()
                try:
                    run(browser, origin, tmp)
                    print('PASS',engine,'temperature display, units, limits, live replacement, controls and native fallback')
                finally:
                    browser.close()
