"""Optional foreground idle benchmark. Use fresh browser processes and loopback data only."""
import argparse
import json
import subprocess
from statistics import median
import time

from playwright.sync_api import sync_playwright

from browser import host, open_section, SETTINGS
from ca_store import CATALOG, FLAGS
from login_ui import SAMPLE
from profiles_ui import seed
from workloads import metrics, retained


CASES = {
    'native': ('/Dashboard?crimson-core=off', {}),
    'static': ('/Dashboard', dict(animated=False, motion=False, ambient='grid')),
    'dashboard': ('/Dashboard', {}),
    'relay': ('/Dashboard', dict(art='relay', palette='obsidian', ambient='grid')),
    'rain': ('/Dashboard', dict(ambient='rain')),
    'dust': ('/Dashboard', dict(ambient='dust')),
    'apps': ('/Apps', {}),
    'settings': (SETTINGS, {}),
    'login-preview': (SETTINGS, {}),
    'gallery': (SETTINGS, dict(ambient='rain')),
    'login-gallery': (SETTINGS, {}),
    'login': ('/signin.html', {}),
    'login-static': ('/signin.html', dict(loginMotion=False)),
}


def prepare(tmp, config, route):
    if route == '/signin.html':
        # Compile the packaged CSS, with no server login endpoint or credentials.
        css = subprocess.check_output(['php', '-r', r"""
          namespace CrimsonCore;
          require 'src/lib/Login.php';
          echo loginCss(json_decode(stream_get_contents(STDIN),true), new \DateTimeImmutable('2033-01-03'));
        """], input=json.dumps(config), text=True)
        assert '--cc-image:' in css
        (tmp / 'signin.html').write_text('<!doctype html><style>' + css + '</style>' + SAMPLE, encoding='utf-8')


def processes(session):
    return {p['id']: p for p in session.send('SystemInfo.getProcessInfo')['processInfo']}


def measure(page, session, client, seconds):
    # Sample all processes in this isolated browser. CPU percentages use one
    # logical core. GPU *process CPU* does not measure graphics engine usage.
    mem = retained(page, client)
    initial = processes(session)
    t0 = time.monotonic()
    start = metrics(client)
    page.wait_for_timeout(1000 * seconds)
    end = metrics(client)
    elapsed = time.monotonic() - t0
    final = processes(session)
    assert {pid for pid,p in initial.items() if p['type'] in ('GPU','renderer')} <= final.keys()
    cpu = {pid: 100*(p['cpuTime'] - initial[pid]['cpuTime'])/elapsed
           for pid,p in final.items() if pid in initial}
    after = retained(page, client)
    return dict(browserCpu=sum(cpu.values()), gpuProcessCpu=sum(v for k,v in cpu.items() if final[k]['type']=='GPU'),
                rendererBusy=100*(end['TaskDuration']-start['TaskDuration'])/elapsed,
                layouts=(end['LayoutCount']-start['LayoutCount'])/elapsed,
                recalcs=(end['RecalcStyleCount']-start['RecalcStyleCount'])/elapsed,
                heapKiB=after['heap']/1024, heapDeltaKiB=(after['heap']-mem['heap'])/1024,
                nodesDelta=after['nodes']-mem['nodes'], listenerDelta=after['listeners']-mem['listeners'])


