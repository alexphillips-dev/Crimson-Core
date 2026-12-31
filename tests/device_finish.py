"""nchan/device_list and parity_list rendering and update contracts."""
from temperatures import seed, install, host
from playwright.sync_api import sync_playwright, expect

ROW = """<tr><td><a class=info><i onclick="window.spun=true" class="fa fa-circle orb green-orb">●</i></a>
<a href="/Main/Device?name=disk1">Disk 1</a></td><td class=desc><span style="font-family:bitstream">disk_model_ID</span> - 8 TB (sdb)</td>
<td>38 °C</td><td><span class=diskio>0,0 KB/s</span><span class=number>1,298</span></td>
<td><span class=diskio>1.2 MB/s</span><span class=number>0</span></td><td>0</td>
<td><a class=info onclick="window.padlock=true"><i class=padlock>▣</i><span>Locked</span></a>xfs</td>
<td>8 TB</td><td>4 TB</td><td>4 TB</td></tr>"""
MAIN = (f'<table class="disk_status unraid"><tbody id=array_devices>{ROW}</tbody></table>'
        f'<table class="disk_status"><tbody id=other>{ROW}</tbody></table>'
        '<form name=arrayOps><table class=array_status><tr><td id=line2>4 TB (50,0 %)</td></tr></table></form>')


def check(browser, origin, tmp):
    seed(tmp)
    page=browser.new_page()
    page.set_default_timeout(4000)
    install(page,origin,'/Main',MAIN)
    row=page.locator('#array_devices tr')
    expect(row.locator('span[data-cc-fs=xfs]')).to_have_text('xfs')
    expect(row.locator('[data-cc-io=zero]')).to_have_count(3)
    expect(row.locator('[data-cc-io=busy]')).to_have_count(2)
    expect(page.locator('#other :is([data-cc-io],[data-cc-fs])')).to_have_count(0)
    row.locator('.orb').click()
    row.locator('.padlock').click()
    assert page.evaluate('window.spun && window.padlock')
    assert page.evaluate("line2.style.getPropertyValue('--cc-parity')==='50%'")
    page.evaluate("""() => {
      line2.textContent='Unknown';
      const row=document.getElementById('array_devices').rows[0];
      row.cells[3].firstChild.firstChild.data='2.5 MB/s';
      row.cells[5].textContent='1';
      row.cells[6].textContent='btrfs';
    }""")
    expect(row.locator('[data-cc-io=error]')).to_have_text('1')
    expect(row.locator('[data-cc-io=busy]')).to_have_count(3)
    expect(row.locator('[data-cc-fs=btrfs]')).to_have_count(1)
    assert page.evaluate("!line2.style.getPropertyValue('--cc-parity')")
    page.emulate_media(forced_colors='active')
    expect(row.locator('[data-cc-io],[data-cc-fs]')).to_have_count(0)
    expect(row.locator('td').nth(6)).to_have_text('btrfs')
    page.emulate_media(forced_colors='none')
    expect(row.locator('[data-cc-fs=btrfs]')).to_have_count(1)
    page.close()


if __name__=='__main__':
    with sync_playwright() as pw, host() as (origin,tmp):
        check(pw.chromium.launch(),origin,tmp)
    print('PASS Main device meters, counter updates, filesystem badges and parity progress')
