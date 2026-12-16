"""Room backdrop kit (ROOM-THEMES.md, "Backdrop kit").

Builds, for the rooms that have a layout in stanze/<castle>_<room>.txt, and for every other room
of a themed colour with an automatic layout (autoroom.py, 0.40.0):
- the seamless wall tile of the theme (from an AI texture in sorgenti_ai/stanze/);
- the niches cut into the wall, drawn in the oblique projection of the game (depth towards the
  upper right, light from the upper left), with their content baked in;
- the wall pieces (shelves, candle holders...) and the frames of the occasional events
  (homunculus blinking, grimoire page turning);
- stanze.txt for the renderer: per room the wall tile, the pieces to blit and the effects that
  the renderer draws by code (candle flames, bubbles, lights, random events).

All sizes are engine pixels (room = 320x200); images are saved at SC px per engine px.
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

SC = 8
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sorgenti_ai', 'stanze')
LAYOUTS = os.path.join(HERE, 'stanze')

# AI sheets: object name -> cell (x0, y0, x1, y1) in the sheet
SHEETS = {
    'alchimia_oggetti.jpg': {
        'alambicco': (90, 0, 330, 345), 'vaso': (410, 0, 680, 345), 'bunsen': (760, 0, 1000, 345),
        'scaffale': (990, 0, 1400, 345), 'homunculus': (90, 345, 330, 704),
        'homunculus2': (410, 345, 670, 704), 'grimorio': (670, 345, 1060, 704),
        'alambicco_rame': (1060, 345, 1400, 704),
    },
    'caldaia_oggetti.jpg': {
        'fornace': (40, 50, 490, 630), 'caldaia': (570, 50, 830, 625),
        'carbone': (900, 0, 1380, 390), 'valvola': (1080, 390, 1380, 650),
    },
    # (0.36.0) mad scientist's electrical laboratory, 1930s horror films
    'laboratorio_oggetti.jpg': {
        'quadro': (74, 24, 442, 303), 'coltello': (591, 12, 822, 310), 'isolatori': (900, 69, 1350, 297),
        'jacob': (106, 322, 358, 662), 'voltmetro': (580, 364, 822, 663), 'valvole': (890, 450, 1125, 625),
        'schema': (1141, 350, 1365, 660),
    },
    'laboratorio_oggetti2.jpg': {
        'quadro2': (80, 31, 467, 332), 'coltello2': (530, 14, 859, 323), 'isolatori2': (890, 72, 1372, 275),
        'jacob2': (122, 353, 370, 689), 'voltmetro2': (549, 349, 840, 657),
    },
    # (0.39.0) Victorian library with dusty books
    'biblioteca_oggetti.jpg': {
        'libreria': (74, 21, 461, 649), 'credenza': (531, 159, 997, 641), 'libreria_stretta': (1083, 81, 1339, 642),
    },
    'biblioteca_oggetti2.jpg': {
        'libreria2': (84, 16, 445, 649), 'credenza2': (527, 248, 954, 637), 'libreria_stretta2': (1047, 72, 1321, 643),
    },
    # (0.41.0) Hammer-film mausoleum (light blue rooms) and gothic hall (purple rooms)
    'mausoleo_oggetti.jpg': {
        'angelo': (20, 30, 362, 668), 'urna': (427, 49, 611, 358),
        'candelabro': (1180, 15, 1362, 356), 'corona': (411, 379, 698, 665), 'colonna': (789, 335, 1074, 664),
        'ossario': (1118, 367, 1393, 657),
    },
    # (0.57.0) the sarcophagus redrawn seen from the front, lying along the wall (TODO 29)
    'mausoleo_oggetti2.jpg': {'sarcofago': (30, 80, 1355, 635)},
    'prigione_oggetti.jpg': {'torcia': (86, 16, 219, 415), 'catene': (329, 31, 548, 352), 'scheletro': (555, 31, 857, 426), 'grata': (892, 31, 1361, 321), 'botte': (78, 446, 269, 670), 'botti': (269, 446, 696, 670), 'vergine': (759, 305, 939, 670), 'cavalletto': (923, 383, 1158, 670), 'gabbia': (1197, 332, 1369, 670)},
    'ingranaggi_oggetti.jpg': {'ingranaggio': (110, 31, 410, 310), 'ingranaggio2': (451, 47, 707, 285), 'quadrante': (849, 34, 1130, 300), 'tubo_manometro': (1130, 16, 1385, 344), 'pendola_ingranaggi': (55, 300, 242, 676), 'automa': (352, 332, 540, 676), 'automa2': (626, 332, 798, 676), 'peso': (845, 321, 986, 649), 'banco': (1020, 410, 1392, 681)},
    'clinica_oggetti.jpg': {'vasca': (39, 0, 375, 654), 'vasi_scaffale': (383, 31, 688, 332), 'operatoria': (790, 149, 1236, 339), 'lampada_op': (1017, 8, 1322, 340), 'armadio': (426, 372, 723, 660), 'cervello': (760, 388, 876, 657), 'sedia': (853, 372, 1139, 670), 'tavola_anatomica': (1170, 372, 1380, 645)},
    'cripta_oggetti.jpg': {'monaco': (19, 13, 294, 676), 'lapide': (363, 44, 613, 357), 'tomba': (302, 443, 707, 660), 'radici': (779, 0, 1170, 300), 'nicchia_teschio': (1186, 13, 1395, 347), 'lanterna': (1061, 278, 1208, 519), 'ossa': (756, 443, 1137, 660), 'croce': (1194, 372, 1395, 685)},
    'specchio_oggetti.jpg': {'specchio': (113, 5, 504, 660), 'specchio_ovale': (622, 144, 929, 615), 'fantasma': (989, 130, 1333, 607)},
    'industriale_oggetti.jpg': {'ventola': (66, 28, 415, 357), 'gancio': (548, 0, 634, 372), 'lampada_gabbia': (826, 13, 986, 297), 'sfiato': (1058, 39, 1358, 310), 'scatola_fusibili': (34, 379, 258, 685), 'fusti': (310, 404, 681, 685), 'carrucola': (806, 372, 1006, 670), 'manometri': (1134, 399, 1361, 670)},
    'forgia_oggetti.jpg': {'incudine': (19, 59, 344, 294), 'braciere': (360, 81, 591, 294), 'crogiolo': (620, 23, 826, 305), 'ganci_carne': (1089, 19, 1389, 300), 'attrezzi': (13, 347, 325, 676), 'mantice': (332, 316, 645, 670), 'casse': (717, 410, 1072, 681), 'grata_lava': (1119, 347, 1349, 676)},
    'gotica_oggetti.jpg': {
        'finestra': (20, 20, 436, 650), 'ritratto_vampiro': (471, 40, 681, 313), 'stendardo': (703, 23, 872, 406),
        'candelabro_muro': (1165, 68, 1349, 215), 'trono': (1052, 222, 1391, 678), 'armatura': (473, 322, 683, 671),
        'candeliere': (757, 399, 899, 590),
    },
    'biblioteca_oggetti3.jpg': {
        'mappamondo': (65, 10, 429, 577), 'scrittoio': (376, 55, 910, 687), 'ritratto': (585, 40, 905, 398),
        'applique': (953, 111, 1085, 366), 'pendola': (1137, 14, 1359, 690),
    },
}
# wall textures: theme -> (file, stone courses in the image); a course is 8 engine px
WALLS = {'alchimia': ('alchimia_muro.jpg', 14), 'caldaia': ('caldaia_muro.jpg', 14), 'laboratorio': ('laboratorio_muro.jpg', 14),
         'biblioteca': ('biblioteca_muro.jpg', 14), 'mausoleo': ('mausoleo_muro.jpg', 14),
         'gotica': ('gotica_muro.jpg', 14), 'prigione': ('prigione_muro.jpg', 14),
         'ingranaggi': ('ingranaggi_muro.jpg', 14), 'clinica': ('clinica_muro.jpg', 14),
         'cripta': ('cripta_muro.jpg', 14), 'industriale': ('industriale_muro.jpg', 14),
         'forgia': ('forgia_muro.jpg', 14)}   # (the course count is no longer used: the mortar lines are found)
DESTREAK = {'caldaia': 1.0}
COURSE_SCALE = {'ingranaggi': 2.0, 'prigione': 1.6}   # theme -> course height in units of 8 px (large brass plates)
CROP = {'caldaia': (0.22, 0.80, 0.10, 1.0), 'gotica': (0.12, 0.88, 0.10, 0.90), 'ingranaggi': (0.08, 0.88, 0.0, 1.0),
        'clinica': (0.10, 0.90, 0.10, 0.90), 'cripta': (0.13, 0.87, 0.0, 1.0)}     # theme -> (x0, x1, y0, y1) fractions of the AI picture      # theme -> how much of the vertical streaks to flatten (0..1)
# colour grading of each theme (multiplier per channel, then gamma, then saturation)
GRADE = {'alchimia': ((0.50, 0.60, 0.56), 1.15, 0.75), 'caldaia': ((0.70, 0.56, 0.50), 1.10, 0.75),
         'laboratorio': ((0.52, 0.58, 0.70), 1.10, 0.80), 'biblioteca': ((0.64, 0.57, 0.50), 1.10, 0.75),
         'mausoleo': ((0.54, 0.58, 0.64), 1.25, 0.45), 'gotica': ((0.56, 0.48, 0.66), 1.25, 0.85),
         'prigione': ((0.80, 0.82, 0.86), 1.05, 0.60), 'ingranaggi': ((0.76, 0.66, 0.46), 1.12, 0.70),
         'clinica': ((0.60, 0.68, 0.64), 1.25, 0.55), 'cripta': ((0.50, 0.57, 0.50), 1.30, 0.50),
         'industriale': ((1.00, 1.03, 1.10), 0.95, 0.60), 'forgia': ((0.95, 0.85, 0.80), 1.0, 0.95)}
SOFTEN = {'mausoleo': 4.0}   # theme -> blur (source px) of the fine marble veins, that turn into hatching when shrunk


# ---------------------------------------------------------------------------
def save(img, path):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA').save(path, optimize=True)

def rgba_resize(img, w, h):
    a = img[..., 3:4] / 255.0
    pm = np.dstack([img[..., :3] * a, img[..., 3:4]]).clip(0, 255).astype(np.uint8)
    out = np.asarray(Image.fromarray(pm, 'RGBA').resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS),
                     np.float32).copy()
    a2 = np.maximum(out[..., 3:4] / 255.0, 1e-3)
    out[..., :3] = np.clip(out[..., :3] / a2, 0, 255)
    return out

def paste(dst, src, x, y):
    """Alpha-over src onto dst at integer (x, y) px."""
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x0 >= x1 or y0 >= y1: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; d = dst[y0:y1, x0:x1]
    sa = s[..., 3:4] / 255.0; da = d[..., 3:4] / 255.0
    oa = sa + da * (1 - sa)
    rgb = (s[..., :3] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-4)
    dst[y0:y1, x0:x1] = np.dstack([rgb, oa * 255])

def grade(rgb, theme):
    mul, gam, sat = GRADE[theme]
    x = (rgb / 255.0) ** gam * np.array(mul)
    g = x.mean(axis=-1, keepdims=True)
    return np.clip((g + (x - g) * sat) * 255, 0, 255)


# ---------------------------------------------------------------------------
def wall_tile(theme):
    """Seamless wall tile from an AI masonry texture.

    The low-frequency light of the picture is flattened (it would repeat as patches); the tile is
    cut on two mortar lines, so it repeats vertically without blending, and only a narrow band at
    the left/right edges is cross-faded with the opposite side.
    """
    f, courses = WALLS[theme]
    img = np.asarray(Image.open(os.path.join(SRC, f)).convert('RGB'), np.float32)
    if theme in CROP:                                   # keep the even part of the picture
        x0, x1, y0, y1 = CROP[theme]
        img = img[int(y0 * img.shape[0]):int(y1 * img.shape[0]), int(x0 * img.shape[1]):int(x1 * img.shape[1])]
    if theme in SOFTEN:
        img = ndimage.gaussian_filter(img, (SOFTEN[theme], SOFTEN[theme], 0))
    lum = img.mean(axis=-1)
    low = ndimage.gaussian_filter(lum, img.shape[0] / (16 if theme in DESTREAK else 10))
    img = img * (lum.mean() / np.maximum(low, 1))[..., None]
    if theme in DESTREAK:
        # long vertical soot runs would repeat as stripes across the room: each column is
        # brought to the same mean brightness, then half of the original streaks are kept
        lum = img.mean(axis=-1)
        colm = ndimage.gaussian_filter(ndimage.uniform_filter1d(lum, img.shape[0] // 2, axis=0, mode='wrap'), (0, 6))
        k = (lum.mean() / np.maximum(colm, 1)) ** DESTREAK[theme]
        img = img * k[..., None]
    # mortar lines: rows where most pixels are dark (a continuous dark band across the wall).
    # The AI courses are irregular, so they are found one by one, not from an expected period
    thr = np.percentile(img.mean(axis=-1), 25)
    frac = ndimage.gaussian_filter1d((img.mean(axis=-1) < thr).mean(axis=1), 1.5)
    rows = [i for i in range(3, len(frac) - 3) if frac[i] == frac[i - 3:i + 4].max() and frac[i] > 0.45]
    rows = [r for r in rows if 6 <= r <= len(frac) - 7]           # a whole line, not the image edge
    # whole courses between the first and the last mortar line found
    top, bot = rows[0], rows[-1]
    n_courses = len(rows) - 1
    img = img[top:bot]
    h = img.shape[0]
    band = int(img.shape[1] * 0.08)
    w = img.shape[1] - band
    t = img[:, :w].copy()
    ramp = np.linspace(0, 1, band)[None, :, None]
    t[:, :band] = img[:, w:] * (1 - ramp) + img[:, :band] * ramp     # right edge flows into the left
    size = int(n_courses * 8 * COURSE_SCALE.get(theme, 1))            # engine px (course = 8 px)
    H = size * SC; W = int(round(H * t.shape[1] / t.shape[0]))
    t = np.asarray(Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS), np.float32)
    t = grade(t, theme)
    return np.dstack([t, np.full(t.shape[:2], 255, np.float32)]), (W / SC, size)


CANDLES = {'alambicco_rame': 3, 'credenza': 1, 'credenza2': 2, 'candelabro': 5, 'candelabro_muro': 4, 'candeliere': 3}   # sprites with painted candle flames (how many)
DESPILL = ('scrittoio', 'applique')   # sprites with a lamp glow tinted by the magenta key
PINKCUT = ('ventola', 'gancio', 'lampada_gabbia', 'sfiato', 'scatola_fusibili', 'fusti', 'carrucola', 'manometri',
           'incudine', 'attrezzi', 'mantice', 'casse', 'ganci_carne', 'angelo', 'finestra', 'candelabro', 'candelabro_muro', 'candeliere', 'torcia', 'gabbia', 'vergine',
           'cavalletto', 'ingranaggio', 'pendola_ingranaggi', 'grata', 'scheletro', 'monaco', 'specchio',
           'specchio_ovale', 'fantasma', 'lanterna', 'sedia')   # magenta light leak / candle halos: cut away
WARMWAX = ('candelabro', 'candelabro_muro', 'candeliere')
TORCHES = {'torcia': 0.41}   # wall torches: painted flame above this height fraction, replaced by code
CLEAR = {'lampada_op': [(1017, 156, 1240, 340)], 'cervello': [(830, 560, 876, 657), (845, 453, 876, 657)],
         'scheletro': [(751, 305, 857, 426)], 'cavalletto': [(923, 383, 939, 670)],
         'vergine': [(759, 305, 800, 322)]}   # sheet rects of a neighbour
RECOLOUR = ('quadrante',)    # magenta seen through translucent glass: back to yellowed ivory
_SPR = {}       # the last sprites() result (the mirror ghost needs the face)
FLAMES = {}     # sprite name -> [(x, y_base) fractions of the sprite]: candle flames drawn by code

def sprites():
    import build_hd_pack as B
    out = {}
    for f, cells in SHEETS.items():
        k = B.key_magenta(np.asarray(Image.open(os.path.join(SRC, f)).convert('RGB'), np.float32))
        for name, (x0, y0, x1, y1) in cells.items():
            cut = k[y0:y1, x0:x1].copy()
            for cx0, cy0, cx1, cy1 in CLEAR.get(name, []):
                cut[max(0, cy0 - y0):max(0, cy1 - y0), max(0, cx0 - x0):max(0, cx1 - x0), 3] = 0
            if name in RECOLOUR:
                c3 = cut[..., :3]
                pink = (c3[..., 0] > c3[..., 1] + 25) & (c3[..., 2] > c3[..., 1] + 5)
                lum = c3[..., 0][pink] * 0.5 + c3[..., 2][pink] * 0.3 + c3[..., 1][pink] * 0.2
                c3[..., 0][pink], c3[..., 1][pink], c3[..., 2][pink] = lum * 1.05, lum * 0.95, lum * 0.72
            img = B.largest_part(cut).copy()
            rgb, a = img[..., :3], img[..., 3]
            # painted candle flames: removed, the renderer draws animated ones in their place
            if name in CANDLES:
                top = np.arange(img.shape[0])[:, None] < img.shape[0] * (0.5 if name in WARMWAX else 0.22)
                core = (a > 60) & (rgb[..., 0] > 200) & (rgb[..., 2] < 110) & (rgb[..., 1] < 210) & top
                lab, n = ndimage.label(ndimage.binary_dilation(core, iterations=2))
                white = rgb.min(axis=-1) > 200
                if name in WARMWAX:     # candles lit warm: cream wax
                    white = (rgb[..., 0] > 165) & (rgb[..., 1] > 130) & (rgb[..., 2] > 90)
                sizes = []
                for li, sl in enumerate(ndimage.find_objects(lab), 1):
                    # a flame stands on a white candle: wax just below it
                    below = white[sl[0].stop:sl[0].stop + 12, sl[1].start:sl[1].stop]
                    sizes.append((lab[sl] == li).sum() if below.mean() > 0.3 else 0)
                big = set(int(i) + 1 for i in np.argsort(sizes)[::-1][:CANDLES[name]] if sizes[i] > 0)
                fl = []
                for li, sl in enumerate(ndimage.find_objects(lab), 1):
                    if li not in big: continue
                    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
                    h, w = y1 - y0, x1 - x0
                    ex0, ex1, ey0, ey1 = max(0, x0 - w), x1 + w, max(0, y0 - int(1.6 * h)), y1 + 1
                    sub = img[ey0:ey1, ex0:ex1]
                    bright = sub[..., :3].min(axis=-1) > 150
                    warm = (sub[..., 0] > 180) & (sub[..., 2] < 150)
                    sub[..., 3][bright | warm] = 0
                    fl.append(((x0 + x1) / 2 / img.shape[1], y1 / img.shape[0]))
                FLAMES[name] = fl
                if name in WARMWAX:     # sparks left around the removed flames
                    lab2, n2 = ndimage.label(a > 20)
                    if n2 > 1:
                        sz = ndimage.sum(np.ones_like(a), lab2, range(1, n2 + 1))
                        a[(lab2 > 0) & (sz[np.maximum(lab2 - 1, 0)] < 60)] = 0
            if name in TORCHES:
                # the painted flame goes, the renderer draws a live one on the cup
                yc = int(img.shape[0] * TORCHES[name])
                img[:yc, :, 3] = 0
                img = B.largest_part(img).copy()
                rgb, a = img[..., :3], img[..., 3]
                xs = np.nonzero(a[3] > 128)[0]      # the cut is cropped: the cup rim is at the top
                FLAMES[name] = [((xs.min() + xs.max()) / 2 / img.shape[1] if len(xs) else 0.5, 4 / img.shape[0])]
            if name == 'monaco':        # green statue in a pale pink haze: whatever is not green goes
                sat = rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])
                yy = np.arange(a.shape[0])[:, None]
                haze = ((sat < 22) & (rgb.mean(axis=-1) > 75) & (yy < a.shape[0] * 0.4)) | \
                       ((rgb.mean(axis=-1) > 120) & (sat < 45) & (yy < a.shape[0] * 0.18))
                a[ndimage.binary_opening(haze, iterations=2)] = 0
                img = B.largest_part(img).copy(); rgb, a = img[..., :3], img[..., 3]
            if name in PINKCUT:
                pink = (rgb[..., 0] > 100) & (rgb[..., 0] > rgb[..., 1] + 25) & (rgb[..., 2] > rgb[..., 1] + 5)
                # pale salmon light leak (magenta glow washed out by a light spot in the sheet)
                pink |= (rgb[..., 0] > 200) & (rgb[..., 0] > rgb[..., 1] + 50) & (rgb[..., 2] > 120) & (rgb[..., 2] > rgb[..., 1] - 35)
                a[ndimage.binary_dilation(pink, iterations=1)] = 0
                img = B.largest_part(img).copy() if name in ('angelo', 'finestra', 'ingranaggio', 'pendola_ingranaggi', 'monaco', 'specchio', 'specchio_ovale') else img
                rgb, a = img[..., :3], img[..., 3]
            if name in DESPILL:
                # magenta background bled into the lamp glow: the pink light cone under the desk
                # lamp is cut away (the renderer lights it), the pink lamp glass turns amber
                pink = (rgb[..., 0] > 140) & (rgb[..., 0] > rgb[..., 1] + 30) & (rgb[..., 2] > rgb[..., 1] - 10)
                if name == 'scrittoio':
                    cone = ndimage.binary_fill_holes(ndimage.binary_closing(pink, iterations=6))
                    a[ndimage.binary_dilation(cone, iterations=5)] = 0
                else:
                    r_ = rgb[..., 0][pink]
                    rgb[..., 1][pink] = np.maximum(rgb[..., 1][pink], r_ * 0.72)
                    rgb[..., 2][pink] = rgb[..., 1][pink] * 0.55
            out[name] = img
    if 'pendola' in out:
        # (0.71.0, user) the grandfather clock: the pendulum leaves the painting and swings in
        # a looping event over the case (pendulum.py)
        import pendulum
        out['pendola'], PENDULUM['pendola'] = pendulum.split(out['pendola'])
    if 'radici' in out:
        # (0.48.0) the roots were cut flat at the top: they come out of a breach in the wall
        import wallbreach
        out['radici'] = wallbreach.breach(out['radici'])
    if 'scrittoio' in out:
        # (0.48.0) the painting on the desk was the same old man as the big wall portrait:
        # a Victorian lady instead (AI image, Magnific), painted into the same canvas
        out['scrittoio'] = desk_portrait(out['scrittoio'])
    if 'ritratto' in out:
        # (0.59.1, user) the big library portrait shows Doctor Creep (riferimenti/mood-1.webp,
        # sorgenti_ai/ritratto_creep.png) instead of the old bearded man
        out['ritratto'] = creep_portrait(out['ritratto'])
    # (0.48.0) the second Jacob's ladder looked like the first: a Tesla coil column instead
    import teslacoil
    out['tesla'] = teslacoil.column(420)
    # (0.48.0) and the second electrical panel looked like the first: a board of glowing tubes
    import labboard
    out['provette'] = labboard.board(400)
    if 'ingranaggio' in out:
        import gearmount
        out['ingranaggio'] = gearmount.repair_teeth(out['ingranaggio'])
    if 'ingranaggio2' in out:
        # a brass twin of the round iron gear (the big brass gear lost teeth to the light leak)
        g = out['ingranaggio2'].copy()
        lum = g[..., :3].mean(axis=-1, keepdims=True) / 255
        ramp = np.array([[40, 26, 8], [150, 104, 34], [226, 182, 80], [255, 240, 170]], np.float32)
        t = np.clip(lum * 1.15, 0, 1) * 3
        i0 = np.minimum(t.astype(int), 2)
        g[..., :3] = ramp[i0[..., 0]] + (ramp[i0[..., 0] + 1] - ramp[i0[..., 0]]) * (t - i0)
        out['ingranaggio3'] = g
    if 'finestra' in out:
        # 0.45.0: the window must read as a hole in the wall, not a picture: the night behind
        # the panes is darker than anything in the room, with a deep shadowed reveal along the
        # top and left of the glass; the frame stone a little lighter for contrast. The lit
        # original stays for the storm flash frames (window_frames).
        w = out['finestra']
        out['finestra_lit'] = w.copy()
        out['finestra'] = darken_window(w)
    _SPR.update(out)
    return out


def niche(w, h, wall, theme, arch=True, depth=3.0, wear=(), seed=0):
    """Niche w x h (engine px) cut into the wall, as RGBA at SC; returns (image, offset, floor_y):
    offset = engine px from the image's top left corner to the opening's.

    Oblique projection: the back of the niche is shifted up-right by depth (engine px), so the
    inner left face (in shadow, it faces right, away from the light) and the floor (lit) show.
    wear (0.27.0): 'rotta' broken rim (jagged opening, stones missing), 'crepe' cracks running
    into the wall, 'sporca' soot, grime, damp streaks and moss; 'grezza' (0.32.0) a rough hole
    hacked out of the bricks, with no dressed rim. Cobwebs go in front of the
    contents (cobweb()).
    """
    rng = np.random.default_rng(seed)
    W, H, D = w * SC, h * SC, depth * SC
    rim = int(SC * 1.5)             # stone rim around the opening
    off = rim + (int(SC * 5) if wear else 0)       # room for cracks and streaks outside the rim
    Wt, Ht = W + 2 * off, H + 2 * off
    yy, xx = np.mgrid[0:Ht, 0:Wt].astype(np.float32) + 0.5

    def shape(ox, oy):              # opening: rectangle with a round arch on top
        r = W / 2
        inside = (xx >= ox) & (xx < ox + W) & (yy >= oy + (r if arch else 0)) & (yy < oy + H)
        if arch:
            inside |= ((xx - ox - r) ** 2 + (yy - oy - r) ** 2 <= r * r) & (yy < oy + r + 1)
        return inside

    def noise(sig):
        n = ndimage.gaussian_filter(rng.random((Ht, Wt)).astype(np.float32), sig)
        return (n - n.mean()) / (n.std() + 1e-6)

    O0 = shape(off, off)
    O = O0.copy()
    if 'rotta' in wear:
        # broken edge: the opening bites into the rim here and there, with a jagged outline
        dO = ndimage.distance_transform_edt(~O0)
        bite = np.clip(noise(SC * 1.6) * 0.9, 0, None) * rim * 1.1 + np.clip(noise(SC * 0.4), 0, None) * SC * 0.25
        O = O0 | ((dO < bite) & (yy > off + SC))          # not the very top of the arch
    rough = 'grezza' in wear
    if rough:
        # hacked-out hole (0.32.0): no dressed rim, the outline follows broken brick ends (steps
        # of brick size, staggered courses) and is jagged at a finer scale
        bw, bh = SC * 3.4, SC * 2.0
        row = (yy // bh).astype(int)
        col = ((xx + (row % 2) * bw / 2) // bw).astype(int)
        cell = rng.random((row.max() + 2, col.max() + 2))
        sd = np.where(O0, -ndimage.distance_transform_edt(O0), ndimage.distance_transform_edt(~O0))
        step = (cell[row, col] - 0.45) * SC * 4.5
        O = (sd - step - noise(SC * 1.2) * SC * 1.2 - noise(SC * 0.3) * SC * 0.5) < 0
        O &= yy < off + H + SC * 0.6           # the bottom stays roughly level: the heap stands on it
        lab, n = ndimage.label(O)
        if n > 1:
            O = lab == (np.argmax(ndimage.sum(O, lab, range(1, n + 1))) + 1)
        sx, sy = int(round(D * 0.7)), int(round(D * 0.7))
        B = np.roll(np.roll(O, sx, 1), -sy, 0) & O
    else:
        B = shape(off + D * 0.7, off - D * 0.7) & O0          # back panel visible through the opening
    if not rough:
        B = B | (O & ~O0 & (yy < off + H - D * 0.5) & (xx > off + D))   # bites into the back panel
    side = O & ~B
    # left face: side pixels left of the back panel on the same row; the others are the floor
    bx = np.where(B.any(axis=1), np.argmax(B, axis=1), Wt)
    left = side & (xx < bx[:, None])
    floor = side & ~left
    img = np.zeros((Ht, Wt, 4), np.float32)
    tile = wall[..., :3]
    th, tw = tile.shape[:2]
    ty, tx = (np.arange(Ht) * 7 + 13 + seed * 31) % th, (np.arange(Wt) * 7 + 29 + seed * 17) % tw
    tex = tile[ty][:, tx]
    # back panel: darker stone, with the shadow of the top-left rim
    dist = ndimage.distance_transform_edt(B)
    shade = 0.42 + 0.18 * np.clip(dist / (SC * 4), 0, 1)
    # cast shadow from the upper left edge
    sh = ndimage.shift(O.astype(np.float32), (D * 0.9, D * 0.9), order=1)
    shade = shade * (1 - 0.35 * (1 - sh))
    rgb = tex * shade[..., None]
    rgb[left] = tex[left] * 0.30
    rgb[floor] = tex[floor] * 0.78 + np.array([10, 12, 10])
    a = O.astype(np.float32)
    # rim: lighter worn stone ring around the opening, darker on the lower right
    ring = ndimage.binary_dilation(O0, iterations=rim) & ~O
    rd = ndimage.distance_transform_edt(~O0)
    rim_t = np.clip(1 - rd / rim, 0, 1)
    gy, gx = np.gradient(ndimage.gaussian_filter(O.astype(np.float32), SC * 0.8))
    lightdir = np.clip(-(gx * -0.7 + gy * -0.7) * 40, -1, 1)   # >0 on the upper left of the ring
    rimc = tex * (1.05 + 0.25 * lightdir[..., None])
    if not rough:
        rgb[ring] = rimc[ring]
        a[ring] = np.clip(rim_t[ring] * 1.6, 0, 1)
    if rough:
        # dug into the core of the wall: dark, lumpy, no clean back panel
        blot = np.clip(0.78 + 0.22 * noise(SC * 0.8), 0.45, 1.1)
        earth = np.array([34, 26, 22], np.float32)
        rgb[B] = (rgb[B] * 0.55 + earth * 0.45) * blot[B][:, None]
        rgb[floor] = (tex[floor] * 0.45 + earth * 0.55) * blot[floor][:, None]
        # broken brick ends around the hole: fresh, lighter fractures facing the light, dark
        # gaps elsewhere; a few loose bricks missing just outside the hole
        ring = ndimage.binary_dilation(O, iterations=max(1, int(SC * 0.7))) & ~O
        frac_c = tex * (0.80 + 0.35 * np.clip(lightdir, 0, 1)[..., None]) + np.array([8, 3, 0])
        dark = lightdir < -0.15
        rgb[ring] = frac_c[ring]
        rgb[ring & dark] = tex[ring & dark] * 0.40
        a[ring] = 1.0
        band = ndimage.binary_dilation(O, iterations=int(SC * 2.6)) & ~ndimage.binary_dilation(O, iterations=int(SC * 0.7))
        missing = band & (cell[row, col] > 0.80)
        rgb[missing] = tex[missing] * 0.38
        a[missing] = 1.0
        edge = ndimage.binary_dilation(missing, iterations=max(1, SC // 4)) & ~missing & band
        rgb[edge] = tex[edge] * 0.6
        a[edge] = 1.0
        # coal dust smeared on the wall below the hole
        below = (yy > off + H * 0.8) & (yy < off + H + SC * 4) & ~O
        span = ndimage.binary_dilation(O, iterations=int(SC * 1.5)).any(axis=0)[None, :]
        dust = below & span & (noise(SC * 0.6) > -0.3)
        fade = np.clip(1 - (yy - off - H) / (SC * 4), 0, 1) * 0.55
        sel = dust & (a < 0.99)
        rgb[sel] = 14
        a[sel] = np.maximum(a[sel], fade[sel])
        rgb[dust & (a >= 0.99)] *= 0.6
    if 'rotta' in wear:
        # stones missing from the rim: rough darker holes with a lit lower edge
        holes = ring & (noise(SC * 0.9) > 1.15)
        rgb[holes] = tex[holes] * 0.45
        a[holes] = np.maximum(a[holes], 0.9)
        lip = ring & ~holes & ndimage.binary_dilation(holes, iterations=max(1, SC // 4)) & (np.roll(holes, -SC // 3, 0))
        rgb[lip] = np.minimum(rgb[lip] * 1.35, 255)
    if 'sporca' in wear:
        inner = O.astype(np.float32)
        # soot on the back panel, from below: darker towards the top
        top = np.clip(1 - (yy - off) / max(1, H), 0, 1)
        g = 1 - 0.30 * top * inner * np.clip(0.6 + 0.4 * noise(SC * 1.2), 0, 1.4)
        # grime and dust on the floor and the rim
        g = g * (1 - 0.12 * np.clip(noise(SC * 0.5), 0, None))
        rgb *= g[..., None]
        moss = ring & (yy > off + H * 0.55) & (noise(SC * 0.7) > 0.6)
        rgb[moss] = rgb[moss] * 0.5 + np.array([46, 70, 30]) * 0.5
        # damp streaks running down the wall below the niche
        n_st = 2 + int(rng.random() * 3)
        for _ in range(n_st):
            sx = off + W * (0.15 + 0.7 * rng.random())
            L = SC * (2.5 + 2.5 * rng.random())
            y0 = off + H
            wdt = SC * (0.35 + 0.4 * rng.random())
            m = (np.abs(xx - sx - (yy - y0) * 0.04) < wdt * (1 - (yy - y0) / L).clip(0, 1)) & (yy >= y0) & (yy < y0 + L)
            fade = np.clip(1 - (yy - y0) / L, 0, 1) * 0.5
            sel = m & (a < 0.99)
            rgb[sel] = 18
            a[sel] = np.maximum(a[sel], fade[sel])
    if 'crepe' in wear:
        crack = np.zeros((Ht, Wt), bool)
        n_cr = 2 + int(rng.random() * 2)
        edge_pts = np.argwhere(O0 & ~ndimage.binary_erosion(O0))
        for _ in range(n_cr):
            py, px = edge_pts[int(rng.random() * len(edge_pts))].astype(np.float32)
            cy, cx = off + H / 2, off + W / 2
            ang = math.atan2(py - cy, px - cx) + (rng.random() - 0.5) * 0.6
            L = rim + SC * (2 + 3 * rng.random())
            pts = [(px, py)]
            for k in range(14):
                ang += (rng.random() - 0.5) * 0.8
                d = L / 14
                pts.append((pts[-1][0] + math.cos(ang) * d, pts[-1][1] + math.sin(ang) * d))
            im = Image.new('L', (Wt, Ht), 0)
            ImageDraw.Draw(im).line(pts, fill=255, width=max(1, SC // 5))
            crack |= np.asarray(im) > 0
        crack &= ~O
        lit = np.roll(np.roll(crack, SC // 5, 0), SC // 5, 1) & ~crack & ~O
        rgb[crack] = 10
        a[crack] = np.maximum(a[crack], 0.85)
        sel = lit & (a > 0.5)
        rgb[sel] = np.minimum(rgb[sel] * 1.3, 255)
    img[..., :3] = rgb; img[..., 3] = a * 255
    floor_y = (off + H) / SC - depth * 0.35        # where objects stand (engine px from the top)
    return img, off / SC, floor_y


def cobweb(img, off, w, h, corner='sx', seed=0, size=0.5):
    """Cobweb across a top corner of the opening (in front of the contents)."""
    rng = np.random.default_rng(seed + 7)
    Ht, Wt = img.shape[:2]
    o = off * SC
    L = min(w, h) * size * SC
    cx = o + SC * 0.3 if corner == 'sx' else o + w * SC - SC * 0.3
    cy = o + SC * 0.3
    sgn = 1 if corner == 'sx' else -1
    lay = Image.new('L', (Wt, Ht), 0)
    d = ImageDraw.Draw(lay)
    angs = [math.radians(a) for a in np.linspace(5, 85, 6) + rng.normal(0, 4, 6)]
    ends = []
    for k, ang in enumerate(angs):
        r = L * (0.75 + 0.35 * rng.random())
        e = (cx + sgn * math.cos(ang) * r, cy + math.sin(ang) * r)
        ends.append((ang, r))
        d.line([(cx, cy), e], fill=200, width=max(1, SC // 6))
    for ring in np.linspace(0.25, 0.95, 5):
        pts = []
        for ang, r in ends:
            rr = r * ring
            pts.append((cx + sgn * math.cos(ang) * rr, cy + math.sin(ang) * rr))
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            # threads sag a little between the spokes
            sag = (0.6 + 0.6 * rng.random()) * SC * 0.35 * ring
            mx -= sgn * sag * 0.5; my += sag
            d.line([(x0, y0), (mx, my), (x1, y1)], fill=150, width=max(1, SC // 8))
    m = np.asarray(lay, np.float32) / 255 * 0.55
    m = ndimage.gaussian_filter(m, 0.4)
    a0 = img[..., 3] / 255
    col = np.array([205, 205, 210], np.float32)
    out_a = m + a0 * (1 - m)
    img[..., :3] = (col * m[..., None] + img[..., :3] * (a0 * (1 - m))[..., None]) / np.maximum(out_a, 1e-4)[..., None]
    img[..., 3] = out_a * 255


def shards(img, floor_y, x_frac, seed=0, col=(170, 190, 180), off=0.0):
    """A few broken glass shards on the niche floor."""
    rng = np.random.default_rng(seed + 3)
    Ht, Wt = img.shape[:2]
    lay = Image.new('RGBA', (Wt, Ht), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(5):
        cx = off * SC + (Wt - 2 * off * SC) * x_frac + rng.normal(0, SC * 2.2)
        cy = floor_y * SC - rng.random() * SC * 0.8
        r = SC * (0.3 + 0.45 * rng.random())
        pts = [(cx + math.cos(t) * r * (0.5 + rng.random()), cy + math.sin(t) * r * 0.45) for t in np.linspace(0, 2 * math.pi, 4, endpoint=False) + rng.random()]
        d.polygon(pts, fill=tuple(int(c * (0.8 + 0.4 * rng.random())) for c in col) + (210,))
    paste(img, np.asarray(lay, np.float32), 0, 0)


def place_in(niche_img, sprite, height, x_frac, floor_y, dark=0.82, angle=0.0, broken=False, seed=0, off=0.0):
    """Put sprite (height engine px) on the niche floor, x_frac across the niche; angle (degrees,
    counter-clockwise) leans or lays it down, broken draws cracks over it."""
    s = rgba_resize(sprite, sprite.shape[1] * height * SC / sprite.shape[0], height * SC)
    s[..., :3] *= dark
    if broken:
        rng = np.random.default_rng(seed + 11)
        lay = Image.new('L', (s.shape[1], s.shape[0]), 0)
        dr = ImageDraw.Draw(lay)
        for _ in range(3):
            p = [(s.shape[1] * (0.3 + 0.4 * rng.random()), s.shape[0] * (0.3 + 0.4 * rng.random()))]
            for k in range(5):
                p.append((p[-1][0] + rng.normal(0, SC * 0.9), p[-1][1] + rng.normal(0, SC * 0.9)))
            dr.line(p, fill=255, width=max(1, SC // 6))
        cr = (np.asarray(lay) > 0) & (s[..., 3] > 128)
        s[cr, :3] = s[cr, :3] * 0.3 + 200 * 0.7
    if angle:
        im = Image.fromarray(np.clip(s, 0, 255).astype(np.uint8), 'RGBA').rotate(angle, Image.BICUBIC, expand=True)
        s = np.asarray(im, np.float32).copy()
        ys, xs = np.nonzero(s[..., 3] > 20)
        s = s[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    o = off * SC                                   # x_frac is across the opening
    x = int(o + (niche_img.shape[1] - 2 * o) * x_frac - s.shape[1] / 2)
    y = int(floor_y * SC - s.shape[0])
    paste(niche_img, s, x, y)
    return x, y, s


# --- event frames ----------------------------------------------------------
# eyes of the sprites that blink: (x, y, rx, ry) as fractions of the sprite size
EYES = {'homunculus': [(0.465, 0.472, 0.062, 0.030), (0.627, 0.469, 0.062, 0.030)]}

def blink_frames(img, eyes):
    """Eyelids closing over the eyes (frames: half closed, closed, half closed)."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    frames = []
    for amount in (0.55, 1.0, 0.55):
        f = img.copy()
        for (ex, ey, rx, ry) in eyes:
            cx, cy, ax, ay = ex * W, ey * H, rx * W * 1.15, ry * H * 1.3
            m = ((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2 <= 1
            skin = img[int(cy - ay * 1.8), int(cx), :3]
            cut = cy - ay + 2 * ay * amount
            lid = m & (yy < cut)
            f[..., :3][lid] = skin * (0.95 - 0.25 * (yy[lid] - (cy - ay)) / (2 * ay))[..., None]
            edge = m & (np.abs(yy - cut) < max(1.0, H / 160))
            f[..., :3][edge] = skin * 0.3
        frames.append(f)
    return frames


def page_frames(img, n=5):
    """Grimoire: a page lifts from the right page and falls on the left one."""
    rgb = img[..., :3]; a = img[..., 3]
    paper = (rgb[..., 0] > 150) & (rgb[..., 1] > 120) & (rgb[..., 2] < rgb[..., 0] - 10) & (a > 200)
    paper = ndimage.binary_fill_holes(ndimage.binary_closing(paper, iterations=4)) & (a > 200)
    lab, nl = ndimage.label(paper)
    if nl > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, nl + 1))
        paper = lab == 1 + int(np.argmax(sizes))
    ys, xs = np.nonzero(paper)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    spine = int((x0 + x1) / 2)
    page = img[y0:y1, spine:x1].copy()
    page[..., 3] = np.where(paper[y0:y1, spine:x1], 255, 0)
    frames = []
    for k in range(1, n + 1):
        th = math.pi * k / (n + 1)
        c = math.cos(th)
        w = max(2, int(abs(c) * page.shape[1]))
        p = rgba_resize(page, w, page.shape[0])
        if c < 0: p = p[:, ::-1]
        lift = int(math.sin(th) * page.shape[0] * 0.55)
        p[..., :3] = np.clip(p[..., :3] * (1.15 - 0.3 * (c < 0)), 0, 255)
        f = img.copy()
        x = spine if c >= 0 else spine - w
        paste(f, p, x, y0 - lift)
        frames.append(f)
    return frames


