"""Login motion layers for the first 29 festival illustrations.

Anchors live in the original 1920 by 1080 scene. Keep all light passes and
foreground details aligned with the geometry in holiday-login/*.cjs.
"""
from . import svg, glow, ripple, burst, meteor, birds, flecks


def glints(color, path, width=3):
    return svg(f'<path stroke="{color}" stroke-width="{width}" stroke-linecap="round" fill="none" d="{path}"/>')


def twinkle(color):
    return svg(f'<path fill="{color}" d="M50 0Q52 47 99 50Q52 53 50 100Q48 53 1 50Q48 47 50 0"/>'
               '<path fill="#fff" d="M22 21L50 45 78 21 55 50 78 79 50 55 22 79 45 50Z"/>')


def cloud(color):
    return (f'radial-gradient(ellipse 33% 27% at 38% 46%,{color}72,#0000),'
            f'radial-gradient(ellipse 41% 18% at 56% 62%,{color}69,#0000),'
            f'radial-gradient(ellipse 18% 26% at 69% 42%,{color}52,#0000)')


def lamps(color, points):
    return ','.join(f'radial-gradient(ellipse 11% 44% at {x}% {y}%,#fffde8 2%,{color}bd 16%,#0000)'
                    for x, y in points)


STEAM = glints('#fff2dba1', 'M27 97Q38 82 25 67T29 32M51 79Q33 60 46 38T46 6M70 91Q58 75 71 50T67 21', 5)
CINDERS = glints('#ffe68c', 'M21 88l2 -5M80 67l3 -7M29 42l-2 -4M70 20l1 -4M48 62l1 -8M40 17l3 -7M61 95l-1 -3', 2)
BUTTERFLY = svg('<path fill="#57274f" d="M50 60C-12 107 8 63 21 56C-19 15 13-20 50 46C87-20 119 15 79 56C92 63 112 107 50 60"/>'
                '<path fill="#ffb938" d="M46 46Q5-8 18 32L26 44ZM54 46Q95-8 82 32L74 44ZM45 56L21 60Q12 86 45 56M55 56L79 60Q88 86 55 56"/>')
MAPLE = svg('<path fill="#e53416" d="M48 94V78L16 81 20 72 1 51 11 49 7 31 24 38 29 28 35 49 31 16 42 22 50 3 58 22 69 16 65 49 71 28 76 38 93 31 89 49 99 51 80 72 84 81 52 78 52 94Z"/>'
            '<path stroke="#ffb349" stroke-width="2" d="M50 78V26M50 73L23 51M50 73L76 51"/>')
DOVE = svg('<path fill="#fff4db" d="M31 56Q14 46 4 21L23 33 14 18Q38 22 50 47Q51 19 81 5L78 20 89 16 66 51Q84 36 90 50L99 53 87 56Q70 80 42 67L15 86 1 70Z"/>'
           '<path fill="#e1b786" d="M38 57L18 35 44 50 63 31 52 54Z"/>')


