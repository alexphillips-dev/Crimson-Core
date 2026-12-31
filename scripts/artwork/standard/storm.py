"""Stormfront. Cape observatory in a squall with a revolving Fresnel light."""
from .studio import B, C, D, E, F, W, H, at, dim, el, g, l, many, p, rect, u


def compose(s):
    r, move = s.roll, s.move
    fog = s.halo('fog', '#c1e9ff')
    sky = s.field(s.grad('cloud', F, '#202347', '#473552', C, B), end=71)
    cloud = many(10, lambda i:el(16 + i*33, r(10), 62, r(7, 21), '#151327'))
    sky += move('drift', s.strip('banks', 305, -7, cloud), 19, 4, 24)
    sky += s.strip('cape', 611, 71, p('M0 0L33-5 40-14 80-10 129-5 164-16 226-6 277-10 302 0H324L340-12 416-33 446-29 507-7 572-3 611 0Z', D))
    # Separate flashes light the cloud interiors. Their small areas stay local.
    flash = el(4, -7, 52, 45, fog) + p('M-20-75L14-20 0-7 13-9-12 35 6 0-7 2 8-19Z', W)
    flash += l('M3 9L18 6 30 18M9-15L-4-10-9-13-24 0', B, .63)
    s.define('bolt', flash)
    sky += move('thunder', u('bolt', -65, 32) + u('bolt', 409, 27), 15, 4)
    sky += move('thunder', u('bolt', 69, 3) + u('bolt', -449, 32), 23, 11)
    sea = s.field(s.grad('sea', '#7e566f', '#35425c', E, F), 71)
    waves = many(13, lambda j:f'M{r(240)} {r(13)}q14-4 25-2l-12 1 10 1Z')
    sea += move('ripples', dim(.55, s.field(s.tile('surf', 270, 13, p(waves, '#d3dfeb')), 72)), 7)
    sea += move('drift', s.strip('swell', 287, 91, p('M0 0Q34-13 74-6T182 0Q229-15 265-3L287 0V56H0Z', E) +
              l('M4-2Q34-13 72-7M192-3Q230-16 261-5', B)), 8, 2, 16)
    cliff = p('M-85 128L-75 106-32 85-25 69 12 58 40 63 77 80 98 93 277 116V150H-255Z')
    cliff += l('M-79 115L-62 104-45 99-36 89M-25 82L-20 72-8 70-16 88M4 61L-4 87M22 62L25 76 48 86', C, 1.7)
    tower = p('M-10 0L-6-46H6L10 0Z', B) + p('M-2 0L-1-46H6L10 0Z', '#36435a')
    tower += p('M-8-16H8L7-26H-7ZM-7-33H7V-41H-7Z', C) + rect(-6, -55, 12, 10)
    tower += p('M-10-56L0-62 10-56Z') + l('M-10-45H10M0-60V-66M-3-9V-16M-3-30V-33', F, 1.8)
    tower += at(0, -50, move('track', dim(.37, p('M0 0L-145-12V40Z', W)), 19) + s.lamp(0, 0, 8, 'light'))
    tower += move('blink', s.lamp(0, -63, 4), 5) + move('blink', s.lamp(22, -10, 4), 5, 1)
    tower += move('blink', s.lamp(-14, -4, 3), 5, 3)
    tower += p('M7-2V-6L19-12 32-4V0Z') + l('M12-5h3m2 0h3m2 0h3', H, 2)
    tower += l('M-8-45V-48H8V-45M-8-54V-56H8V-54M-5-54V-47M5-54V-47M-9-32H9M-10-17H10', F, .8)
    tower += p('M-5 0V-5Q-3-9-1-5V0ZM-12 0H11L14 3H-14Z')
    tower += l('M-2-54H2M-6-44H4', W, .67)
    cliff += p('M-34 83L-17 67 2 62 43 66 20 74-4 71-27 85Z')
    cliff += l('M-28 101L-12 87-3 90 1 78 23 83 28 91 46 97M-46 112L-12 96-9 105 14 99 41 111M28 68L52 79 62 87', E, 2)
    cliff += l('M-25 76L-15 71-7 71M-36 94L-20 86M-6 90L-11 98M47 78L61 88', C, .9)
    shoal = p('M0 22L27 11 48 9 57 4 62 7 81 8 88 14 113 9 160 23 211 21 226 18 281 22V59H0Z')
    sea += s.strip('breakwater', 281, 79, shoal + l('M19 13L32 8 49 8 57 4M87 16L113 9 125 12', B, .76))
    ship = p('M-20-4H18L15 0H-14ZM-11-4V-10H-1V-5ZM-4-8V-15H-3V-7Z') + l('M-11-8H-3', H, 1, '1 1')
    sea += move('drift', at(-95, 74, ship, .65) + at(199, 73, ship, .49), 24, 9, 11)
    art = sky + sea + cliff + at(0, 64, tower, 1.53 if s.login else .89)
    art += move('rise', dim(.75, l(many(38, lambda i:f'M{r(-56, -22)} {r(80, 98)}l-1-2'), W)), 6, 2)
    if s.login:
        art += p('M-240 15L-188 57-164 56-155 64-123 69-96 95-70 99-33 140H-240Z')
        art += l('M-214 19L-142 88-79 104-47 140M-102 91L-66 140', '#323455', 4)
        art += l('M-79 104L-70 103-39 134M-214 26L-169 64M52 78L84 98M46 101L101 113', '#2f2e49', .8)
        art += move('rise', dim(.57, l(many(62, lambda j:f'M{r(-141, 54)} {r(88, 139)}l2-4'), '#e1e5ff', .41)), 7, 4)
        art += at(26, 70, rect(-2, -27, 4, 27) + at(0, -27, move('track', p('M-14-8Q-2 10 12-9Z', E) +
                     l('M-13-8L0-14 11-8M0-14V0', F, 1.3), 13)))
    rain = s.tile('rain', 96, 24, l(many(24, lambda i:f'M{r(95)} {r(14)}v{r(2, 11)}'), B, .41))
    return art + g(move('shower', dim(.46, s.field(rain, s.top-25)), 1.45), 'transform="matrix(1 0 -.33333 1 0 0)"')
