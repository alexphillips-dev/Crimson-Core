"""Event Horizon. Lensed emission bands and a silhouetted survey craft."""
from .studio import A, B, C, E, F, W, I, H, at, dim, dot, el, l, many, p, rect, ref


def compose(s):
    r, move = s.roll, s.move
    art = s.field(s.grad('space', F, E, '#23102c', F))
    dust = l(many(92, lambda i:f'M{r(320)} {r(-46, 138)}l.7.1'), W, .38)
    art += s.strip('stars', 320, 0, dust)
    trail = 'M-440 23Q-118 30-39 11C-63 47 63 47 39 11Q118 30 440 23'
    art += dim(.48, l(trail, C, 2))
    # Edge-on cyclones seen through the top and bottom folds of the disk.
    glow = s.halo('radiance', '#ff722b')
    accretion = s.grad('hot', C, H, W, H, A, C, horizontal=True)
    body = el(0, 0, 285, 49, ref('glow')) + el(0, 0, 89, 72, glow) + dot(0, 0, 30, F)
    blades = l('M-32-18A36 36 0 0 1 29-21M-28-19Q-8-45 18-29M20 28A35 35 0 0 1-30 20', B, 1.1, '10 3 1 1 8 4')
    body += move('ring', blades, 24)
    body += l('M-410 3Q-80-11-42-19C-15-31 15-31 42-19Q80-11 410 3', A, 1)
    body += l('M-370 5Q-66 6-32-14C-14-37 14-37 32-14Q66 6 370 5', accretion, 2)
    body += l('M-150 1Q-51-7-33-24C-12-46 15-46 34-25Q58-5 172-2', H, 1)
    body += dot(0, 0, 25.5, W) + dot(0, 0, 24.3, '#01020a')
    body += p('M-320 4Q-59-4-24-3T337 4Q98 9 41 13Q3 17-39 12T-320 4Z', accretion)
    body += l('M-201 4Q-61 9-22 5T199 4M-115 1Q-43 5 12 1T154 1', F, .68)
    body += dim(.72, el(3, 4, 215, 5, ref('light')))
    body += move('drift', l('M-97 2H85M-56 7H65M-118 4H178', W, .8, '18 22 1 4 6 2'), 8, 2, 13)
    # A thin lens of compressed material appears below the central shadow.
    body += l('M-119 10Q-44 12-28 20C-12 34 9 36 28 20Q52 10 120 9', B, 1.7)
    body += l('M-80 12Q-36 14-23 22C-5 36 11 32 25 22Q46 11 91 11', A, .9)
    body += move('pulse', el(-26, 3, 22, 8, ref('light')) + el(26, 4, 34, 10, glow), 8)
    art += at(0, 40 if s.login else 48, body, 1.66 if s.login else 1, -11)
    art += move('drift', s.strip('debris', 431, 4, p(many(19, lambda i:f'M{r(144, 385)} {r(0, 105)}l6-2 2 2-4 3Z'))), 32, 12, 36)
    craft = p('M-20-1L-5-3 0-8 2-3 15-2 22 0 5 3-7 4Z')
    craft += l('M-17-1H-4L0-8M7-2L20 0', I, .6) + rect(-12, -10, 4, 19) + s.lamp(-17, 0, 3)
    art += at(-61 if s.login else -153, 91 if s.login else 79, move('drift', craft, 27, 7, 14), .84 if s.login else .61, -8)
    if s.login:
        art += p('M-231 65L-180 88-133 100-111 127-54 140H-231ZM57 138L75 115 91 110 103 102V140Z')
        art += l('M-118 127L-111 127-54 140M60 135L75 116 88 112', C, 1.5)
        art += at(0, 38, move('ring', l('M-85-23Q-61-91 0-91M13 91A91 91 0 0 1-90 14', A, .52, '7 11 37 18'), 94))
    art += s.strip('dust', 350, 33, dim(.53, l(many(36, lambda i:f'M{r(320)} {r(-38, 76)}l{r(2, 9)}-1'), A, .34)))
    # Layered toroidal arcs are not concentric circles. Light from the
    # receding and approaching halves takes different paths to the camera.
    filament = l('M-208-3C-34-9-34-44 3-44S51-3 178-5M-204 12C-47 7-40 44 5 44S60 4 183 9', B, .62, '2 3 11 2 3 2')
    filament += l('M-112 6Q-68 1-39 9T17 5Q89 9 151 4', H, .74)
    filament += l('M-165 12Q-88 15-46 26T24 33Q52 13 99 10', A, .63)
    filament += el(0, 7, 226, 1.35, ref('light')) + el(33, -3, 62, 4, glow)
    art += at(0, 40 if s.login else 48, move('pulse', filament, 12), 1.66 if s.login else 1, -11)
    if s.login:
        art += l(many(58, lambda j:f'M{r(-183, -42)} {r(-26, 58)}l{r(1, 24)} {r(-6, 5)}'), C, .57)
        art += p('M-244-48H-106L-99-42-134-40-161-22-184-4-208 22-229 64Z')
        art += l('M-211 30L-169-21-140-42H-99M-198 10L-178-25', I, 1.24)
        art += p('M-115 140L-104 126-79 118-52 125-42 130 29 130 65 119 84 92 110 74V140Z')
        art += l('M-78 119L-42 132H37L61 128 78 114M-59 124L-41 128H-16', C, 1.1)
        art += l('M-51 135H26M44 132L69 124', H, .77, '5 3 2 3')
        art += dim(.55, l('M-31 132H7M-4 137H11M63 128L70 125', W, .7))
    return art
