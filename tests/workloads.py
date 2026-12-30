"""Browser workload sample, independent of a production server or real array."""
import argparse
import json
import sys
from statistics import median
import time

from playwright.sync_api import sync_playwright
from browser import host, open_section, ROOT, SETTINGS
from profiles_ui import seed
from bench_assets import check_seasons, inventory

sys.path.insert(0, str(ROOT / "scripts"))
import build


# Plugin resource timing for the uncompressed loopback fixture. Transfer includes
# response overhead, CSS and JS use decoded bytes. DOM counts include SVG clones.
BUDGETS = {
    '/Dashboard': dict(transfer=180224, css=81920, js=65536, nodes=2600, listeners=40),
    '/Apps': dict(transfer=212992, css=114688, js=65536, nodes=2600, listeners=40),
    SETTINGS: dict(transfer=303104, css=139264, js=122880, nodes=8500, listeners=380),
}


def metrics(client):
    return {m['name']: m['value'] for m in client.send('Performance.getMetrics')['metrics']}


def retained(page, client):
    # Drop replaced shadow trees and allow pending paint/observer tasks to
    # finish before measuring retained nodes and post-GC JavaScript heap.
    page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
    client.send('HeapProfiler.collectGarbage')
    client.send('HeapProfiler.collectGarbage')
    counters = client.send('Memory.getDOMCounters')
    return dict(nodes=counters['nodes'], listeners=counters['jsEventListeners'],
                documents=counters['documents'], heap=int(metrics(client)['JSHeapUsedSize']))


def stable(label, snapshots):
    # Exclude the first pass for cache fill and delayed navigation cleanup.
    first, final = snapshots[1], snapshots[-1]
    for key, allowance in dict(nodes=120, listeners=3, documents=1, heap=384*1024).items():
        assert final[key] <= first[key] + allowance, (label, key, snapshots)
    print(label, 'post-GC deltas', {k: final[k]-v for k,v in first.items()})


def exercise(browser, origin, tmp, cycles):
    file, cfg = seed(tmp)
    names, dates = inventory()
    page = browser.new_page(viewport=dict(width=1440,height=900), reduced_motion='no-preference')
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    client = page.context.new_cdp_session(page)
    client.send('Performance.enable')
    client.send('Network.enable')
    client.send('Network.setCacheDisabled', dict(cacheDisabled=True))
    snapshots = {key: [] for key in BUDGETS}
    for _ in range(cycles):
        for route, limits in BUDGETS.items():
            page.goto(origin+route)
            page.locator('#header .crimson-core-live').wait_for(state='attached')
            sample = retained(page, client)
            sizes = page.evaluate("""() => {
              const out={transfer:0,css:0,js:0};
              for (const entry of performance.getEntriesByType('resource')) {
                const path=new URL(entry.name).pathname;
                if (!path.startsWith('/plugins/crimson-core/')) continue;
                out.transfer+=entry.transferSize;
                if (path.endsWith('.css')) out.css+=entry.decodedBodySize;
                if (path.endsWith('.js')) out.js+=entry.decodedBodySize;
              }
              return out;
            }""")
            sample.update(sizes)
            for key, limit in limits.items():
                assert 0 < sample[key] <= limit, (route,key,sample,limit)
            snapshots[route].append(sample)
    for route, series in snapshots.items():
        print(route,'peaks', {key:max(s[key] for s in series) for key in series[0]})
        stable(route, series)

    open_section(page,'profiles')
    presets = page.locator('[data-preset]').all()
    assert len(presets) == 10
    profiles = []
    for _ in range(cycles):
        for button in presets:
            button.click()
        # Locator.wait_for avoids pinning an ElementHandle to every replaced
        # shadow tree, which would distort the retained DOM measurements.
        page.locator('#header [data-scene=horizon]').wait_for()
        profiles.append(retained(page,client))
    stable('Profile switches', profiles)
    page.locator('button[type=reset]').click()
    assert json.loads(file.read_text()) == cfg

    page.goto(origin+'/Dashboard')
    scenes = []
    costs = {}
    for i in range(cycles):
        for name in names:
            page.evaluate('id=>document.documentElement.dataset.crimsonCoreArt=id', name)
            page.wait_for_function("id=>document.querySelector('#header .crimson-core-live')?.dataset.scene===id", arg=name)
            if not i:
                anim = page.evaluate("document.querySelector('#header .crimson-core-live').shadowRoot.getAnimations().length")
                count = retained(page,client)['nodes']
                assert 0 < anim <= 40 and count <= BUDGETS['/Dashboard']['nodes'], (name,anim,count)
                costs[name] = count
        # Compare the same native banner between cycles. No SVG or animated
        # shadow tree should stay attached after leaving the built-in artwork.
        page.evaluate("document.documentElement.dataset.crimsonCoreArt='none'")
        page.locator('#header .crimson-core-live').wait_for(state='detached')
        scenes.append(retained(page,client))
    stable('Header switches', scenes)
    print('Header nodes', costs)
    loads = page.evaluate("""performance.getEntriesByType('resource').filter(
      e=>e.initiatorType==='fetch' && e.name.endsWith('.svg')).map(e=>[e.name,e.decodedBodySize])""")
    assert len(dict(loads)) == len(loads) == 21, loads
    sizes = dict(loads).values()
    assert 0 < min(sizes) and max(sizes) <= 16384 and sum(sizes) <= 160*1024, loads
    print('Header SVG fetch bytes, all unique layers', sum(sizes))

    page.goto(origin+'/Apps')
    catalogs = []
    for _ in range(cycles):
        page.evaluate("""() => {
          const list=document.createElement('div');
          list.className='ca_templatesDisplay';
          list.innerHTML=('<div class="ca_holder"><div class="cardFlagStack"><div class="installedCardBackground">' +
             '<span class="installedCardText">Running</span></div></div>' +
             '<div class="ca_bottomLine"><div class="caButton infoButton">Details</div>' +
             '<div class="caButton infoButtonAction isInstalled">Manage</div><span class="appDocker"></span></div>' +
             '<div class="ca_appPopup"><div class="ca_iconArea"></div><div class="ca_applicationName">Sample</div>' +
             '<div class="ca_author">Repository</div></div>' +
             '<div class="cardDescription"><div class="cardDesc">Application summary.</div></div></div>').repeat(300);
          list.style.cssText='display:grid;grid-template-columns:repeat(3,36rem);grid-auto-rows:24rem';
          document.querySelector('.content').append(list);
        }""")
        page.wait_for_function("document.querySelectorAll('[data-cc-status=running]').length===300")
        page.evaluate("document.querySelector('.ca_templatesDisplay').remove()")
        catalogs.append(retained(page,client))
    stable('300-card catalog replacements', catalogs)
    check_seasons(page,origin,file,cfg,dates)
    assert not errors, errors
    page.close()


