"""Real foreground navigation through the opt-in, same-tab comparison."""
import json
from statistics import median
from urllib.parse import urlsplit, parse_qs

from playwright.sync_api import expect, sync_playwright
from browser import host, SETTINGS, open_section, submit
from profiles_ui import seed
from page_timing import report


def setup(tmp, page, delay=40000):
    docker = page == 'Docker'
    table, cell = ('docker_list', 'ct-name') if docker else ('kvm_list', 'vm-name')
    endpoint = 'dynamix.docker.manager/include/DockerContainers.php' if docker else 'dynamix.vm.manager/include/VMMachines.php'
    path = tmp/'plugins'/endpoint
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<?php usleep({delay}); ?><tr class="sortable"><td class="{cell}">private-host</td></tr>')
    (tmp/'workload.html').write_text(f"""<table><tbody id="{table}"><tr><td></td></tr></tbody></table>
      <script>
        const folderEvents = new EventTarget();
        document.addEventListener('DOMContentLoaded', async () => {{
          const observed = JSON.parse(sessionStorage.getItem('observed') || '[]');
          observed.push({{theme:document.documentElement.hasAttribute('data-crimson-core'),
            css:!!document.querySelector('link[href*="/theme.css"]'),
            plugin:!!document.querySelector('script[src*="/integration.js"]')}});
          sessionStorage.setItem('observed',JSON.stringify(observed));
          document.getElementById('{table}').innerHTML = await (await fetch('/plugins/{endpoint}?private-query')).text();
          setTimeout(() => {{
            for (const when of ['pre','post'])
              folderEvents.dispatchEvent(new Event('{'docker' if docker else 'vm'}-' + when + '-folders-creation'));
          }},30);
        }});
      </script>""")
    return endpoint


