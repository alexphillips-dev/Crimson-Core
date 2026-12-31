"""Midnight Divide. A broken glacier splits the aurora's reflection."""
from .studio import A, B, D, E, F, W, I, at, dim, el, g, l, many, n, p, u


def compose(s):
    r, move = s.roll, s.move
    glint = s.halo('ice', I)
    aurora = s.grad('curtain', '#17404d', '#187580', '#4dfed8', '#c8ffda')
    image = s.field(s.grad('polar', F, '#132a49', '#602448', A), end=56)
    image += s.strip('sky', 345, 0, l(many(57, lambda i:f'M{r(345)} {r(-42, 35)}h.6'), W))
    ribbon = p('M0-18C68-40 128 17 194-3S279-41 399-18V8C283-36 256 24 182 29S78-6 0 8Z', aurora)
    ribbon += l(many(19, lambda j:f'M{j*7 + 86} 0l-3 {r(11, 26)}'), W, .36)
    ribbon += dim(.56, l(many(38, lambda i:f'M{i*4 + 128} {n(23-abs(i-16)**2*.041)}l5-{r(12, 39)}'), '#c6ffdf', .76))
    s.define('ribbon', ribbon)
    image += move('drift', dim(.32, s.strip('a', 399, 9, u('ribbon'))), 31, 4, 49)
    image += move('drift', dim(.67, s.strip('b', 399, 6, u('ribbon'))), 41, 19, 51)
    image += s.strip('ridge', 380, 56, p('M0 0L10-8 45-13 74-36 107-18 122-16 165-7 202-15 255-31 284-11 330-25 380 0Z', D) +
                   p('M33-8L74-36 107-18 76-30 80-22 69-26ZM229-21L255-31 284-11 255-28Z', B))
    image += p('M-95 58L-58 38-46 39-12 9 4 27 21 18 70 57Z', E)
    image += p('M-71 47L-58 38-46 39-12 9 4 27-11 16-13 21-16 19-25 35-30 32-46 46-54 42Z', W)
    image += s.field(s.grad('river', '#385479', '#82e5ff', '#284d68'), 54)
    image += move('ripples', l(many(22, lambda i:f'M{r(-36, 29)} {r(58, s.bottom)}h{r(1, 11)}'), W, .46), 7, 2)
    # Two distinct fracture profiles, dark blue cavities cut through white caps.
    image += p('M-3000 29L-194 35-102 23-74 47-38 51-12 54-9 63-26 76-25 84-75 103-47 141H-3000Z', '#15304e')
    image += p('M-3000 29L-194 35-102 23-74 47-38 51-12 54-61 54-71 70-79 49-95 42-116 46-142 35-175 55H-3000Z', I)
    image += p('M3000 20L228 42 165 23 113 36 92 17 62 49 18 56 5 60 28 68 24 74 71 94 41 112 38 128 16 140H3000Z', '#0c1a33')
    image += p('M3000 20L228 42 165 23 113 36 92 17 62 49 18 56 5 60 28 57 38 78 42 57 78 56 93 31 98 44 146 42 159 29 207 49H3000Z', '#629eb8')
    image += s.strip('floe', 240, 65, p('M89 14L125-11 143-7 169-15 178-11 154 15 171 31 140 24 114 18Z', E) +
               l('M95 12L125-11 142-7 166-15M120 14L137 5 150-6', I))
    shards = p('M0 9L36-6 55-16 68-8 97-30 117-23 135-29 145-10 169 9 183-3 240 9V60H0Z', '#122440')
    shards += p('M10 10L36-6 55-16 68-8 97-30 117-23 135-29 145-10 120-19 106 12 98-24 71-2 63 24 51-9Z', '#366485')
    shards += l('M37-4L56-16 68-8 97-30 117-23 135-29M101-26L107-7M72-4L87-11M79 32L105 24 122 26 173 18', I, .73)
    shards += p('M0 31L83 12 112 15 138 7 155 15 182 11 219 31 174 16 142 19 137 14 68 34Z', E)
    banks = s.strip('shards', 240, 63, shards)
    s.defs.append('<clipPath id="rift"><path d="M-3000 0H-81L-100 94-65 145H-3000ZM3000 0H94L51 80 109 97 63 145H3000Z"/></clipPath>')
    image += g(banks, 'clip-path="url(#rift)"')
    image += l('M-79 53L-88 46-72 73-60 56-41 57M-21 64L-29 74-28 82-48 87M32 76L46 83 44 65 55 58M51 91L67 99 38 112', '#5184a6', .85)
    image += p('M-76 55L-67 67-69 72-74 63ZM7 62L24 63 29 67ZM-10 62L-36 57-24 57ZM38 78L43 58 52 56 46 63Z', I)
    image += move('pulse', l('M-75 100L-25 84-26 76-9 63M28 68L24 74 71 94 41 112 38 128 18 140', W, 1) + el(12, 80, 64, 24, glint), 9)
    image += move('drift', dim(.35, el(0, 54, 156, 6, glint)), 24, 13, 36)
    camp = p('M-9 0L-2-8 5-8 12 0Z', '#f3832b') + p('M-6 0L-2-7 2 0Z') + s.lamp(9, -2, 4, 'light')
    image += at(-48, 52, camp, .45) + at(-57, 51, camp, .28)
    if s.login:
        image += p('M-244 83L-154 70-94 115-52 96-40 114-19 120-5 148H-244Z')
        image += p('M-162 65L-94 115-52 96-40 114-19 120-40 117-54 104-95 128Z', '#3c7596')
        image += p('M-53 102L-53 88-62 91-57 84-61 85-56 78-59 79-53 68-47 79-50 78-44 85-48 84-43 91-51 88-51 102Z')
        image += p('M78 145L56 99 98 83 81 104 117 94V145Z', E)
        image += l('M56 99L98 83 84 99M72 104L67 128M-95 115L-66 109-50 100M-54 82L-52 75', I, .6)
        image += l('M-68 76L-60 60M57 68L70 63M-39 66L-56 80M22 121L30 113M-9 109L-6 106', W, .62)
        image += move('float', l(many(60, lambda i:f'M{r(-142, 112)} {r(39, 141)}l1-.3'), W, .54), 9)
    return image
