"""Neon District. Rain-cut street under an elevated rapid transit line."""
from .studio import A, B, C, D, E, F, W, H, at, dim, dot, el, l, many, p, rect, ref, u


def compose(s):
    r, move = s.roll, s.move
    cyan = '#49e5f7'
    mint = s.halo('mint', cyan)
    sky = s.field(s.grad('fog', E, '#49385e', C, A), end=74)
    # High rises with uneven roofs and sparse lit rooms.
    block = p('M0 0V-47H9V-54H29V-30H57V-22H78V-39H91V-27H104V-64H135V-26H145V-31H162V-22H192V0Z', D)
    block += dim(.5, l(many(26, lambda i:f'M{r(184)} {r(-20, 0)}h4'), B, 1))
    block += l('M8 0V-45M24-51V-36M107-55H133M129-30V-59M85-37V-51', A, .8)
    sky += s.strip('blocks', 192, 72, block)
    # Each storefront has a different setback and profile.
    street = p('M47 0V-56H92V-86H136V-63H175V-32H193V-134H245V-75H279V-106H321V-87H353V0Z', E)
    street += l('M49-54H76V-31H53V-50M94-85V-30M191-26H101V-63M103-64H119M119-58H103M119-53H103M119-48H103M203-71H242V-80M244-67V-27M261-69V-36', cyan, 1.1)
    street += l('M58-46H70M57-40H71M155-61V-38H125V-57M205-32V-62H226V-51H209M313-84H287V-41M310-46H328M50-23H126M86-34V-56M82-34V-56', A, 2.4)
    street += l('M50-61Q78-22 108-70M111-63Q166-33 209-91M208-79Q150-8 94-71', F, 1.25)
    street += l('M57-16H197M231-16H328M296-57H348', W, 3, '9 4 8 7')
    street += p('M48 0V-18H176V-28H216V-13H259V-20H322V0Z')
    street += l('M87-13H148M190-22H211M232-10H251M270-17H316', A, 3)
    street += at(73, 0, p('M-10 0V-28H12V0Z') + l('M-6-22H7V-2M-6-17V-3', H, 2))
    s.define('arcade', street)
    sky += s.strip('shops', 712, 75, u('arcade') + u('arcade', 712, 0, '-1 1'))
    sky += s.field(s.grad('road', D, '#161126', F), 75)
    sky += s.strip('wet', 286, 77, el(101, 0, 44, 61, ref('glow')) + el(53, 0, 18, 75, mint))
    sky += move('ripples', s.strip('puddles', 152, 77, l(many(44, lambda i:f'M{r(130)} {r(0, 56 if s.login else 20)}h{r(1, 22)}'), E, 1.75)), 5)
    if s.login:
        # Foreground sign brackets, a traffic signal and shopfront canopy.
        sky += at(-118, 93, u('arcade', 0, 0, '-1 1') + p('M-14-210H39V-42H31V12H-19Z'))
        sky += p('M53-55H111V119L91 106V-5H50Z')
        sky += l('M59-43V-9H92M-88-9H-115V47H-106M-96-38V-18M-93-38V-18', cyan, 2.4)
        sky += l('M-101-5V29M-107-3V21M-85-19H-114M54-26H88V-14H57', A, 2)
        sky += l('M-17 72L-175 138M13 73L123 132', cyan, 1.25, '5 6 9 12')
        sky += l('M-3 78L-16 140', H, 1.2, '3 4 7 5 11 6')
    # The train crosses behind the near girder supports. Delay the steam
    # from the grates until the train has started moving into view.
    car = p('M0 0V-11H56L69-3V0Z', '#a3cede') + l('M3-7H59', E, 4, '7 2') + l('M0-2H66', A, 1.7)
    s.define('car', car)
    y = 17 if not s.login else 1
    train = u('car', -69) + u('car', -127) + u('car', -185) + s.lamp(-3, -3, 6, 'mint')
    sky += at(0, y, move('courier', train, 19, 8, 450))
    sky += rect(-3000, y, 6000, 6) + s.strip('viaduct', 223, y, l('M0 2H222', cyan, .8) + p('M68 4H122L100 14V75H90V14Z') + l('M98 18V43', A, 1.1))
    sky += move('rise', dim(.62, el(43, 78, 9, 22, mint) + el(-76, 91, 12, 15, ref('light'))), 9, 6)
    rain = s.tile('drops', 87, 24, l(many(18, lambda i:f'M{r(86)} {r(15)}l-1 7'), W, .35))
    sky += move('shower', dim(.38, s.field(rain, s.top-25)), 1.9)
    # Hung light boxes, vents and taxi beacons. All signs use abstract
    # graphic marks so the camera can also face right on the login screen.
    sign = rect(-6, -20, 12, 24, F) + l('M-5-19H5V3H-5ZM-3-14H3M-3-11H3M-3-8H3', cyan, .85)
    sign += dot(0, -3, 2, H)
    vent = l(many(6, lambda i:f'M-7 {i*1.25}h14'), E, .68) + l('M-7 11H8', A, 1.9)
    sky += s.strip('shop-signs', 350, 57, at(70, 0, sign, .78) + at(102, -25, vent) + at(242, -14, sign) + at(167, -14, vent))
    taxi = p('M-12 1L-9-4H5L8 0H13V5H-13Z') + l('M-7-2H5M-9 2H-6M5 2H8', H, .8)
    sky += at(0, 63, move('courier', taxi, 31, 13, 190), .56)
    if s.login:
        sky += l('M-140-29Q-64-6 66-33M-140-39Q-60-23 66-32M-140-19Q-41 14 66-33', F, .9)
        sky += l('M-45 12Q-30 27 49 19Q60 42 71 20', F, .7)
        sky += at(-93, 78, sign, 2.7) + at(77, 42, sign, 1.65)
        sky += at(67, 62, vent, 1.65) + at(-62, 39, vent, 2.2)
        sky += l('M57 8V76L97 104M59 2V75L102 104M-116 81L-96 79H-58', cyan, 1)
        sky += p('M-244 23L-147 44-129 79-94 96-61 117-45 140H-244ZM74 81H98V140H64L75 125Z')
        sky += l('M-102 103L-57 122-51 140M77 90V121L70 137', A, 1.5)
        sky += l('M69 66v12L96 96M68 15V42M70 15V42M74 51H84', H, 1)
        sky += l(many(81, lambda j:f'M{r(-98, 84)} {r(80, 132)}h{r(2, 8)}'), B, .35)
        sky += move('pulse', at(-30, 88, taxi, 1.6) + el(-36, 101, 12, 20, ref('glow')), 7)
    return sky
