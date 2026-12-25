"""Browser workload sample, independent of a production server or real array."""
import argparse
import json
from statistics import median
import time

from playwright.sync_api import sync_playwright
from browser import host, open_section, SETTINGS
from profiles_ui import seed


def metrics(client):
    return {m['name']: m['value'] for m in client.send('Performance.getMetrics')['metrics']}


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
    args=parser.parse_args()
    with sync_playwright() as pw, host() as (origin,tmp):
        browser=pw.chromium.launch(args=[] if args.gpu else ['--disable-gpu'])
        try:
            print('Dashboard and settings workload',json.dumps(collect(browser,origin,tmp)))
        finally:
            browser.close()