def collect(browser, origin, tmp):
    file, cfg = seed(tmp)
    context=browser.new_context(viewport=dict(width=1440,height=900))
    p=context.new_page()
    client=context.new_cdp_session(p)
    client.send('Performance.enable')
    p.add_init_script("""window.longTasks=[];
      new PerformanceObserver(list=>window.longTasks.push(...list.getEntries().map(e=>e.duration)))
        .observe({type:'longtask',buffered:true});
      new MutationObserver(function(_,observer){
        if (!document.body) return;
        observer.disconnect();
        window.firstTheme=document.documentElement.dataset.crimsonCore;
      }).observe(document,{childList:true,subtree:true})""")
    times=[]
    for _ in range(5):
        p.goto(origin+'/Dashboard')
        p.wait_for_selector('#header .crimson-core-live',state='attached')
        times.append(p.evaluate("""async()=>{
          await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
          return {theme:firstTheme,load:performance.getEntriesByType('navigation')[0].loadEventEnd,
            paint:performance.getEntriesByName('first-contentful-paint')[0]?.startTime,
            js:performance.getEntriesByType('resource').filter(r=>r.initiatorType==='script').reduce((n,r)=>n+r.decodedBodySize,0),
            transfer:performance.getEntriesByType('resource').filter(r=>r.name.includes('/crimson-core/')).reduce((n,r)=>n+r.transferSize,0),
            longest:Math.max(0,...longTasks)};}"""))
    assert all(t['theme']=='crimson' for t in times),times
    samples=[]
    for _ in range(4):
        count=p.evaluate("""() => {
          const table=document.createElement('table');table.id='docker_containers';
          const row='<tr><td>Sample</td><td><div class="usage-bar"><span style="width:31%"></span></div></td><td>Running</td></tr>';
          table.innerHTML='<tbody>'+row.repeat(500)+'</tbody>';
          document.querySelector('.content').append(table);
          const count=table.rows.length;table.offsetHeight;
          table.remove();return count;}""")
        assert count==500
        client.send('HeapProfiler.collectGarbage')
        samples.append(client.send('Memory.getDOMCounters'))
    assert samples[-1]['nodes']-samples[1]['nodes']<100, samples
    assert samples[-1]['jsEventListeners']-samples[1]['jsEventListeners']<10, samples
    frames=p.evaluate("""async()=>{const a=[];for(let i=0;i<24;i++) a.push(await new Promise(requestAnimationFrame));
      return a.slice(1).map((v,i)=>v-a[i]);}""")
    before=metrics(client)
    start=time.monotonic()
    p.wait_for_timeout(750)
    after=metrics(client)
    idle=(after['TaskDuration']-before['TaskDuration'])/(time.monotonic()-start)
    second=context.new_page()
    second.goto(origin+SETTINGS)
    open_section(second,'typography')
    p.bring_to_front()
    assert second.evaluate("document.querySelector('[name=font]').value")=='mono'
    second.bring_to_front()
    open_section(second,'effects')
    second.get_by_text('Artwork and effects',exact=True).click()
    second.locator('[name=brightness]').wait_for(state='visible')
    edits=second.evaluate("""async()=>{const field=document.querySelector('[name=brightness]'),elapsed=[];
      for(let i=0;i<20;i++){
        const t=performance.now();
        field.value=65+i; field.dispatchEvent(new Event('input',{bubbles:true}));
        await new Promise(requestAnimationFrame);
        elapsed.push(performance.now()-t);
      }return elapsed;}""")
    assert json.loads(file.read_text())==cfg
    context.close()
    return {'cold':times[0], 'repeatLoadMs':median(t['load'] for t in times[1:]),
            'frameMedianMs':median(frames),'frameMaxMs':max(frames),'editFrameMedianMs':median(edits),
            'taskTimeFraction':round(idle,4),'nodes':[s['nodes'] for s in samples],
            'listeners':[s['jsEventListeners'] for s in samples]}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--gpu',action='store_true',help='Let Chromium choose its graphics backend')
    parser.add_argument('--cycles',type=int,default=4,help='Repetitions per workload (minimum 4)')
    args=parser.parse_args()
    if args.cycles<4:
        parser.error('--cycles must be at least 4')
    with sync_playwright() as pw, host() as (origin,tmp):
        # Include the installer-generated build identity when testing a source checkout.
        (tmp/'plugins/crimson-core/release.json').write_bytes(build.release_info(ROOT, 'dev'))
        browser=pw.chromium.launch(args=[] if args.gpu else ['--disable-gpu'])
        try:
            print('Dashboard and settings workload',json.dumps(collect(browser,origin,tmp)))
            exercise(browser,origin,tmp,args.cycles)
        finally:
            browser.close()