def check_grading(page, context):
    # Restore captured values through the same path as a return via back/forward cache.
    sample = dict(context=context, capturedAt=1700000000000, renderMs=1000, listStartMs=500, downloadMs=40, processingMs=250, frameMs=150,
                  rowCount=4, orphanCount=0, collapsedRowCount=3, visibleRowCount=1, folderCount=2, nestedFolderCount=1,
                  listingFixed=0, folderBuildMs=0, forcedLayoutMs=100, phpConfigUs=200)
    timing = page.locator('#cc-timings')
    grade = timing.locator('.cc-grade')
    table = timing.locator('.cc-medians')
    def display(native, themed):
        page.evaluate("""args => {
          sessionStorage.setItem('cc-compare-Docker',JSON.stringify(args));
          window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));
        }""", dict(native=native if isinstance(native,list) else [native]*3, theme=themed))
    def repeat(**change):
        display(sample,[sample | change]*3)
    # Alternate AB, BA, AB. Page wait can obscure a reproducible increase in
    # rendering work, and paired changes need not equal the median difference.
    def visits(rows):
        return [sample | dict(renderMs=end,pageWaitMs=wait,listStartMs=end-span-100,frameMs=span-250)
                for end, wait, span in rows]
    native = visits([(4100,1600,780),(3600,1400,770),(3300,1200,710)])
    themed = visits([(4010,1700,860),(3950,1700,810),(3220,900,880)])
    display(native,themed)
    render = timing.locator('.cc-render-grade')
    expect(render).to_contain_text('High overhead · Download end to frame +90 ms (+11.7%)')
    expect(render).to_contain_text('Paired changes · +80 / +40 / +170 ms')
    expect(render).to_contain_text('Limited confidence')
    expect(grade).to_contain_text('Review · List frame +350 ms')
    expect(grade).to_contain_text('Page wait +300 ms · Paired changes +100 / +300 / -300 ms')
    analysis = report(page)['comparisonAnalysis']['Docker']
    assert analysis['renderMs']['pairedDeltasMs'] == [-90,350,-80]
    assert analysis['renderMs']['medianPairedDeltaMs'] == -80
    assert analysis['renderMs']['deltaMs'] == 350
    assert analysis['responseToFrameMs'] == dict(deltaMs=90, nativeRangeMs=[710,780], themeRangeMs=[810,880],
        pairedDeltasMs=[80,40,170], medianPairedDeltaMs=80, grade='High overhead',confidence='limited')
    repeat(renderMs=1300,listStartMs=800)
    expect(render).to_have_attribute('data-grade','Good')
    expect(grade).to_have_attribute('data-grade','High overhead')
    expect(grade).to_contain_text('Consistent direction')
    repeat(renderMs=1020,frameMs=170)
    expect(render).to_have_attribute('data-grade','Good')
    repeat(renderMs=1040,frameMs=190)
    expect(render).to_have_attribute('data-grade','Review')
    repeat(renderMs=1041,frameMs=191)
    expect(render).to_have_attribute('data-grade','High overhead')
    # An outlier and a larger overlapping metric must not change the grade or phase.
    slow = sample | dict(renderMs=1225, processingMs=450, frameMs=175,
                         forcedLayoutMs=800, folderBuildMs=350, phpConfigUs=101)
    display(sample, [sample, slow, slow | dict(renderMs=5999, frameMs=4949)])
    expect(grade).to_contain_text('High overhead · List frame +225 ms (+22.5%)')
    expect(grade).to_contain_text('Largest increase · List processing (+200 ms)')
    expect(table.locator('tr').filter(has_text='PHP configuration')).to_contain_text('-0.099 -49.5%')
    expect(table.locator('tr').filter(has_text='Folder creation')).to_contain_text('+350 —')
    repeat(renderMs=1050, frameMs=200)
    expect(grade).to_have_attribute('data-grade','Good')
    expect(grade).to_contain_text('Frame wait (+50 ms)')
    repeat(renderMs=1100)
    expect(grade).to_have_attribute('data-grade','Review')
    expect(grade).to_contain_text('List request and download (+100 ms)')
    repeat(renderMs=1101,listStartMs=601)
    expect(grade).to_have_attribute('data-grade','High overhead')
    expect(grade).to_contain_text('Before list request (+101 ms)')
    repeat(renderMs=900, processingMs=150)
    expect(grade).to_contain_text('Good · List frame -100 ms (-10%)')
    expect(grade).to_contain_text('No phase increased.')
    for field in ('collapsedRowCount','nestedFolderCount','listingFixed','orphanCount'):
        display(sample, [sample,sample,sample | {field:0 if sample[field] else 1}])
        expect(grade).to_have_count(0)
        expect(timing).to_contain_text('varied between visits')
        expect(render).to_have_count(0)
    assert report(page)['comparisonAnalysis']['Docker'] == {'ungraded':'workload'}
    display(sample | dict(renderMs=0), [sample]*3)
    expect(grade).to_have_count(0)
    expect(timing).to_contain_text('native list frame time is zero')
    old = {k:v for k,v in sample.items() if k.endswith('Ms') or k in ('context','capturedAt')}
    display(old, [old]*3)
    expect(grade).to_have_count(0)
    expect(timing).to_contain_text('capture row and folder counts')
    expect(table).to_have_count(1)
    assert 'NaN' not in timing.inner_text() and 'Infinity' not in timing.inner_text()
    # A raw text copy must also keep script and resource details on separate lines.
    item = dict(count=1, bytes=0, slowestMs=1)
    single = sample | dict(resources=dict(theme=item | dict(types=dict(script=item,style=item))),
                           longFrameScripts=[dict(group=group,phase=1,count=1,durationMs=5,forcedLayoutMs=2)
                                             for group in ('folderView1','folderView2','folderView3','folderView',
                                                           'folderViewPro','dockerFolders')])
    page.evaluate("d=>sessionStorage.setItem('cc-timing-Docker', JSON.stringify(d))",single)
    repeat()
    detail = timing.locator('details').last
    detail.locator('summary').click()
    text = detail.text_content()
    for label in ('FolderView 2','FolderView 3','FolderView Plus','FolderView Pro','Docker Folders'):
        assert '\nList processing · '+label+' scripts' in text
    assert 'Slowest 1 ms\nStylesheets' in text
    expect(detail.locator('.cc-reading')).to_have_count(8)
    assert detail.locator('.cc-reading').evaluate_all(
        'items=>items.every((e,i)=>i===0 || e.getBoundingClientRect().top>=items[i-1].getBoundingClientRect().bottom)')
    if page.context.browser.browser_type.name == 'chromium':
        # Render comparable samples in each layout. Resizing must retire the old results.
        for width in (390, 1440):
            page.set_viewport_size(dict(width=width,height=900))
            expect(table).to_have_count(0)
            resized = sample | dict(context=context | dict(viewport=[width,900]))
            display(resized, [resized]*3)
            assert table.evaluate('el=>el.scrollWidth <= el.clientWidth+2')


