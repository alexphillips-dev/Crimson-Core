"""Compose login accents and match the selected header to a page texture.

The editor receives the whole catalog. PHP keeps just the active row on the
login page. A focus point is measured on a 1920 x 1080 landscape before flip.
"""
from pathlib import Path
import json
from random import Random

BASE = Path(__file__).resolve().parent

# Artwork coordinates, signature lightweight action, matched page texture.
STANDARD = {
    'tower': (1320, 800, 'wake', 'grid'),
    'dial': (1318, 513, 'tuner', 'blueprint'),
    'relay': (1240, 343, 'radio', 'hex'),
    'reactor': (1318, 524, 'induction', 'circuit'),
    'orbit': (1312, 422, 'moon', 'stars'),
    'horizon': (1344, 760, 'harbor', 'perspective'),
    'storm': (1310, 430, 'squall', 'aurora'),
    'neon': (1370, 606, 'traffic', 'mesh'),
    'singularity': (1344, 516, 'plasma', 'stars'),
    'ghost': (1344, 624, 'headlights', 'grain'),
    'divide': (1344, 348, 'curtain', 'terrain'),
    'iron': (1488, 636, 'forge', 'steel'),
    'grid': (1344, 828, 'rush', 'perspective'),
    'forest': (1344, 570, 'fireflies', 'grain'),
    'station': (1260, 420, 'docking', 'blueprint'),
    'stream': (1344, 372, 'packet', 'rain'),
}

# The engine moves one small masked layer. Use complementary local accents
# rather than duplicate the large SVG timeline or repaint the whole page.
FX = {
    'wake': ('reflection', 'ellipse 19% 1% at 54% 43%,#fff9,#0000'),
    'harbor': ('reflection', 'ellipse 5% 14%,var(--cc-accent),#0000'),
    'tuner': ('tune', 'circle closest-side,#0000 64%,#ffe7a274 66%,#0000 68%'),
    'radio': ('pulse', 'circle closest-side,#0000 39%,#c1eaff8a 40%,#0000 42% 78%,#fff7 79%,#0000 81%'),
    'induction': ('rotate', 'circle closest-side,#0000 55%,#ffb5645c 62%,#0000 67%'),
    'moon': ('cross', 'circle 5px,#fffbe9,#fc9 57%,#0000 78%'),
    'squall': ('fall', 'ellipse 1px 17px,#b3d9ffb3,#0000'),
    'traffic': ('cross', 'ellipse 20px 2px at 46% 52%,#ff83c1,#0000'),
    'plasma': ('reflection', 'ellipse 38% 3%,#ffecc5a8,#0000'),
    'headlights': ('breath', 'ellipse 15% 10%,#ffe79992,#0000'),
    'curtain': ('haunt', 'ellipse 37% 23%,#75ffe737,#0000'),
    'forge': ('embers', 'ellipse 29% 16%,#ff5b1525,#0000'),
    'rush': ('rush', 'ellipse 18% 1%,#ffba87,#0000'),
    'fireflies': ('dance', 'circle 5px,#ffda72,#0000'),
    'docking': ('cross', 'ellipse 4px 1px,#fff,#0000'),
    'packet': ('cross', 'ellipse 24px 1.5px,var(--cc-accent),#0000'),
}