# --- free wall check ---------------------------------------------------------
def room_boxes(d64, castle, room):
    """Boxes (x0, y0, x1, y1, what) of the room's game elements, engine px, from the castle file."""
    import build_hd_pack as B
    raw = B.d64_read(d64, 'Z' + castle.upper())
    mem = bytearray(0x10000); mem[0x7800:0x7800 + len(raw) - 2] = raw[2:]
    r = 0x7900 + room * 8
    p = mem[r + 6] | mem[r + 7] << 8
    X = lambda v: (v - 16) * 2
    out = []
    for _ in range(64):
        f = mem[p] | mem[p + 1] << 8; p += 2
        if f == 0: break
        if f == 0x0803:                                     # doors (HD arch with lanterns)
            c = mem[p]; p += 1
            for k in range(c):
                x, y = X(mem[p]), mem[p + 1]; out.append((x - 8, y - 10, x + 40, y + 32, 'door')); p += 8
        elif f == 0x080F:                                   # doorbells
            c = mem[p]; p += 1
            for k in range(c):
                x, y = X(mem[p]), mem[p + 1]; out.append((x, y - 2, x + 24, y + 20, 'doorbell')); p += 3
        elif f in (0x0806, 0x0809, 0x080C):                 # walkways, poles, ladders
            while mem[p]:
                n, x, y = mem[p], X(mem[p + 1]), mem[p + 2]
                if f == 0x0806: out.append((x, y, x + n * 8, y + 10, 'walkway'))
                elif f == 0x0809: out.append((x - 2, y - 4, x + 10, y + n * 8, 'pole'))
                else: out.append((x, y, x + 16, y + n * 8, 'ladder'))
                p += 3
            p += 1
        elif f == 0x0833:                                   # text (body: TrueType ~4.5 px a letter; titles: C64 width)
            while mem[p]:
                x, y, col, font = mem[p:p + 4]; p += 4; t = 0
                while not mem[p] & 0x80: p += 1; t += 1
                p += 1; t += 1
                size = (font & 3) or 1
                out.append((X(x), y, X(x) + t * (4.5 if size == 1 else 8 * size), y + 8 * size, 'text'))
            p += 1
        else:
            out.append((0, 0, 0, 0, f'object {f:#06x} not checked'))
            break
    return out