def check_health_layout(page):
    # Unraid's desktop definition lists are spaced like forms.
    style = page.add_style_tag(content="""
      dl { padding:1rem 0; gap:1.5rem 2rem; align-items:baseline }
      dt { text-align:right }
      dd { display:flex; flex-direction:column }
    """)
    rows = page.locator('#crimson-core-health > dl')
    expect(rows).to_be_visible()
    assert rows.evaluate("""list => {
      const labels = [...list.querySelectorAll('dt')];
      const first = list.getBoundingClientRect().left;
      const values = labels[0].nextElementSibling.getBoundingClientRect().left;
      const aligned = (x, y) => Math.abs(x - y) < 0.5;
      return values - first < list.clientWidth * 0.4 && labels.every(label => {
        const value = label.nextElementSibling;
        const a = label.getBoundingClientRect(), b = value.getBoundingClientRect();
        return getComputedStyle(label).textAlign === 'left' && getComputedStyle(value).textAlign === 'left'
          && aligned(a.left, first) && aligned(b.left, values) && aligned(a.top, b.top) && aligned(a.bottom, b.bottom)
          && a.height < 40 && (!value.nextElementSibling || aligned(value.nextElementSibling.getBoundingClientRect().top, a.bottom));
      });
    }""")
    # Long missing-file reports should wrap within the value column.
    size = page.viewport_size
    page.set_viewport_size(dict(width=320, height=800))
    assert rows.evaluate("""list => {
      const value = list.querySelector('dd'), saved = value.textContent;
      value.textContent = 'Missing ' + 'filename'.repeat(20) + '.svg';
      const fits = list.scrollWidth <= list.clientWidth + 1 && value.scrollWidth <= value.clientWidth + 1;
      value.textContent = saved;
      return fits;
    }""")
    style.evaluate('el => el.remove()')
    page.set_viewport_size(size)


def check_inactive(page, origin, tmp):
    # The two deferred scripts must agree before timing observes a native visit.
    probe = """<script>
      window.observers = 0;
      window.measurements = 0;
      window.addEventListener('crimson-core:measurement', () => measurements++);
      window.PerformanceObserver = class extends PerformanceObserver {
        observe(options) { observers++; super.observe(options); }
      };
    </script>"""
    def visit(name, markup, message):
        (tmp/'workload.html').write_text(probe + markup)
        page.goto(origin + '/' + name + '?crimson-core-compare=native&cc-step=0')
        expect(page.locator('#cc-comparison')).to_contain_text(message)
        expect(page.locator('script[src*="/timing.js"]')).to_have_count(1)
        expect(page.locator('#cc-list-result')).to_have_count(0)
        assert page.evaluate('[observers, measurements]') == [0, 0]
    visit('Docker', '<table><tbody id="docker_list"></tbody></table>', 'inactive')
    visit('VMs', '', 'inactive')  # No second notice when the host list is missing.
    page.evaluate("""sessionStorage.setItem('cc-compare-run',
        JSON.stringify({page:'VMs',started:Date.now(),samples:[],
          context:document.querySelector('script[src*="timing.js"]').dataset.context}))""")
    visit('VMs', """<table><tbody id="kvm_list"></tbody></table>
          <script>Object.defineProperty(document, 'hidden', {value:true});</script>""",
          'Keep this tab visible')
    assert page.evaluate("sessionStorage.getItem('cc-compare-run')") is None


