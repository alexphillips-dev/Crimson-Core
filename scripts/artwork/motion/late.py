"""Login motion from King's Day to the winter railway, in 1920 × 1080 scene space.

Keep each moving detail on its own plane. The first element is the motion
that identifies the scene, including when the lighter quality is selected.
"""
from . import svg, glow, ripple, burst, meteor, birds, flecks


def silhouette(color, d):
    return svg(f'<path fill="{color}" d="{d}"/>')


def wisp(color):
    return silhouette(color, 'M17 96Q42 70 19 55T31 3Q11 29 32 46T17 96M53 78Q72 56 52 40T69 6Q55 26 69 41T53 78M74 96Q65 85 89 67Q61 76 74 96')


def butterfly(color):
    return svg(f'<path fill="{color}" d="M44 50Q-5-6 5 28T29 62Q10 87 27 90T49 68Q62 99 77 85L72 61Q105 37 93 8Q73 3 44 50"/>'
               '<path fill="#391a30" d="M47 37Q39 68 52 80L53 36ZM12 24L28 39L17 36Z M86 18L72 42L83 34Z"/>')


def pinpoints(color):
    return silhouette(color, 'M19 4L21 16 28 19 21 22 19 33 17 22 9 19 17 16ZM76 46L80 66 96 71 80 74 76 92 73 74 57 70 73 66ZM36 79L39 85 36 92 33 85Z')


def wheel_lights(color):
    # A chase around the inner rim, clear of the suspended gondolas.
    return svg(f'<circle cx="50" cy="50" r="47" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-dasharray="1 4 2 6 4 20"/>')


def flame(color):
    return svg(f'<path fill="{color}" d="M49 100Q0 85 28 51L26 66Q51 46 47 2Q106 78 49 100"/>'
               '<path fill="#fff3cb" d="M53 99Q28 92 56 58Q72 86 53 99"/>')


def pollen(color):
    return silhouette(color, 'M14 4l1 5 -1 1 -2-6ZM62 14l2 5 -2 1 -2-6ZM40 33h3v4h-3ZM81 27l3 7 -3-1ZM6 55h2v4H6ZM50 61l3 5 -4-2ZM93 76h2v4h-2ZM23 84l4 4 -4-1ZM68 89l-2 7 -1-5Z')