def check(boxes, rect, what, log, margin=4):
    x0, y0, x1, y1 = rect
    for (a0, b0, a1, b1, kind) in boxes:
        if kind.startswith('object'):
            continue
        if x0 < a1 + margin and x1 > a0 - margin and y0 < b1 + margin and y1 > b0 - margin:
            log(f'  ATTENZIONE: {what} {x0:.0f},{y0:.0f}-{x1:.0f},{y1:.0f} sovrapposto a {kind} '
                f'{a0:.0f},{b0:.0f}-{a1:.0f},{b1:.0f}')


# ---------------------------------------------------------------------------
def read_layout(path):
    rows = []
    for line in open(path):
        line = line.split('#')[0].split()
        if line: rows.append(line)
    return rows


def build(out_dir, d64=None, log=print):
    """Build every room layout in stanze/ into out_dir; returns the lines of stanze.txt."""
    files = sorted(f for f in os.listdir(LAYOUTS) if f.endswith('.txt'))
    if not files: return []
    spr = sprites()
    lines = ['# Room backdrops (roomkit.py): coordinates in engine px of the room (320x200)',
             '# stanza CASTLE ROOM | muro IMAGE W H | pezzo IMAGE X Y W H',
             '# fiamma X Y SIZE | bolle X Y W H R G B N | luce X Y RADIUS R G B STRENGTH FLICKER',
             '# evento IMAGE FRAMES FPS MIN_S MAX_S X Y W H  (frames IMAGE_f1..fN, played now and then)',
             '# fine']
    walls = {}
    entries = []
    for f in files:
        castle, room = os.path.splitext(f)[0].rsplit('_', 1)
        entries.append((castle, room, read_layout(os.path.join(LAYOUTS, f)), log))
    if d64:
        # (0.40.0) the themes applied to every room of the same colour in all the castles
        import autoroom, zlib
        hand = {(c, r) for c, r, _, _ in entries}
        quiet = lambda *a, **k: None
        for castle in autoroom.castles(d64):
            for room, colour in autoroom.room_list(d64, castle):
                theme = autoroom.THEME_BY_COLOUR.get(colour)
                if not theme or (castle, str(room)) in hand: continue
                boxes = autoroom.element_boxes(d64, castle, room)
                if boxes is None:
                    log(f'stanza {castle} {room}: oggetto sconosciuto, niente tema automatico'); continue
                rows = autoroom.layout(theme, boxes, spr, zlib.crc32(f'{castle}_{room}'.encode()))
                entries.append((castle, str(room), rows, quiet))
    for castle, room, rows, log in entries:
        theme = next(r[1] for r in rows if r[0] == 'tema')
        if theme not in walls:
            walls[theme] = wall_tile(theme)
            save(walls[theme][0], os.path.join(out_dir, f'muro_{theme}.png'))
        wall, wsize = walls[theme]
        boxes = room_boxes(d64, castle, int(room)) if d64 else []
        lines += [f'stanza {castle} {room}', f'muro muro_{theme} {wsize[0]:.2f} {wsize[1]}']
        k = 0
        for r in rows:
            cmd = r[0]
            if cmd == 'nicchia':
                # nicchia X Y W H arco|piatta [FLAG ...] item:height:xfrac[:OPTION ...] ...
                # flags: rotta crepe sporca ragnatela ragnatela_dx profonda=N
                # item options: rN (leaning N degrees, 90 = lying down), rotto (cracked), cocci (shards)
                x, y, w, h = map(float, r[1:5])
                check(boxes, (x, y, x + w, y + h), f'nicchia', log)
                flags = [t for t in r[6:] if ':' not in t]
                items = [t for t in r[6:] if ':' in t]
                depth = next((float(t.split('=')[1]) for t in flags if t.startswith('profonda=')), 3.0)
                seed = int(x * 7 + y * 13)
                wear = [t for t in flags if t in ('rotta', 'crepe', 'sporca', 'grezza')]
                img, m, floor_y = niche(int(w), int(h), wall, theme, arch=(r[5] == 'arco'),
                                        depth=depth, wear=wear, seed=seed)
                fx = []
                for n_it, item in enumerate(items):
                    p = item.split(':')
                    name, hgt, xf = p[0], float(p[1]), float(p[2])
                    opts = p[3:]
                    ang = next((float(o[1:]) for o in opts if o.startswith('r') and o[1:].lstrip('-').replace('.', '').isdigit()), 0.0)
                    if 'cocci' in opts:
                        shards(img, floor_y, xf, seed + n_it, off=m)
                    px, py, s = place_in(img, spr[name], hgt, xf, floor_y, angle=ang,
                                         broken='rotto' in opts, seed=seed + n_it, off=m)
                    ox, oy = x - m + px / SC, y - m + py / SC     # sprite top-left in room px
                    sw, sh = s.shape[1] / SC, s.shape[0] / SC
                    if not ang:                                   # leaning items: no effects
                        fx.append((name, ox, oy, sw, sh, s))
                for t in flags:
                    if t.startswith('ragnatela'):
                        cobweb(img, m, int(w), int(h), 'dx' if t.endswith('_dx') else 'sx', seed)
                name = f'stz_{castle}_{room}_{k}'; k += 1
                save(img, os.path.join(out_dir, name + '.png'))
                lines.append(f'pezzo {name} {x - m:.2f} {y - m:.2f} {img.shape[1] / SC:.2f} {img.shape[0] / SC:.2f}')
                for (nm, ox, oy, sw, sh, s) in fx:
                    lines += effects_for(nm, ox, oy, sw, sh, s, out_dir, f'stz_{castle}_{room}_{k}')
                    k += 1
            elif cmd == 'muro_pezzo':
                # muro_pezzo NAME X Y HEIGHT : wall piece standing at (X, Y) = bottom-left
                name, x, y, hgt = r[1], float(r[2]), float(r[3]), float(r[4])
                ww = spr[name].shape[1] * hgt / spr[name].shape[0]
                check(boxes, (x, y - hgt, x + ww, y), name, log)
                s = rgba_resize(spr[name], spr[name].shape[1] * hgt * SC / spr[name].shape[0], hgt * SC)
                s[..., :3] *= 0.85
                # soft shadow on the wall (light from the upper left)
                sh = np.zeros((s.shape[0] + 2 * SC, s.shape[1] + 2 * SC, 4), np.float32)
                sha = ndimage.gaussian_filter(s[..., 3], SC * 0.6) * 0.55
                sh[SC + SC // 2:SC + SC // 2 + s.shape[0], SC + SC // 2:SC + SC // 2 + s.shape[1], 3] = sha
                if name in ROTATE_DISK:
                    # fan: the frame stays in the backdrop, the blades turn in a looping event
                    gn = f'ruota_{name}'
                    if not os.path.exists(os.path.join(out_dir, f'{gn}_f1.png')):
                        g0 = rgba_resize(spr[name], spr[name].shape[1] * 30 * SC / spr[name].shape[0], 30 * SC)
                        g0[..., :3] *= 0.85
                        g0[~disk_mask(g0, ROTATE_DISK[name]), 3] = 0
                        for i, f in enumerate(gear_frames(g0, 1, n=24), 1):
                            save(f, os.path.join(out_dir, f'{gn}_f{i}.png'))
                    s[disk_mask(s, ROTATE_DISK[name]), 3] = 0
                    paste(sh, s, SC, SC)
                    lines.append(f'evento {gn} 24 14 0 0 {x:.2f} {y - hgt:.2f} {s.shape[1] / SC:.2f} {hgt:.2f}')
                elif name in ROTATE:
                    # a turning gear: the backdrop keeps only its shadow, the gear itself is a
                    # looping event (MIN = MAX = 0) drawn over it
                    # the frames are drawn once per gear type, at the largest size, and shared by
                    # all the rooms (the renderer scales them to the event box)
                    gn = f'ruota_{name}'
                    if not os.path.exists(os.path.join(out_dir, f'{gn}_f1.png')):
                        g0 = rgba_resize(spr[name], spr[name].shape[1] * 30 * SC / spr[name].shape[0], 30 * SC)
                        g0[..., :3] *= 0.85
                        for i, f in enumerate(gear_frames(g0, ROTATE[name]), 1):
                            save(f, os.path.join(out_dir, f'{gn}_f{i}.png'))
                    fps = next((float(t[4:]) for t in r[5:] if t.startswith('fps=')), 6.0)
                    lines.append(f'evento {gn} 48 {fps:.2f} 0 0 {x:.2f} {y - hgt:.2f} {s.shape[1] / SC:.2f} {hgt:.2f}')
                    # (0.48.0) the nut on the axle: it does not turn (a one-frame endless event over the gear)
                    import gearmount
                    nut = gearmount.hub_nut(hgt / 2, gearmount.BRASS if name in ('ingranaggio', 'ingranaggio3') else gearmount.IRON)
                    nn = f'stz_{castle}_{room}_{k}_dado'
                    save(nut, os.path.join(out_dir, nn + '_f1.png'))
                    nw = nut.shape[1] / SC
                    lines.append(f'evento {nn} 1 1 0 0 {x + s.shape[1] / SC / 2 - nw / 2:.2f} {y - hgt / 2 - nw / 2:.2f} {nw:.2f} {nw:.2f}')
                elif name in PENDULUM:
                    # (0.71.0, user) the clock stays in the backdrop, its pendulum swings over the
                    # glass case: 32 frames a full swing, one swing a second each way (the tick);
                    # frames drawn once at the size of the tallest clock, shared by every room
                    import pendulum
                    paste(sh, s, SC, SC)
                    gn = f'pendolo_{name}'
                    p0 = PENDULUM[name]
                    cx0, cy0, cx1, cy1 = pendulum.CASE
                    if not os.path.exists(os.path.join(out_dir, f'{gn}_f1.png')):
                        fh = (cy1 - cy0) * 56 * SC / p0.shape[0]
                        for i, f in enumerate(pendulum.frames(p0), 1):
                            f = rgba_resize(f, f.shape[1] * fh / f.shape[0], fh)
                            f[..., :3] *= 0.85
                            save(f, os.path.join(out_dir, f'{gn}_f{i}.png'))
                    fx, fy = hgt / p0.shape[0], hgt / p0.shape[0]
                    lines.append(f'evento {gn} 32 16 0 0 {x + cx0 * fx:.2f} {y - hgt + cy0 * fy:.2f} '
                                 f'{(cx1 - cx0) * fx:.2f} {(cy1 - cy0) * fy:.2f}')
                else:
                    paste(sh, s, SC, SC)
                pn = f'stz_{castle}_{room}_{k}'; k += 1
                save(sh, os.path.join(out_dir, pn + '.png'))
                lines.append(f'pezzo {pn} {x - 1:.2f} {y - hgt - 1:.2f} {sh.shape[1] / SC:.2f} {sh.shape[0] / SC:.2f}')
                lines += effects_for(name, x, y - hgt, s.shape[1] / SC, hgt, s, out_dir, f'stz_{castle}_{room}_{k}')
                k += 1
            elif cmd == 'goccia':
                # goccia X TOP LENGTH : (0.70.0) a water drop falling now and then from a damp
                # patch of the wall onto the walkway LENGTH px below (frames shared by length)
                x, top, L = float(r[1]), float(r[2]), int(r[3])
                stain = damp_patch(seed=int(x * 13 + top))
                pn = f'stz_{castle}_{room}_{k}'; k += 1
                save(stain, os.path.join(out_dir, pn + '.png'))
                lines.append(f'pezzo {pn} {x - stain.shape[1] / SC / 2:.2f} {top - 4:.2f} {stain.shape[1] / SC:.2f} {stain.shape[0] / SC:.2f}')
                gn = f'goccia_{L}'
                if not os.path.exists(os.path.join(out_dir, f'{gn}_f1.png')):
                    for i, f in enumerate(drip_frames(L), 1):
                        save(f, os.path.join(out_dir, f'{gn}_f{i}.png'))
                lines.append(f'evento {gn} {len(drip_frames(L))} 20 2.5 8 {x - 3:.2f} {top - 1:.2f} 6 {L + 3}')
            elif cmd == 'cavo':
                # cavo XA YA XB YB SAG [spire] : a loose cable between two wall insulators (0.48.0)
                import cables
                xa, ya, xb, yb, sag = map(float, r[1:6])
                img, x0, y0 = cables.cable(xa, ya, xb, yb, sag, seed=int(xa * 7 + ya), coil='spire' in r[6:])
                pn = f'stz_{castle}_{room}_{k}'; k += 1
                save(img, os.path.join(out_dir, pn + '.png'))
                lines.append(f'pezzo {pn} {x0:.2f} {y0:.2f} {img.shape[1] / SC:.2f} {img.shape[0] / SC:.2f}')
            elif cmd == 'meccanismo':
                # meccanismo KIND CX CY R [SIDE LENGTH] : what a turning gear is part of (0.48.0)
                import gearmount
                kind, cx, cy, R = r[1], float(r[2]), float(r[3]), float(r[4])
                if kind == 'albero':
                    img, x0, y0 = gearmount.shaft(cx, cy, R, int(r[5]), float(r[6]))
                elif kind == 'staffa':
                    img, x0, y0 = gearmount.bracket(cx, cy, R)
                else:
                    img, x0, y0 = gearmount.wall_flange(cx, cy, R)
                img[..., :3] *= 0.85                  # same light as the wall pieces
                pn = f'stz_{castle}_{room}_{k}'; k += 1
                save(img, os.path.join(out_dir, pn + '.png'))
                lines.append(f'pezzo {pn} {x0:.2f} {y0:.2f} {img.shape[1] / SC:.2f} {img.shape[0] / SC:.2f}')
            elif cmd == 'tubo':
                # tubo MATERIAL RADIUS X,Y X,Y ... [inizio=muro|libero] [fine=muro|libero]
                #      [fascette=A,B] [griglie=A-B,C-D] [sfiato=X] [flange=A,B|auto]
                # (A, B: arc lengths along the pipe, engine px; X: abscissa of the vent)
                import pipes
                mat, rad = r[1], float(r[2])
                pts = [tuple(map(float, t.split(','))) for t in r[3:] if '=' not in t]
                opt = dict(t.split('=', 1) for t in r[3:] if '=' in t)
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                mg = rad * 2 + 4
                cv = pipes.Canvas(min(xs) - mg, min(ys) - mg - 6, max(xs) + mg, max(ys) + mg)
                check(boxes, (min(xs) - rad, min(ys) - rad, max(xs) + rad, max(ys) + rad), f'tubo', log, margin=0)
                seed = int(sum(xs) + 3 * sum(ys))
                mouth = None
                if 'sfiato' in opt:
                    vx = float(opt['sfiato'])
                    vy = next(p0[1] for p0, p1 in zip(pts, pts[1:]) if p0[1] == p1[1] and min(p0[0], p1[0]) <= vx <= max(p0[0], p1[0]))
                    mouth = pipes.vent(cv, vx, vy - rad, rad * 0.55, mat, height=4.5, seed=seed)
                grl = [tuple(map(float, g.split('-'))) for g in opt['griglie'].split(',')] if 'griglie' in opt else []
                fl = opt.get('flange', 'auto')
                fl = fl if fl == 'auto' else [float(v) for v in fl.split(',') if v]
                P, T, arc = pipes.pipe(cv, pts, rad, mat, ends=(opt.get('inizio', 'muro'), opt.get('fine', 'muro')),
                                       flanges=fl, seed=seed,
                                       straps=[float(v) for v in opt['fascette'].split(',')] if 'fascette' in opt else (),
                                       grilles=grl)
                img = pipes.shadow_and_result(cv)
                pn = f'stz_{castle}_{room}_{k}'; k += 1
                save(img, os.path.join(out_dir, pn + '.png'))
                lines.append(f'pezzo {pn} {cv.x0:.2f} {cv.y0:.2f} {cv.W / SC:.2f} {cv.H / SC:.2f}')
                for (g0, g1) in grl:                       # fire flickering behind the grilles
                    q = P[int(np.argmin(np.abs(arc - (g0 + g1) / 2)))]
                    lines.append(f'luce {q[0]:.2f} {q[1]:.2f} {rad * 3.2:.1f} 255 110 35 0.40 0.70')
                if mouth:                                  # steam from the vent now and then
                    fw, fh = 16, 18
                    base = f'stz_{castle}_{room}_{k}'; k += 1
                    fr = steam_frames(fw, fh, fw / 2, fh - 2, seed=seed, drift=0.3)
                    for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
                    lines.append(f'evento {base} {len(fr)} 12 4 9 {mouth[0] - fw / 2:.2f} {mouth[1] - fh + 2:.2f} {fw:.2f} {fh:.2f}')
            elif cmd in ('fiamma', 'luce', 'bolle'):
                lines.append(' '.join(r))
        lines.append('fine')
        log(f'stanza {castle} {room}: tema {theme}, {k} immagini')
    return lines


def damp_patch(seed=0):
    """(0.70.0) A small dark damp patch on the wall (8 x 7 engine px) with a wet glint at the
    bottom, where the drop gathers."""
    rng = np.random.default_rng(seed)
    w, h = 8, 7
    W, H = w * SC, h * SC
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / SC
    n = ndimage.gaussian_filter(rng.random((H, W)).astype(np.float32), SC * 0.5)
    n = (n - n.mean()) / (n.std() + 1e-6)
    d = ((xx - w / 2) / 3.2) ** 2 + ((yy - 3.2) / 2.8) ** 2
    a = np.clip((1 - d) * 1.6 + 0.35 * n, 0, 1) * 0.55
    img = np.zeros((H, W, 4), np.float32)
    img[..., :3] = (14, 20, 18)
    img[..., 3] = a * 255
    # the wet drip point: a darker lip with a light glint
    g = np.exp(-(((xx - w / 2) / 0.6) ** 2 + ((yy - 4.6) / 0.45) ** 2))
    img[..., :3] = img[..., :3] * (1 - g[..., None] * 0.8) + np.array([170, 195, 200]) * g[..., None] * 0.8
    img[..., 3] = np.maximum(img[..., 3], g * 200)
    return img


_DRIP_CACHE = {}
def drip_frames(L):
    """(0.70.0) Frames (6 x L+3 engine px, drawn at 20 fps) of a water drop: it swells on the
    wall, lets go, falls accelerating, stretched by its speed, and splashes on the walkway."""
    if L not in _DRIP_CACHE:
        w, h = 6, L + 3
        W, H = w * SC, h * SC
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / SC
        cx, y0, yb = w / 2, 1.0 + 4.6 - 4 + 0.4, L + 1.0      # drop hangs at the patch lip
        def drop(cy, r, stretch, alpha):
            d = ((xx - cx) / r) ** 2 + ((yy - cy) / (r * stretch)) ** 2
            body = np.clip((1 - d) * 3, 0, 1)
            hi = np.exp(-(((xx - cx + r * 0.35) / (r * 0.35)) ** 2 + ((yy - cy + r * stretch * 0.3) / (r * 0.4)) ** 2))
            img = np.zeros((H, W, 4), np.float32)
            img[..., :3] = np.array([150, 182, 192]) * (1 - hi[..., None]) + np.array([235, 245, 250]) * hi[..., None]
            img[..., 3] = np.clip(body * 0.85 + hi * body, 0, 1) * 255 * alpha
            return img
        fr = []
        for i in range(8):                                   # swelling (0.4 s)
            r = 0.3 + 0.55 * (i + 1) / 8
            fr.append(drop(y0 + r * 0.6, r, 1.0 + 0.25 * i / 7, 1.0))
        g = 260.0                                             # engine px / s^2
        t = 0.0
        while True:                                           # falling
            t += 0.05
            dy = 0.5 * g * t * t
            if y0 + dy >= yb - 0.5: break
            v = g * t
            fr.append(drop(y0 + 0.85 + dy, 0.8, 1.0 + min(1.6, v / 90), 1.0))
        for i in range(5):                                    # splash: a crown of droplets
            u = (i + 1) / 5
            img = np.zeros((H, W, 4), np.float32)
            for sx in (-1, 1):
                px, py = cx + sx * (0.6 + 1.6 * u), yb - 1.6 * np.sin(np.pi * min(1, u * 1.1)) - 0.2
                d = ((xx - px) / 0.42) ** 2 + ((yy - py) / 0.42) ** 2
                img[..., 3] = np.maximum(img[..., 3], np.clip(1 - d, 0, 1) * 255 * (1 - u * 0.7))
            ring = np.clip(1 - (((xx - cx) / (0.8 + 1.4 * u)) ** 2 + ((yy - yb) / 0.35) ** 2 - 0.6) ** 2 * 4, 0, 1)
            img[..., 3] = np.maximum(img[..., 3], ring * 200 * (1 - u))
            img[..., :3] = (200, 220, 228)
            fr.append(img)
        _DRIP_CACHE[L] = fr
    return _DRIP_CACHE[L]


def steam_frames(w, h, sx, sy, n=12, seed=0, drift=0.0):
    """A puff of steam (w x h engine px, source at (sx, sy) engine px in the frame): soft blobs
    that leave the source, rise, grow and fade."""
    rng = np.random.default_rng(seed)
    W, H = int(w * SC), int(h * SC)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    blobs = [(rng.random() * 0.35, (rng.random() - 0.5) * 1.6, 0.7 + 0.6 * rng.random()) for _ in range(9)]
    out = []
    for f in range(n):
        t = (f + 1) / n
        al = np.zeros((H, W), np.float32)
        for (t0, dx, sz) in blobs:
            u = (t - t0) / (1 - t0)
            if u <= 0: continue
            cx = (sx + dx * u * 3 + drift * u * 4) * SC
            cy = (sy - u * h * 0.75) * SC
            r = (0.8 + u * 3.2) * sz * SC
            k = (1 - u) ** 1.3 * min(1.0, u * 6)
            al = np.maximum(al, np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)) * k)
        al = ndimage.gaussian_filter(al, SC * 0.3) * 0.75
        img = np.zeros((H, W, 4), np.float32)
        img[..., :3] = (215, 212, 205)
        img[..., 3] = np.clip(al, 0, 1) * 255
        out.append(img)
    return out


