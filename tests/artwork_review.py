"""Validate compiled artwork. Optionally export an offline viewer and contact sheets."""
import argparse
import base64
import itertools
import json
import math
import re
import statistics
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from scenes import layers, SRC, SCRIPTS
from artwork.direction import STANDARD, SEASONS


def read(file):
    return file.read_text(encoding='utf8')


def catalog(page):
    page.add_script_tag(content=read(SCRIPTS/'design.js'))
    page.add_script_tag(content=read(SRC/'festivals.js'))
    entries = {}
    standard = layers()
    holidays = json.loads(read(SRC/'login-holidays.json'))
    assert set(standard) == set(STANDARD) and set(holidays) == set(SEASONS)
    for name,header in standard.items():
        login = read(SRC/'assets'/f'login-{name}.svg')
        title = re.search('<title>(.*?)</title>', login).group(1).split(' / ')[-1]
        entries[name] = dict(title=title,header=header,login=login)
    for name, data in sorted(holidays.items(), key=lambda item:item[1]['name']):
        art = page.evaluate('key=>ccPanorama(key,mixHex)',name)
        assert data['name'] == art['name'], name
        login = read(SRC/'assets/login-holidays'/(name+'.svg'))
        entries['holiday-'+name] = dict(title=data['name'],header=art['svg'],login=login)
    for role in ('header','login'):
        assert len({item[role] for item in entries.values()})==len(entries)
    return entries


# Render the installed header's shadow mount. Keep SVG CSS, IDs and SMIL clocks isolated.
def viewer(entries):
    source = read(SRC/'scenes.js')
    assert source.count('function mount(')==1
    source = source.replace('function mount(', 'window.previewMount=mount;function mount(')
    data = json.dumps(entries,ensure_ascii=False).replace('<',r'\u003c')
    return (read(Path(__file__).with_suffix('.html'))
            .replace('/*SOURCE*/',read(SRC/'festivals.js')+'\n'+source)
            .replace('/*CATALOG*/',data))


VERIFY = r"""i => {
  show(i);
  const rows=[];
  for(const root of roots) {
    const ids=new Set(), references=[];
    for(const el of root.querySelectorAll('*')){
      if(el.id && ids.has(el.id))throw Error('Duplicate '+el.id);
      if(el.id)ids.add(el.id);
      for(const {name,value} of el.attributes){
        if(name.endsWith('href') && value.startsWith('#'))references.push(value.slice(1));
        for(const group of value.matchAll(/url\(#([^)]+)\)/g))references.push(group[1]);
        if(/NaN|Infinity|undefined/.test(value))throw Error(value.slice(0,120));
      }
    }
    for(const ref of references)if(!ids.has(ref))throw Error('Missing '+ref);
    const animations=root.getAnimations();
    // Some definitions still drive visible <use> instances, e.g. the
    // station roof lights. Only unreferenced animated templates waste work.
    if(!rows.length && names[i]==='relay') {
      for(const a of animations){
        const source=a.effect.target.closest('defs > [id]');
        if(source && !references.includes(source.id))throw Error('Unused animated template '+source.id);
      }
    }
    const smil=[...root.querySelectorAll('animate,animateTransform')];
    const targets=new Set([...animations.map(a=>a.effect.target),...smil.map(a=>a.parentNode)]);
    const poses=new Set();
    for(const time of [0,.08,.25,.5,.75,.92,.999,1.001]){
      seek([root],time);
      const state=[];
      for(const el of targets) {
        const m=el.getCTM();
        if(!m)continue;
        const matrix=[m.a,m.b,m.c,m.d,m.e,m.f];
        if(!matrix.every(Number.isFinite))throw Error('Invalid transform');
        state.push(...matrix,getComputedStyle(el).opacity);
      }
      poses.add(state.join(' '));
    }
    if(poses.size<2)throw Error('No motion in '+(rows.length?'login':'header'));
    rows.push({nodes:root.querySelectorAll('*').length,css:animations.length,smil:smil.length,poses:poses.size});
  }
  return rows;
}"""


def compare(page,images):
    # Luma composition is a review cue only. Two dark scenes may have different
    # stories despite a similar horizon. Use the contact sheets for that judgement.
    vectors = page.evaluate("""async images => {
      const out=[{},{}], ctx=document.createElement('canvas').getContext('2d');
      for(const [keys,url,boxes] of images){
        const img=new Image();img.src=url;await img.decode();
        for(const [j,id] of keys.entries())for(const role of [0,1]){
          const {x,y,width,height}=boxes[j][role];
          ctx.canvas.width=40;ctx.canvas.height=role?22:6;
          ctx.imageSmoothingQuality='high';
          ctx.drawImage(img,x,y,width,height,0,0,40,ctx.canvas.height);
          const rgb=ctx.getImageData(0,0,40,ctx.canvas.height).data;
          const vec=[];
          for(let i=0;i<rgb.length;i+=4)vec.push(.2126*rgb[i]+.7152*rgb[i+1]+.0722*rgb[i+2]);
          out[role][id]=vec;
        }
      }
      return out;
    }""",images)
    report = {}
    for role, features in zip(['headers','logins'], vectors):
        for name,row in features.items():
            avg = statistics.mean(row)
            length = math.sqrt(sum((v-avg)**2 for v in row))
            assert length>1,(name,role,'blank')
            features[name] = [(v-avg)/length for v in row]
        pairs = sorted(((round(sum(x*y for x,y in zip(features[a],features[b])),4),a,b)
                        for a,b in itertools.combinations(features,2)),reverse=True)
        report[role]=dict(pairs=len(pairs),median=statistics.median(p[0] for p in pairs),closest=pairs[:12])
    return report


def export(page, entries, html, out):
    out.mkdir(exist_ok=True,parents=True)
    (out/'index.html').write_text(html,encoding='utf8')
    page.set_viewport_size(dict(width=1560,height=1200))
    images=[]
    for i in range(0,len(entries),9):
        names=list(entries)[i:i+9]
        page.evaluate("keys=>sheet(keys)",names)
        boxes=page.evaluate("""()=>[...document.querySelectorAll('article')].map(cell=>
          [...cell.querySelectorAll('section,div')].map(el=>el.getBoundingClientRect().toJSON()))""")
        png=page.locator('main').screenshot(path=out/f'Artwork-{i//9+1:02}.png')
        images.append([names,'data:image/png;base64,'+base64.b64encode(png).decode(),boxes])
    return compare(page,images)


def review(out=None):
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(viewport=dict(width=1680,height=920),reduced_motion='no-preference')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text[:220]) if m.type=='error' else None)
        entries=catalog(page)
        html=viewer(entries)
        page.goto('about:blank')
        page.set_content(html)
        results={}
        for i,name in enumerate(entries):
            try:
                results[name]=page.evaluate(VERIFY,i)
                assert not errors,errors[:3]
            except Exception as exc:
                raise AssertionError(name,errors[:3],str(exc)[:350]) from exc
        if out:
            matches=export(page,entries,html,out)
            assert not errors,errors[:3]
            (out/'review.json').write_text(json.dumps(dict(metrics=results,similarity=matches),indent=2)+'\n')
            for role,item in matches.items():
                print(role,item['pairs'],'pairs, median',item['median'],'nearest',item['closest'][:3])
        browser.close()
        print('PASS',len(results),'header/login pairs at eight motion phases')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export',type=Path)
    review(parser.parse_args().export)
