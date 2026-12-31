"""Orbital Station. A turning habitat, docking tugs and a planetary limb."""
from .studio import A, B, C, D, E, F, W, I, H, at, dim, dot, el, l, many, p, rect, ref, u


def compose(s):
    r, move = s.roll, s.move
    art = s.field(s.grad('deep', F, '#17162e', C))
    art += s.strip('sky', 337, 0, l(many(95, lambda i:f'M{r(337)} {r(-41, 117)}h{r(1, 3)}'), B, .31))
    art += el(-53, 61, 196, 80, ref('glow'))
    art += dot(83, 19, 13, B) + dot(85, 18, 12.5, D)
    # Upper atmosphere, cloud streaks and city clusters below the terminator.
    horizon = 90 if s.login else 73
    planet = s.grad('earth', I, '#23588f', '#152551', '#090b21')
    surface = p('M-406 100Q0-100 406 100V172H-406Z', planet) + l('M-406 100Q0-100 406 100', W, 1.7)
    surface += dim(.6, l('M-90 28Q-13 9 101 24M-188 45Q-100 18-44 19M39 9Q104 11 159 27', W, 1.5, '6 2 2 3 25 8'))
    surface += l('M-88 26L-72 24-31 33-14 29 28 35 62 21 92 31', H, .8, '1 2')
    surface += move('pulse', many(11, lambda i:s.lamp(r(-84, 94), r(24, 51), 2)), 9, 2)
    art += at(0, horizon, surface)
    alloy = s.grad('al', W, '#8195b0', '#2c3648', F)
    panel = rect(0, 0, 64, 15, '#222345') + l('M0 0H64V15H0ZM0 7H64', I, .65)
    panel += l(many(11, lambda i:f'M{i*6} 0V15'), '#62769f', .54) + rect(28, 0, 2, 15, B)
    s.define('solar', panel)
    wing = u('solar', -112, -18) + u('solar', -112, 3) + u('solar', 48, -18) + u('solar', 48, 3)
    module = p('M-14-6H14L19-1 14 6H-14L-19 1Z', alloy) + l('M-11-6V6M11-6V6', C, 2)
    module += l('M-8-2H8', I, 2, '2 1')
    s.define('module', module)
    ring = dot(0, 0, 33, F) + dot(0, 0, 31, alloy) + dot(0, 0, 26, '#12172d')
    spoke = p('M-1-8L-3-26H3L1-8Z', alloy) + rect(-4, -34, 8, 7, E) + l('M-3-31H3', B, 1.8)
    s.define('arm', spoke)
    ring += many(10, lambda j:u('arm', 0, 0, 1, j*36))
    station = wing + rect(-106, -2, 212, 4, F) + l('M-106-1H106', W, .55) + u('module', -49) + u('module', 49)
    station += move('ring', ring, 61) + dot(0, 0, 13, A) + dot(0, 0, 11, alloy) + dot(0, 0, 7, E) + u('module', 0, 0, .56)
    station += move('blink', s.lamp(47, -6, 6) + s.lamp(-47, -6, 6), 6)
    art += at(-14 if s.login else 0, 24 if s.login else 39, station, 1.22 if s.login else 1, -15)
    tug = u('module') + p('M-17-5L-26-12-22-2V6L-26 11-12 6Z') + s.lamp(-22, 1, 9, 'light')
    art += at(0, 64, move('courier', at(0, 0, tug, .38), 26, 14, 175))
    art += move('drift', s.strip('satellites', 493, 19, u('module', 292, 16, .33) + u('solar', 266, 13, .39)), 52, 4, 37)
    if s.login:
        art += p('M-234 9L-195 56-80 116-24 145H-244ZM72 138L100 82V140Z')
        art += l('M-225 32L-195 56-80 116M73 138L99 91', I, 1.4)
        art += l('M-196 64L-70 131M-123 112L-89 126', A, 3, '13 6')
    # Docking collars, radial heat sinks, antenna masts and individual
    # observatory ports. Keep the launch utility clear of the spinning rim.
    collar = rect(-6, -10, 12, 20, alloy) + l('M-5-11V11M5-11V11', E, 2) + l('M0-8V8', A, 1.4, '2 1')
    dish = p('M-8-12Q0 1 8-12Z', B) + l('M-6-11L0-18 6-11M0-18V0', E, .9)
    upper = l('M33 0V-28H42M37-8V-26H43M41-8V-28H46M37 0V19M51 0V24', E, 1.5)
    upper += at(39, 19, u('module'), .51) + at(42, -26, dish, .69)
    upper += at(30, 1, collar, .65) + at(-35, 0, collar, .8) + at(-44, 15, dish, .66, 180)
    upper += l('M-104-4H-51M50-4H94M-108 4H-66', W, .5, '2 1')
    upper += move('blink', s.lamp(42, -38, 4), 7, 2)
    art += at(-14 if s.login else 0, 24 if s.login else 39, upper, 1.22 if s.login else 1, -15)
    art += dim(.7, s.strip('dust', 226, 41, l(many(32, lambda i:f'M{r(221)} {r(-45, 44)}h.5'), I, .6)))
    if s.login:
        art += p('M-249 39L-156 103-71 126-39 144H-255ZM70 138L95 88H108V140Z', E)
        art += l('M-166 112L-67 137M-176 114L-91 137M72 138L101 97', I, .94)
        art += l('M-108 130L-90 133M-76 134L-69 136M81 130L99 107', A, 2.25, '5 1')
        art += dim(.46, l(many(44, lambda j:f'M{r(-110, 64)} {r(100, 135)}l{r(1, 20)}-{r(1, 4)}'), W, .52))
    return art