def _bolt(d, pts, sc, rng, width):
    """Jagged electric arc through pts (canvas px): glow, then a white core."""
    path = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) / (1.2 * sc)))
        for k in range(1, n + 1):
            t = k / n
            j = 0 if k == n else rng.normal(0, 0.45 * sc)
            path.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + j))
    d.line(path, fill=(150, 120, 255, 110), width=int(width * 3))
    d.line(path, fill=(200, 190, 255, 200), width=int(width * 1.6))
    d.line(path, fill=(255, 255, 255, 255), width=max(1, int(width * 0.6)))


def jacob_frames(s, n=10):
    """Frames (sprite size) of an arc rising between the rods of a Jacob's ladder."""
    a = s[..., 3] > 128
    H, W = a.shape
    rows = []
    for y in range(int(H * 0.05), int(H * 0.72)):
        xs = np.nonzero(a[y])[0]
        if len(xs) >= 2 and xs[-1] - xs[0] > W * 0.06: rows.append((y, xs[0], xs[-1]))
    rng = np.random.default_rng(11)
    out = []
    for f in range(n):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if rows and f < n - 1:
            y, x0, x1 = rows[int((len(rows) - 1) * (1 - f / (n - 2)))]
            sag = (x1 - x0) * 0.12
            pts = [(x0 + 1, y), ((x0 + x1) / 2, y - sag * (0.5 + f / n)), (x1 - 1, y)]
            _bolt(ImageDraw.Draw(im), pts, SC, rng, max(1.0, SC * 0.35))
        out.append(np.asarray(im, np.float32).copy())
    return out


