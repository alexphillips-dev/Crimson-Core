"""Real meter shapes from Unraid device_list, update_2 and Unassigned Devices."""
import json
import re
from playwright.sync_api import expect, sync_playwright
from browser import ROOT, SETTINGS, host, open_section, submit
from profiles_ui import seed
from temperatures import install


def meter(pct, amount, level='', ud=False):
    style = ('margin:0;' if ud else '') + f'width:{pct}%'
    return (f'<td><div class="usage-disk"><span style="{style}" class="{level}"></span>'
            f'<span>{amount}</span></div></td>')


def pair(pct, used, free, level='', ud=False):
    return meter(pct, used, level, ud) + meter(100-pct, free, level, ud)


def disk(slot, usage):
    return f"""<tr id="{slot}"><td><a href="/Main/Device?name={slot}">{slot}</a></td>
      <td class="desc">Disk</td><td>2 W / 31 °C</td>
      <td><span class="diskio">0</span></td><td><span class="diskio">1</span></td>
      <td>0</td><td>xfs</td><td>10 TB</td>{usage}</tr>"""


def devices(body, rows):
    headings = ('Device','Identification','Temp','Reads','Writes','Errors','FS','Size','Used','Free')
    head = ''.join(f'<td>{h}</td>' for h in headings)
    return (f'<div class="TableContainer"><table class="unraid disk_status"><thead><tr>{head}</tr></thead>'
            f'<tbody id="{body}">{rows}</tbody></table></div>')


# No color class is a valid native display choice. It lets us distinguish per-slot
# policy from a global fallback even when no native severity class is present.
ARRAY = (disk('disk1', pair(83, '8.3 TB', '1.7 TB')) +
         disk('disk2', pair(99, '9.9 TB', '100 GB')) +
         disk('disk3', '<td>3 TB</td><td>7 TB</td>') +
         disk('disk4', meter(25, '2.5 TB', 'greenbar') + '<td>7.5 TB</td>') +
         '<tr class="tr_last"><td></td><td>Total</td><td>31 °C</td><td>0</td><td>0</td>'
         '<td>0</td><td></td><td>40 TB</td>' + pair(59.25, '23.7 TB', '16.3 TB', 'greenbar') + '</tr>')
POOL = ('<tr class="pool_header"><td></td><td class="desc">Cache</td><td colspan="4"></td>'
        '<td>btrfs</td><td>1 TB</td>' + pair(92, '920 GB', '80 GB', 'redbar') + '</tr>')
UD = ("""<div id="usb_devices_list"><table><tbody id="disk-table-body">
      <tr class="toggle-disk"><td><a href="/Main/New?name=dev1">Dev 1</a></td><td>Drive</td>
      <td class="mount"><button>Unmount</button></td><td>26 °C</td><td>0</td><td>1</td><td></td>
      <td>xfs</td><td>100 GB</td>""" + pair(20, '20 GB', '80 GB', 'greenbar', True) +
      '</tr></tbody></table></div>')
MAIN = (devices('array_devices', ARRAY) + devices('pool_device0', POOL) +
        devices('boot_device', disk('flash', pair(25, '2.5 TB', '7.5 TB', 'greenbar'))) +
        devices('third_party', disk('foreign', pair(25, '2.5 TB', '7.5 TB'))) + UD)
DASH = """<table class="dashboard"><tbody id="array_list">
  <tr class="updated"><td><span class="w26"><a href="/Dashboard/Main/Settings/Device?name=disk1">Disk 1</a></span>
  <span class="w18">OK</span><span class="w18"><span class="green-text">32 °C</span></span>
  <span class="w18">SMART</span><span class="w18"><span class="load">83%</span>
  <div class="usage-disk sys"><span style="width:83%" class="orangebar"></span><span></span></div></span></td></tr>
  <tr class="updated"><td><span class="w18"><span class="load">-</span>
  <div class="usage-disk sys none"><span></span></div></span></td></tr></tbody>
  <tbody id="cores"><tr><td><div class="usage-disk sys"><span style="width:50%"></span>
  <span></span></div></td></tr></tbody></table>"""