# Subject-specific colors, size in pixels, motion and composition.
SEASONS = {
    'anzac': ('breath','#ffbc76',6,'horizon'), 'arborday': ('leaves','#a1d271',4,'leaf'),
    'australia': ('reflection','#ffefae',6,'wake'), 'bastille': ('bloom','#a5dfff',2,'firework'),
    'bonfire': ('embers','#ff7424',3,'sparks'), 'boxing': ('fall','#c5eaff',2,'snow'),
    'canada': ('reflection','#ff6348',7,'wake'), 'carnival': ('dance','#2dfbdb',4,'confetti'),
    'christmas': ('fall','#fff6cc',2,'snow'), 'chuseok': ('haunt','#ffe2ad',13,'mist'),
    'countdown': ('bloom','#ffdc87',3,'firework'), 'diwali': ('breath','#ffc635',6,'flames'),
    'dragonboat': ('cross','#e8fbff',6,'wake'), 'earthday': ('haunt','#7adeff',13,'mist'),
    'easter': ('dance','#fff1c3',4,'leaf'), 'epiphany': ('breath','#ffe490',3,'star'),
    'eve': ('fall','#e5f8ff',2,'snow'), 'family': ('breath','#ffbd77',7,'flames'),
    'fathers': ('embers','#ffb360',2,'sparks'), 'festive': ('rotate','#ffde85',4,'wheel'),
    'fourth': ('bloom','#ff6673',3,'firework'), 'goldenweek': ('leaves','#ffbfcb',4,'leaf'),
    'halloween': ('haunt','#debcff',18,'mist'), 'harvest': ('leaves','#ffa341',5,'leaf'),
    'heritage': ('breath','#d9f2ea',2,'horizon'), 'holi': ('bloom','#fb65ba',15,'confetti'),
    'joint': ('dance','#ffdd90',3,'sparks'), 'juneteenth': ('dance','#ff946f',4,'confetti'),
    'king': ('reflection','#ffeabe',5,'wake'), 'kingsday': ('cross','#fe872c',8,'wake'),
    'labor': ('embers','#c9feff',2,'sparks'), 'lanterns': ('embers','#ff8b40',8,'lamps'),
    'lights': ('breath','#e5beff',3,'star'), 'lunar': ('dance','#ed503b',9,'lamps'),
    'mardigras': ('fall','#ffc528',4,'confetti'), 'matariki': ('breath','#acdfff',3,'star'),
    'memorial': ('breath','#ffaa5e',5,'flames'), 'midautumn': ('haunt','#ffd78c',11,'mist'),
    'midsummer': ('dance','#fff4b2',2,'sparks'), 'mothers': ('fall','#ff9abf',5,'leaf'),
    'muertos': ('breath','#ff9832',5,'flames'), 'newyear': ('reflection','#ffd671',7,'wake'),
    'october': ('leaves','#ce8842',4,'leaf'), 'oktoberfest': ('rotate','#ffd979',4,'wheel'),
    'onam': ('reflection','#ffa024',5,'wake'), 'patrick': ('dance','#9dd953',3,'leaf'),
    'peaceday': ('haunt','#ecffe3',12,'mist'), 'presidents': ('breath','#fad192',4,'horizon'),
    'remember': ('leaves','#f34f48',5,'leaf'), 'saints': ('breath','#ffd071',6,'flames'),
    'seollal': ('fall','#c1daed',2,'snow'), 'spring': ('leaves','#ffb0db',5,'leaf'),
    'tanabata': ('breath','#fff2cb',3,'star'), 'thanksgiving': ('embers','#ffe8c0',10,'mist'),
    'valentine': ('reflection','#ff9acd',5,'wake'), 'veterans': ('breath','#ffd28a',4,'horizon'),
    'winter': ('fall','#abe5ff',2,'snow'),
}


# Action and framing need not share a center. Light the river below the
# bridge, the wheel rather than its tent, and the sky beside the clock.
ACTION = {
    'anzac': (960, 575), 'australia': (1440, 875), 'bastille': (1700, 242),
    'canada': (1261, 897), 'countdown': (1747, 308), 'dragonboat': (1300, 860),
    'family': (1460, 838), 'festive': (1210, 442), 'fourth': (1463, 354),
    'king': (1300, 840), 'muertos': (1290, 787), 'newyear': (1330, 880),
    'oktoberfest': (1572, 430), 'onam': (1290, 650), 'valentine': (1550, 930),
}