def spark_frames(w, h, n=6, seed=0):
    """A short spark jumping across the middle of an object (w x h engine px)."""
    W, H = int(w * SC), int(h * SC)
    rng = np.random.default_rng(seed)
    out = []
    for f in range(n):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if f in (0, 1, 3):
            y = H * (0.30 + 0.1 * rng.random())
            x0 = W * (0.25 + 0.1 * rng.random()); x1 = W * (0.55 + 0.15 * rng.random())
            _bolt(ImageDraw.Draw(im), [(x0, y), ((x0 + x1) / 2, y - H * 0.12), (x1, y)], SC, rng, max(1.0, SC * 0.3))
        out.append(np.asarray(im, np.float32).copy())
    return out


PENDULUM = {}       # (0.71.0) name -> the pendulum cut out of the clock (sprites())
ROTATE = {'ingranaggio': 1, 'ingranaggio2': -1, 'ingranaggio3': 1}   # (0.67.5) the big brass one too   # gears turning for ever (direction); round ones only
ROTATE_DISK = {'ventola': 0.405}   # only a disk of this radius (fraction of the width) turns: fan blades


def disk_mask(s, frac):
    H, W = s.shape[:2]
    yy, xx = np.mgrid[:H, :W]
    return (xx - (W - 1) / 2) ** 2 + (yy - (H - 1) / 2) ** 2 <= (frac * W) ** 2


