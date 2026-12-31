"""Exercise list feedback and native status styling through the real theme hook."""
from datetime import datetime, timedelta, timezone
import json

from playwright.sync_api import sync_playwright
from browser import host
from profiles_ui import seed


def check(browser, origin, tmp):
    file, cfg = seed(tmp)
    file.write_text(json.dumps(cfg | dict(integration=False, animated=False)))
    page = browser.new_page(reduced_motion='reduce', viewport=dict(width=360, height=680))
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    clock = datetime(2026, 5, 14, tzinfo=timezone.utc)
    page.clock.install(time=clock)
    page.clock.pause_at(clock + timedelta(seconds=1))
    workload = tmp / 'workload.html'
    saved = workload.read_bytes() if workload.is_file() else None
    try:
        for name, table, column, span, prefix in [
            ('Docker', 'docker_list', 'ct-name', 10, 'docker'),
            ('VMs', 'kvm_list', 'vm-name', 8, 'vm')
        ]:
            vm = name == 'VMs'
            shell = f"""<section role="tabpanel"><div class="TableContainer">
              <table><tbody id="{table}"><tr><td colspan="{span}"></td></tr></tbody></table>
              </div><div class="spinner fixed"></div></section>
              <script>window.readyCount=0;addEventListener('crimson-core:list-ready',()=>readyCount++);
              function toggle_id(id){{document.getElementById(id).hidden=!document.getElementById(id).hidden;return false}}</script>"""
            workload.write_text(shell)
            page.goto(origin + '/' + name)
            labels = json.loads(page.locator('#crimson-core-start').get_attribute('data-waits'))
            assert len(set(labels)) == 3 and ('machines' if vm else 'containers') in labels[0]
            rows = page.locator('#' + table)
            notice = page.locator('#cc-list-wait')
            page.clock.run_for(499)
            assert not notice.count()
            page.clock.run_for(1)
            assert notice.get_attribute('role') == 'status' and notice.inner_text() == labels[0]
            assert notice.evaluate("""n=>n.offsetWidth<=innerWidth && getComputedStyle(n).pointerEvents==='none'""")
            assert page.locator('.spinner.fixed').count() == 1 and rows.locator('tr').count() == 1
            page.locator('section[role=tabpanel]').evaluate('e=>e.style.display="none"')
            assert not notice.is_visible()
            page.locator('section[role=tabpanel]').evaluate('e=>e.style.display=""')
            page.clock.run_for(2600)
            assert notice.inner_text() == labels[1] and page.evaluate('readyCount') == 1
            page.clock.fast_forward(7000)
            assert notice.inner_text() == labels[2]
            rows.evaluate("""(list,n)=>list.innerHTML='<tr><td colspan="'+n+
                '" style="text-align:center;padding:12px">Ninguno</td></tr>'""", span)
            assert not notice.count()
            page.clock.fast_forward(30000)
            assert page.evaluate('readyCount') == 1 and not notice.count()

            # A folder placeholder is not completion. Resolve a collapsed
            # result through the plugin's event, without inspecting descendants.
            workload.write_text(shell + '<script>const folderEvents = new EventTarget()</script>')
            page.reload()
            rows.evaluate("""r=>r.innerHTML='<tr class="fv-runtime-loading-row"><td>Wait</td></tr>'""")
            page.clock.run_for(600)
            assert notice.count()
            page.evaluate('type=>folderEvents.dispatchEvent(new Event(type))', prefix + '-post-folders-creation')
            assert not notice.count()
            page.clock.run_for(60)
            assert page.evaluate('readyCount') == 1

            # A provider can move every row synchronously, before the native
            # observer runs. Stop inspecting rows when the pre event takes over.
            page.reload()
            page.clock.run_for(600)
            assert notice.count()
            rows.evaluate("""(r,prefix)=>{
              folderEvents.dispatchEvent(new Event(prefix+'-pre-folders-creation'));
              window.scans=0;
              const row=r.insertRow();
              row.querySelector=()=>{scans++;return null};
              row.remove();
            }""", prefix)
            page.clock.run_for(1100)
            assert not notice.count() and page.evaluate('scans===0 && readyCount===0')
            # No post event. The bounded fallback still releases the list.
            page.clock.run_for(200)
            assert page.evaluate('readyCount===1')

            # During a fast load the creation event may have fired before
            # our deferred script runs, leaving only collapsed folder rows.
            folder = '<tr class="folder"><td class="folder-name"><div class="folder-storage"></div></td></tr>'
            workload.write_text(shell.replace('</tbody>', folder + '</tbody>') +
                                '<script>const folderEvents = new EventTarget()</script>')
            page.reload()
            page.clock.run_for(600)
            assert not notice.count() and page.evaluate('readyCount') == 1

            workload.write_text(shell)
            page.reload()
            link = ('<a href="#" onclick=\'return toggle_id("name-0")\'>Work VM</a>'
                    if vm else '<span class="appname">Database</span>')
            detail = '<tr child-id="0" id="name-0" hidden><td>Disks</td></tr>' if vm else ''
            markup = f"""<tr class="sortable" parent-id="0"><td class="{column}"><span class="outer">
              <span class="inner">{link}<br><i class="fa fa-play started green-text"></i><span class="state">Started</span>
              </span></span></td></tr>{detail}"""
            rows.evaluate('(list,html)=>list.innerHTML=html', markup)
            page.clock.run_for(620)
            assert not notice.count() and page.evaluate('readyCount') == 1
            icon = rows.locator('i')
            for state in ('started', 'paused', 'stopped'):
                icon.evaluate('(n,s)=>n.className="fa "+s', state)
                assert icon.evaluate('n=>getComputedStyle(n).boxShadow!=="none"')
            page.add_style_tag(content='@keyframes spin {to{transform:rotate(360deg)}}.fa-spin{animation:spin 1s infinite}')
            icon.evaluate('n=>n.classList.add("fa-refresh","fa-spin")')
            assert icon.evaluate('n=>getComputedStyle(n).animationName==="none"')
            assert rows.locator('.state').inner_text() == 'Started'
            if vm:
                anchor = rows.locator('.vm-name a')
                arrow = 'a=>getComputedStyle(a,"::before").transform'
                closed = anchor.evaluate(arrow)
                assert closed != 'none' and anchor.get_attribute('aria-expanded') == 'false'
                anchor.evaluate('a=>a.click()')
                assert anchor.evaluate(arrow) != closed and anchor.get_attribute('aria-expanded') == 'true'
                assert anchor.text_content() == 'Work VM'
            rows.locator('tr.sortable').evaluate('r=>r.classList.add("folder")')
            assert icon.evaluate('n=>getComputedStyle(n).boxShadow==="none"')

            # Even a permanently unanswered request has bounded feedback.
            page.reload()
            page.clock.fast_forward(1000)
            assert notice.count()
            page.clock.fast_forward(30000)
            assert not notice.count()
        assert not errors, errors
    finally:
        page.close()
        file.write_text(json.dumps(cfg))
        if saved is None:
            workload.unlink(missing_ok=True)
        else:
            workload.write_bytes(saved)


if __name__ == '__main__':
    with sync_playwright() as pw, host() as (origin, tmp):
        for engine in ('chromium', 'firefox', 'webkit'):
            browser = getattr(pw, engine).launch()
            try:
                check(browser, origin, tmp)
                print('PASS', engine, 'native list feedback, statuses and VM disclosure')
            finally:
                browser.close()
