"""Build the original Crimson Core panorama and sign-in families.

Header geometry is normalized to 100 units tall with scenery extending past
ultrawide viewports. Login scenes use a taller composition and heavier detail
beside the panel. Only sign-in files contain an autonomous SVG timeline.
"""
from math import sin, tau
from random import Random

CREATIONS = {
    'storm': 'Stormfront', 'neon': 'Neon District', 'singularity': 'Event Horizon',
    'ghost': 'Ghost Station', 'divide': 'Midnight Divide', 'iron': 'Iron Cathedral',
    'grid': 'The Grid', 'forest': 'Silent Forest', 'station': 'Orbital Station', 'stream': 'Data Stream',
}

A, B, C, D, E, F = '#ff4050', '#ffadb0', '#85182e', '#290c20', '#080716', '#030511'


def repeat(count, draw):
    return ''.join(draw(i) for i in range(count))


def f(num):
    return str(round(num, 2)).removesuffix('.0')


def path(color, d, width=0):
    ink = f'stroke="{color}" stroke-width="{width}" fill="none"' if width else f'fill="{color}"'
    return f'<path {ink} d="{d}"/>'


def dot(x, y, r, color):
    return f'<circle fill="{color}" cx="{f(x)}" cy="{f(y)}" r="{r}"/>'


def oval(x, y, rx, ry, color):
    return f'<ellipse fill="{color}" cx="{x}" cy="{y}" rx="{rx}" ry="{ry}"/>'


def group(shape, attrs):
    return f'<g {attrs}>{shape}</g>'


def fade(opacity, shape):
    return group(shape, f'opacity="{opacity}"')


def at(x, y, shape, size=1):
    return group(shape, f'transform="translate({f(x)} {f(y)}) scale({size})"')


def use(key, x=0, y=0, factor=1):
    if factor == 1:
        return f'<use href="#{key}" x="{f(x)}" y="{f(y)}"/>'
    return f'<use href="#{key}" transform="translate({f(x)} {f(y)}) scale({factor})"/>'


def gradient(key, stops, kind='linear'):
    props = ' x2="0" y2="1"' if kind == 'linear' else ''
    return f'<{kind}Gradient id="{key}"{props}>' + ''.join(
        f'<stop offset="{x}" stop-color="{color}" stop-opacity="{alpha}"/>' for x, color, alpha in stops
    ) + f'</{kind}Gradient>'