def run(browser, origin, tmp):
    file, config = seed(tmp)
    (tmp/'temperature-drives.json').write_text(json.dumps([
        dict(name='disk1', warning=83, critical=95, serial='PRIVATE_SERIAL'),
        dict(name='disk2', warning=0, critical=0)]))
    page = browser.new_page(viewport=dict(width=1440, height=950))
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def main(**prefs):
        file.write_text(json.dumps(config | prefs))
        install(page, origin, '/Main', MAIN)

    def check(row, level, style='slim', count=2):
        expect(page.locator(f'{row} .usage-disk[data-cc-cap="{style}"][data-cc-level="{level}"]')).to_have_count(count)

    main()
    check('#disk1', 'warning')
    check('#disk2', 'normal')
    check('#disk4', 'normal', count=1)
    check('.tr_last', 'normal')
    check('.pool_header', 'critical')
    check('#flash', 'normal')
    check('.toggle-disk', 'normal')
    expect(page.locator('#disk3 .usage-disk,#foreign [data-cc-cap],[data-cc-pct]')).to_have_count(0)
    expect(page.locator('#disk3 td:last-child')).to_have_text('7 TB')
    expect(page.locator('#disk1 [data-cc-temperature]')).to_have_text('31 °C')
    meters = page.locator('#disk1 .usage-disk')
    expect(meters.first).to_have_attribute('title', re.compile('83%'))
    expect(meters.last).to_have_attribute('data-cc-mark', re.compile(r'\btint\b'))
    expect(meters.first.locator('.cc-cap-unit')).to_have_text('TB')
    for mark in ('bold', 'glow'):
        expect(page.locator(f'.pool_header [data-cc-mark~="{mark}"]')).to_have_count(1)
    assert 'PRIVATE_SERIAL' not in page.locator('script[data-thermal]').get_attribute('data-thermal')
    assert meters.evaluate_all('ms=>ms.map(m=>m.firstElementChild.style.width)') == ['83%','17%']
    assert meters.all_text_contents() == ['8.3 TB','1.7 TB']
    # Fixed width desktop columns and the native horizontal scroll container on phones.
    page.add_style_tag(content="""
      .TableContainer { overflow-x:auto }
      table.disk_status { table-layout:fixed; width:100%; min-width:1000px }
      table.disk_status td { overflow:hidden; white-space:nowrap }
    """)
    for width in (1440, 360):
        page.set_viewport_size(dict(width=width, height=850))
        assert meters.evaluate_all("""ms=>ms.every(m=>{
          const cell=m.closest('td').getBoundingClientRect(), r=document.createRange();
          r.selectNodeContents(m.lastElementChild);
          const value=r.getBoundingClientRect();
          return value.width>0 && value.left>=cell.left-1 && value.right<=cell.right+1;
        })"""), width
    page.set_viewport_size(dict(width=1440, height=950))
    if browser.browser_type.name == 'chromium':
        page.emulate_media(forced_colors='active')
        expect(page.locator('[data-cc-cap],.cc-cap-unit')).to_have_count(0)
        page.emulate_media(forced_colors='none')
        check('#disk1', 'warning')
    # Partial updates to an existing meter must not wait for a row refresh.
    page.locator('#disk1').evaluate("""r=>{
        const bars = r.querySelectorAll('.usage-disk');
        bars[0].firstElementChild.style.width='96%';
        bars[1].firstElementChild.style.width='4%';
        bars[0].lastElementChild.textContent='9.6 TB';
        bars[1].lastElementChild.textContent='400 GB';
    }""")
    check('#disk1','critical')
    expect(meters.last).to_have_attribute('title',re.compile('400 GB'))
    assert page.locator('#disk1').evaluate("""async row=>{
        const unit=row.querySelector('.cc-cap-unit');
        for(let n=0;n<100;n++) row.querySelector('.diskio').textContent=n;
        await new Promise(requestAnimationFrame);
        return unit.isConnected;
    }""")
    # Unraid replaces rows as the device list changes. Only the replacement should be marked.
    page.locator('#disk1').evaluate('(row,html)=>row.outerHTML=html', disk('disk1', pair(95, '9.5 TB', '500 GB')))
    check('#disk1', 'critical')
    expect(meters.last).to_have_text('500 GB')
    expect(meters.last).to_have_attribute('title', re.compile('95%'))
    page.evaluate("document.documentElement.removeAttribute('data-crimson-core')")
    expect(page.locator('[data-cc-cap],[data-cc-level],[data-cc-pct],.usage-disk[title]')).to_have_count(0)
    assert meters.all_text_contents() == ['9.5 TB','500 GB']
    assert meters.last.evaluate('m=>m.firstElementChild.style.width') == '5%'

    install(page, origin, '/Dashboard', DASH)
    check('#array_list', 'warning', count=1)
    expect(page.locator('#cores [data-cc-cap],.none[data-cc-cap]')).to_have_count(0)
    expect(page.locator('#array_list .load').first).to_have_text('83%')
    expect(page.locator('#array_list [data-cc-temperature]')).to_have_text('32 °C')
    expect(page.locator('#array_list .load').first).to_have_attribute('title',re.compile('83%'))
    page.evaluate("document.documentElement.removeAttribute('data-crimson-core')")
    expect(page.locator('#array_list [title],#array_list [data-cc-load]')).to_have_count(0)
    main(tempEnabled=False, capPercent=True, capAbsolute=True, capGB=85, scheme='light')
    expect(page.locator('[data-cc-temperature]')).to_have_count(0)
    check('#disk1', 'warning')
    check('.toggle-disk', 'warning')  # 80 GB free on a 100 GB device.
    expect(meters.first).to_have_attribute('data-cc-pct','83%')
    expect(meters.last).to_have_attribute('data-cc-pct','17%')
    # my_scale() omits the byte unit with Number scaling disabled.
    display = tmp/'banner-colors.json'
    for scale, number, label, expected in [
        ('-1','.,','80 GB','warning'), ('-1','.,','80,000,000,000','normal'),
        ('0','.,','80,000,000,000','warning'), (0,',.','80.000.000.000','warning'),
        ('0',', ','85 000 000 000','warning'), ('0','.','85000000001','normal'),
        ('0','.,','80,00','normal'), ('0','.,','80.000','normal'), ('0','.,','80 units','normal')
    ]:
        display.write_text(json.dumps(dict(scale=scale, number=number)))
        install(page, origin, '/Main', devices('array_devices', disk('disk1', pair(20, '20 GB', label, 'greenbar'))))
        check('#disk1', expected)
        expect(meters.last).to_have_text(label)
        if expected == 'warning':
            expect(meters.last).to_have_attribute('title', re.compile('≤ 85 GB'))
    display.unlink()
    main(integration=False, capUsed=False, capTint=False)
    check('#disk1', 'warning')
    expect(page.locator('.toggle-disk [data-cc-cap]')).to_have_count(0)
    expect(page.locator('#disk1 [data-cc-mark~="bar"]')).to_have_count(1)
    expect(page.locator('#disk1 [data-cc-mark~="tint"]')).to_have_count(0)
    for prefs in [dict(capEnabled=False), dict(capStyle='native')]:
        main(**prefs)
        expect(page.locator('#disk1 [data-cc-temperature]')).to_have_count(1)
        expect(page.locator('[data-cc-cap],[data-cc-level],[data-cc-pct],.usage-disk[title]')).to_have_count(0)
        assert meters.all_text_contents() == ['8.3 TB','1.7 TB']

    file.write_text(json.dumps(config))
    page.goto(origin + SETTINGS)
    open_section(page, 'colors')
    preview = page.locator('#cc-cap-preview .usage-disk[data-cc-cap]')
    expect(preview.first).to_be_visible()
    page.locator('[name=capAbsolute]').evaluate('el=>el.click()')
    expect(preview.first).to_have_attribute('data-cc-level','warning')
    page.locator('[name=capAbsolute]').evaluate('el=>el.click()')
    expect(preview.first).to_have_attribute('data-cc-level','normal')
    for style in ('native','numbers','minimal','gradient','slim'):
        page.select_option('[name=capStyle]', style)
        if style == 'native':
            expect(preview).to_have_count(0)
        else:
            expect(preview.first).to_have_attribute('data-cc-cap', style)
    for color in ('status','accent','spectrum'):
        page.select_option('[name=capColor]', color)
        expect(preview.first).to_be_visible()
    page.select_option('[name=capLimits]', 'custom')
    for name, val in [('capWarn','65'), ('capCrit','83')]:
        field = page.locator(f'[name={name}]')
        field.fill(val)
        field.press('Tab')
    for name in ('capBlend','capTips','capMute','capBold','capGlow','capPercent'):
        page.locator(f'[name={name}]').evaluate('el=>el.click()')
    submit(page, 'save')
    saved = json.loads(file.read_text())
    assert saved['capLimits']=='custom' and saved['capWarn']==65 and saved['capCrit']==83
    assert saved['capPercent'] and not any(saved[k] for k in ('capTips','capMute','capBold','capGlow','capBlend'))
    install(page, origin, '/Main', MAIN)
    check('#disk1', 'critical')
    expect(page.locator('.usage-disk[title]')).to_have_count(0)
    expect(page.locator('.cc-cap-unit,[data-cc-mark~="glow"],[data-cc-mark~="bold"]')).to_have_count(0)
    expect(meters.first).to_have_attribute('data-cc-pct','83%')

    page.goto((ROOT/'Crimson-Core-Preview.html').as_uri()+'#settings')
    open_section(page, 'colors')
    expect(preview.first).to_be_visible()
    page.set_viewport_size(dict(width=360,height=820))
    page.select_option('[name=capLimits]','custom')
    assert page.locator('#cc-capacity').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
    page.select_option('[name=capStyle]','gradient')
    expect(preview.first).to_have_attribute('data-cc-cap','gradient')
    expect(page.locator('#array_devices .usage-disk').first).to_have_attribute('data-cc-cap','gradient')
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for engine in ('chromium','firefox','webkit'):
            with host() as (origin,tmp):
                browser = getattr(pw,engine).launch()
                try:
                    run(browser, origin, tmp)
                    print('PASS', engine, 'Used and Free, policy, updates, native fallback, controls and preview')
                finally:
                    browser.close()
