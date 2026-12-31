"""Build-time, scene-local static sprites. CSS moves only each small rectangle."""
from urllib.parse import quote
from xml.etree import ElementTree
import re


def svg(body, w=100, h=100):
    image = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="none">{body}</svg>'
    ElementTree.fromstring(image)
    assert not re.search(r'<(?:script|animate|style|image|foreignObject)|href=|\bon\w+=', body, re.I)
    return 'url("data:image/svg+xml,' + quote(image, safe="/: .,-=") + '")'


def glow(color):
    return f'radial-gradient(ellipse closest-side,{color},transparent)'


def ripple(color):
    return svg(f'<path stroke="{color}" opacity=".78" stroke-width="3" d="M31 12h44M16 31h34m9 0h26M27 48h44M3 69h34m8 0h52M21 84h24m8 0h24"/>')


def burst(color):
    return svg(f'<circle cx="50" cy="50" r="32" fill="none" stroke="{color}" stroke-width="30" stroke-dasharray="1.4 6.64"/>'
               '<circle cx="50" cy="50" r="13" stroke="#fff9d1" fill="none" stroke-width="11" stroke-dasharray="1 5.28"/>')


def meteor(color):
    return svg(f'<path fill="{color}" d="M0 48L91 41 98 50 91 59Z"/><ellipse fill="#fffee4" cx="94" cy="50" rx="5" ry="13"/>')


def birds(color):
    return svg(f'<path fill="{color}" d="M0 20q13-2 18 8q6-12 18-11q-12 4-18 22Q11 24 0 20M32 64q11-2 15 7q6-10 17-10q-10 3-17 21Q43 70 32 64M63 26q11-2 17 10q6-13 19-12q-13 5-19 23Q75 32 63 26"/>')


def flecks(color):
    return svg(f'<path fill="{color}" d="M4 28Q5 8 25 12Q19 33 4 28M60 23q17 0 20 19Q60 40 60 23M36 89Q42 67 59 72Q50 91 36 89"/>')


# Each path includes a closed cycle. The event version occupies the first
# fifth of a much longer cycle so its subject disappears between appearances.
PATHS = {
    'drift': ('translateX(-12%)', 'translateX(12%)'),
    'float': ('translateY(-15%)', 'translateY(15%)'),
    'sway': ('rotate(-9deg)', 'rotate(9deg)'),
    'swing': ('rotate(-10deg)', 'rotate(10deg)'),
    'rock': ('translateY(-3%) rotate(-3deg)', 'translateY(3%) rotate(3deg)'),
    'surge': ('scale(.75)', 'scale(1.35)'),
    'pulse': ('scale(.8);opacity:.32', 'scale(1.12);opacity:.92'),
    'shimmer': ('translateX(-7%) scaleX(.75);opacity:.3', 'translateX(7%) scaleX(1.12);opacity:.9'),
    'spin': ('rotate(0turn)', 'rotate(1turn)'),
    'rise': ('translateY(55%)', 'translateY(-55%)'),
    'fall': ('translateY(-55%)', 'translateY(55%)'),
    'fly': ('translateX(-70%)', 'translateX(70%)'),
    'dash': ('translate(-60%,-22%)', 'translate(60%,22%)'),
    'expand': ('scale(.22)', 'scale(1.08)'),
    'approach': ('scale(.12)', 'scale(1)'),
    'blink': ('none', 'none'),
}


def interpolate(a, b, t):
    """Interpolate matching transform lists at each fade stop."""
    number = r'-?(?:\d+\.?\d*|\.\d+)'
    end = iter(map(float, re.findall(number, b)))
    return re.sub(number, lambda m: f'{float(m[0])*(1-t)+next(end)*t:.5g}', a)


def frames(path, event):
    name = 'cc-act-' + ('rare-' if event else '') + path
    a, b = PATHS[path]
    loop = path not in ('spin','rise','fall','fly','dash','expand','approach')
    # A timing function runs per keyframe interval, not per cycle. Put
    # transform and opacity at the same stops to keep travel at the target
    # cadence instead of taking a handful of large jumps during an event.
    if path == 'blink':
        values = ['opacity:'+v for v in (('0','.9','.52','.85','0') if event
                                        else ('.28','.9','.54','.86','.8','.28'))]
    elif loop and not event:
        values = ['transform:'+v for v in (a,b,a)]
    elif path == 'spin' and not event:
        values = ['transform:'+a, 'transform:'+b]
    else:
        start, finish = a.split(';')[0], b.split(';')[0]
        values = []
        for i, opacity in enumerate(('0','.95','.88','.75','0')):
            t = 1-abs(i-2)/2 if loop else i/4
            values.append(f'transform:{interpolate(start,finish,t)};opacity:{opacity}')
    end = 20 if event else 100
    interval = end/(len(values)-1)
    body = ''.join(f'{i*interval:g}%{{{value}}}' for i,value in enumerate(values))
    if event:
        body += '100%{' + values[-1] + '}'
    return name, f'/*track-{name}*/@keyframes {name}{{{body}}}', interval/100


def compose(scenes, focus):
    assert set(scenes) == set(focus)
    tracks, rows = {}, []
    for scene, sprites in scenes.items():
        assert len(sprites) == 4, scene
        fx, fy = focus[scene][:2]
        for i,(x,y,w,h,path,duration,bg) in enumerate(sprites):
            assert 0 <= x <= 1920 and 0 <= y <= 1080 and w > 0 and h > 0 and 2 <= duration <= 90, (scene,i)
            assert not any(ch in bg for ch in '{};\n'), (scene,i)
            name, track, segment = frames(path, i==3)
            tracks[name] = track
            delay = ((x+y)%7)/3 if i==3 else -duration*((x+y)%17)/17
            values = dict(segment=f'{duration*segment:.4g}',x=f'{(x-fx)/1920:.6f}',y=f'{(y-fy)/1920:.6f}',w=f'{w/1920:.6f}',h=f'{h/1920:.6f}',
                          bg=bg,track=name,period=f'{duration:g}',start=f'{delay:.2f}s',
                          pivot={'sway':'50% 0','approach':'50% 100%'}.get(path,'center'))
            css = ''.join(f'--cc-{k}{i}:{v};' for k,v in values.items())
            rows.append(f'/*act-{scene}-{i}*/.cc-screen[data-art-key="{scene}"]'+'{'+css+'}')
    return '\n'.join([*tracks.values(), *rows])


def assign_slots(template):
    for i in range(4):
        values = ''.join(f'--{k}:var(--cc-{k}{i});' for k in ('x','y','w','h','pivot','period','segment','start'))
        template = template.replace(f'/*slot{i}*/', values + f'--sprite:var(--cc-bg{i});--track:var(--cc-halt,var(--cc-play{i},none));content:var(--cc-on{i},none);')
    return template


def motion_rules(focus):
    from .standard import SCENES as main
    from .early import SCENES as early
    from .late import SCENES as late
    assert len(main)==16 and len(early)==29 and len(late)==28
    return compose(main | early | late, focus)