def generate(name, login):
    rng = Random(name + ('-login' if login else '-wide'))
    roll = rng.randrange
    width = 310 if login else 3000
    top, bottom = (-80, 175) if login else (0, 100)
    horizon = 75 if login else 77
    center = 26 if login else 40
    title = CREATIONS[name]
    defs = []

    def symbol(key, shape):
        defs.append(group(shape, f'id="{key}"'))

    def tile(key, w, h, shape):
        defs.append(f'<pattern id="{key}" width="{w}" height="{h}" patternUnits="userSpaceOnUse">{shape}</pattern>')

    def field(fill, y=top, end=bottom):
        return path(fill, f'M-{width} {y}H{width}V{end}H-{width}Z')

    def motion(kind, shape, seconds, offset=0, travel=12):
        if not login:
            return group(shape, f'class="{kind}" style="--time:{seconds}s;--offset:-{offset}s;--travel:{travel}px"')
        timing = f'dur="{seconds}s" begin="-{offset}s" repeatCount="indefinite"'
        if kind in ('pulse', 'blink', 'thunder'):
            vals = {'pulse':'.34;1;.34', 'thunder':'0;0;.8;.23;0;0;0;0;0;0', 'blink':'.25;.25;1;.25;.25'}[kind]
            return group(shape, 'class="lamp"').replace('>', f'><animate attributeName="opacity" values="{vals}" {timing}/>', 1)
        if kind == 'ring':
            mode, values = 'rotate', '0;360'
        elif kind == 'shower':
            mode, values = 'translate', '0 0;0 24'
        elif kind == 'track':
            mode, values = 'rotate', '-8;11;-8'
        elif kind == 'ripples':
            mode, values = 'translate', '4 0;-4 1;4 0'
        elif kind == 'charge':
            mode, values = 'translate', f'0 0;{travel} 0'
        elif kind == 'rise':
            mode, values = 'translate', '0 0;13 -31'
        elif kind == 'float':
            mode, values = 'translate', '0 4;7 -19'
        elif kind == 'drift':
            mode, values = 'translate', f'{-travel} 0;{travel} 0;{-travel} 0'
        elif kind == 'tide':
            mode, values = 'translate', '0 0;0 16'
        else:
            raise ValueError(kind)
        opacity = f'<animate attributeName="opacity" values="0;1;1;0" {timing}/>' if kind in ('rise', 'float') else ''
        return f'<g><animateTransform attributeName="transform" type="{mode}" values="{values}" {timing}/>{opacity}{shape}</g>'

    def ember(x, y, radius=3):
        return dot(x, y, radius, 'url(#glow)') + dot(x, y, .16 * radius, '#fff6e2')

    def ridge(key, color, jag):
        marks = ' '.join(f'{x} {-roll(jag)-2}' for x in range(12, 324, 12))
        symbol(key, path(color, f'M-1 -8L{marks} 325 -8V104H-1Z'))

    strips = set()

    def strip(key, y, w, start=0):
        if login:
            count = width // w + 2
            return repeat(2 * count, lambda i: use(key, (i-count)*w + start, y))
        # Each <use> instantiates its entire SVG subtree, even outside the
        # viewport. Repeat a single tile instead. Adjacent copies inside it
        # preserve features that straddle either edge of the pattern.
        if key not in strips:
            strips.add(key)
            tile('row-' + key, w, 320, ''.join(use(key, x, 128) for x in (-w, 0, w)))
        shape = field(f'url(#row-{key})', 0, 320)
        return group(shape, f'transform="translate({start} {y-128})"')

    def water(base):
        # Interleaved bands of reflected light drift in opposing directions.
        tile('reflections', 178, 47, path(B, repeat(59, lambda _: f'M{roll(178)} {roll(47)}h{roll(2,17)}'), .22))
        return field(E, base) + fade(.64, oval(0, base+2, 153, 60, 'url(#glow)')) + \
            motion('drift', fade(.29, field('url(#reflections)', base+1)), 16, 4, 11) + \
            motion('ripples', path(B, repeat(36 if login else 12, lambda i: f'M{-roll(7,34)-i} {f(base+1+i*1.6)}h{roll(5,25)+i}'), .58), 9, 2, 4)

    def woods():
        symbol('pine', path(F, 'M-1 0H1V-5L7-4 5-6 6-6 4-9 7-8 4-12 5-12 3-15 5-13 2-19 4-17 2-23 3-22 0-31-2-23-1-24-4-17-2-18-5-13-3-14-6-8-4-9-7-5-5-6-8-4-1-5Z'))
        trees = repeat(33, lambda i: use('pine', i*9, 0, f(.35 + roll(56)/100)))
        if login:
            return ''.join(use('pine', s*(65+i*11), 155-roll(34), f(2.4+roll(11)/5)) for i in range(15) for s in [-1,1])
        # Leave an inlet between irregular banks so the reflections remain visible.
        bank = path(F, 'M-63 4L-25 2H-41L-13 0H-7L8-2H279L305 0H317L306 2H337L361 4H330L386 7H-101Z')
        symbol('copse', trees + bank)
        return strip('copse', 93, 480, 96)

    def tower(offset=2):
        mast = path(F, 'M-10 0 0-64 10 0M-8-8 6-23-4-38 2-52M8-8-6-23 4-38-2-52M-12-39H12M-8-45H8M-5-53H5M0-59V-73', 1.35)
        return mast + path(F, 'M-62 0 0-53 65 0M-23 0 0-60 25 0', .44) + motion('blink', ember(0,-73,5), 4, offset)

    grad = [(0, F, 1), (.35, D, 1), (.75, C, 1), (.96, A, 1), (1, B, 1)]
    if name in ('station', 'singularity', 'stream'):
        grad = [(0, F, 1), (.65, '#121025', 1), (1, D, 1)]
    defs += [gradient('sky', grad),
             gradient('glow', [(0, B, .89), (.21, A, .69), (1, C, 0)], 'radial'),
             gradient('mist', [(0, B, .65), (1, B, 0)], 'radial'),
             gradient('sun', [(0, '#fff7e7', 1), (.6, B, 1), (1, A, 1)]),
             gradient('depth', [(0,F,.25), (.3,F,0), (.69,F,0), (1,F,.5)])]
    stars = path('#fff3d9', repeat(83, lambda _: f'M{roll(185)} {roll(120)}h.38'), .44)
    tile('stars', 185,120, stars)
    sky = field('url(#sky)', top, horizon) + field(E,horizon)
    sky += motion('pulse', fade(.68, field('url(#stars)', top, horizon)), 8, 3)
    sky += motion('pulse', oval(0, center+8, 251, 84, 'url(#glow)'), 9, 2)
    body = ''
    if name in ('divide','forest','storm','ghost'):
        ridge('range', D, 27)
        ridge('near', E, 18)
        if name == 'divide':
            defs.append(gradient('aurora', [(0,'#45f9ef',0), (.73,'#6de7c6',.72), (1,'#afffea',0)]))
            wave = path('url(#aurora)', 'M-194-63H197V13C94-18 97 79-11 38S-130 33-194 13Z')
            symbol('curtain', wave + path('#b5fff3', repeat(53, lambda i: f'M{i*7-180} {f(15+sin(i/4)*10)}l5-{roll(6,29)}'), .24))
            sky += motion('drift', strip('curtain', 9, 391, -195), 27, 9, 47)
            sky += motion('drift', fade(.48,strip('curtain', -4,391,-134)), 41, 18, -22)
            sky += path(D,'M-100 71-32 15-26 22-5-4 44 47 53 34 86 72Z')
            sky += path(B,'M-63 41-32 15-26 22-5-4 21 22-6 5-3 16-9 10-27 31-32 20Z')
        elif name == 'forest':
            sky += dot(0, center, 31, 'url(#sun)') + fade(.32, dot(-12,center+7,7,A)+dot(9,center-10,10,A)+dot(1,center-17,4,A))
            sky += motion('drift', fade(.43,oval(-14, center+6, 128, 5, 'url(#mist)')), 38, 8, 62)
        else:
            if name == 'ghost':
                sky += dot(0,center,31, 'url(#sun)')
                # Hinge the moving beam at the mast lamp, not the SVG origin.
                beam = path(B, 'M0 0L-119 74-128 30Z' if login else 'M0 0L-119 46-128 2Z')
                sky += at(6,-19.63 if login else 8,motion('track',fade(.38,beam),16,1))
            else:
                symbol('cloud', repeat(13, lambda i: oval(i*29-36,roll(13)-8,63,roll(10,26),E)))
                sky += motion('drift',strip('cloud', top+4,290),25,9,30)
                bolt = path('#fff7cd', 'M43-64 45 4 28 16 39 13 21 33 32 31 17 52 40 28 30 28 46 8 37 10 49 2Z')
                bolt += path(B,'M37 19 49 20 55 31 52 23 69 29M33 30 18 25-3 30',.48)
                symbol('bolt', bolt + fade(.68,oval(36,18,66,42,'url(#mist)')))
                sky += motion('thunder',strip('bolt', 0,743), 13, 2)
                sky += motion('thunder',strip('bolt', 7,743,331), 11, 4)
        body += strip('range',72,324,32) + strip('near',77,324) + water(77)
        if name in ('storm','ghost'):
            body += path(F,'M-96 90-48 80-24 72 15 74 42 80 85 87Z')
            if name == 'storm':
                body += at(-8,77,tower(),1.28 if login else .94)
                body += at(-42,81,tower(1),.47) + at(41,82,tower(3),.55)
                body += path(E,'M-42 58Q-24 62-8 35Q18 62 41 55',.66)
                # A full tile moves vertically in local space. Skew the parent
                # for crosswind so the next frame joins without a sideways snap.
                tile('rain', 96,24, path(B,repeat(30,lambda i:f'M{roll(96)} {roll(24)}v6'),.31))
                rain = motion('shower',fade(.41,field('url(#rain)',top-25,bottom+25)),1.4)
                body += group(rain, 'transform="matrix(1 0 -.33333 1 0 0)"')
            else:
                body += at(6,76,tower(),1.31 if login else .94)
                body += path(F,'M-32 78V55L-8 43 15 54V60H27V78Z')
                body += path(C,'M-23 76V61H-15V76ZM1 65H7V68H1Z')
                body += motion('blink',path(B,'M-9 62H-5V68H-9Z'),8,2)
                body += motion('drift',oval(0,78,177,9,'url(#mist)'),28,19,35)
                body += path(F,'M-110 150V84L-30 73H-12L-39 143Z')
        body += woods()
        if name in ('forest','divide','ghost'):
            for i in range(2):
                symbol('fireflies'+str(i),repeat(12,lambda _: ember(roll(201),roll(72),roll(2,4))))
                body += group(motion('float',strip('fireflies'+str(i),43,201),13+i*2,i*6),'class="particles"')
    elif name in ('neon','iron'):
        tile('windows', 6, 8, path(A,'M0 0h2v1H0ZM3 4h2v1H3Z')+path(B,'M3 2h2v1H3ZM0 6h2v1H0Z'))
        def rooftop(i):
            x = i*14
            h = roll(8,43)
            return at(x, 0, path(E,f'M0 0v-{h}h15V0Z')+fade(.66,path('url(#windows)',f'M1 0v-{h-2}h12V0Z')))
        symbol('blocks', repeat(21,rooftop))
        body += fade(.54,strip('blocks',68,294)) + strip('blocks',79,294,73)
        if name == 'neon':
            # Recessed illuminated terraces with skybridges and transit trails.
            body += path(F,'M-35 82V37H-27V22H-19V11H-12V-16H-11V10H-5V26H-1V50H10V26H14V17H23V28H25V60H40V85Z')
            body += path(A,'M-28 69V27H-20V12H-6V25H-3V50M10 29H24V65M-4 57H21',1)
            body += path('#00e5eb','M-16 28V18M-23 38V64M17 29V21M20 23V40M-4 53H13',.8)
            body += motion('blink',path(B,repeat(14,lambda i:f'M-18 {31+i*3}h10'),.82),8,3)
            body += motion('pulse',ember(-12,9),7,3)
            symbol('jet', path(B,'M-19 1H2L11 0H3L0-1H-4L-10 0ZM-1 0-6-4H-3L2-1Z')+ember(-4,0,2))
            body += motion('charge',strip('jet',19,255),18,5,255)
            body += water(82)
            body += path(F,f'M-{width} 65H{width}V74H-{width}Z')
            symbol('pier',path(F,'M-4 70H4V157H-4ZM-13 72H13L0 81Z'))
            body += strip('pier',0,62,22)
            tram = path('#88eaff','M0 64V60H46L55 64Z') + path(B,'M0 65H50',.76) + ember(53,64)
            tram += path(E,repeat(8,lambda i:f'M{i*6+1} 61h4v2h-4Z')) + dot(0,63,1.1,A)
            symbol('tram',tram)
            body += motion('charge',strip('tram',0,172),5,3,172)
        else:
            symbol('works',path(F,'M0 0V-26L32-13V-28L63-11V-30H69V-12H74V-41H81V-17H111V-24L133-14V-28L162-14V0Z')+
                path('url(#windows)','M6-12H51V-3H6ZM72-12H110V-4H72Z')+path(A,'M74-35H81M74-38H81',1.5))
            body += strip('works',84,161,37)
            body += field(F,84)
            for i, x in enumerate([-44,-26,0,32,53]):
                h = (109 if login else 69) - abs(x)*.65
                body += at(x,75,path(F,f'M-5 0L-3 -{h:.1f}H3L5 0Z')+path(A,f'M-3 -{h-3:.1f}h6M-3 -{h-7:.1f}h6',2))
                body += motion('blink',ember(x,75-h),5+i,i)
                body += motion('rise',at(x,73-h,fade(.58,oval(0,0,6,5,'url(#mist)')+oval(3,-6,10,14,'url(#mist)')+oval(8,-12,15,8,'url(#mist)'))),9+i,i*3)
            body += path(E,'M-78 68H-24V47L0 31 22 47V72H58V100H-78Z')
            body += path(A,'M-25 70V49L0 35 24 49V70M-51 65H-24M24 65H54M-22 51H22',.85)
            body += motion('pulse',path(B,repeat(9,lambda i:f'M{i*4-16} 54v13'),1.4),6)
            body += motion('pulse',oval(0,61,37,21,'url(#glow)'),4,1)
            body += path(F,'M-14 84V72H14V84M-9 76V85H9V76Z')
            symbol('pipe',path(C,'M0 0h87M0 4h87M12-2v8M16-2v8',1))
            body += strip('pipe',86,86)
            body += group(motion('rise',strip('fire',80,222),9,4),'class="particles"')
            symbol('fire',repeat(23,lambda _:dot(roll(217),-roll(58),.54,B)))
    elif name in ('station','singularity'):
        sky += field('url(#stars)',horizon)
        symbol('meteor',path(B,'M0 0l18-5L3 0Z')+ember(0,0,1.6))
        body += group(motion('charge',strip('meteor',15,343),27,8,-343),'class="particles"')
        if name == 'singularity':
            # A lensed inner disk and brighter, foreshortened foreground band.
            disk = repeat(6, lambda i: f'<circle r="{19+i*3}" stroke="{[B,A,C][i%3]}" stroke-width="{1+(i%2)}" fill="none" stroke-dasharray="{roll(8,62)} 3 13 2"/>')
            disk += ember(0,-24,3) + ember(31,0,2)
            shadow = dot(0,0,17,F) + dot(0,0,14,E)
            warp = path('url(#sun)','M-71 0Q-31-3-23-13C-13-34 13-34 23-13Q29-4 71 0Q19 1 19-8C11-29-14-26-19-8Q-20-1-71 0Z')
            disk = dot(0,0,49,'url(#glow)') + motion('ring',disk,57) + shadow + warp + \
                group(motion('ring',disk,24), 'transform="scale(2.5 .19)"')+path(B,'M-190 0Q-14 5 181 0',1)
            body += at(0,center+4,group(disk,'transform="rotate(-9)"'),1.75 if login else 1)
            symbol('cloud', oval(0,10,149,9,'url(#glow)')+path(C,'M-60 0L37-7 0-3Z'))
            body += motion('drift',strip('cloud',71,280,139),66,21,23)
        else:
            body += at(0, 82, oval(0,48,325,68,'url(#sun)')+oval(0,50,328,68,C)+oval(0,59,352,73,D))
            body += at(88 if login else 122,-19 if login else 22,dot(0,0,17,'url(#sun)')+dot(5,-2,18,E))
            symbol('craft',path(E,'M-3-5H3V5H-3ZM-16-7H-5V7H-16ZM5-7H16V7H5Z')+path(B,'M-16 1H16M-9-6V6M10-6V6',.8))
            body += motion('charge',strip('craft',36,319,147),100,14,319)
            tile('solar',5,4,path(E,'M0 0H5V4H0Z')+path(C,'M0 0H5V4',.4))
            pane = path('url(#solar)','M-61-12H-17V12H-61ZM17-12H61V12H17Z')
            pane += path(B,'M-61-12H-17V12H-61ZM17-12H61V12H17ZM-63 0H63',.75)
            pane += motion('blink',ember(-63,0,5)+ember(63,0,5),4,1)
            hub = path(F,'M-15-9H15V9H-15ZM-5-31H5V29H-5Z')+path(B,'M0-35V35M-4-26H4M-4-23H4',.74)
            wheel = f'<circle r="22" fill="none" stroke="{E}" stroke-width="4"/><circle r="22" fill="none" stroke="{B}" stroke-width="1" stroke-dasharray="9 1 1 1"/>'
            wheel += repeat(8,lambda i:group(path(A,'M0 0V-22',.9),f'transform="rotate({i*45})"'))
            hub += motion('ring',wheel,32)+dot(0,0,8,F)+dot(0,0,5,B)+dot(0,0,4,C)+motion('blink',ember(0,-35),8,2)
            body += at(0,center,group(pane+hub,'transform="rotate(-16)"'),1.48 if login else 1)
    elif name == 'grid':
        sun = dot(0,0,28,'url(#sun)')+path(C,repeat(11,lambda i:f'M-30 {i*2.2:.1f}h60'),.72)
        defs.append('<clipPath id="sun-mask"><circle r="28"/></clipPath>')
        body += at(0,center,group(sun,'clip-path="url(#sun-mask)"'),1.48 if login else 1)
        ridge('range', D, 18)
        body += strip('range',64,324)
        body += field(F,64)
        symbol('vanish',path(A,repeat(20,lambda i:f'M0 64L{i*33-310} 167'),.42))
        body += strip('vanish',0,360)
        tile('grid', 15,16,path(B,'M0 2H15M0 10H15',.55))
        defs.append('<clipPath id="floor"><rect x="-3000" y="65" width="6000" height="128"/></clipPath>')
        body += group(motion('tide',field('url(#grid)',40),2),'clip-path="url(#floor)"')
        body += motion('pulse',path(B,f'M-{width} 64H{width}',1.25),6,3)
        body += path(E,'M-24 80-20 63-10 57H10L20 63 24 80Z')
        body += path(B,'M-24 78H24L21 64H-21ZM-20 64-10 57H10L20 64',.78)
        lamps = path(A,'M-21 69H-7M7 69H21',3)
        # Tail lights fall away from the vanishing point across the road.
        lamps += oval(-14,69,17,5,'url(#glow)')+oval(14,69,17,5,'url(#glow)')
        lamps += fade(.64,path('url(#sun)','M-22 82H-8L-15 97H-34ZM22 82H8L15 97H34Z'))
        body += motion('pulse',lamps,3)+path(B,'M-21 68H-7M7 68H21',.98)
    elif name == 'stream':
        wire = repeat(8,lambda j:path([C,A,B][j%3],f'M0 {j*4}H{j*6+8}l12 8h56l12-8H160',.58))
        symbol('trace',wire+dot(64,12,2,B))
        symbol('signal',path(B,'M0 0h33',1.5)+ember(33,0,4))
        for k in range(4 if login else 3):
            body += fade(.62,strip('trace',top+k*33,160,k*13))
            signal = motion('charge',strip('signal',top+15+k*33,197,k*27),6+k,k*2,197)
            body += group(signal, 'transform="scale(-1 1)"') if k == 1 else signal
        frame = path(F,'M-42-17 0-35 42-17V16L0 35-42 16Z')
        frame += path(A,'M-42-17 0-35 42-17V16L0 35-42 16ZM-42-17 0 0 42-17M0 0V35',1.1)
        frame += repeat(6,lambda k: path(B,f'M-37 {k*4-10}l31 13M37 {k*4-10}l-31 13',.55))
        frame += motion('pulse',path(B,'M-28-18 0-30 28-18 0-6Z')+ember(0,-17,21),4)
        if login:
            body += strip('trace', 88,160,37)
            body += motion('charge',strip('signal', 100,197),8,2,-197)
        body += at(0,center+7,frame,1.6 if login else 1)
    else:
        raise ValueError(name)
    if login:
        defs.append(gradient('veil',[(0,F,.9),(.35,E,.58),(.75,F,0),(1,F,.08)]).replace('x2="0" y2="1"','x2="1" y2="0"'))
        # Bring the artwork below the horizon with a secondary set of lights.
        if name in ('neon', 'iron'):
            body += path(F,'M-70 90H-36L-51 138H-231V59H-148V85H-70ZM98 79H220V136H72Z')
            body += path(C,'M-133 135-78 92H-38M134 112H96L83 135',1)
        # Fine foreground details survive login crops but would clutter a short header.
        if name in ('forest', 'divide', 'ghost', 'storm'):
            # Stagger the banks and let the wavelets widen toward the viewer.
            body += path(F,'M-96 85L-50 91-70 94-31 98-53 103-30 107-44 110-24 119-39 121-15 133H-122ZM95 90L45 94 62 96 23 101 38 104 30 107 53 109 12 116 27 120 10 132H112Z')
            body += fade(.55,path(C,'M-70 94L-31 98-53 103M-44 110L-24 119M62 96L23 101 38 104M53 109L12 116 27 120',.55))
            glints = path(B,'M1 93h10M-7 98H8M-12 104H4M-8 109H12M-17 118H5M-14 125H-5',.58)
            body += motion('drift',fade(.63,glints),8,4,3)
        elif name == 'neon':
            body += path('#00e5eb','M-96 116l28-21h23M92 125l6-9h25',.64)
            body += path(B,'M-42 73V105M22 74V104M84 74V105',.44)
            body += motion('pulse',ember(22,104,5)+ember(-42,104,4),6,2)
        elif name == 'iron':
            body += path(E,'M-88 102H99V109H-88Z')
            body += path(C,'M-88 102H99M-88 108H99M-35 102V108M-32 102V108M37 102V108M40 102V108',.65)
            body += path(B,'M-14 87H14L21 104H-21Z',.55)
            body += motion('pulse',fade(.6,oval(0,92,17,8,'url(#glow)')),4,1)
        elif name == 'station':
            # A network of settlements on the dark side.
            body += fade(.48, path(A,'M-74 99L-57 106-43 104-17 112-9 109M-17 112L-30 122M24 92L37 98 54 95 68 103',.38))
            lights = ''.join(ember(x,y,2.8) for x,y in [(-57,106),(-43,104),(-17,112),(37,98),(68,103)])
            body += motion('pulse',lights,7,1)
        elif name == 'singularity':
            halo = path(B,'M-61-4A62 62 0 0 1-8-61M13 60A62 62 0 0 1-34 51M54 28A61 61 0 0 1 41 45',.4)
            halo += path(C,'M-61-20L-55-34-52-32ZM-39-46L-30-51-32-49ZM59 9L62 5 62 11Z')
            body += at(0,30,motion('ring',fade(.75,halo),84,7))
        elif name == 'grid':
            body += path(F,'M-23 76H-14V82H-23ZM23 76H14V82H23Z')
            body += path(C,'M-13 62L-8 59H8L13 62ZM-6 72H6V76H-6Z')
            body += path(B,'M-17 68V70M-12 68V70M12 68V70M17 68V70M-6 75H6',.58)
        elif name == 'stream':
            body += path(F,repeat(6,lambda i:f'M-52 {f(17+i*6.4)}l13 5.4M52 {f(17+i*6.4)}l-13 5.4'),1.8)
            body += motion('blink',repeat(6,lambda i:ember(48,19+i*6.4,2.2)),5,1)
            body += path(A,'M-18 5Q0-11 18 5Q0 21-18 5ZM-24 5Q0-18 24 5Q0 28-24 5Z',.95)
        scene = group(sky+body+field('url(#depth)'),'transform="translate(1290 302) scale(5.9)"')
        scene += path('url(#veil)','M0 0H1920V1080H0Z')
        spec = 'viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice"'
    else:
        spec = 'width="100%" height="100%" viewBox="-210 0 420 100" preserveAspectRatio="xMidYMid meet"'
        scene = sky+body+field('url(#depth)')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" {spec}>\n<title>Crimson Core / {title}</title>\n'
            + '<defs>\n' + '\n'.join(defs) + '\n</defs>\n' + scene + '\n</svg>\n')

