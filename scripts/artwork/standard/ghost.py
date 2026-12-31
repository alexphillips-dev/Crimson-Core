"""Ghost Station. One-point perspective under the abandoned arched concourse."""
from .studio import A, B, W, at, dim, dot, el, l, many, n, p, pair, rect, ref, u


def compose(s):
    r, move = s.roll, s.move
    night, tile, jade, silver = '#030b13', '#215055', '#448782', '#adf4d9'
    brass = '#e0bc75'
    cyan = s.halo('mist', '#4ddbd6')
    yellow = s.halo('train', '#ffaf44')
    y = 69 if s.login else 66
    image = s.field(s.grad('mortar', night, '#17363a', tile), end=y)
    image += s.strip('tiles', 64, 0, l('M0-50V68M32-50V68' + many(13, lambda j:f'M0 {j*10-50}h64'), night, .5))
    image += s.field(s.grad('floor', jade, '#102b36', night), y)
    # Receding arch ribs and striplights. The cable droop is above the platform.
    image += pair(l('M29 27L294-50M34 32L513-48M32 47L290 16', night, 2.5) +
                  l('M22 19L89-50M30 22L175-50', silver, 2.3) +
                  l('M38 24Q72 33 100 14Q173 28 261-10', night, 1.1))
    vault = 'M-54 0V-13a54 54 0 0 1 108 0V0'
    image += at(0, y, p(vault, night) + many(5, lambda i:at(0, 0, l(vault, tile if i%2 else jade, 4 if i%2 else 1), 1-.107*i)))
    # Pillars pair polished tile, brass inlays and a dark stone plinth.
    column = rect(-12, -146, 24, 146, night) + rect(-2, -146, 12, 146, tile) + rect(6, -146, 4, 146, jade)
    column += l('M9-145V-5M-11-84H8', silver, .7) + rect(-15, -14, 30, 14, '#061d27')
    column += l('M-16-15H16M-15-78H15M-15-73H15', jade, 3)
    column += l('M-6-18V-51H-3V-60H0V-68H3V-51H6V-18M0-58V-18', brass, .9)
    s.define('column', column)
    if s.login:
        image += u('column', -47, 71, .63) + u('column', -69, 78, .91) + u('column', -114, 89, 1.4)
        image += u('column', -201, 120, 2.6)
        image += l('M37 68L98 72M38 55L99 38M44 47L106 18M47 40L112-4', night, 1.9)
    else:
        image += pair(''.join(u('column', x, 66 + x*.033, .54 + x*.0024) for x in (62, 99, 156, 246, 396, 649, 902)))
        image += s.strip('lamps', 170, 16, el(82, 0, 76, 18, cyan) + rect(52, -1, 60, 1.8, silver))
    # Rails, screen-left bench with a red scarf, and fractured reflections.
    image += pair(p('M5 65L181 144H234L9 65Z', night) + l('M7 65L208 144', silver, 1.4) +
                  l('M18 67L354 141', brass, 1.4))
    image += many(11, lambda i:l(f'M{n(-6-i*i*1.35)} {n(67 + i*i*.61)}h{n(12 + i*i*2.7)}', night, .6 + i*.14))
    image += move('ripples', dim(.55, l(many(88 if s.login else 33, lambda i:
        f'M{r(-209, 116)} {r(78, s.bottom)}h{r(3, 22)}'), silver, .42)), 6)
    image += move('drift', dim(.46, el(-20, 63, 145, 14, cyan) + el(20, 70, 196, 8, cyan)), 16, 3, 16)
    image += move('approaching', el(0, 58, 46, 18, yellow) +
                  pair(s.lamp(6, 58, 7, 'train') + el(8, 79, 1.4, 13, yellow)), 21, 4)
    clock = dot(0, 0, 15, night) + dot(0, 0, 13, brass) + dot(0, 0, 11, W)
    clock += l('M-5-4L0 0 8-5', night, 1.4) + many(12, lambda j:at(0, 0, l('M0-11V-9', night, 1), 1, j*30))
    clock += move('ring', l('M0 2V-9', A, .5), 60)
    # Sway a loose strap about its attachment under the clock.
    clock += at(0, 15, move('track', l('M0 0q4 6 0 11', brass, .8), 13))
    x, z = (-83, 5) if s.login else (-194, 28)
    image += at(x, z, l('M-35-11H0V0', night, 3) + clock)
    bench = p('M-29 0V-8H-31V-23H30V-8H32V-5H30V0H27V-5H-26V0Z', night)
    bench += l('M-28-19H28M-28-15H28M-28-11H28M-32-7H32', '#805a42', 2)
    bench += p('M-16-24H-7L-4-8-8 1H-13L-11-8Z', A) + l('M-12-21L-8-9-10 2', B, .65)
    image += at(-88 if s.login else -183, 86 if s.login else 74, bench)
    image += at(65 if s.login else 123, 74, rect(-2, -46, 4, 46, night) + rect(-7, -48, 14, 19, night) +
                dot(0, -39, 5, A) + move('pulse', dot(0, -39, 18, ref('glow')) +
                el(18, 14, 21, 4, ref('glow')), 4) + dot(0, -39, 1.6, W))
    # Bracket the platform clock and interrupt the reflected light at the
    # joints in the ceramic tiles. A narrow ribbon of brass runs on each side.
    image += at(x, z, l('M-32-19Q-29-27-13-22T-1-16V-13M-9-11L-15-4', brass, 1.2))
    image += l('M-20 67L-334 140M19 67L331 140', brass, .73, '2 2')
    image += dim(.42, l(many(10, lambda i:f'M-770 {n(71 + i*i*.82)}h1540'), night, .63))
    image += dim(.52, l(many(20, lambda i:f'M0 64L{(i-10)*322} 140'), night, .49))
    image += at(0, 0, l('M-20 0L-6 17M0 0V16M20 0L6 17', '#06212a', 1))
    image += move('drift', dim(.32, el(-52, 66, 170, 7, cyan) + el(84, 68, 64, 7, cyan)), 22, 7, -22)
    if s.login:
        # The low camera catches both reflections in the puddles. Chipped
        # masonry, hanging wire and individual steam wisps break up the tile.
        image += l('M-186-26Q-158 30-128-27Q-103 2-83-30Q-60 31-34-12Q-28 16-16 9', night, 2)
        image += l('M-186-17Q-151 24-128-34Q-112-9-108-21M-58-33Q-55 14-41-15', night, .8)
        image += l('M-4-46L-1 3M8-46L3 4M-33-46L-9 2', silver, .74)
        image += many(16, lambda j:at(-171 + j*9, r(25, 65), p('M-1 0L-2-1 0-3 1-2 4-4 6-4 2-1Z', night), r(2, 11)/10))
        image += l('M8 67L228 140M-8 67L-228 140', jade, 1.2)
        image += move('pulse', l('M68 82h14m-10 2h24M79 86h7M83 90h16M88 94h32', A, 1), 4)
        image += at(-111, 89, p('M-13 0L-8 1 4 3 21 9 18 21 20 29-14 12Z', night))
        image += dim(.68, l(many(75, lambda i:f'M{r(-108, 108)} {r(88, 133)}h{r(1, 11)}'), jade, .48))
        image += move('pulse', el(-47, 97, 7, 23, cyan) + el(-121, 103, 17, 30, cyan), 6)
        image += l('M-119 66H-62M-115 65H-61', brass, .45)
        image += p('M-114 73H-107L-104 82-107 88-112 87Z', A)
    return image
