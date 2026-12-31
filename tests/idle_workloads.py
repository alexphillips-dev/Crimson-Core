"""Foreground Docker/VM idle regression on the installed loopback theme.

The default run advances the inactivity deadline only. CPU and rendering
samples always use wall time. For an unmodified browser clock on the host,
run python3 -B tests/idle_workloads.py --real-time --channel chrome --seconds 5.
"""
import argparse
import json

from playwright.sync_api import sync_playwright
from browser import host
from idle import measure
from list_benchmark import setup
from profiles_ui import seed


# Document animations exclude the animated SVG inside its shadow tree.
MOTION = """() => {
  const layer = document.querySelector('#header .crimson-core-live');
  const scene = layer?.shadowRoot.getAnimations() || [];
  return {
    visible: !document.hidden,
    scene: layer?.dataset.scene,
    running: [...document.getAnimations(), ...scene].filter(a => a.playState === 'running').length,
    live: scene.filter(a => a.playState === 'running').length,
    paused: document.documentElement.style.getPropertyValue('--crimson-core-play') === 'paused'
  };
}"""


def check(browser, origin, tmp, seconds, real_time):
    file, config = seed(tmp)
    file.write_text(json.dumps(config | dict(art='ghost', ambient='grid', palette='obsidian',
        surface='terminal', motion=False, animated=True, particles=True, motionRate='auto', idleMotion='60')))
    page = browser.new_page(viewport=dict(width=1920, height=911), reduced_motion='no-preference')
    page.set_default_timeout(8000)
    if not real_time:
        page.clock.install()
    session = browser.new_browser_cdp_session()
    client = page.context.new_cdp_session(page)
    client.send('Performance.enable')
    client.send('LayerTree.enable')
    gpu = session.send('SystemInfo.getInfo')['gpu']
    print('GPU process CPU is a CPU metric. Hardware GPU utilization is unmeasured.')
    print('Chromium', browser.version, gpu['featureStatus']['gpu_compositing'], gpu['auxAttributes'].get('glRenderer'))
    errors, paints = [], []
    client.on('LayerTree.layerPainted', lambda event: paints.append(event['layerId']))
    page.on('pageerror', lambda error: errors.append(str(error)))

    def sample(surface, state):
        page.wait_for_timeout(500)
        before = page.evaluate(MOTION)
        # Composited SVG transforms can move without new paint events.
        # Check pixels outside the measurement interval as a separate signal.
        header = page.locator('#header')
        first = header.screenshot()
        paints.clear()
        stats = measure(page, session, client, seconds)
        stats['paints'] = len(paints)
        stats['headerChanged'] = first != header.screenshot()
        after = page.evaluate(MOTION)
        assert before['visible'] and after['visible'] and not errors, (errors, before, after)
        print(surface, state, json.dumps({k:round(v, 2) if isinstance(v, float) else v for k,v in stats.items()}), flush=True)
        assert stats['headerChanged'] == (state == 'active'), (surface, state, stats)
        return before, after, stats

    try:
        for surface in ('Docker', 'VMs'):
            setup(tmp, surface)
            for themed in (False, True):
                assert page.goto(origin + '/' + surface + ('' if themed else '?crimson-core=off')).ok
                page.wait_for_function('window.listReady === true')
                if not themed:
                    assert not page.locator('html[data-crimson-core]').count()
                    sample(surface, 'native')
                    continue
                page.locator('#header .crimson-core-live').wait_for(state='attached')
                before, after, _ = sample(surface, 'active')
                assert before['scene'] == 'ghost' and before['live'] and after['live'], (before, after)
                if real_time:
                    page.wait_for_timeout(61000)
                else:
                    page.clock.fast_forward(61000)
                before, after, stats = sample(surface, 'idle')
                for state in (before, after):
                    assert state['paused'] and state['scene'] == 'ghost' and not state['running'], state
                # Process CPU includes browser background work. Gate repeatable
                # rendering signals to avoid hardware-dependent thresholds.
                assert stats['layouts'] <= 1 and stats['recalcs'] <= 2 and stats['paints'] <= 2, stats
                page.keyboard.press('Shift')
                page.wait_for_function('(' + MOTION + ')().live > 0')
                assert not page.evaluate(MOTION)['paused'] and not errors, errors
    finally:
        session.detach()
        page.close()
    print('PASS  Docker and VM idle rendering, animation pause and wakeup')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--channel', help='Optional installed Chromium channel')
    parser.add_argument('--seconds', type=float, default=1.5)
    parser.add_argument('--real-time', action='store_true', help='Wait through both real 60-second idle timeouts')
    args = parser.parse_args()
    if not 1 <= args.seconds <= 30:
        parser.error('Use 1 to 30 seconds per sample to finish before the active timeout')
    with sync_playwright() as pw, host() as (origin, tmp):
        browser = pw.chromium.launch(channel=args.channel)
        try:
            check(browser, origin, tmp, args.seconds, args.real_time)
        finally:
            browser.close()
