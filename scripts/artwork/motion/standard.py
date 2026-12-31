"""Small, separately composited elements in each original login landscape.

Positions are in the unmirrored 1920 x 1080 illustration. The four entries
describe scenery, light, reflected light and an occasional passing event.
All foreground shapes have transparent negative space around the landmark.
"""

from . import svg, glow, ripple, birds


def stroke(d, color, width=1, dash=None):
    pattern = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path fill="none" stroke="{color}" stroke-width="{width}"{pattern} d="{d}"/>'


def shape(d, color):
    return f'<path fill="{color}" d="{d}"/>'


def halo(color, x=50, y=50, w=50, h=50):
    return f'radial-gradient(ellipse {w}% {h}% at {x}% {y}%,{color},transparent)'


def streak(color):
    # Direction of the tail follows the diagonal dash. A broad faint trail,
    # a fine core and a circular head survive the very wide sprite crop.
    return svg(
        shape('M3 29L90 57L90 66Z', color+'40') +
        shape('M29 39L90 60L90 63Z', color) +
        f'<ellipse cx="90" cy="61" rx="1.6" ry="5" fill="{color}"/>')


# A few objects carry their own shading. One SVG is one static texture, with
# all travel, fades and rotation handled by the containing compositor layer.
_PROBE = svg(
    shape('M22 24H78V76H22Z', '#151b38') +
    shape('M0 31H36V69H0ZM64 31H100V69H64Z', '#305d97') +
    stroke('M1 50H35M65 50H99M12 31V69M24 31V69M76 31V69M88 31V69', '#93d5fd', 2) +
    shape('M41 16H59V73H41Z', '#cbd3e9') +
    shape('M29 72H71Q50 100 29 72Z', '#ffd577') +
    stroke('M50 8V19M50 79V96', '#fff', 3))

_TRAIN = svg(
    shape('M7 89V29Q7 10 27 10H73Q93 10 93 29V89L83 96H17Z', '#081824') +
    shape('M11 88V28Q11 14 29 14H71Q89 14 89 28V88Z', '#406372') +
    shape('M15 54V26H47V54ZM53 54V26H85V54Z', '#05141e') +
    shape('M11 59H89V68H11Z', '#b23a32') +
    stroke('M36 20H64M17 29H40M55 29H78', '#ffe7ab', 3) +
    stroke('M34 76H66M34 82H66M18 92H82', '#0b1a25', 3) +
    '<g fill="#fff4bf" stroke="#ffb442" stroke-width="2">'
    '<circle cx="23" cy="77" r="6"/><circle cx="77" cy="77" r="6"/></g>')