def circuit_board():
    """Route a board on a wrapping grid. Reserve diagonals as well as pads."""
    rng = Random('Crimson Core / PCB')
    size = 48
    occupied, diagonals = set(), set()
    tracks, parts, pins = [], [], []
    directions = [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]

    def point(x, y):
        return (x % size, y % size)

    def route(start, direction, length, pin=False):
        x, y = start
        line = [start]
        cells, cuts = {start}, set()
        for i in range(length):
            turn = rng.choice([-1, 1])
            choices = [0, turn, -turn] if rng.random() < .79 else [turn, 0, -turn]
            for delta in ([0] if i < 2 else choices):
                d = (direction + delta) % 8
                dx, dy = directions[d]
                target = point(x + dx, y + dy)
                if target in occupied or target in cells:
                    continue
                if dx and dy:
                    square = point(min(x, x+dx), min(y, y+dy))
                    if square in diagonals or square in cuts:
                        continue
                    cuts.add(square)
                if delta:
                    line.append((x, y))
                direction = d
                cells.add(target)
                x, y = x + dx, y + dy
                break
            else:
                break
        if len(cells) < 6 and not pin:
            return
        occupied.update(cells)
        diagonals.update(cuts)
        line.append((x,y))
        # Continue any crossing trace on the opposite edge, including corners.
        xs, ys = zip(*line)
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                if max(xs)+ox < 0 or min(xs)+ox >= size or max(ys)+oy < 0 or min(ys)+oy >= size:
                    continue
                tracks.append('M' + ' '.join(f'{10*(a+ox)+5} {10*(b+oy)+5}' for a,b in line))
        for a,b in ([(x,y)] if pin else [start,(x,y)]):
            cx, cy = point(a,b)
            parts.append(f'<circle cx="{10*cx+5}" cy="{10*cy+5}" r="2.5"/>')

    # Small packages with parallel exits. Start each run two pitches out
    # so that a neighbouring track cannot obstruct a pin.
    for x,y,r in [(10,12,3),(35,32,2),(30,7,2),(15,37,2)]:
        for i in range(-r-1,r+2):
            for j in range(-r-1,r+2):
                occupied.add((x+i,y+j))
        left, top, side = 10*(x-r)+5, 10*(y-r)+5, 20*r
        parts.append(f'<rect x="{left}" y="{top}" width="{side}" height="{side}" rx="4" stroke-width="2"/>')
        parts.append(f'<circle cx="{left+9}" cy="{top+9}" r="2.5" fill="white"/>')
        for d in range(0,8,2):
            dx,dy = directions[d]
            for i in range(1-r,r):
                a,b = x+r*dx+i*dy, y+r*dy+i*dx
                tracks.append(f'M{10*a+5} {10*b+5}l{20*dx} {20*dy}')
                pin = a+2*dx,b+2*dy
                occupied.add(pin)
                pins.append((pin,d))
    rng.shuffle(pins)
    for pin,d in pins:
        route(pin,d,rng.randrange(5,19),True)
    for _ in range(220):
        start = rng.randrange(size),rng.randrange(size)
        if start not in occupied:
            route(start,rng.randrange(8),rng.randrange(7,23))
    return group('<path d="' + ''.join(tracks) + '"/>' + ''.join(parts),
                 'stroke="white" stroke-width="1.4" stroke-linejoin="round" fill="none"')