def check_recovery_and_workload(page, origin, tmp):
    path = tmp/'config/settings.json'
    original = path.read_bytes()
    cfg = json.loads(original) | dict(art='none', ambient='off', holidays=False)
    try:
        path.write_text(json.dumps(cfg))
        setup(tmp, 'Docker')
        page.goto(origin+'/Docker?crimson-core-timing=1')
        expect(page.locator('#cc-list-result')).to_contain_text('List frame')
        page.goto(origin+SETTINGS)
        open_section(page, 'advanced')
        current = report(page)
        assert 'Docker' in current['timings'] and not current['bypassed']
        for delta in (dict(art='tower'), dict(ambient='grid'), dict(art='tower',ambient='grid'), dict(font='inter')):
            path.write_text(json.dumps(cfg | delta))
            page.reload()
            open_section(page, 'advanced')
            expect(page.get_by_text('Historical timings',exact=False)).to_be_visible()
            assert 'timings' not in report(page), delta
        path.write_bytes(original)
        page.goto(origin+SETTINGS+'?crimson-core=off&private=never-export')
        open_section(page, 'advanced')
        expect(page.locator('#crimson-core-state')).to_have_text('Bypassed')
        detail = report(page)
        assert detail['bypassed'] and detail['pageRecovery'] and not detail['serverBypassed']
        assert not detail['sessionPaused'] and 'never-export' not in json.dumps(detail)
        expect(page.get_by_text('Compare Docker',exact=True)).to_have_count(0)
        page.goto(origin+SETTINGS)
        open_section(page, 'advanced')
        assert not report(page)['pageRecovery']
    finally:
        path.write_bytes(original)


def check_browser_appearance(page, origin, tmp):
    config, display = tmp/'config/settings.json', tmp/'banner-colors.json'
    original = config.read_bytes()
    setup(tmp, 'Docker')
    def visit(cfg, scene):
        config.write_text(json.dumps(cfg))
        page.goto(origin+'/Docker?crimson-core-timing=1')
        expect(page.locator('#cc-list-result')).to_contain_text('List frame')
        expect(page.locator('html')).to_have_attribute('data-crimson-core-art', scene)
        page.goto(origin+SETTINGS)
        open_section(page, 'advanced')
        data = report(page)
        assert data['settings']['art'] == scene
        return data['timings']['Docker']
    def historical():
        page.reload()
        open_section(page, 'advanced')
        expect(page.get_by_text('Historical timings',exact=False)).to_be_visible()
        assert 'timings' not in report(page)
    try:
        cfg = json.loads(original) | dict(holidays=False, rotation='session', rotationList='tower')
        first = visit(cfg, 'tower')
        cfg['rotationList'] = 'orbit'
        config.write_text(json.dumps(cfg))
        historical()
        second = visit(cfg, 'orbit')
        assert first['context']['options']['workload'] != second['context']['options']['workload']
        assert 'orbit' not in json.dumps(second['context'])
        display.write_text(json.dumps(dict(resize='1')))
        historical()
        fixed = visit(cfg, 'orbit')
        assert second['listingFixed'] == 0 and fixed['listingFixed'] == 1
        assert second['context'] != fixed['context']

        # Match an active system look through a full comparison including native visits.
        look = dict(art='orbit',ambient='grid',palette='cobalt',font='inter',animated=False,linkfv=False,
                    loginArt='orbit', deviceFont='Private Font')
        profile = dict(id='1234567890abcdef',name='Private Look',values=look)
        cfg.update(rotation='off', schedule='system',dayProfile=profile['id'],profiles=json.dumps([profile]))
        page.emulate_media(color_scheme='light')
        measured = visit(cfg, 'orbit')
        data = report(page)
        for key in ('art','ambient','palette','font','animated','linkfv'):
            assert data['settings'][key] == look[key], (key,data)
        assert data['settings']['loginArt'] == data['serverSettings']['loginArt'] == cfg['loginArt']
        assert data['serverSettings']['art'] == cfg['art']
        assert 'Private' not in json.dumps(data) and profile['id'] not in json.dumps(data)
        page.emulate_media(color_scheme='dark')
        assert report(page)['settings']['art'] == cfg['art']
        page.emulate_media(color_scheme='light')
        cfg.update(rotation='session',rotationList='storm,forest')
        config.write_text(json.dumps(cfg))
        page.reload()
        open_section(page, 'advanced')
        selected = report(page)['settings']['art']
        assert selected in ('storm','forest')
        page.get_by_text('Compare Docker',exact=True).click()
        page.wait_for_url(origin+SETTINGS+'#cc-timings-Docker',timeout=40000)
        data = report(page)
        assert data['settings']['art'] == selected
        pair = data['comparisons']['Docker']
        assert not any(word in json.dumps(pair) for word in ('Private', 'storm', 'forest', 'orbit', 'cobalt', profile['id']))
        assert all(item['context']['options']['workload'] != measured['context']['options']['workload']
                   for mode in pair.values() for item in mode['samples'])
    finally:
        config.write_bytes(original)
        display.unlink(missing_ok=True)
        page.emulate_media(color_scheme='light')


