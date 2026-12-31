"""Iron Cathedral. Foundry floor under buttressed roof vaults."""
from .studio import A, B, C, D, F, W, H, at, dim, dot, el, l, many, p, rect, ref, u


def compose(s):
    r, move = s.roll, s.move
    hot = s.halo('cast', '#ff740e')
    metal = s.grad('steel', '#18152c', '#5d2737', D, C, horizontal=True)
    bath = s.grad('bath', W, H, A, C, D)
    art = s.field(s.grad('foundry', F, D, C, A, '#461922'))
    # Towers, rows of steel doors, tall arched clerestory windows and gantries.
    art += s.strip('aisle', 47, 72, p('M0 0V-97H7V-54H32V-70H39V-105H47V0Z', D) +
                 l('M9-15V-39A10 10 0 0 1 29-39V-15Z', A) +
                 l('M13-17V-41M17-17V-44M21-17V-44M25-17V-41', B, 1.45))
    pier = p('M-22 0L-15-52-10-59-12-77-31-132H29L12-80 11-61 17-51 22 0Z', metal)
    pier += l('M-13-4L-9-49-4-55-5-78-21-129M14-3L10-50 6-55 6-80 23-131', F, 2)
    pier += l('M-4-54L-2-2M4-54L7-2', H, .62, '2 3') + l('M-16-43H15M-19-17H20M-13-60H12', F, 4)
    pier += p('M-21-63H19V-55H-21Z') + l('M-18-63h36', B, .53)
    arch = p('M0-55Q6-101 78-143 146-93 156-54V-180H0Z')
    arch += l('M6-51Q11-98 78-139Q136-95 149-51', C, 2.2)
    arch += at(9, 0, pier)
    s.define('vault', arch)
    art += s.strip('bays', 156, 88, u('vault', -68) + u('vault', 88))
    art += s.field(s.grad('molten', C, D, F), 76)
    art += s.strip('hearth', 156, 73, p('M90 0V-25L98-38H135L144-25V0Z') +
                  p('M97-2V-22L102-29H132L137-22V-2Z', bath) +
                  l('M104-30V-3M113-30V-3M122-30V-3M131-30V-3', D, 2))
    art += move('pulse', s.strip('heat', 156, 73, el(118, 0, 61, 51, hot)), 7)
    # Pouring ladle suspended by hook. The fluid starts at the lip.
    art += l('M-11-54V15M14-54V15', F, 1.7) + rect(-18, 12, 37, 6)
    art += l('M-9 18L-17 40M6 18L10 43', F, 1.8)
    ladle = p('M-25-13H23L18 11 3 14-19 11Z', metal)
    ladle += l('M-26-12H25M-22-6H19M-19 5H17', F, 2.5)
    ladle += l('M-24-10H23', H, 1.5) + dot(0, 0, 6, F) + dot(0, 0, 3, C)
    art += at(-3, 41, ladle, 1, 29)
    art += move('pulse', el(24, 58, 48, 59, hot) + p('M21 41Q24 42 25 79H32Q23 36 21 41Z', W), 3.1)
    # Molten stream and refracted light across the foreground conveyor belt.
    art += p('M-136 140L11 76H41L65 140Z', bath)
    art += move('ripples', l('M-21 93h53M-5 87h24M-44 107h53M-67 118h83M11 80H36', W, 1.1), 4)
    art += move('rise', l(many(29, lambda j:f'M{r(17, 46)} {r(58, 88)}l-1 2'), W, .62), 3)
    art += move('rise', dim(.67, el(13, 43, 29, 20, hot) + el(-43, 58, 19, 18, ref('glow'))), 8, 2)
    wheel = dot(0, 0, 12, D) + l(many(8, lambda i:'M0 0L' + ['0-10', '7-7', '10 0', '7 7', '0 10', '-7 7', '-10 0', '-7-7'][i]), A, 1.6) + dot(0, 0, 3, F)
    art += at(-42, 46, move('ring', wheel, 19))
    y = 116 if s.login else 91
    rails = rect(0, 0, 48, 5) + l('M0-6H48M1-6V0M25-6V0M12 5L24 16 36 5', F, 1.2)
    art += s.strip('bridge', 48, y, rails)
    if s.login:
        art += at(-157, 130, pier, 2.1) + at(97, 138, pier, 2.6)
        art += l('M-122-56V89M-103-53V67M61-53V27', F, 2, '5 1')
        art += p('M-132 90H-111L-117 104H-128ZM-109 66H-99L-102 72V78L-98 76L-101 82H-106V71Z')
        art += p('M-235 106H-155L-127 128H-69L-59 140H-240Z')
        art += s.strip('warning', 18, 121, p('M3 0H8L5 3H0Z', '#c38131'))
        art += move('drift', dim(.36, el(-51, 51, 111, 14, ref('glow'))), 22, 3, 19)
    # Suspended gantry and overhead transfer crane.
    truss = l('M0 0H80M0 8H80M0 8L10 0 20 8 30 0 40 8 50 0 60 8 70 0 80 8', F, 1.7)
    art += s.strip('trusses', 80, 3, truss)
    crane = rect(-23, 0, 46, 5) + l('M-12 4V20M12 4V20M-17 21H17', F, 1.75)
    crane += p('M-15 21H15L11 30H-11Z', D) + l('M-12 23H12', H, 1.3, '3 2')
    crane += move('blink', s.lamp(17, 3, 4), 3)
    art += at(-80, 7, move('drift', crane, 17, 8, 12))
    art += s.strip('braces', 156, 72, l('M16 0V-32M4-44L16-32H63M35-19H62M38-17V-3', F, 1.74) +
                 l('M-1 6H155M110-7H135', B, .59, '5 2 3 4'))
    art += move('rise', l(many(21, lambda i:f'M{r(-40, -21)} {r(80, 91)}l-1 2'), B, .62), 4, 2.7)
    if s.login:
        art += at(-32, -25, move('drift', crane, 29, 7, 24), 1.86)
        art += l('M-65 42Q-35 118 9 110M-72 31Q-31 146 24 103M-70 18Q-58 121 37 103', F, .95)
        art += l('M-83 103H-22M-74 106H-42M-64 87H8M-74 98H-34', A, .78)
        art += l(many(25, lambda i:f'M{r(-50, 27)} {r(97, 111)}h{r(2, 14)}'), H, .45)
    return art