SCENES = {
    'kingsday': (
        # Streamers attached to the fixed canal cable, clear of the moving barge.
        (1213, 160, 79, 147, 'sway', 4,
         svg('<path fill="#ff7e1a" d="M40 0H60V12L98 22 93 66 53 46 8 65 3 18 40 12Z"/>'
             '<path fill="#ffe8ba" d="M44 29Q18 50 37 98L23 94Q4 45 42 29Z"/>'
             '<path fill="#fc591f" d="M53 33Q92 62 61 88L51 84Q83 58 53 33Z"/>')),
        (1714, 941, 134, 121, 'blink', 5, glow('#ffb558')),
        (1270, 912, 435, 38, 'shimmer', 4, ripple('#ffac65')),
        (1196, 243, 215, 81, 'fly', 34, birds('#fff5de')),
    ),
    'labor': (
        # Cutting sparks above the foreground railing, red pilot light at the mast.
        (1053, 816, 139, 167, 'rise', 3,
         svg('<path stroke="#ffae4b" fill="none" stroke-width="2" d="M26 18L5 2M57 26L63 8M63 69L75 51M29 69L19 54M79 87L95 75M42 49L37 33M46 98L50 82"/>'
             '<path fill="#fffef1" d="M54 43L49 53 58 47ZM13 37L18 49 25 48ZM63 82L61 92 67 88ZM82 15L73 28 81 24Z"/>')),
        (1784, 565, 91, 86, 'blink', 3, glow('#ff5122')),
        (1050, 896, 141, 53, 'blink', 5, glow('#ffbf6f')),
        (1234, 145, 237, 58, 'fly', 42, birds('#202738')),
    ),
    'lanterns': (
        (1157, 381, 69, 114, 'rise', 9,
         svg('<path fill="#ff7241" d="M9 16Q50 3 91 16L75 92H25Z"/><path fill="#ffb14e" d="M28 17H70L63 91H34Z"/>'
             '<path fill="#fff8ab" d="M49 63Q27 91 50 94Q73 91 49 63"/>')),
        (1311, 362, 273, 272, 'pulse', 5, glow('#ffba66')),
        (1616, 788, 179, 78, 'shimmer', 4, ripple('#ffc572')),
        (1060, 807, 147, 31, 'expand', 21, svg('<ellipse cx="50" cy="50" rx="46" ry="44" stroke="#ffc880" stroke-width="3" fill="none"/>')),
    ),
    'lights': (
        # The telescope scans a field of scintillating double stars.
        (1452, 166, 268, 144, 'pulse', 4, pinpoints('#efe0ff')),
        (1574, 969, 209, 194, 'blink', 6, glow('#ffb858')),
        (1293, 482, 134, 134, 'spin', 11, svg('<path d="M6 50A44 44 0 0 1 50 6M94 50A44 44 0 0 1 50 94" stroke="#b7d9ff" stroke-width="2" fill="none"/>')),
        (1093, 217, 231, 14, 'dash', 24, meteor('#c3e8ff')),
    ),
    'lunar': (
        # Catch the dragon's breath beside the jaw, out of the path of its whiskers.
        (1659, 611, 159, 89, 'fly', 4, silhouette('#ffda48', 'M1 40L32 46 17 48ZM44 35L65 23 56 34ZM52 62L84 77 66 74ZM70 43L96 43 86 48ZM50 50L60 52 43 55Z')),
        (1390, 553, 122, 99, 'blink', 5, glow('#fff469')),
        (1320, 1028, 164, 37, 'shimmer', 4, ripple('#ff9b46')),
        (1580, 741, 205, 199, 'expand', 19, burst('#ffce42')),
    ),
    'mardigras': (
        (1464, 337, 163, 236, 'fall', 6,
         svg('<path d="M12 0Q6 63 38 42T73 96" fill="none" stroke="#ffe478" stroke-dasharray="1 7" stroke-linecap="round" stroke-width="5"/>'
             '<path fill="#6adf8a" d="M54 15l11 5 -3 5 -12-6ZM6 84l6-8 4 4 -5 8ZM84 61l11-2 -2 6 -9 3Z"/>')),
        (1494, 474, 204, 313, 'pulse', 3, glow('#ffcd59')),
        (1317, 930, 398, 56, 'shimmer', 5, ripple('#d589ff')),
        (1637, 385, 127, 146, 'rise', 23, silhouette('#ffee85', 'M2 48Q20 32 22 48V5L86 0V37Q60 53 63 31L79 26V10L29 17V53Q6 70 2 48ZM43 92Q38 79 61 77V51L88 63 69 62V88Q54 103 43 92Z')),
    ),
    'matariki': (
        (1289, 494, 469, 114, 'drift', 14,
         silhouette('#b0e6ff4d', 'M2 45Q25 19 48 43Q84 19 98 42L56 49 72 56ZM24 68Q49 56 84 71L39 75Z')),
        (1466, 401, 136, 136, 'pulse', 5, glow('#d7fcff')),
        (1347, 951, 434, 52, 'shimmer', 5, ripple('#8fd7ff')),
        (1099, 778, 118, 25, 'expand', 28, svg('<ellipse cx="50" cy="50" rx="48" ry="44" stroke="#9fe1ff" stroke-width="3" fill="none"/>')),
    ),
    'memorial': (
        (1364, 461, 84, 148, 'rock', 2, flame('#ffb931')),
        (1367, 467, 319, 277, 'blink', 4, glow('#ff912e')),
        (1356, 971, 454, 54, 'pulse', 7, glow('#ffbc58')),
        (1102, 200, 191, 67, 'fly', 52, birds('#542a3f')),
    ),
    'midautumn': (
        (1113, 777, 69, 108, 'rise', 5, wisp('#fff5ca9c')),
        (1280, 347, 556, 556, 'pulse', 13, glow('#ffe6a061')),
        (1603, 886, 163, 28, 'shimmer', 8, glow('#ffcd80')),
        (1550, 334, 154, 247, 'dash', 24, flecks('#f78426')),
    ),
    'midsummer': (
        # Extra ribbon trails down from the floral cap.
        (1360, 437, 139, 389, 'sway', 7, silhouette('#ffe7b0', 'M46 0H54C6 23 96 36 68 55T41 100L29 98C4 76 84 63 55 42Q18 18 46 0Z')),
        (1582, 508, 461, 389, 'pulse', 9, glow('#ffdf9f80')),
        (1193, 818, 260, 153, 'float', 5, pollen('#fff9c3')),
        (1152, 571, 63, 52, 'fly', 28, butterfly('#ffe780')),
    ),
    'mothers': (
        (1411, 475, 58, 47, 'float', 4, butterfly('#ffd65c')),
        (1055, 391, 489, 463, 'pulse', 13, glow('#fff7b668')),
        (1517, 840, 121, 93, 'shimmer', 7, glow('#ffe6a889')),
        (1144, 550, 207, 262, 'fall', 24, flecks('#ffbdc3')),
    ),
    'muertos': (
        (1398, 421, 255, 357, 'fall', 6, flecks('#ffc231')),
        (914, 380, 144, 205, 'blink', 4, glow('#ffae48')),
        (1290, 845, 465, 39, 'shimmer', 6, glow('#ffa340')),
        (1128, 477, 103, 180, 'rise', 27, pollen('#ffdc5c')),
    ),
    'newyear': (
        (1420, 492, 345, 345, 'spin', 24, wheel_lights('#fff6b4')),
        (1045, 559, 399, 389, 'pulse', 11, glow('#ffe19990')),
        (1620, 858, 365, 133, 'shimmer', 4, ripple('#ffd788')),
        (1368, 191, 298, 298, 'expand', 35, burst('#ffefb5')),
    ),
    'october': (
        (1178, 729, 507, 92, 'drift', 13,
         silhouette('#ffcd8b7d', 'M1 35L39 20 82 30 32 33 64 38ZM23 74L66 54 99 58 80 62 92 71ZM13 52L31 45 19 56Z')),
        (954, 446, 334, 305, 'pulse', 12, glow('#ffcd86ae')),
        (1220, 835, 193, 31, 'shimmer', 6, ripple('#abf5ed')),
        (1271, 131, 132, 58, 'fly', 36, birds('#442437')),
    ),
    'oktoberfest': (
        (1572, 430, 504, 504, 'spin', 25, wheel_lights('#ffe877')),
        (1108, 685, 429, 210, 'pulse', 7, glow('#ffed907a')),
        (1490, 996, 233, 28, 'shimmer', 3, glow('#ffd85c')),
        (1423, 914, 52, 61, 'rise', 18,
         svg('<g fill="none" stroke="#fffec4" stroke-width="4"><circle cx="27" cy="36" r="10"/><circle cx="66" cy="78" r="7"/>'
             '<circle cx="52" cy="18" r="6"/><circle cx="43" cy="53" r="4"/></g>')),
    ),
    'onam': (
        # The canal wake sits below the houseboat and above the floral railing.
        (1277, 617, 429, 21, 'drift', 5, ripple('#fff3a1')),
        (1779, 487, 197, 174, 'blink', 4, glow('#ffdb5e')),
        (1291, 863, 247, 91, 'pulse', 6, glow('#fff67385')),
        (1231, 396, 258, 226, 'fall', 31, flecks('#f79435')),
    ),
    'patrick': (
        (1338, 835, 217, 206, 'dash', 7,
         svg('<path fill="#99e643" stroke="#236435" stroke-width="1" d="M55 45Q19 21 43 17Q47-1 59 15Q76 3 77 21Q86 38 55 45Q101 24 97 48Q108 65 86 59Q65 72 55 45Q39 66 53 92L48 95Q35 73 49 49Q32 75 18 63Q-5 63 9 42Q4 25 25 29Z"/>'
             '<path fill="#c4ec51" d="M301 147Q238 95 307 96Q351 91 301 147ZM170 323Q221 260 218 308Q231 351 170 323Z"/>', 411, 386)),
        (1491, 428, 303, 273, 'pulse', 9, glow('#ffea77a1')),
        (924, 788, 244, 42, 'shimmer', 5, ripple('#b9ffdc')),
        (1327, 205, 193, 61, 'fly', 37, birds('#214336')),
    ),
    'peaceday': (
        (1321, 664, 96, 139, 'dash', 10,
         svg('<path fill="#f0ffff" d="M15 5Q91 22 83 65L67 54L76 73L63 67Q47 60 24 33L37 36Z"/>'
             '<path d="M24 16L94 92" stroke="#a7d0e5" stroke-width="2"/>')),
        (947, 561, 344, 292, 'pulse', 12, glow('#fff4ad')),
        (1224, 499, 220, 113, 'shimmer', 7, glow('#bcf6ff80')),
        (988, 341, 195, 93, 'fly', 31, birds('#ffffff')),
    ),
    'presidents': (
        (1463, 256, 432, 114, 'drift', 17,
         silhouette('#ffc4926b', 'M1 59Q22 9 39 41Q68 5 72 43L99 49Q76 63 41 57L56 66Z')),
        (1724, 665, 130, 175, 'blink', 6, glow('#ffbd56')),
        (1309, 782, 354, 75, 'shimmer', 11, glow('#ffcc89aa')),
        (1477, 118, 193, 78, 'fly', 48, birds('#241937')),
    ),
    'remember': (
        (1225, 574, 302, 301, 'fall', 9, flecks('#ff4147')),
        (876, 334, 394, 376, 'pulse', 14, glow('#ffe4af')),
        (1552, 278, 72, 88, 'blink', 9, glow('#ffe599ad')),
        (1097, 189, 146, 74, 'fly', 63, birds('#402c3e')),
    ),
    'saints': (
        (1210, 523, 376, 574, 'drift', 18, silhouette('#ffd6ac35', 'M72 1L81 0 25 98 0 97ZM80 7L84 9 39 95 33 96Z')),
        (1304, 441, 231, 231, 'pulse', 6, glow('#fff6c1')),
        (1336, 966, 552, 66, 'blink', 4, glow('#ff9628b8')),
        (1451, 531, 143, 317, 'rise', 26, pollen('#fff7bb')),
    ),
    'seollal': (
        # A bangpae-style kite above the tiled gate.
        (1190, 123, 93, 170, 'swing', 9,
         svg('<path fill="#fff2c4" d="M7 1H93V56H7Z"/><path fill="#d94042" d="M7 1H93V12H7Z"/>'
             '<path fill="#326594" d="M7 56L50 29 93 56Z"/><ellipse fill="#805485" cx="50" cy="28" rx="13" ry="7"/>'
             '<path d="M49 46Q12 65 45 98" fill="none" stroke="#f2c69a" stroke-width="2"/>')),
        (1566, 548, 179, 147, 'blink', 5, glow('#ffd85c')),
        (1646, 872, 202, 34, 'shimmer', 7, glow('#ffe094')),
        (1263, 375, 384, 313, 'fall', 25, pollen('#effaff')),
    ),
    'spring': (
        (1377, 530, 423, 468, 'fall', 8, flecks('#ff86ac')),
        (1056, 873, 123, 156, 'blink', 6, glow('#ffe592')),
        (1375, 835, 337, 89, 'drift', 11, silhouette('#fffacc96', 'M8 38Q15 26 43 33L20 38ZM45 65L72 49L89 61ZM41 8L53 25L30 16ZM28 84L51 83 18 95Z')),
        (1264, 605, 74, 52, 'fly', 32, butterfly('#bc477a')),
    ),
    'tanabata': (
        # Tie a new wish on the bowed bamboo branch between the gold and coral slips.
        (1570, 360, 48, 173, 'sway', 6,
         svg('<path stroke="#fff9a0" stroke-width="3" d="M50 0V18"/>'
             '<path fill="#47dabb" d="M4 18H96V99H4Z"/><path stroke="#321a60" stroke-width="6" d="M50 32V54M50 60V72M50 76V86"/>')),
        (1408, 487, 127, 130, 'pulse', 4, glow('#fff9d8')),
        (1265, 993, 246, 52, 'shimmer', 7, ripple('#e1c6ff')),
        (1264, 267, 260, 15, 'dash', 23, meteor('#e2faff')),
    ),
    'thanksgiving': (
        (1420, 666, 122, 149, 'rise', 6, wisp('#fff3da9e')),
        (1740, 629, 182, 192, 'blink', 4, glow('#ffd967')),
        (1746, 875, 116, 38, 'shimmer', 5, glow('#ff996f')),
        (1508, 346, 154, 173, 'dash', 26, flecks('#d95634')),
    ),
    'valentine': (
        (1509, 520, 213, 318, 'fall', 8, flecks('#ffd5e2')),
        (1171, 690, 136, 148, 'blink', 5, glow('#ffbb6d')),
        (1558, 974, 374, 79, 'shimmer', 4, ripple('#ffc489')),
        (1335, 551, 63, 121, 'rise', 30,
         svg('<path fill="#ff4668" d="M50 41Q-6 22 12 9Q31-4 50 11Q72-4 88 9Q107 22 50 41Z"/>'
             '<path d="M50 41Q29 61 56 74T50 99" fill="none" stroke="#ffcf92" stroke-width="2"/>')),
    ),
    'veterans': (
        # Ripple a highlight down the flag fabric without moving the flagpole.
        (1705, 482, 126, 111, 'drift', 5,
         silhouette('#ffefc683', 'M26 0Q48 17 23 100H47Q63 31 51 2ZM69 7Q85 38 72 99H79Q94 52 82 8Z')),
        (1291, 538, 202, 189, 'pulse', 8, glow('#ffdf95bf')),
        (1280, 952, 461, 43, 'blink', 5, glow('#ffbd7f')),
        (1294, 178, 213, 72, 'fly', 46, birds('#27253e')),
    ),
    'winter': (
        # Steam drifts above the bridge, with a glint on the snow below its centre span.
        (1323, 411, 152, 137, 'rise', 6, wisp('#dff4ff91')),
        (984, 258, 346, 337, 'pulse', 11, glow('#c3f3ffad')),
        (1298, 930, 87, 36, 'shimmer', 7, ripple('#d0fbff')),
        (1433, 295, 327, 273, 'fall', 24, pollen('#ffffff')),
    ),
}
