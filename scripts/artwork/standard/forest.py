"""Silent Forest. View from under an ancient oak looking down a mossy trail."""
from .studio import B, D, E, F, W, at, dim, el, g, l, many, p, ref, u


def compose(s):
    r, move = s.roll, s.move
    moss, fern = '#4b835f', '#194043'
    moth = s.halo('lucent', '#bdf776')
    image = s.field(s.grad('hush', '#113042', '#375562', '#94c598', B, D, E))
    # Layered bark strips leave slivers of mist visible between trees.
    image += s.strip('haze', 212, 64, dim(.38, l(many(16, lambda i:
        f'M{i*13} 0l{r(-9, 12)}-129'), E, 3)))
    branch = p('M-2 0L-1-22-4-38-3-62-9-72-3-68-5-100 1-110 0-52 8-63 17-68 6-58 0-46 3-24 2-6 5 0Z', '#21414a')
    image += s.strip('wood', 300, 66, many(14, lambda j:at(j*21, r(-3, 6), branch, r(7, 15)/10)))
    image += dim(.37, p('M-3-56L-98 96-44 94 3-52M13-51L-19 100 22 100Z', W))
    image += move('drift', dim(.54, el(10, 62, 163, 10, ref('light'))), 21, 4, 42)
    image += s.field(s.grad('soil', moss, '#12292a', F), 66)
    image += p('M0 65Q-28 68 1 72C28 75-43 83-22 91S42 107-23 145H48C90 91-51 100 9 81S-25 72 0 65Z', '#968975')
    image += move('ripples', l('M-8 71H3M3 74h6M-7 81h9M-19 86h12M-22 89h14M-11 97H4M-3 106h14', W, .53), 8)
    trunk = p('M-44 2L-19-11-12-35-14-61-35-81-41-98-25-82-15-75-24-105-19-179H4L1-102 8-77 41-87 56-101 49-84 26-76 5-63 2-50 6-18 13-6 42 2 19 0 33 8 7 1-1-6-9 3-21 8-13-2Z')
    trunk += l('M-35-1L-18-11-11-31M-6-11L-3-33-7-66M-18-123L-14-102-3-84M20-4L10-8 5-21 1-63 12-72', fern, 1.4)
    trunk += p('M-29-9L-15-15-8-35-13-11ZM0-67L12-80 7-74 31-83 12-73 1-57Z', moss)
    s.define('oak', trunk)
    image += s.strip('grove', 388, 81, u('oak', 57, -4, .84) + u('oak', 145, 8, 1.2) + u('oak', 246, -8, .79) + u('oak', 306, 3, 1.23))
    # Feathered ferns, fallen limb, shelves of luminous fungi.
    frond = l('M0 0Q0-11 10-14', fern, .8) + p('M1-3Q-5-7-4-10L1-6 2-11 4-9 6-15 11-15 6-10 11-9 4-7 10-5Z', fern)
    image += s.strip('plants', 145, 91, many(7, lambda j:at(35 + 14*j, r(-3, 7), frond, r(5, 14)/10, r(-52, 28))))
    mushroom = l('M0 0Q2-4 0-7', W) + p('M-5-6Q0-15 5-6Z', '#a0fbe6') + el(0, -6, 8, 4, moth)
    image += at(24, 86, move('pulse', mushroom + at(-6, 2, mushroom, .63) + at(6, 2, mushroom, .52), 7))
    image += at(-70, 80, u('oak') + at(3, -21, mushroom, .42) + at(5, -25, mushroom, .57))
    image += s.strip('roof', 198, -18, p('M0-60H198V30L165 26 160 36 155 31 132 39 100 18 96 35 84 24 73 42 55 33 51 40 40 31 0 30Z'))
    image += move('drift', dim(.31, el(6, 83, 130, 6, moth)), 16, 6, 19)
    flies = many(2, lambda j:move('float', many(7, lambda i:
        s.lamp(r(-89, 65), r(54, 114), r(2, 5), 'lucent')), 9 + j*4, 2 + j*5))
    image += g(flies, 'class="particles"')
    if s.login:
        image += u('oak', -98, 116, 1.9) + u('oak', 84, 127, '-1.65 1.65')
        image += many(16, lambda j:at(r(34, 88), r(106, 140), frond, r(10, 19)/10, r(-71, 42)))
        image += at(44, 121, mushroom + at(-9, 2, mushroom, .7), 1.85)
        image += at(-27, 71, p('M-6 0L-5-8-9-9-6-11-1-10 6-11 8-18 9-21 10-18 13-17 14-16 10-15 7-9 6-6 6 0 5 0 4-7-3-6-5 0Z') +
            l('M10-18L7-22 7-25M8-21L5-22 4-24', F, .7), .75)
    # Painted shafts of light near leaf silhouettes. Moss tendrils are
    # attached to the overhead branches, without an ambient particle layer.
    cluster = p('M0 0Q-5 0-7-4Q-2-5 0 0Q0-6 3-8L2-2Q7-6 10-5Q8-1 0 0Z', fern)
    cluster += l('M0 0L-4-3M0 0L7-4M0 1V5', moss, .57)
    s.define('sprig', cluster)
    image += s.strip('branch', 183, -9, many(12, lambda j:u('sprig', j*13 + 13, r(7, 21), r(5, 14)/10, r(70, 170))))
    image += dim(.22, p('M-6-54L-42 47-60 78-58 71ZM0-51L-16 42-29 75-29 68Z', W))
    if s.login:
        # Forest canopy catching the light. Each tuft is a pencil of
        # overhanging leaves on a winding limb.
        image += p('M-115-34Q-40 12 73-21L98-14Q-14 23-115-26Z')
        image += many(37, lambda j:u('sprig', r(-122, 98), r(-8, 5), r(4, 17)/10, r(-90, 110)))
        image += l('M-69 3Q-62 32-70 47M16 3Q11 21 18 28M23 0L20 17M29-12Q25 28 43 22', fern, .8)
        image += many(24, lambda j:u('sprig', r(34, 91), r(87, 131), r(6, 17)/10, r(-140, 38)))
        image += many(19, lambda j:u('sprig', r(-129, -47), r(103, 132), r(8, 16)/10, r(-38, 145)))
        image += p('M-132 115L-94 104-81 108-53 118-38 140H-167Z')
        image += at(-63, 116, mushroom + at(-6, 1, mushroom, .72), 1.65)
        image += l(many(50, lambda j:f'M{r(-30, 47)} {r(100, 134)}l{r(-2, 4)}-1'), '#a2875d', .54)
    return image
