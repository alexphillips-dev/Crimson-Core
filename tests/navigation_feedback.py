"""Hold native menu requests to observe the old document during actual navigation."""
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

SRC = Path(__file__).resolve().parents[1] / 'src'
HOST = """<!doctype html><html data-crimson-core="crimson"><body>
<div id="menu"><div class="nav-tile">
 <div class="nav-item"><a href="/Docker">Docker</a></div>
 <div class="nav-item"><a href="/VMs">VMs</a></div>
 <div class="nav-item"><a href="#here">Same page</a></div>
 <div class="nav-item"><a href="/Cancel" onclick="return false">Cancelled</a></div>
 <div class="nav-item"><a href="data:text/plain,fixture" download>Download</a></div>
 <div class="nav-item"><a href="/Tools" target="_blank">Tools</a></div>
</div>
<div class="nav-tile right"><div class="nav-item util"><a href="/Utility">Utility</a></div></div>
</div></body></html>"""


def check(browser, script):
    page = browser.new_page(viewport=dict(width=375, height=640), reduced_motion='reduce')
    page.set_default_timeout(4000)
    pending, errors = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def handle(route):
        if route.request.url.endswith(('/Docker','/VMs')):
            pending.append(route)
        else:
            route.fulfill(body=HOST, content_type='text/html')

    page.context.route('**/*', handle)
    try:
        page.goto('http://127.0.0.1/Dashboard')
        for sheet in ('tokens.css', 'theme.css'):
            page.add_style_tag(path=SRC / sheet)
        page.add_script_tag(content=script)
        status = page.locator('#cc-opening')
        page.get_by_text('Cancelled').click()
        page.get_by_text('Same page').click()
        with page.expect_popup() as popup:
            page.get_by_text('Tools').click()
        popup.value.close()
        page.bring_to_front()
        with page.expect_download():
            page.get_by_text('Download').click()
        page.wait_for_timeout(330)
        assert not pending and status.count() == 0

        # A pending request may block external DOM reads. Sample the source
        # document directly and signal completion through its console.
        page.evaluate("""() => {
          window.trace = [];
          navigation.addEventListener('navigate', e => {
            if (!e.sourceElement) return;
            const docker = e.sourceElement.pathname === '/Docker';
            setTimeout(() => trace.push(!!document.getElementById('cc-opening')), 45);
            setTimeout(() => {
              const el = document.getElementById('cc-opening');
              if (el) trace.push(el.textContent, el.role, getComputedStyle(el).pointerEvents,
                                 el.getAnimations().length, document.activeElement.pathname);
              if (docker) {
                // WebKit may omit abort on window.stop(), so also cover Escape.
                window.stop();
                if (!e.signal.aborted) window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}));
              }
              else window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));
              setTimeout(()=>console.log('result',JSON.stringify(trace),!!document.getElementById('cc-opening')),50);
            }, 430);
          });
        }""")
        page.locator('a[href="/Docker"]').focus()
        result = lambda msg: msg.text.startswith('result ')
        with page.expect_console_message(predicate=result) as observed:
            page.keyboard.press('Enter')
        assert 'false,"Opening Docker…","status","none",0,"/Docker"' in observed.value.text, observed.value.text
        assert observed.value.text.endswith('false'), observed.value.text
        pending[0].abort()
        with page.expect_console_message(predicate=result) as observed:
            page.evaluate("document.querySelector('a[href=\"/VMs\"]').click()")
        assert 'false,"Opening VMs…","status","none",0,' in observed.value.text, observed.value.text
        assert observed.value.text.endswith('false'), observed.value.text
        assert len(pending) == 2
        pending.pop().fulfill(body=HOST, content_type='text/html')
        page.wait_for_url('**/VMs')
        page.go_back()
        expect(status).to_have_count(0)
        assert not errors,errors
    finally:
        page.context.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for engine in [pw.chromium, pw.firefox, pw.webkit]:
            browser = engine.launch()
            try:
                for bundle in ('appearance-base.js', 'appearance.js'):
                    check(browser, (SRC / bundle).read_text(encoding='utf8'))
                print('PASS',engine.name,'delayed task feedback, cancellation, tab and history isolation')
            finally:
                browser.close()