def check_build_change(page, origin, tmp):
    # Collect real samples, then exercise a repair, upgrade and channel change
    # without closing the tab (its sessionStorage survives all three).
    plugin = tmp/'plugins/crimson-core'
    release = plugin/'release.json'
    current = dict(channel='dev',version='2026.12.29.07')
    release.write_text(json.dumps(current))
    setup(tmp, 'Docker')
    page.goto(origin+'/Docker?crimson-core-timing=1')
    expect(page.locator('#cc-list-result')).to_contain_text('List frame')
    page.goto(origin+SETTINGS)
    open_section(page,'advanced')
    page.get_by_text('Compare Docker',exact=True).click()
    page.wait_for_url(origin+SETTINGS+'#cc-timings-Docker',timeout=40000)
    for file in ('tokens.css','theme.css'):
        asset = plugin/file
        saved = asset.read_bytes()
        asset.unlink()
        try:
            page.reload()
            expect(page.get_by_text('Compare Docker',exact=True)).to_have_count(0)
            expect(page.get_by_text('Measure VMs',exact=True)).to_have_count(0)
            expect(page.get_by_text('Download Docker results',exact=True)).to_be_visible()
            data = report(page)
            assert 'Docker' in data['comparisons'] and 'Docker' in data['timings']
            context = data['timings']['Docker']['context']
            assert context['schema']==5 and context['channel']=='dev' and context['version']==current['version']
            assert context['unraid']==data['unraid'] and context['options']['performance']=='balanced'
            assert data['timings']['Docker']['capturedAt'] > 0
            assert not {'paletteName','profiles','font','art'} & context['options'].keys()
        finally:
            asset.write_bytes(saved)
    var = tmp/'var.ini'
    settings = tmp/'config/settings.json'
    for target, replacement in ((var,var.read_text()+'\nversion="7.4.1"\n'),
                                (settings,json.dumps(json.loads(settings.read_text())|dict(compact=True)))):
        original = target.read_bytes()
        try:
            target.write_text(replacement)
            page.reload()
            expect(page.get_by_text('Historical timings',exact=False)).to_be_visible()
            assert 'comparisons' not in report(page)
        finally:
            target.write_bytes(original)
    for patch in (dict(version='2026.12.30.01'),dict(channel='main')):
        release.write_text(json.dumps(current | patch))
        page.reload()
        expect(page.get_by_text('Historical timings',exact=False)).to_be_visible()
        expect(page.locator('.cc-medians')).to_have_count(0)
        data = report(page)
        assert 'comparisons' not in data and 'timings' not in data
    page.evaluate("""sessionStorage.setItem('cc-compare-run',
      JSON.stringify({page:'Docker',started:Date.now(),samples:[],
       context:JSON.stringify(JSON.parse(sessionStorage['cc-timing-Docker']).context)}))""")
    page.goto(origin+'/Docker?crimson-core-compare=native&cc-step=0')
    expect(page.locator('#cc-comparison')).to_contain_text('Comparison interrupted')
    assert page.evaluate("sessionStorage.getItem('cc-compare-run')") is None