def gear_frames(s, direction, n=48):
    """Frames (sprite size) of a whole turn of a gear (the spokes would jump with a one-tooth
    loop): played in a loop it turns for ever."""
    step = 360.0 / n
    pm = s.copy()
    pm[..., :3] *= pm[..., 3:] / 255
    out = []
    for f in range(n):
        r = ndimage.rotate(pm, -direction * step * f, axes=(1, 0), reshape=False, order=1, mode='constant')
        al = np.clip(r[..., 3:], 0, 255)
        r[..., :3] = np.where(al > 0, r[..., :3] * 255 / np.maximum(al, 1e-3), 0)
        r[..., 3:] = al
        out.append(np.clip(r, 0, 255))
    return out


def desk_portrait(s):
    """Paint the Victorian lady (sorgenti_ai/stanze/ritratto_donna.png) into the canvas of the
    framed picture standing on the desk sprite (canvas box measured on the cut sprite; the
    inkwell in front of its bottom right corner is kept)."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorgenti_ai', 'stanze', 'ritratto_donna.png')
    if not os.path.exists(p) or s.shape[:2] != (632, 534):
        return s
    s = s.copy()
    x0, y0, x1, y1 = 256, 51, 476, 324
    W, H = x1 - x0, y1 - y0
    src = Image.open(p).convert('RGB')
    sw, sh = src.size
    k = max(W / sw, H / sh)
    src = src.resize((int(sw * k + 1), int(sh * k + 1)), Image.LANCZOS)
    ox, oy = (src.size[0] - W) // 2, int((src.size[1] - H) * 0.25)
    src = src.crop((ox, oy, ox + W, oy + H)).filter(ImageFilter.ModeFilter(3))
    a = np.asarray(src, np.float32)
    # the old paint: darker, warmer, a varnish vignette, like the rest of the desk
    lum = a.mean(axis=-1, keepdims=True)
    a = (a * 0.8 + lum * 0.2) * np.array((1.0, 0.93, 0.80), np.float32) * 0.92
    yy, xx = np.mgrid[:H, :W]
    vig = 1 - 0.45 * np.clip(np.hypot((xx - W * 0.45) / (W * 0.62), (yy - H * 0.4) / (H * 0.7)) - 0.35, 0, 1)
    a *= vig[..., None]
    m = np.ones((H, W), np.float32)
    m[292 - y0:, 412 - x0:] = 0                        # the inkwell
    m = ndimage.gaussian_filter(m, 1.2)
    m[:2] = m[-2:] = 0; m[:, :2] = m[:, -2:] = 0
    m = ndimage.gaussian_filter(m, 0.8)[..., None]
    reg = s[y0:y1, x0:x1, :3]
    s[y0:y1, x0:x1, :3] = reg * (1 - m) + a * m
    return s


def creep_portrait(s):
    """Paint Doctor Creep (the canvas of sorgenti_ai/ritratto_creep.png, straightened) into the
    canvas of the gilded wall portrait (box measured on the cut sprite; the inkwell in front of
    its bottom right corner is kept)."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorgenti_ai', 'ritratto_creep.png')
    if not os.path.exists(p) or s.shape[:2] != (343, 314):
        return s
    s = s.copy()
    x0, y0, x1, y1 = 50, 52, 267, 322
    W, H = x1 - x0, y1 - y0
    src = Image.open(p).convert('RGB').rotate(4.5, resample=Image.BICUBIC, center=(512, 512))
    src = src.crop((245, 180, 790, 850))
    sw, sh = src.size
    k = max(W / sw, H / sh)
    src = src.resize((int(sw * k + 1), int(sh * k + 1)), Image.LANCZOS)
    ox, oy = (src.size[0] - W) // 2, 0
    a = np.asarray(src.crop((ox, oy, ox + W, oy + H)), np.float32)
    # old varnished paint, a little warmer and darker like the frame, with a vignette
    a = a * np.array((1.0, 0.96, 0.88), np.float32) * 0.95
    yy, xx = np.mgrid[:H, :W]
    vig = 1 - 0.40 * np.clip(np.hypot((xx - W * 0.5) / (W * 0.62), (yy - H * 0.42) / (H * 0.7)) - 0.4, 0, 1)
    a *= vig[..., None]
    m = np.ones((H, W), np.float32)
    m[297 - y0:, 207 - x0:] = 0                        # the inkwell
    m = ndimage.gaussian_filter(m, 1.2)
    m[:2] = m[-2:] = 0; m[:, :2] = m[:, -2:] = 0
    m = ndimage.gaussian_filter(m, 0.8)[..., None]
    reg = s[y0:y1, x0:x1, :3]
    s[y0:y1, x0:x1, :3] = reg * (1 - m) + a * m
    return s


