"""SVG drafting primitives. Scene modules own their composition, light and choreography.

The 100-unit header extends to both sides of the host. Login has 320×180
design units with a quiet left third reserved for the native credentials form.
"""
from importlib import import_module
from random import Random

# Standard anchors resolved by the login palette and the WebGUI tint controls.
A, B, C, D = '#ff4050', '#ffadb0', '#85182e', '#290c20'
E, F, W = '#101326', '#040612', '#fff7de'
H, I = '#ffb549', '#76daf5'


def n(x):
    return str(round(x, 2)).removesuffix('.0') if isinstance(x, float) else str(x)


def many(count, draw):
    return ''.join(draw(i) for i in range(count))


def p(d, c=F):
    return f'<path fill="{c}" d="{d}"/>'


def l(d, c=B, width=.5, dash=None):
    style = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path stroke="{c}" stroke-width="{n(width)}" fill="none"{style} d="{d}"/>'


def rect(x, y, w, h, c=F):
    return p(f'M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}Z', c)


def dot(x, y, r, c):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c}"/>'


def el(x, y, w, h, c):
    return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(w)}" ry="{n(h)}" fill="{c}"/>'


def g(shape, attrs):
    return f'<g {attrs}>{shape}</g>'


def dim(a, shape):
    return g(shape, f'opacity="{n(a)}"')


def trans(x, y, scale=1, angle=0):
    return f'translate({n(x)} {n(y)})' + (f' rotate({n(angle)})' if angle else '') + (
        f' scale({n(scale)})' if scale != 1 else '')


def at(x, y, shape, scale=1, angle=0):
    return g(shape, f'transform="{trans(x, y, scale, angle)}"')


def u(key, x=0, y=0, scale=1, angle=0):
    where = f'x="{n(x)}" y="{n(y)}"' if scale == 1 and not angle else (
        f'transform="{trans(x, y, scale, angle)}"')
    return f'<use href="#{key}" {where}/>'


def ref(key):
    return f'url(#{key})'


def pair(shape):
    return shape + g(shape, 'transform="scale(-1 1)"')


class Plate:
    def __init__(self, name, login):
        self.login = login
        self.roll = Random(name + ('-login' if login else '-wide')).randrange
        self.top, self.bottom = (-50, 140) if login else (0, 100)
        self.defs = []
        self.halo('glow', A)
        self.halo('light', W)

    def define(self, key, shape):
        self.defs.append(g(shape, f'id="{key}"'))
        return key

    def tile(self, key, w, h, shape):
        self.defs.append(f'<pattern id="{key}" patternUnits="userSpaceOnUse" width="{w}" height="{h}">{shape}</pattern>')
        return ref(key)

    def strip(self, key, w, y, shape):
        """Repeat architectural detail without creating hundreds of DOM clones."""
        fill = self.tile(key, w, 480, at(0, 220, shape))
        return at(0, y-220, rect(-3000, 0, 6000, 480, fill))

    def grad(self, key, *tones, horizontal=False):
        end = 'x2="1" y2="0"' if horizontal else 'x2="0" y2="1"'
        body = ''.join(f'<stop offset="{n(i/(len(tones)-1))}" stop-color="{c}"/>' for i, c in enumerate(tones))
        self.defs.append(f'<linearGradient id="{key}" {end}>{body}</linearGradient>')
        return ref(key)

    def halo(self, key, c):
        self.defs.append(f'<radialGradient id="{key}"><stop stop-color="{c}"/>'
                         f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
        return ref(key)

    def field(self, color, top=None, end=None):
        y = self.top if top is None else top
        bottom = self.bottom if end is None else end
        return rect(-3000, y, 6000, bottom-y, color)

    def lamp(self, x, y, r=4, key='glow'):
        return dot(x, y, r, ref(key)) + dot(x, y, r*.16, W)

    def move(self, kind, shape, duration, phase=0, travel=10):
        # A CSS animation for the live shadow tree and a declarative SVG
        # timeline on the isolated login image. Static modes retain the pose.
        if not self.login:
            style = f'--time:{duration}s'
            if phase:
                style += f';--offset:-{phase}s'
            if kind in ('charge', 'drift'):
                style += f';--travel:{travel}px'
            return g(shape, f'class="{kind}" style="{style}"')
        timing = f'dur="{duration}s" begin="-{phase}s" repeatCount="indefinite"'
        opacity = {'pulse':'.34;1;.34', 'blink':'.24;.24;1;.24;.24',
                   'thunder':'0;0;.75;.12;0;0;0;0;0;0', 'approaching':'.28;.28;.32;.9;1;.24;.28'}
        if kind in opacity:
            return g(f'<animate attributeName="opacity" values="{opacity[kind]}" {timing}/>' + shape, '')
        mode, values = {
            'race':('scale', '1;2'), 'ring':('rotate', '0;360'), 'track':('rotate', '-7;9;-7'),
            'shower':('translate', '0 0;0 24'), 'charge':('translate', f'0 0;{travel} 0'),
            'rise':('translate', '0 0;12 -33'), 'float':('translate', '0 0;10 -16;16 -13;23 -28'),
            'drift':('translate', f'{-travel} 0;{travel} 0;{-travel} 0'),
            'ripples':('translate', '2 0;-2 1;2 0'), 'tide':('translate', '0 0;0 16'),
            'courier':('translate', f'{-travel} 0;{travel} 0')
        }[kind]
        fade = (f'<animate attributeName="opacity" values="0;1;1;0" {timing}/>'
                if kind in ('rise', 'float', 'courier') else '')
        return g(f'<animateTransform attributeName="transform" type="{mode}" values="{values}" {timing}/>' + fade + shape, '')


def render(name, title, login):
    s = Plate(name, login)
    art = import_module(f'artwork.standard.{name}').compose(s)
    if login:
        shade = '<linearGradient id="veil"><stop stop-color="#030512" stop-opacity=".87"/>' \
                '<stop offset=".63" stop-color="#040513" stop-opacity="0"/></linearGradient>'
        s.defs.append(shade)
        art = at(1344, 276, art, 6) + rect(0, 0, 1920, 1080, ref('veil'))
        spec = 'viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice"'
    else:
        spec = 'width="100%" height="100%" viewBox="-210 0 420 100" preserveAspectRatio="xMidYMid meet"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" {spec}>\n<title>Crimson Core / {title}</title>\n'
            + '<defs>\n' + '\n'.join(s.defs) + '\n</defs>\n' + art + '\n</svg>\n')
