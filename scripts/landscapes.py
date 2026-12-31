"""Build the original Crimson Core panorama and sign-in families.

Header geometry is normalized to 100 units tall with scenery extending past
ultrawide viewports. Login scenes use a taller composition and heavier detail
beside the panel. Only sign-in files contain an autonomous SVG timeline.
"""
from math import sin, tau
from random import Random

from artwork.standard.studio import render

CREATIONS = {
    'storm': 'Stormfront', 'neon': 'Neon District', 'singularity': 'Event Horizon',
    'ghost': 'Ghost Station', 'divide': 'Midnight Divide', 'iron': 'Iron Cathedral',
    'grid': 'The Grid', 'forest': 'Silent Forest', 'station': 'Orbital Station', 'stream': 'Data Stream',
}


def f(num):
    return str(round(num, 2)).removesuffix('.0')


def path(color, d, width=0):
    ink = f'stroke="{color}" stroke-width="{width}" fill="none"' if width else f'fill="{color}"'
    return f'<path {ink} d="{d}"/>'


def group(shape, attrs):
    return f'<g {attrs}>{shape}</g>'


def fade(opacity, shape):
    return group(shape, f'opacity="{opacity}"')


def at(x, y, shape, size=1):
    return group(shape, f'transform="translate({f(x)} {f(y)}) scale({size})"')


def generate(name, login):
    return render(name, CREATIONS[name], login)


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
        # Silk-screen contact bars and a smaller exposed thermal pad.
        parts.append(f'<path d="M{left+8} {top+side-8}h{side-16}m-8 -4h8" opacity=".65"/>')
        parts.append(f'<rect x="{left+side//2-6}" y="{top+side//2-6}" width="12" height="12" fill="white" opacity=".34"/>')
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
            paths.append(fade(1 if level%5==0 else .94, path('white',''.join(lines),16 if level%5==0 else 10)))
    return group(''.join(paths),'transform="scale(.1)"')


def textures():
    for key, shape in [('circuit',circuit_board()),('terrain',topography())]:
        yield 'texture-' + key + '.svg', (
            '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="480" viewBox="0 0 480 480">'
            f'<title>Crimson Core / {key}</title>{shape}</svg>\n')
    rng = Random('Crimson Core')
    # Adjacent tiles share the vertical edges at x=0/112.
    hexes = path('white','M0 16 28 0 56 16 84 0 112 16M0 48 28 64 56 48 84 64 112 48M0 16V48M56 16V48M112 16V48M28 64V96M84 64V96',1.2)
    hexes += fade(.50,path('white','M7 20 28 8 49 20M63 45 84 57 105 45',1))
    hexes += '<circle cx="56" cy="48" r="2.4" fill="white"/>'
    # Each lane is a loop with a staggered head and a fading binary trail.
    digits = ('M1 0H5V7H1ZM1 7 5 0','M1 2 3 0V7M1 7H5')
    rain = ''
    for x in range(8):
        start, length = rng.randrange(10), rng.randrange(6,11)
        for age in range(length):
            rain += fade(f((1-age/length)**1.4), at(x*14+3,(start-age)%10*11+2,
                path('white',rng.choice(digits),1)))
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