def mirror_frames(s, face, n=18):
    """Frames (sprite size) of a pale face fading in and out of a dark, empty mirror."""
    a = s[..., 3] > 128
    H, W = a.shape
    inner = ndimage.binary_erosion(ndimage.binary_fill_holes(a), iterations=max(2, int(W * 0.10)))
    glass = inner & (s[..., :3].mean(axis=-1) < 95)
    glass = ndimage.binary_closing(glass, iterations=3) & inner
    ys, xs = np.nonzero(glass)
    if not len(ys) or face is None:
        return []
    gx0, gx1, gy0, gy1 = xs.min(), xs.max(), ys.min(), ys.max()
    fw = (gx1 - gx0) * 0.78
    fh = min(fw * face.shape[0] / face.shape[1], (gy1 - gy0) * 0.75)
    fw = fh * face.shape[1] / face.shape[0]
    f0 = rgba_resize(face, fw, fh)
    mask = ndimage.gaussian_filter(glass.astype(np.float32), 1.5)
    out = []
    for f in range(n):
        env = np.sin(np.pi * f / (n - 1)) ** 1.5 * 0.7
        im = np.zeros((H, W, 4), np.float32)
        x = int((gx0 + gx1) / 2 - f0.shape[1] / 2)
        y = max(0, int(gy0 + (gy1 - gy0) * 0.12 - f / max(1, n - 1) * (gy1 - gy0) * 0.17))
        hh, ww = min(f0.shape[0], H - y), min(f0.shape[1], W - x)
        im[y:y + hh, x:x + ww] = f0[:hh, :ww]
        im[..., 3] *= env * mask
        out.append(im)
    return out


def _window_glass(s):
    a = s[..., 3] > 128
    rgb = s[..., :3]
    W = a.shape[1]
    inner = ndimage.binary_erosion(ndimage.binary_fill_holes(a), iterations=max(2, int(W * 0.07)))
    glass = inner & (rgb[..., 2] > rgb[..., 0] + 35)
    return ndimage.binary_closing(glass, iterations=2) & inner


def darken_window(s):
    s = s.astype(np.float32).copy()
    a = s[..., 3] > 128
    H, W = a.shape
    rgb = s[..., :3]
    inner = ndimage.binary_erosion(ndimage.binary_fill_holes(a), iterations=max(2, int(W * 0.07)))
    # the stone tracery (and the white moon) are unsaturated: everything else inside is the night
    sat = rgb.max(axis=-1) - rgb.min(axis=-1)
    stone = (sat < 28) & (rgb.mean(axis=-1) > 70)
    stone = ndimage.binary_opening(stone, iterations=1)
    g = inner & ~stone
    if not g.any():
        return s
    night = rgb * np.array((0.20, 0.22, 0.30), np.float32)       # same scene, deep in the dark
    # reveal: the glass sits deep in the wall, the stone throws a shadow from the top and left
    k = max(2, int(W * 0.09))
    gi = ndimage.binary_fill_holes(inner)
    lit = np.zeros_like(gi)
    lit[k:, k:] = gi[:-k, :-k]
    reveal = ndimage.gaussian_filter((gi & ~lit).astype(np.float32), k * 0.35)
    night *= (1 - 0.8 * np.clip(reveal * 1.6, 0, 1))[..., None]
    gm = ndimage.gaussian_filter(g.astype(np.float32), 0.8)[..., None]
    out = rgb * 1.06 * (1 - gm) + night * gm
    # the tracery inside the reveal is in its shadow too, the moon a little dimmer
    out *= (1 - 0.45 * np.clip(reveal * 1.6, 0, 1) * inner)[..., None]
    s[..., :3] = np.clip(out, 0, 255)
    return s


def window_frames(s, n=7, seed=3):
    """Frames (sprite size) of lightning seen through a gothic window: the glass flashes
    pale blue twice and a bolt forks down the sky behind the panes."""
    a = s[..., 3] > 128
    rgb = s[..., :3]
    H, W = a.shape
    # blue glass (the stone frame is grey-violet: smaller blue excess), away from the outer rim
    inner = ndimage.binary_erosion(ndimage.binary_fill_holes(a), iterations=max(2, int(W * 0.07)))
    glass = inner & (rgb[..., 2] > rgb[..., 0] + 35)
    glass = ndimage.binary_closing(glass, iterations=2) & inner
    glass = ndimage.gaussian_filter(glass.astype(np.float32), 1.0)
    # the sky lights up, the castle and the hills stay as black silhouettes against it
    pane = glass.copy()
    sky = np.clip((rgb.mean(axis=-1) - 85) / 40, 0, 1)
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(glass > 0.5)
    out = []
    if not len(ys):
        return out
    gx0, gx1, gy0, gy1 = xs.min(), xs.max(), ys.min(), ys.max()
    bolt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x = gx0 + (gx1 - gx0) * (0.3 + 0.4 * rng.random())
    pts = [(x, gy0)]
    for k in range(1, 7):
        x += (gx1 - gx0) * (rng.random() - 0.5) * 0.22
        pts.append((x, gy0 + (gy1 - gy0) * 0.75 * k / 6))
    _bolt(ImageDraw.Draw(bolt), pts, SC, rng, max(1.5, SC * 0.6))
    bolt = np.asarray(bolt, np.float32).copy()
    bolt[..., 3] *= pane
    for f, lv in enumerate((0.85, 0.25, 0.95, 0.55, 0.25, 0.1, 0.0)[:n]):
        im = np.zeros((H, W, 4), np.float32)
        for c, (lo, hi) in enumerate(((18, 225), (20, 235), (34, 255))):
            im[..., c] = lo + (hi - lo) * sky
        im[..., 3] = pane * 255 * lv
        if f in (2, 3):
            ba = bolt[..., 3:] / 255
            im[..., :3] = im[..., :3] * (1 - ba) + bolt[..., :3] * ba
            im[..., 3] = np.maximum(im[..., 3], bolt[..., 3])
        out.append(im)
    return out


