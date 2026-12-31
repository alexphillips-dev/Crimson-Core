"""The Grid. Rear chase camera through a sequence of highway portals."""
from .studio import A, B, C, D, E, F, W, H, I, at, dim, el, g, l, many, p, rect, ref, u


def compose(s):
    r, move = s.roll, s.move
    lane = s.halo('gel', '#a388fc')
    art = s.field(s.grad('highway', '#14182c', '#302458', C, A), end=54)
    art += s.strip('facades', 342, 55, p(many(27, lambda i:f'M{i*13} 0v-{r(4, 47)}h14V0Z'), E) +
        l('M40-1V-24M43-3V-19M71-4H111M140-12H180M220-3V-33M282-3V-23', C, 1.25))
    edge = p('M5 0V-9H49V0ZM71 0V-25L78-32H90V0ZM103 0V-18H121V0ZM182 0V-38H211V0Z', F)
    edge += l('M10-6H44M74-21H87M184-32H208M184-26H208M103-12H119M184-20H208', B, 1.4, '2 2')
    edge += l('M80-30V-39M195-38V-54M189-39V-46M107-20H124', F, 1.1) + s.lamp(195, -53, 3)
    art += s.strip('city', 229, 54, edge)
    art += el(0, 45, 111, 34, ref('glow'))
    art += s.field(s.grad('road', '#704572', E, F), 54)
    art += l('M-8 54L-352 140M8 54L352 140M-3 54L-120 140M3 54L120 140', I, .9)
    gate = p('M-134 34V-21L-97-66H97L134-21V34H124V-20L93-58H-93L-124-20V34Z')
    gate += l('M-123 28V-18L-91-57H91L123-18V28', '#c094f4', 2.4)
    gate += l('M-95-62H94', A, 2.6, '21 3') + rect(-91, -48, 43, 14) + rect(48, -48, 43, 14)
    gate += l('M-80-44L-75-39-70-44M70-44L75-39 80-44', W, 2)
    gate += l('M-131 25V-18M131 25V-18', C, 5, '3 3')
    s.define('portal', gate)
    arches = many(6, lambda k:u('portal', 0, 0, 2**(k-4)))
    s.defs.append('<clipPath id="street"><path d="M-3000-52H3000V62H-3000Z"/></clipPath>')
    art += g(at(0, 54, move('race', arches, 7)), 'clip-path="url(#street)"')
    # Side barriers, delineators and reflectors pass along the road edges.
    art += s.strip('walls', 184, 61, rect(0, 0, 184, 20) + rect(0, 2, 183, 2, A) +
                 l('M0 16H184', I, 1.7, '18 4') + p('M52 0V-31H59V0Z') + s.lamp(56, -29, 7))
    art += p('M-16 54H16L343 141H-343Z', s.grad('asphalt', C, E, F))
    art += l('M-15 54L-331 141M15 54L331 141', W, 1.45)
    art += l('M-11 54L-248 141M11 54L248 141', A, 2.4)
    art += l('M-5 54L-103 141M5 54L103 141', I, .7, '3 5 10 17')
    texture = s.tile('cross', 56, 16, rect(0, 0, 56, .58, '#b26da9'))
    s.defs.append('<clipPath id="run"><path d="M-16 54H16L343 141H-343Z"/></clipPath>')
    art += g(move('tide', dim(.66, s.field(texture, 38)), 1.9), 'clip-path="url(#run)"')
    art += l('M-70 69L-325 127M70 69L325 127', H, 1.75, '4 2 10 14')
    art += l('M-97 72L-321 121M97 72L321 121', I, .76, '14 5')
    art += dim(.6, l('M-332 53H-132M141 53H310M288 43H998M-314 41H-1192', A, 1.6, '23 5 6 2'))
    art += el(0, 72, 82, 16, lane)
    car = p('M-42 9L-44-3-33-6-19-18H19L32-6 44-3 42 9 36 13H-36Z')
    car += rect(-40, 7, 10, 10) + rect(30, 7, 10, 10)
    car += p('M-28-5L-18-16H17L28-5Z', s.grad('windscreen', '#bc7af6', C, D))
    car += l('M-44-3L-32-6-19-18H19L32-6 44-3M-40 9H40', I, 1.1)
    car += l('M-29-5H28M-20-12H21M-21-9H23', F, 1.2)
    car += l('M-44-7H44M-34-6V-3M34-6V-3', '#341245', 2)
    car += l('M-42 3H-8M8 3H42', A, 4.5, '8 1')
    car += l('M-42 2H42M-32 8H-16M16 8H32', H, .6)
    car += rect(-6, 6, 12, 4, '#cdcae0') + l('M-35 11h6m-5 2h5M28 11h6m-5 2h6', B, .72)
    car += move('blink', el(-28, 3, 32, 11, ref('glow')) + el(28, 3, 32, 11, ref('glow')), 12, 6)
    if s.login:
        art += l('M-202 113L-115 84M-173 120L-132 98M89 94L112 109M-54 130L-44 118', B, 1.1)
        art += l('M-11 111H11M-13 115H13M-19 127H19M-21 134H21', I, .5)
        art += l('M-216 76L-72 61M74 61L124 66M-220-36L-75 21M88 25L153-12', I, 1.5)
        art += move('pulse', el(-39, 120, 23, 27, ref('glow')) + el(39, 120, 23, 27, ref('glow')), 6)
    art += at(0, 88 if s.login else 66, car, 1.31 if s.login else .82)
    return art
