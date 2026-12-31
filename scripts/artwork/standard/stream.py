"""Data Stream. Looking directly down the cold aisle of a server hall."""
from .studio import A, B, C, D, E, F, W, I, at, dim, dot, el, g, l, many, n, p, rect, ref, u


def compose(s):
    r, move = s.roll, s.move
    art = s.field(s.grad('vault', F, '#202649', '#623044', D, F))
    art += el(0, 56, 92, 72, ref('glow'))
    # Cable tray with repeating jumpers along the upper run.
    art += s.strip('tray', 239, 8, l(many(5, lambda i:f'M0 {i*3}H64L75 {i*3-9}H166L178 {i*3}H239'), E, 2.6))
    art += l('M-451-44L-13 33H13L451-44M-389-48L-8 25H8L389-48', I, 1.5)
    art += s.field(s.grad('tiles', '#443654', '#1d162d', F), 61)
    art += l(many(9, lambda i:f'M0 61L{(i-4)*83} 145') + many(13, lambda i:
        f'M-330 {n(61 + i*i*.62)}H330'), '#816485', .55)
    art += l('M-9 61L-173 148M9 61L173 148', B, .96)
    s.define('unit', rect(0, 0, 39, 6, F) + l('M0 0H39M4 5H27', '#3b455d') +
             l('M3 2H28', '#375067', 2, '1 1') + l('M33 3H37', I, 1.3, '1 2'))
    rack = rect(-2, -91, 44, 95, E) + many(13, lambda j:u('unit', 0, j*6.6-87))
    rack += p('M-2-91L-12-82V-3L-2 4Z', '#080b1f') + l('M-3-90V3M40-87V-4', C, .95)
    rack += l('M20-85Q57-64 27-54T19-18M26-83Q53-51 20-56T26-3', C, .56)
    rack += l('M3-77H11M10-31H24M3-17H16', A, 1.24, '1 2')
    s.define('rack', rack)
    rear = many(3, lambda j:u('rack', 12 + j*44, -3, 1))
    rear += p('M133-100H174V6H132Z') + l('M137-89V1M142-89V1M164-89V1', C, 1.4)
    rear += l('M153-79V-9', I, 4, '3 7 1 3')
    s.defs.append('<clipPath id="side"><path d="M-3000-100H-149V144H-3000ZM149-100H3000V144H149Z"/></clipPath>')
    art += g(s.strip('row', 174, 95, rear), 'clip-path="url(#side)"')
    art += p('M-72 2L-17 33H17L72 2V84L12 61H-12L-72 87Z', E)
    art += dim(.7, el(0, 44, 55, 42, ref('glow')))
    # Opposite runs face each other. Their projected spacing opens toward us.
    run = u('rack', 18, 63, .35) + u('rack', 36, 71, .61) + u('rack', 65, 83, .96) + u('rack', 117, 104, 1.65)
    run += move('blink', l('M27 39h3M39 50h8M70 34h14M124 64h18', I, 1.3, '2 2'), 4, 2)
    run += move('pulse', l('M19 52h6M40 61h6M66 78h16M132 14h24', A, 2, '2 1'), 3, 1)
    art += run + g(run, 'transform="scale(-1 1)"')
    art += u('rack', -9, 63, .46) + move('pulse', el(0, 45, 17, 33, ref('glow')), 6)
    # Light traveling along the patch rail.
    line = 'M0 0H178'
    cable = l(line, D, 3) + l(line, A, 1.2) + l(line, I, .52)
    art += s.strip('bus', 178, 16, cable)
    art += move('charge', s.strip('pulses', 178, 16, el(69, 0, 18, 3, ref('light')) + rect(66, -.7, 9, 1.4, W)), 3.6, 1, 178)
    if s.login:
        art += at(75, 63, move('ring', many(7, lambda i:at(0, 0, p('M0 0Q1-7-6-9Q-1-14 4-9Z', '#384367'), 1, i*360/7)), 8))
        art += dot(75, 63, 3, F)
        art += p('M51 134H32L8 65H12ZM-40 134H-67L-15 65H-12Z', D)
        art += move('pulse', l('M11 65L44 139M-12 65L-56 139', A, 1.2, '3 4 9 3'), 4, 1)
        art += p('M-255-54H121V-40L50-20H-53L-255-17Z', '#101327')
        art += l('M-221-30H-60L-27-20H31L97-40H135M-65-38H57M-27-16H26', I, 1)
        art += l('M-209-52Q-47-38 29 17M-196-50Q-61-33 21 15M112-43Q59-33 39 16', F, 3.3)
        art += l('M-192-52Q-61-33 21 15M112-43Q59-33 39 16', C, .8)
        art += l('M-5-43H48L60-49M-57-26H-49L-42-23', B, 1)
        art += l('M19 16H42M-22-16H23', F, 6) + l('M20 16H42M-22-16H23', I, 1, '3 2')
        # Ventilation fan housing, safety cage and raised floor inspection panels.
        art += l('M63 51H87V75H63ZM65 54H85M65 72H85M64 59H86M64 63H86M64 67H86', F, 1)
        art += l('M-52 137L-14 66M39 136L9 66', I, .6, '3 6')
        art += l('M-146 137L-54 110H-143M89 115H114M-107 107L-81 97', B, .74)
        art += dim(.65, l('M78 129L62 108M-109 123L-75 111', F, 8, '2 1'))
    return art