def check_resolved_context(page, origin, tmp):
    path = tmp/'config/settings.json'
    original = path.read_bytes()
    profile = dict(id='1234567890abcdef', name='private-name', values=dict(linkfv=False, animated=False))
    setup(tmp, 'Docker')
    try:
        path.write_text(json.dumps(json.loads(original) | dict(schedule='system', dayProfile=profile['id'],
                                                               profiles=json.dumps([profile]))))
        page.emulate_media(color_scheme='light')
        page.goto(origin+SETTINGS)
        open_section(page, 'performance')
        for key in ('compact', 'still'):
            page.locator('#cc-device-' + key).check()
        page.locator('#cc-device-save').click()
        page.goto(origin+'/Docker?crimson-core-timing=1')
        expect(page.locator('#cc-list-result')).to_contain_text('List frame')
        expect(page.locator('html')).to_have_attribute('data-crimson-core-linkfv', 'false')
        expect(page.locator('html')).to_have_attribute('data-crimson-core-compact', 'on')
        expect(page.locator('html')).to_have_attribute('data-crimson-core-reduce', 'true')
        page.goto(origin+SETTINGS)
        open_section(page, 'advanced')
        page.get_by_text('Compare Docker',exact=True).click()
        page.wait_for_url(origin+SETTINGS+'#cc-timings-Docker',timeout=40000)
        data = report(page)
        identity = data['timings']['Docker']['context']
        assert identity['system'] == 'light'
        assert all(identity['options'][key] for key in ('reduce','compact'))
        assert not any(identity['options'][key] for key in ('linkfv','animated'))
        for results in data['comparisons']['Docker'].values():
            assert all(sample['context'] == identity for sample in results['samples'])
        assert not any(value in json.dumps(data) for value in (profile['id'], profile['name'], 'dayProfile'))
        page.emulate_media(color_scheme='dark')
        expect(page.locator('.cc-medians')).to_have_count(0)
        assert 'timings' not in report(page)
        page.emulate_media(color_scheme='light')
        expect(page.locator('.cc-medians')).to_have_count(1)
        open_section(page, 'performance')
        page.locator('#cc-device-still').uncheck()
        page.locator('#cc-device-save').click()
        open_section(page, 'advanced')
        expect(page.locator('.cc-medians')).to_have_count(0)
        assert 'comparisons' not in report(page)
        setup(tmp, 'Docker', 700000)
        page.get_by_text('Compare Docker',exact=True).click()
        expect(page.locator('#cc-comparison')).to_contain_text('Visit 1')
        page.emulate_media(color_scheme='dark')
        expect(page.locator('#cc-comparison')).to_contain_text('Comparison interrupted')
        assert page.evaluate("sessionStorage.getItem('cc-compare-run')") is None
    finally:
        path.write_bytes(original)
        page.evaluate("localStorage.removeItem('crimson-core-device-1')")