def exercise(browser, origin, tmp, cases, repeats, seconds, warmup=1, motion_rate='auto', viewport=(1440, 900)):
    file, config = seed(tmp)
    config['motionRate'] = motion_rate
    config['loginRate'] = motion_rate
    page = browser.new_page(viewport=dict(width=viewport[0], height=viewport[1]), reduced_motion='no-preference')
    page.set_default_timeout(7000)
    # Never let the editor restore the last sample's tab or animated preview.
    page.add_init_script("sessionStorage.clear()")
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    client = page.context.new_cdp_session(page)
    client.send('Performance.enable')
    session = browser.new_browser_cdp_session()
    gpu = session.send('SystemInfo.getInfo')['gpu']
    print(browser.version, gpu['featureStatus']['gpu_compositing'], gpu['auxAttributes'].get('glRenderer'))
    samples = {case: [] for case in cases}
    for i in range(repeats):
        offset = i % len(cases)
        for name in cases[offset:] + cases[:offset]:
            route, changes = CASES[name]
            settings = config | changes
            file.write_text(json.dumps(settings))
            prepare(tmp, settings, route)
            assert page.goto(origin+route).ok
            assert not page.locator('body').inner_text().startswith(('Warning:', 'Fatal error:'))
            if route == '/Apps':
                card = '<div class="ca_holder"><div class="cardFlagStack">' + FLAGS + '</div></div>'
                page.locator('.content').evaluate('(el,html)=>el.innerHTML=html',
                                                CATALOG.replace('ca_templatesDisplay">','ca_templatesDisplay">'+card*100))
                page.wait_for_function("document.querySelectorAll('[data-cc-status=running]').length===100")
            if route == '/signin.html':
                assert page.evaluate("getComputedStyle(document.body,'::before').backgroundImage.includes('data:image')")
            elif name not in ('native','static'):
                page.locator('#header .crimson-core-live').wait_for(state='attached')
            else:
                assert page.locator('html[data-crimson-core]').count() == (name == 'static')
            if route == SETTINGS:
                assert page.locator('#cc-view').input_value() == 'Dashboard'
            if name in ('login-preview', 'gallery', 'login-gallery'):
                login = name.startswith('login-')
                open_section(page, 'login' if login else 'header')
                if login:
                    page.locator('#crimson-core-login-preview[data-scene]').wait_for()
            if name.endswith('gallery'):
                field = 'loginArt' if login else 'art'
                page.locator(f'.cc-row:has([name={field}]) .cc-gallery-button').click()
                page.locator('#cc-gallery canvas').first.wait_for()
            page.wait_for_timeout(1000 * warmup)
            assert page.evaluate("!document.hidden")
            sample = measure(page, session, client, seconds)
            assert page.evaluate("!document.hidden") and not errors, errors
            samples[name].append(sample)
            print('sample', name, json.dumps({k:round(v,2) for k,v in sample.items()}), flush=True)
    page.close()
    print('medians', json.dumps({k:{m:round(median(x[m] for x in rows),2) for m in rows[0]}
                                 for k,rows in samples.items()}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--channel', help='Optional installed Chromium channel, e.g. chrome')
    parser.add_argument('--seconds', type=float, default=5)
    parser.add_argument('--motion-rate', choices=['auto', '15', '30', 'full'], default='auto')
    parser.add_argument('--viewport', nargs=2, type=int, metavar=('WIDTH','HEIGHT'), default=(1440, 900))
    parser.add_argument('--warmup', type=float, default=1,
                        help='Seconds to wait before sampling. Use 65 for the WebGUI or 305 for the default login idle pause.')
    parser.add_argument('--repeats', type=int, default=3)
    parser.add_argument('--cases', nargs='+', choices=CASES, default=list(CASES))
    args = parser.parse_args()
    if not 851 <= args.viewport[0] <= 8192 or not 480 <= args.viewport[1] <= 4320:
        parser.error('Use a desktop viewport between 851 × 480 and 8192 × 4320 for animated headers')
    if not 1 <= args.seconds <= 3600 or not 1 <= args.warmup <= 3600 or args.repeats < 1:
        parser.error('Use 1 to 3600 seconds for measurement and warmup, and at least one repetition')
    with sync_playwright() as pw, host() as (origin,tmp):
        browser = pw.chromium.launch(channel=args.channel)
        try:
            exercise(browser, origin, tmp, args.cases, args.repeats, args.seconds, args.warmup,
                     args.motion_rate, args.viewport)
        finally:
            browser.close()