def technique(key):
    rng = Random(key)
    if key in FX:
        path, core = FX[key]
        layers = [f'radial-gradient({core})']
        shape = {'wake':'wake', 'harbor':'wake', 'forge':'sparks', 'squall':'rain',
                 'fireflies':'sparks', 'packet':'wake', 'rush':'wake'}.get(key)
        color = 'var(--cc-bright)'
        unit = 12 if shape == 'wake' else 3
        if key in ('induction','tuner'):
            layers.insert(0,'conic-gradient(from 5deg,#0000 73%,#fff3 86%,#fff8 87%,#0000 87.5%)')
    else:
        path, color, unit, shape = SEASONS[key]
        layers = []
    if shape in ('wheel','firework'):
        n = rng.choice((10,12,15,18))
        layers.append(f'repeating-conic-gradient(transparent 0deg {n-1}deg,{color} {n-1}deg {n}deg)')
    if shape:
        count = 5 if shape in ('mist','lamps','flames') else 9
        for i in range(count):
            x, y = rng.randrange(20,81), rng.randrange(18,83)
            size = rng.choice((unit,unit,unit*.65))
            w,h = {'leaf':(size,size*.55),'wake':(size*1.9,1.2),'mist':(size*11,size*2),
                   'flames':(size,size*1.8),'lamps':(size,size*1.35),'rain':(1,13),
                   'horizon':(size,2),'sparks':(size,size*1.3)}.get(shape,(size,size))
            if shape in ('horizon','wake'):
                y = 42 + i*3
            if shape == 'flames':
                x,y = 26+12*i, 50+rng.randrange(-4,5)
            tint = color if i%3 else ('#ffffff88' if shape!='confetti' else '#49ffab')
            if shape == 'mist':
                tint = color+'20'
            layers.append(f'radial-gradient(ellipse {w:g}px {h:g}px at {x}% {y}%,{tint},#0000)')
    return path, ','.join(layers)


def login_styles(template):
    focus = json.loads((BASE/'holiday-login/focus.json').read_text())
    assert set(focus)==set(SEASONS)
    rows = []
    for name, (x,y) in {**focus, **{k:v[:2] for k,v in STANDARD.items()}}.items():
        # Keep the target in the same relative position under cover scaling.
        path, texture = technique(STANDARD[name][2] if name in STANDARD else name)
        point = ACTION.get(name)
        extra = ''
        if point:
            extra = f'--cc-dx:{(point[0]-x)/1920:.5f};--cc-dy:{(point[1]-y)/1920:.5f};'
        if name in SEASONS and SEASONS[name][3] in ('wheel','firework'):
            extra += '--cc-mask:circle;'
        rows.append(f'/*scene-{name}*/.cc-screen[data-art-key="{name}"]' +
            '{' + f'--cc-focus:{x/19.2:.2f}%;--cc-level:{y/10.8:.2f}%;--cc-height:{y/1080:.4f};' +
            f'--cc-sky-{name}:{texture};--cc-path-{name}:cc-login-{path};' + extra + '}')
    from .motion import motion_rules, assign_slots
    rows.append(motion_rules(focus | STANDARD))
    return assign_slots(template).replace('/*SCENE_RULES*/','\n'.join(rows))


def background_styles(template):
    """Use the resolved header identity, including rotation and seasonal overrides."""
    import re
    from collections import defaultdict
    motifs = {
        'snow':'stars', 'sparks':'dust', 'lamps':'dust', 'confetti':'dust',
        'star':'stars', 'wheel':'hex', 'firework':'stars', 'mist':'mesh',
        'leaf':'terrain', 'wake':'lines', 'flames':'grain', 'horizon':'shade',
    }
    groups = defaultdict(list)
    for name, (_,_,_,texture) in STANDARD.items():
        groups[texture].append(name)
    for name, (_,_,_,shape) in SEASONS.items():
        groups[motifs[shape]].append('holiday-'+name)
    groups['aurora'].extend(['none','upload'])

    def include_match(m):
        texture = m[1]
        if texture not in groups:
            return m[0]
        arts = ','.join(f'[data-crimson-core-art="{name}"]' for name in groups[texture])
        match = f'[data-crimson-core-ambient="match"]:is({arts})'
        if texture in ('steel','perspective'):
            return match
        return f':is({m[0]},{match})'
    return re.sub(r'\[data-crimson-core-ambient="([a-z]+)"\]', include_match, template)