def effects_for(name, ox, oy, sw, sh, s, out_dir, base):
    """Code effects and event frames attached to a content sprite."""
    L = []
    a = s[..., 3] > 128
    rgb = s[..., :3]
    green = a & (rgb[..., 1] > rgb[..., 0] * 1.25) & (rgb[..., 1] > rgb[..., 2] * 1.25) & (rgb[..., 1] > 50)
    if name in ('alambicco', 'vaso', 'bunsen') and green.sum() > 20:
        ys, xs = np.nonzero(green)
        x0, x1, y0, y1 = np.percentile(xs, 15), np.percentile(xs, 85), np.percentile(ys, 20), ys.max()
        L.append(f'bolle {ox + x0 / SC:.2f} {oy + y0 / SC:.2f} {(x1 - x0) / SC:.2f} {(y1 - y0) / SC:.2f} 170 255 150 {3 if name == "vaso" else 4}')
        L.append(f'luce {ox + sw / 2:.2f} {oy + sh * 0.6:.2f} {max(sw, sh) * 0.9:.1f} 90 255 110 0.18 0.15')
    if name == 'bunsen':
        # small blue flame under the flask
        L.append(f'fiamma {ox + sw * 0.5:.2f} {oy + sh * 0.92:.2f} 1.3 blu')
    if name == 'homunculus':
        fr = blink_frames(s, EYES[name])
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        L.append(f'evento {base} {len(fr)} 14 3 9 {ox:.2f} {oy:.2f} {sw:.2f} {sh:.2f}')
    if name == 'grimorio':
        fr = page_frames(s)
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        L.append(f'evento {base} {len(fr)} 10 6 14 {ox:.2f} {oy:.2f} {sw:.2f} {sh:.2f}')
    if name == 'fornace':
        # glowing coals: a warm flickering light and small flames licking out of the coal bed
        hot = a & (rgb[..., 0] > 200) & (rgb[..., 1] > 90) & (rgb[..., 2] < 90)
        if hot.sum() > 20:
            ys, xs = np.nonzero(hot)
            cx, cy = ox + xs.mean() / SC, oy + ys.mean() / SC
            x0, x1, y1 = np.percentile(xs, 10) / SC, np.percentile(xs, 90) / SC, np.percentile(ys, 85) / SC
            L.append(f'luce {cx:.2f} {cy:.2f} {max(sw, sh) * 1.1:.1f} 255 120 40 0.30 0.45')
            for fr in (0.25, 0.6, 0.85):
                L.append(f'fiamma {ox + x0 + (x1 - x0) * fr:.2f} {oy + y1:.2f} 0.8 giallo')
    if name in ('caldaia', 'valvola'):
        # a puff of steam now and then: from the top pipe of the boiler, from the valve's joint
        sx_, sy_ = (sw * 0.5, sh * 0.06) if name == 'caldaia' else (sw * 0.78, sh * 0.45)
        fw, fh = 16, 18
        fr = steam_frames(fw, fh, fw / 2, fh - 2, seed=len(base), drift=0.4)
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        L.append(f'evento {base} {len(fr)} 12 {5 if name == "caldaia" else 8} {11 if name == "caldaia" else 16} '
                 f'{ox + sx_ - fw / 2:.2f} {oy + sy_ - fh + 2:.2f} {fw:.2f} {fh:.2f}')
    if name in ('jacob', 'jacob2'):
        # Jacob's ladder: an arc climbs between the two rods and breaks at the top, now and then
        fr = jacob_frames(s)
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        L.append(f'evento {base} {len(fr)} 14 1 4 {ox:.2f} {oy:.2f} {sw:.2f} {sh:.2f}')
        L.append(f'luce {ox + sw / 2:.2f} {oy + sh * 0.5:.2f} {sh * 0.8:.1f} 170 140 255 0.10 0.60')
    if name == 'provette':
        # bubbles rising in the three tubes, and their coloured glow on the wall
        import labboard as LB
        for i, tx in enumerate(LB.TUBES_X):
            c = LB.FLUIDS[i]
            bx = ox + (tx - LB.TUBE_HW * 0.7) * sw
            by = oy + LB.FLUID_Y0[i] * sh
            L.append(f'bolle {bx:.2f} {by:.2f} {LB.TUBE_HW * 1.4 * sw:.2f} {(LB.TUBE_Y1 - LB.FLUID_Y0[i]) * sh:.2f} '
                     f'{int(c[0])} {int(c[1])} {int(c[2])} 2')
        L.append(f'luce {ox + sw / 2:.2f} {oy + sh * 0.55:.2f} {sh * 1.2:.1f} 150 230 140 0.14 0.15')
    if name == 'tesla':
        # the bulb flares and small arcs crawl over it, now and then
        import teslacoil
        fr = teslacoil.tesla_frames(s, SC)
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        L.append(f'evento {base} {len(fr)} 12 3 9 {ox:.2f} {oy:.2f} {sw:.2f} {sh:.2f}')
        r_ = min(sh * 0.085, sw * 0.40)
        L.append(f'luce {ox + sw / 2:.2f} {oy + r_ * 1.6:.2f} {sh * 0.7:.1f} 255 200 130 0.14 0.30')
    if name == 'valvole':
        # warm glow of the vacuum tubes, slightly unsteady
        L.append(f'luce {ox + sw / 2:.2f} {oy + sh * 0.5:.2f} {sw * 0.9:.1f} 255 140 60 0.22 0.25')
    if name in ('isolatori', 'isolatori2'):
        # a small spark jumps between two insulators now and then
        fr = spark_frames(sw, sh, seed=len(base))
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        L.append(f'evento {base} {len(fr)} 16 4 10 {ox:.2f} {oy:.2f} {sw:.2f} {sh:.2f}')
    if name == 'applique':
        # oil lamp on the wall: a warm, unsteady glow on the panelling
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.3:.2f} {sh * 2.6:.1f} 255 170 80 0.20 0.40')
    if name == 'scrittoio':
        # banker's lamp: a steady pool of light on the desk under the green shade
        L.append(f'luce {ox + sw * 0.2:.2f} {oy + sh * 0.5:.2f} {sw * 0.9:.1f} 255 220 150 0.20 0.08')
    if name in ('vasca', 'cervello') and green.sum() > 20:
        ys, xs = np.nonzero(green)
        x0, x1, y0, y1 = np.percentile(xs, 15), np.percentile(xs, 85), np.percentile(ys, 10), np.percentile(ys, 95)
        L.append(f'bolle {ox + x0 / SC:.2f} {oy + y0 / SC:.2f} {(x1 - x0) / SC:.2f} {(y1 - y0) / SC:.2f} 190 255 160 {5 if name == "vasca" else 3}')
        L.append(f'luce {ox + sw / 2:.2f} {oy + sh * 0.5:.2f} {max(sw, sh) * 0.9:.1f} 90 255 110 0.20 0.15')
    if name == 'lampada_op':
        # the operating lamp, half broken: a cold light that stutters
        L.append(f'luce {ox + sw * 0.2:.2f} {oy + sh * 0.32:.2f} {sh * 1.1:.1f} 225 240 215 0.24 0.75')
    if name == 'braciere':
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.2:.2f} {sw * 1.6:.1f} 255 90 30 0.30 0.50')
        for fr_ in (0.3, 0.5, 0.7):
            L.append(f'fiamma {ox + sw * fr_:.2f} {oy + sh * 0.22:.2f} 1.2 giallo')
    if name == 'crogiolo':
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.25:.2f} {sw * 1.5:.1f} 255 130 40 0.28 0.35')
    if name == 'grata_lava':
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.55:.2f} {sh * 1.4:.1f} 255 110 30 0.30 0.45')
    if name == 'lampada_gabbia':
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.55:.2f} {sh * 1.9:.1f} 255 220 120 0.22 0.20')
    if name == 'sfiato':
        # a puff of steam out of the vent mouth now and then
        fw, fh = 16, 18
        fr = steam_frames(fw, fh, fw / 2, fh - 2, seed=len(base), drift=-0.5)
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        L.append(f'evento {base} {len(fr)} 12 4 10 {ox + sw * 0.08 - fw / 2:.2f} {oy + sh * 0.45 - fh + 2:.2f} {fw:.2f} {fh:.2f}')
    if name == 'nicchia_teschio':
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.62:.2f} {sh * 1.2:.1f} 255 180 90 0.16 0.35')
    if name == 'lanterna':
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.72:.2f} {sh * 1.8:.1f} 255 170 80 0.20 0.40')
    if name in ('specchio', 'specchio_ovale'):
        # the mirror reflects nothing... but now and then a pale face looks out of it
        # (0.47.1: slow and rare, unlike the quick window flashes; never at the same time)
        fr = mirror_frames(s, _SPR.get('fantasma'), n=24)
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        if fr: L.append(f'evento {base} {len(fr)} 6 16 34 {ox:.2f} {oy:.2f} {sw:.2f} {sh:.2f}')
    if name == 'finestra':
        # cold moonlight through the panes, and now and then a storm flash
        # (0.45.0: weaker and on the sill, so the opening itself stays dark)
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.92:.2f} {sh * 1.1:.1f} 150 180 255 0.10 0.06')
        lit = _SPR.get('finestra_lit')
        if lit is not None:
            lit = np.asarray(Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8), 'RGBA')
                             .resize((s.shape[1], s.shape[0]), Image.LANCZOS), np.float32)
        fr = window_frames(lit if lit is not None else s)
        for i, f in enumerate(fr, 1): save(f, os.path.join(out_dir, f'{base}_f{i}.png'))
        if fr: L.append(f'evento {base} {len(fr)} 18 5 13 {ox:.2f} {oy:.2f} {sw:.2f} {sh:.2f}')
    if name in ('angelo', 'colonna', 'sarcofago'):
        # pale, cold light on the marble
        L.append(f'luce {ox + sw * 0.5:.2f} {oy + sh * 0.35:.2f} {max(sw, sh) * 1.0:.1f} 170 200 255 0.08 0.05')
    for fx_, fy_ in FLAMES.get(name, []):
        if name in TORCHES:
            L.append(f'fiamma {ox + fx_ * sw:.2f} {oy + fy_ * sh:.2f} 2.6 giallo')
            L.append(f'luce {ox + fx_ * sw:.2f} {oy + fy_ * sh - 4:.2f} 34 255 150 60 0.26 0.45')
            continue
        L.append(f'fiamma {ox + fx_ * sw:.2f} {oy + fy_ * sh:.2f} 1.0 giallo')
        L.append(f'luce {ox + fx_ * sw:.2f} {oy + fy_ * sh - 1:.2f} 12 255 170 80 0.12 0.35')
    return L


if __name__ == '__main__':
    import sys
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    d64 = sys.argv[2] if len(sys.argv) > 2 else None
    open(os.path.join(out, 'stanze.txt'), 'w').write('\n'.join(build(out, d64)) + '\n')