def check(browser, origin, tmp):
    config, _ = seed(tmp)
    initial = config.read_bytes()
    page = browser.new_page(viewport={'width':1440,'height':900})
    errors, requests = [], []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda request: requests.append(request.url))
    page.goto(origin+SETTINGS)
    assert not page.locator('script[src*="/health.js"]').count()
    open_section(page, 'advanced')
    check_health_layout(page)
    setup(tmp, 'Docker')
    page.goto(origin+'/Docker?crimson-core-timing=1')
    expect(page.locator('#cc-list-result')).to_contain_text('List frame')
    saved = page.evaluate("JSON.parse(sessionStorage.getItem('cc-timing-Docker'))")
    assert saved['context']['viewport'] == [1440,900]
    assert saved['context']['appearance'] == 'dark' and saved['context']['navigation'] == 'native'
    page.goto(origin+SETTINGS)
    open_section(page, 'advanced')
    for name in ('Docker','VMs'):
        endpoint = setup(tmp, name)
        page.evaluate("sessionStorage.removeItem('observed')")
        requests.clear()
        page.get_by_text('Compare '+name, exact=True).click()
        page.wait_for_url(origin+SETTINGS+'#cc-timings-'+name,timeout=40000)
        summary = page.locator('#cc-timings summary').filter(has_text=name+' · Three-run medians')
        expect(summary).to_be_visible()
        urls = [urlsplit(url) for url in requests]
        modes = [parse_qs(u.query)['crimson-core-compare'][0] for u in urls if u.path == '/'+name]
        assert modes == ['native','theme','theme','native','native','theme'], modes
        assert sum(u.path.endswith(endpoint) for u in urls) == 6
        visit = page.evaluate("JSON.parse(sessionStorage.getItem('observed'))")
        assert visit == [dict(theme=m=='theme',css=m=='theme',plugin=m=='theme') for m in modes], visit
        assert config.read_bytes() == initial
        assert page.evaluate("sessionStorage.getItem('cc-compare-run')") is None
        page.evaluate("""name => {
          const key='cc-compare-'+name, data=JSON.parse(sessionStorage.getItem(key));
          data.native[0].label = 'private-label';
          data.native[0].appearanceUs = 'private-start';
          data.native[0].longFrameScripts = [
            {group:'folderView',phase:2,count:1,durationMs:1,forcedLayoutMs:0,sourceURL:'private-script'},
            {group:'constructor',phase:0,count:1,durationMs:1,forcedLayoutMs:0}];
          data.native[0].resources.theme.types = {other:{bytes:10,count:1,slowestMs:1,url:'private-url'}};
          data.native[0].longTasks = [{phase:2,startMs:10,durationMs:120,detail:'private-body'}];
          sessionStorage.setItem(key, JSON.stringify(data));
        }""",name)
        data = report(page)
        assert 'private-' not in json.dumps(data)
        assert data['timings']['Docker']['renderMs'] == saved['renderMs']
        pair = data['comparisons'][name]
        assert pair['native']['samples'][0]['longFrameScripts'] == [
            dict(group='folderView',phase=2,count=1,durationMs=1,forcedLayoutMs=0)]
        with page.expect_download() as output:
            page.get_by_text('Download '+name+' results',exact=True).click()
        focused = json.loads(output.value.path().read_text())
        assert focused['comparisons'] == {name:pair} and 'settings' not in focused
        summary = data['comparisonAnalysis'][name]
        assert focused['comparisonAnalysis'] == {name:summary}
        for field in ('renderMs','responseToFrameMs'):
            deltas = [b[field] - a[field] for a,b in zip(pair['native']['samples'], pair['theme']['samples'])]
            assert summary[field]['pairedDeltasMs'] == deltas
            assert summary[field]['medianPairedDeltaMs'] == median(deltas)
            assert summary[field]['deltaMs'] == pair['theme']['median'][field] - pair['native']['median'][field]
        for mode in ['native','theme']:
            samples = pair[mode]['samples']
            assert len(samples) == 3
            assert all(sample['rowCount'] == 1 for sample in samples)
            assert all(sample['observationEndMs'] >= sample['renderMs'] + 475 for sample in samples)
            assert ('appearanceUs' in pair[mode]['median']) == (mode == 'theme')
            assert ('phpAppearanceUs' in pair[mode]['median']) == (mode == 'theme')
            assert ('integrationUs' in pair[mode]['median']) == (mode == 'theme')
            for metric in ('renderMs','responseToFrameMs','listStartMs','frameMs','folderBuildMs','phpConfigUs','phpConflictsUs','phpAssetsUs','phpHookUs'):
                assert pair[mode]['median'][metric] == median(s[metric] for s in samples)
        # Returning from either real comparison leaves a hash on Settings.
        # A successful POST must replace the busy editor and its stale revision.
        editor = page.locator('#crimson-core-settings')
        old = editor.get_attribute('data-revision')
        if name == 'Docker':
            editor.evaluate('form=>form.crimsonCoreEditor.apply({compact:true})')
            submit(page, 'save')
            assert json.loads(config.read_text())['compact']
        else:
            submit(page, 'restore')
            assert not json.loads(config.read_text())['enabled']
        expect(editor).not_to_have_attribute('data-revision', old)
        expect(page.locator('#crimson-core-controls')).to_be_enabled()
        config.write_bytes(initial)
        page.reload()
        open_section(page, 'advanced')
    expect(page.locator('.cc-medians')).to_have_count(2)
    if browser.browser_type.name == 'chromium':
        setup(tmp,'Docker',700000)
        page.get_by_text('Compare Docker', exact=True).click()
        page.get_by_text('Cancel comparison', exact=True).click()
        expect(page.locator('#cc-comparison')).to_contain_text('cancelled')
        page.wait_for_timeout(1000)
        assert 'cc-step=0' in page.url
        page.locator('#cc-comparison a').click()
        expect(page.locator('.cc-medians')).to_have_count(2)
        page.evaluate("document.querySelector('#crimson-core-settings').crimsonCoreEditor.apply({compact:true})")
        page.get_by_text('Compare Docker', exact=True).click()
        expect(page.locator('#cc-compare-status')).to_contain_text('Save or discard')
        page.locator('button[type=reset]').click()
        page.evaluate("() => { window.put=Storage.prototype.setItem; Storage.prototype.setItem=()=>{throw new Error('blocked')}; }")
        page.get_by_text('Compare Docker', exact=True).click()
        expect(page.locator('#cc-compare-status')).to_contain_text('Allow tab storage')
        page.evaluate("() => { Storage.prototype.setItem=window.put; }")
    preview = page.locator('#cc-issue pre')
    page.locator('#cc-issue summary').click()
    def preview_results():
        page.locator('[data-report-action=preview]').click()
        expect(preview).to_be_visible()
        assert 'Docker' in json.loads(preview.text_content())['timings']
    for key, value in [('cc_scheme','light'), ('cc_nav','compact')]:
        preview_results()
        page.evaluate("pref=>{document.cookie=pref+'; Path=/'; window.dispatchEvent(new Event('focus'))}", key+'='+value)
        expect(preview).to_be_hidden()
        expect(preview).to_have_text('')
        expect(page.locator('.cc-medians')).to_have_count(0)
        assert 'comparisons' not in report(page)
        page.evaluate("key=>{document.cookie=key+'=; Max-Age=0; Path=/'; window.dispatchEvent(new Event('focus'))}", key)
        expect(page.locator('.cc-medians')).to_have_count(2)
    preview_results()
    page.get_by_text('Clear timings',exact=True).click()
    expect(preview).to_be_hidden()
    expect(preview).to_have_text('')
    expect(page.locator('#cc-timings')).to_be_hidden()
    data = report(page)
    assert 'comparisons' not in data and 'timings' not in data
    check_grading(page, saved['context'])
    # Resume the second visit at a different breakpoint. The first native
    # sample is valid but must not be compared with the new mobile layout.
    page.evaluate("""sample => {
      sessionStorage.removeItem('cc-compare-Docker');
      sessionStorage.setItem('cc-compare-run',JSON.stringify({page:'Docker',started:Date.now(),
        context:JSON.stringify(sample.context),samples:[sample]}))
    }""", saved)
    page.set_viewport_size(dict(width=375, height=900))
    page.goto(origin+'/Docker?crimson-core-compare=theme&cc-step=1')
    expect(page.locator('#cc-comparison')).to_contain_text('Comparison interrupted')
    assert page.evaluate("sessionStorage.getItem('cc-compare-run') || sessionStorage.getItem('cc-compare-Docker')") is None
    page.set_viewport_size(dict(width=1440, height=900))
    check_inactive(page, origin, tmp)
    if browser.browser_type.name == 'chromium':
        check_recovery_and_workload(page, origin, tmp)
        check_browser_appearance(page, origin, tmp)
        check_build_change(page, origin, tmp)
        check_resolved_context(page, origin, tmp)
    (tmp/'workload.html').write_text('')
    for path in ['/Apps?crimson-core-compare=theme','/Docker?crimson-core=off&crimson-core-compare=native',
                 '/VMs?crimson-core-compare=unknown']:
        page.goto(origin+path)
        assert not page.locator('script[src*="/compare.js"],script[src*="/timing.js"]').count()
    assert not errors, errors
    assert config.read_bytes()==initial
    page.close()
    print('PASS',browser.browser_type.name,'paired Docker and VM navigation, medians and privacy')


if __name__ == '__main__':
    import sys
    with sync_playwright() as pw:
        for name in sys.argv[1:] or ['chromium','firefox','webkit']:
            browser = getattr(pw,name).launch()
            try:
                with host() as (origin,tmp):
                    check(browser,origin,tmp)
            finally:
                browser.close()