def topography():
    """Trace evenly spaced elevations on a periodic height field."""
    n = 40
    def height(x, y):
        u, v = x * tau/n, y * tau/n
        return (sin(u + .7*sin(2*v)) + .84*sin(v - .8*sin(u+v)) +
                .48*sin(2*u + v + .5) + .34*sin(2*v-u) + .22*sin(3*u-2*v+1) +
                .13*sin(4*u+3*v) + .08*sin(5*v-u))

    heights = [[height(x,y) for x in range(n)] for y in range(n)]
    paths = []
    for level in range(-12,13):
        # March one extra cell on each side. Shared edge intersections are
        # identical across adjacent cells, even across the tile boundary.
        links = {}
        for y in range(-1,n+1):
            for x in range(-1,n+1):
                corners = [(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
                values = [heights[b%n][a%n] - level*.26 for a,b in corners]
                edges = []
                for i,(a,b) in enumerate(corners):
                    c,d = corners[i-1]
                    h,k = values[i],values[i-1]
                    if (h > 0) != (k > 0):
                        t = h/(h-k)
                        edges.append((round(120*(a+(c-a)*t)),round(120*(b+(d-b)*t))))
                if len(edges)==4 and (sum(values)>0) == (values[0]>0):
                    edges = edges[1:]+edges[:1]
                for a,b in zip(edges[::2],edges[1::2]):
                    if a != b:
                        links.setdefault(a,[]).append(b)
                        links.setdefault(b,[]).append(a)
        # Join crossings into smooth contours, including closed hilltops.
        lines = []
        starts = [p for p in links if len(links[p])==1] + list(links)
        for start in starts:
            if start not in links:
                continue
            chain = [start]
            while chain[-1] in links:
                prev = chain[-2] if len(chain)>1 else None
                dest = next((p for p in links.pop(chain[-1]) if p!=prev),None)
                if dest is None:
                    break
                chain.append(dest)
            if len(chain)<3:
                continue
            if chain[0]==chain[-1]:
                chain.append(chain[1])
            def middle(a,b):
                return f'{(a[0]+b[0])//2} {(a[1]+b[1])//2}'
            lines.append('M'+middle(*chain[:2])+'Q'+' '.join(
                f'{a[0]} {a[1]} {middle(a,b)}' for a,b in zip(chain[1:],chain[2:])))
        if lines:
            paths.append(path('white',''.join(lines),16 if level%5==0 else 10))
    return group(''.join(paths),'transform="scale(.1)"')


def textures():
    for key, shape in [('circuit',circuit_board()),('terrain',topography())]:
        yield 'texture-' + key + '.svg', (
            '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="480" viewBox="0 0 480 480">'
            f'<title>Crimson Core / {key}</title>{shape}</svg>\n')
    rng = Random('Crimson Core')
    hexes = path('white','M0 16 28 0 56 16V48L28 64 0 48ZM56 16 84 0 112 16V48L84 64 56 48ZM28 64V96M84 64V96M0 112 28 96 56 112 84 96 112 112',1)
    rain = repeat(8,lambda x:fade(.3+.1*(x%4),repeat(10,lambda y:at(x*14,y*11+rng.randrange(3),
        path('white','M1 0H5V7H1ZM1 7 5 0' if rng.randrange(2) else 'M1 2 3 0V7M1 7H5',1)))))
    for key, shape in [('hex',hexes),('rain',rain)]:
        height = 96 if key == 'hex' else 112
        yield 'texture-' + key + '.svg', (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="112" height="{height}">'
            f'<title>Crimson Core / {key}</title>{shape}</svg>\n')


def originals():
    for key in CREATIONS:
        yield key + '-wide.svg', generate(key, False)
        yield 'login-' + key + '.svg', generate(key, True)
    yield from textures()