SCENES = {
    # The headland opens to the left of the memorial. Keep the wreath clear.
    'anzac': (
        (1044, 386, 464, 105, 'drift', 16, cloud('#ffd6ab')),
        (1342, 703, 385, 108, 'blink', 6, lamps('#ffb456', [(15, 59), (44, 48), (65, 56), (86, 44)])),
        (995, 637, 297, 69, 'shimmer', 5, ripple('#fff6ba')),
        (1360, 154, 239, 73, 'fly', 66, birds('#412031')),
    ),
    'arborday': (
        (1431, 472, 193, 276, 'fall', 8, flecks('#b9dc46')),
        (1381, 332, 416, 340, 'pulse', 7, glow('#fff9aa')),
        (1301, 809, 638, 99, 'drift', 11, cloud('#dcec69')),
        (1102, 565, 54, 50, 'dash', 38, BUTTERFLY),
    ),
    'australia': (
        (950, 881, 328, 45, 'drift', 3, glints('#c8f5ff', 'M4 20L81 41M24 9L98 39M35 73L81 51M9 94L71 58')),
        (820, 823, 185, 194, 'blink', 5, glow('#ffb563')),
        (1517, 817, 231, 116, 'shimmer', 4, ripple('#ffe599')),
        (1236, 244, 251, 81, 'fly', 47, birds('#14304c')),
    ),
    'bastille': (
        (1320, 175, 537, 139, 'swing', 9, svg('<path fill="#bde4ff65" d="M50 50L0 2V38ZM50 50L100 62V98Z"/>')),
        (1320, 175, 141, 148, 'blink', 5, glow('#feedd5')),
        (1315, 887, 303, 206, 'pulse', 8, glow('#ff966d')),
        (975, 342, 281, 281, 'expand', 22, burst('#fff5c8')),
    ),
    'bonfire': (
        (1273, 438, 235, 296, 'rise', 4, CINDERS),
        (1295, 632, 482, 481, 'blink', 3, glow('#ffba33')),
        (1307, 924, 683, 162, 'shimmer', 5, glow('#ff7629')),
        (1533, 236, 395, 395, 'expand', 23, burst('#ffda8f')),
    ),
    'boxing': (
        (1364, 475, 429, 301, 'fall', 9,
         glints('#f1fcff', 'M5 40v1M29 29v1M64 47v1M17 86v1M55 92v1M47 9v1M86 72v1M95 18v1M38 59v1', 1.5)),
        (1029, 328, 258, 257, 'blink', 6, glow('#ffc261')),
        (1026, 824, 252, 91, 'shimmer', 7, glow('#ffdd8c')),
        (1651, 947, 65, 65, 'pulse', 29, twinkle('#fffbba')),
    ),
    'canada': (
        (1448, 452, 79, 83, 'fall', 10, MAPLE),
        (1493, 566, 169, 81, 'pulse', 5, glow('#ffdfad')),
        (1261, 917, 502, 63, 'shimmer', 4, ripple('#ffd5a7')),
        (1177, 175, 199, 74, 'fly', 58, birds('#3c1937')),
    ),
    'carnival': (
        (1320, 293, 579, 291, 'swing', 6, glints('#ffd474bc', 'M6 77l-4-13M21 53L11 27M38 42L34 13M50 38V6M62 42L66 13M79 53L89 27M94 77l4-13', .8)),
        (1310, 549, 378, 173, 'pulse', 4, lamps('#ffd366', [(16, 49), (50, 39), (84, 49)])),
        (1282, 929, 599, 93, 'shimmer', 7, cloud('#ff69f9')),
        (1310, 490, 122, 122, 'spin', 21, twinkle('#fffbbf')),
    ),
    'christmas': (
        (1739, 598, 101, 105, 'rise', 3, CINDERS),
        (1278, 378, 295, 134, 'blink', 5, lamps('#ffcb44', [(18, 32), (39, 52), (61, 52), (82, 32)])),
        (1680, 768, 384, 117, 'pulse', 4, glow('#ff953e')),
        (1278, 91, 106, 111, 'spin', 25, twinkle('#fff1a6')),
    ),
    'chuseok': (
        (1248, 328, 542, 152, 'drift', 13, cloud('#fff4bc')),
        (1784, 857, 215, 212, 'blink', 6, glow('#ffe88a')),
        (1344, 854, 337, 122, 'shimmer', 8, glow('#ffca87')),
        (1093, 419, 147, 198, 'fall', 36, flecks('#ffc56e')),
    ),
    # Clock hands live exclusively in the source SVG. Highlight the outer
    # brass gear at (932,801) without ever drawing a second hand on the face.
    'countdown': (
        (932, 801, 329, 329, 'spin', 31, svg('<circle cx="50" cy="50" r="46" fill="none" stroke="#ffde87" stroke-width="1.6" stroke-dasharray="8 7 1 4 2 26"/>')),
        (921, 372, 294, 294, 'expand', 7, burst('#ffbc73')),
        (1310, 956, 121, 119, 'pulse', 4, glow('#fff0ae')),
        (1747, 308, 268, 272, 'expand', 21, burst('#cdb6ff')),
    ),
    'diwali': (
        (1291, 547, 158, 197, 'rise', 4, CINDERS),
        (1290, 668, 329, 319, 'blink', 3, glow('#ffaf27')),
        (1295, 864, 463, 118, 'shimmer', 5, glow('#ffdb64')),
        (1660, 208, 260, 260, 'expand', 24, burst('#ffdab2')),
    ),
    'dragonboat': (
        (1157, 831, 636, 56, 'rise', 2, glints('#eafff5', ''.join(f'M{x} 95q-1-44-3-61m4 32l1-16' for x in range(4, 100, 11)), .7)),
        (1592, 646, 65, 65, 'pulse', 4, glow('#ffdb44')),
        (1050, 971, 436, 147, 'shimmer', 5, ripple('#c8fff5')),
        (1319, 237, 261, 81, 'fly', 27, birds('#17594b')),
    ),
    'earthday': (
        (1271, 475, 471, 168, 'drift', 16, cloud('#eefbff')),
        (1063, 178, 186, 187, 'pulse', 5, glow('#fff8dc')),
        (1248, 729, 377, 137, 'shimmer', 10, glow('#4fd8ff')),
        (1517, 105, 232, 51, 'dash', 34, meteor('#b5efff')),
    ),
    'easter': (
        (1072, 477, 63, 68, 'float', 3, BUTTERFLY),
        (981, 327, 338, 347, 'pulse', 9, glow('#fff3b3')),
        (1445, 842, 487, 117, 'drift', 7, cloud('#ffdb86')),
        (1514, 582, 84, 79, 'fly', 25, BUTTERFLY),
    ),
    'epiphany': (
        (1303, 445, 557, 151, 'drift', 19, cloud('#ffdfd2')),
        (1445, 212, 203, 203, 'pulse', 6, twinkle('#ffe093')),
        (1413, 831, 371, 84, 'shimmer', 9, glow('#ffe2a6')),
        (1022, 168, 211, 47, 'dash', 49, meteor('#fffceb')),
    ),
    'eve': (
        (991, 536, 79, 135, 'rise', 7, STEAM),
        (912, 777, 241, 176, 'blink', 5, lamps('#ffbf53', [(19, 50), (79, 50)])),
        (1080, 895, 256, 107, 'pulse', 6, glow('#ffdebb')),
        (1037, 103, 268, 44, 'dash', 32, meteor('#fff5c9')),
    ),
    'family': (
        (1181, 760, 62, 112, 'rise', 5, STEAM),
        (1305, 573, 358, 173, 'blink', 7, lamps('#ffae46', [(26, 50), (75, 50)])),
        (1732, 953, 260, 86, 'pulse', 4, glow('#ffa542')),
        (1436, 184, 73, 113, 'rise', 24, STEAM),
    ),
    'fathers': (
        (1707, 902, 170, 38, 'expand', 4, svg('<ellipse cx="50" cy="50" rx="46" ry="42" fill="none" stroke="#e5f7ff" stroke-width="2"/>')),
        (1484, 648, 216, 239, 'blink', 3, glow('#ffb234')),
        (1769, 780, 247, 101, 'shimmer', 5, ripple('#7accff')),
        (1226, 156, 260, 49, 'dash', 39, meteor('#ffe79a')),
    ),
    'festive': (
        (1210, 442, 581, 581, 'spin', 42, svg('<circle cx="50" cy="50" r="47" fill="none" stroke="#fff1c7" stroke-dasharray="1 3 1 7.3"/>')),
        (1210, 442, 145, 145, 'pulse', 4, glow('#ffd164')),
        (1260, 972, 410, 146, 'shimmer', 8, lamps('#ff9fcd', [(12, 59), (46, 35), (78, 61)])),
        (1724, 327, 284, 284, 'expand', 24, burst('#efc4ff')),
    ),
    'fourth': (
        (1211, 918, 475, 50, 'drift', 6, ripple('#dcbcfb')),
        (1006, 287, 437, 437, 'expand', 5, burst('#ff948c')),
        (1640, 833, 178, 178, 'shimmer', 4, ripple('#ffbfbd')),
        (1452, 280, 453, 453, 'expand', 18, burst('#a2dbff')),
    ),
    'goldenweek': (
        (1008, 548, 238, 213, 'fall', 6, flecks('#ffc3db')),
        (1480, 247, 315, 309, 'pulse', 7, glow('#fffbd6')),
        (1281, 711, 489, 12, 'fly', 9, glow('#fffcea')),
        (1276, 125, 181, 76, 'fly', 44, birds('#234167')),
    ),
    'halloween': (
        (1264, 878, 627, 182, 'drift', 9, cloud('#ccadf6')),
        (1620, 918, 209, 191, 'blink', 4, glow('#ff8c13')),
        (1273, 751, 124, 137, 'pulse', 6, glow('#ffbd52')),
        (1387, 294, 227, 122, 'fly', 31,
         svg('<path fill="#170e27" d="M2 5Q20 22 26 14L27 5 31 12 36 5 36 15Q44 22 62 3Q57 19 59 28Q42 22 31 45Q19 23 4 30Z'
             'M49 59Q62 63 70 56L70 49 74 56 79 49 80 57Q88 65 98 55L95 73Q83 70 74 92Q67 70 51 76Z"/>')),
    ),
    'harvest': (
        (1388, 922, 284, 242, 'swing', 7,
         svg('<path fill="#ffb948" d="M22 98Q15 72 7 55L19 67Q10 53 14 39L24 64Q32 52 37 48Q24 78 24 98ZM45 98Q62 42 48 10L58 30 67 6Q64 62 45 98ZM70 96Q81 79 73 49L83 62 94 31Q89 72 70 96Z"/>')),
        (1460, 407, 103, 104, 'pulse', 5, glow('#ffdb76')),
        (1078, 693, 369, 93, 'drift', 10, cloud('#ffd894')),
        (1024, 306, 201, 85, 'fly', 38, birds('#3e1b34')),
    ),
    'heritage': (
        (1194, 540, 393, 209, 'rise', 11, glints('#ffeaac', 'M11 56v1M24 85v1M38 24v1M55 62v1M65 45v1M71 7v1M92 47v1M85 75v1', 1.3)),
        (1298, 291, 192, 190, 'pulse', 7, glow('#fff395')),
        (1561, 645, 218, 78, 'shimmer', 8, glow('#ffd2a4')),
        (1500, 146, 222, 72, 'fly', 51, birds('#2d3d49')),
    ),
    'holi': (
        (1190, 378, 319, 268, 'rise', 5, cloud('#fb57c4')),
        (1312, 428, 389, 375, 'surge', 7, cloud('#ffdc45')),
        (1584, 914, 270, 126, 'pulse', 6, glow('#ff6779')),
        (1482, 405, 423, 381, 'expand', 18,
         svg('<path stroke="#5dfbff" stroke-width="3" stroke-linecap="round" d="M15 5l2 4M7 55l5-2M91 18l-2 4M73 74l6 6M54 4v8"/>'
             '<g opacity=".65" fill="#3ae1f1"><circle cx="51" cy="41" r="31"/><circle cx="27" cy="57" r="16"/><circle cx="59" cy="65" r="17"/><circle cx="80" cy="42" r="11"/></g>')),
    ),
    'joint': (
        (1546, 631, 114, 123, 'float', 6, flecks('#ffe985')),
        (991, 861, 184, 180, 'blink', 5, glow('#ffae43')),
        (1297, 567, 228, 74, 'shimmer', 4, ripple('#ffeca3')),
        (1035, 173, 296, 95, 'fly', 37, birds('#423253')),
    ),
    'juneteenth': (
        (1275, 384, 194, 230, 'fly', 8,
         svg('<path fill="#fcf4ff2b" d="M52 0Q18 23 37 52T19 100Q76 77 61 52T52 0M66 5Q74 15 75 48T61 88Q90 63 86 43T66 5"/>')),
        (1030, 222, 141, 141, 'pulse', 5, glow('#ffe475')),
        (1379, 817, 307, 75, 'shimmer', 6, lamps('#fff496', [(22, 50), (50, 50), (79, 50)])),
        (1283, 380, 91, 91, 'spin', 27, twinkle('#fffceb')),
    ),
    'king': (
        (1488, 362, 422, 147, 'drift', 17, cloud('#ffeddd')),
        (1300, 129, 97, 98, 'pulse', 7, glow('#ffffc6')),
        (1300, 793, 321, 225, 'shimmer', 4, ripple('#fffac7')),
        (1144, 302, 87, 67, 'fly', 46, DOVE),
    ),
}