SCENES = {
    'tower': (
        # Low banks of mist between the foot of the pylons and the water.
        (1230, 641, 738, 98, 'drift', 13,
         halo('#fed3c750', 37, 47, 35, 36) + ',' + halo('#ffebd969', 68, 57, 28, 19)),
        (1320, 202, 126, 126, 'blink', 6,
         halo('#fffdd5', w=11, h=11) + ',' + glow('#ff5339')),
        (1322, 866, 346, 210, 'shimmer', 5, ripple('#ffdfba')),
        (1030, 101, 284, 88, 'dash', 33, streak('#ffead4')),
    ),
    'dial': (
        # The tuning collar oscillates independently of the fixed dial scale.
        (1318, 513, 402, 402, 'swing', 8, svg(
            stroke('M12 30A43 43 0 0 1 63 9M89 32A43 43 0 0 1 74 86', '#ffd077') +
            shape('M48 4H52L50 12ZM82 79L86 75L78 72Z', '#fff5d7') +
            stroke('M7 50H13M15 75L20 71M89 50H94', '#ff8456', 2))),
        (1650, 118, 98, 72, 'blink', 4, glow('#ff433b')),
        (1252, 419, 221, 97, 'drift', 10, svg(
            shape('M5 95Q16 11 94 4L73 22Q38 24 5 95Z', '#fff6cb36'))),
        (795, 261, 134, 120, 'rise', 24, svg(
            stroke('M6 99V72M19 99V56M32 99V65M45 99V29M58 99V9M71 99V37M84 99V44M97 99V78',
                   '#fff1ad', 4))),
    ),
    'relay': (
        # Dish pivot (1369, 582), 440-unit boom, -31° bearing.
        (1142, 205, 416, 396, 'expand', 4, svg(
            stroke('M8 44Q15 14 51 11M2 37Q13 5 45 3M19 46Q24 26 52 20', '#ffe4d9', 1.1))),
        (1142, 205, 128, 128, 'pulse', 3, glow('#ff9d77')),
        (1357, 437, 441, 195, 'swing', 17, svg(
            stroke('M2 92Q41 80 96 7M16 90L26 85', '#ffe7e078', 1.8))),
        (784, 182, 119, 53, 'fly', 37, _PROBE),
    ),
    'reactor': (
        (1318, 524, 508, 508, 'spin', 13, svg(
            '<circle cx="50" cy="50" r="45" fill="none" stroke="#ffe194" '
            'stroke-width="1.4" stroke-dasharray="14 10 2 3 1 5.34"/>' +
            stroke('M12 50A38 38 0 0 1 50 12M88 50A38 38 0 0 1 50 88', '#ff9189'))),
        (1318, 524, 235, 235, 'pulse', 3, glow('#ffebac')),
        (1318, 155, 229, 46, 'shimmer', 4, glow('#ff5551')),
        (1318, 524, 523, 484, 'blink', 29, svg(
            stroke('M2 48L17 34L20 37L26 22L31 27L41 8L38 28L46 31L50 50L61 58L60 70L77 66L82 81L99 70',
                   '#78cdfa', 1.7) +
            stroke('M2 48L17 34L20 37L26 22L31 27L41 8L38 28L46 31L50 50L61 58L60 70L77 66L82 81L99 70M60 70L63 79L71 83',
                   '#fff', .65))),
    ),
    'orbit': (
        # A shepherd moon travels above the upper cloud belts.
        (1309, 354, 222, 91, 'fly', 26, svg(
            '<circle cx="111" cy="45" r="24" fill="#190e22"/>' +
            shape('M89 55A24 24 0 0 1 130 30Q101 17 89 55Z', '#ffb2a3') +
            shape('M90 34Q110 11 129 30Q108 23 87 47Z', '#ffebb4') +
            stroke('M96 48L103 43M98 54L104 51M113 38L117 38', '#733041', 2), 222, 91)),
        (1123, 183, 195, 142, 'pulse', 7, glow('#fff0c6')),
        (1352, 526, 538, 201, 'drift', 11, svg(
            stroke('M3 95Q56 60 99 11M10 81L41 58M66 55L93 25', '#fff5ce96', 1.5))),
        (1426, 94, 253, 54, 'fly', 42, svg(
            shape('M0 54L66 42L81 54L62 65Z', '#92ebfc68') +
            shape('M46 50H66L75 4L82 38L98 51L76 77L57 91L66 64H46Z', '#98bdd5') +
            stroke('M51 49H70L81 42M57 60H66', '#fff', 4))),
    ),
    'horizon': (
        (1304, 272, 491, 85, 'drift', 19,
         halo('#ffbcca8a', 48, 32, 48, 14) + ',' + halo('#fff6caaa', 37, 61, 33, 9)),
        (946, 441, 136, 262, 'blink', 8, glow('#ff696d')),
        (1285, 845, 353, 147, 'shimmer', 4, ripple('#ffc29f')),
        (1315, 238, 193, 81, 'fly', 35, birds('#290d26')),
    ),
    # Studio illustrations use 6 screen units per local unit, with a common
    # origin at (1344, 276). This anchors the moving parts to their axles.
    'storm': (
        (1016, 183, 592, 203, 'drift', 14,
         halo('#12142ec9', 44, 43, 42, 39) + ',' + halo('#b6e2ff2c', 53, 65, 47, 23)),
        (1344, 198, 157, 143, 'pulse', 4, glow('#fff6bc')),
        (968, 749, 349, 65, 'shimmer', 3, ripple('#cfecff')),
        # Illuminate the existing west fork and branch towards the cape.
        (995, 360, 328, 332, 'blink', 26, svg(
            stroke('M50 25L61 29L57 42L72 44L77 61L88 58L96 75M57 40L45 69L53 76L41 98',
                   '#c6e5ff', .9)) + ',' + glow('#bbdaffc9')),
    ),
    'neon': (
        (1310, 710, 212, 56, 'fly', 10, svg(
            shape('M1 89L6 46L29 40L36 5H68L79 44L97 55V88Z', '#0a132c') +
            shape('M29 40L36 5H68L79 44L71 40L65 11H37L33 40Z', '#ffc050') +
            stroke('M0 51H21M82 66H100M28 90H39M71 90H83', '#fffab2', 7) +
            stroke('M8 36H24M7 97H79', '#ff4593', 4))),
        (1798, 548, 137, 300, 'blink', 5, glow('#03cfee')),
        (1636, 895, 167, 290, 'shimmer', 4, ripple('#68eeff')),
        # Passing reflected streetlights chase across the carriage windows.
        (1126, 241, 359, 72, 'fly', 28,
         halo('#89edffbc', 63, 50, 27, 48) + ',' + halo('#ffe9bcbd', 19, 50, 14, 45)),
    ),
    'singularity': (
        (1344, 516, 664, 664, 'spin', 22, svg(
            stroke('M7 29A48 48 0 0 1 58 3M80 12A48 48 0 0 1 93 71M84 84A48 48 0 0 1 60 97', '#ffd670', .64) +
            shape('M51 5L63 4L52 2ZM94 70L91 76L91 73ZM71 96L65 95L69 94Z', '#fff0be'))),
        (1537, 483, 316, 116, 'pulse', 5, glow('#ffe190')),
        (1192, 553, 457, 152, 'drift', 8, svg(
            stroke('M1 80L93 24M23 74L99 28M1 98L31 80', '#fff9caac', 2))),
        (1344, 516, 571, 570, 'spin', 39, svg(
            shape('M42 8Q75 2 89 31Q77 8 42 8ZM9 62Q3 22 36 13Q7 24 9 62Z', '#fe8853') +
            stroke('M82 17L87 22M13 30L18 24', '#ffecd0', 1.8))),
    ),
    'ghost': (
        (1283, 673, 689, 138, 'drift', 9,
         halo('#8affed73', 33, 56, 33, 24) + ',' + halo('#cffed847', 64, 46, 35, 35)),
        (1734, 486, 182, 182, 'blink', 9,
         halo('#fff5cd', w=10, h=10) + ',' + glow('#ff2037')),
        (1344, 814, 246, 224, 'shimmer', 6,
         halo('#ffbd6ad4', 33, 48, 5, 44) + ',' + halo('#ffbd6ad4', 67, 48, 5, 44)),
        (1344, 585, 191, 206, 'approach', 32, _TRAIN),
    ),
    'divide': (
        # Pale auroral bands over the mountain gap, with separated filaments.
        (1251, 253, 728, 238, 'drift', 15, svg(
            shape('M0 88Q37 23 62 31T100 35Q76 66 61 49Q38 34 0 88Z', '#3bffd555') +
            stroke('M9 77Q45 13 67 37T96 40', '#a6ffeb66', 1.2) +
            stroke('M26 56L29 14M28 54L30 19M30 52L32 7M62 44L64 25M65 45L68 6', '#7affb537', .7))),
        (1064, 583, 106, 60, 'pulse', 5, glow('#ffca6a')),
        (1384, 831, 302, 174, 'shimmer', 7, ripple('#e8ffff')),
        (1505, 117, 265, 95, 'dash', 41, streak('#c4ffe3')),
    ),
    'iron': (
        (1092, 552, 146, 146, 'spin', 14, svg(
            '<circle cx="50" cy="50" r="43" fill="none" stroke="#ffbb78" '
            'stroke-width="7" stroke-dasharray="9 13.515"/>' +
            stroke('M18 50A32 32 0 0 1 50 18M82 50A32 32 0 0 1 50 82', '#ff7256', 3))),
        (1499, 700, 310, 192, 'pulse', 3, glow('#fff581')),
        (1317, 825, 379, 110, 'drift', 4, ripple('#fffad3')),
        (1483, 590, 200, 170, 'rise', 23, svg(
            stroke('M13 13L18 25M41 35L45 51M45 16L45 20M59 45L55 52M23 54L31 62M72 23L66 33M74 53L70 57M48 77L50 86',
                   '#ffdda4', 1.9) +
            stroke('M58 28L64 11M39 62L42 71M89 30L80 47M8 47L14 61M66 59L61 77', '#ff691b', 2.1))),
    ),
    'grid': (
        # Paired lane chevrons rush away from the portal, above the car roof.
        (1344, 598, 518, 158, 'expand', 2, svg(
            stroke('M7 53L42 56L19 95M93 53L58 56L81 95', '#ffe6e9', 2) +
            stroke('M26 51L45 53L31 82M74 51L55 53L69 82', '#81ebff', 1.6))),
        (1344, 827, 647, 114, 'pulse', 5,
         halo('#ff382ed0', 20, 50, 20, 43) + ',' + halo('#ff382ed0', 80, 50, 20, 43)),
        (1344, 986, 660, 143, 'shimmer', 4,
         halo('#ffa062be', 16, 50, 11, 47) + ',' + halo('#ffa062be', 84, 50, 11, 47)),
        (1344, 589, 391, 148, 'approach', 26, svg(
            stroke('M13 42L26 9H74L87 42', '#ffb180', 4) +
            stroke('M16 42L27 14H73L84 42', '#ffd9e5', 1.6))),
    ),
    'forest': (
        (1362, 340, 178, 293, 'sway', 7, svg(
            stroke('M46 0Q40 34 23 60M40 24L73 48M32 44L9 51', '#183432', 2) +
            shape('M32 45Q21 34 1 39L21 47ZM29 46Q34 65 11 85L16 64ZM53 33L72 29L98 33L72 38ZM61 40Q80 44 81 69L65 55Z',
                  '#305443'))),
        (1586, 287, 165, 516, 'swing', 13, svg(
            shape('M67 0L92 1L37 99L8 98ZM55 0H63L4 93Z', '#ecffc245'))),
        (1308, 825, 205, 182, 'shimmer', 5, ripple('#dffbbc')),
        (1271, 427, 144, 59, 'fly', 43, birds('#14202d')),
    ),
    'station': (
        (1260, 420, 462, 462, 'spin', 26, svg(
            '<circle cx="50" cy="50" r="45" fill="none" stroke="#b6eeff" '
            'stroke-width="2" stroke-dasharray="9 5 1 20.34"/>' +
            stroke('M22 50A28 28 0 0 1 50 22M78 50A28 28 0 0 1 50 78', '#ffa893', 1.6))),
        (1485, 72, 104, 94, 'blink', 5, glow('#ff5242')),
        (1316, 910, 471, 98, 'drift', 19, svg(
            stroke('M3 56L56 44M8 62L29 57M56 22L98 36M54 15L68 19', '#eefcfe94', 3))),
        (1426, 705, 216, 66, 'fly', 45, svg(
            shape('M0 51L36 37V66Z', '#69caff9b') +
            shape('M23 22L46 30L57 4H67L71 36L91 43L100 65L80 76H24Z', '#c6e2ef') +
            shape('M23 68H98L84 83H30ZM71 39L86 44L89 56H71Z', '#223461') +
            stroke('M42 29V68M51 27V68', '#a85252', 4))),
    ),
    'stream': (
        (1344, 372, 521, 39, 'fly', 3,
         halo('#ffedca', 77, 50, 20, 36) + ',' + halo('#58d6ffba', 50, 50, 49, 8)),
        (1344, 546, 186, 309, 'blink', 4, glow('#ff4352')),
        (1344, 852, 336, 365, 'pulse', 3, svg(
            stroke('M27 5L5 94M63 6L95 95', '#ff4248', 2, '4 3 7 8'))),
        (1794, 654, 130, 130, 'spin', 22, svg(
            ''.join(f'<path transform="rotate({i * 60} 50 50)" fill="#74caf8ac" '
                    'd="M46 37Q20 34 37 8Q53 14 46 37Z"/>' for i in range(6)))),
    ),
}
