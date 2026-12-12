"""
Frankenstein's coffin (0.20.0): an upright open wooden coffin in the same oblique projection as
the walkways and the mummy tomb (depth going up and to the right), worn and patched: split
planks, chipped edges, scratches, cobwebs. Technical parts from the earlier AI image the user
liked: riveted iron corner plates, brass terminals on top with cables, a gauge, a copper coil
on the side, leather straps inside. The lid leans against the wall beside it, on the side
where Frankenstein walks out (where the floor is), behind him.

Two layers per variant: "dietro" (whole coffin, drawn behind the sprites) and "davanti" (the
bottom sill and the rim opposite to the exit, drawn over Frankenstein standing inside).

state 0 = pointing right (gfx 0x90, lid on the right), state 1 = pointing left (0x91, lid on
the left). Box 56x40, placed 20 left and 6 above the original 16x32 image: the coordinates
below are those of the original image.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W, H = 56, 40
OX, OY = 20.0, 6.0                       # original image origin inside the box
D = 3.5                                  # outer depth (up and right)
DI = 3.0                                 # inner depth (back panel)
OUTER = [(4.0, 2.0), (13.0, 2.0), (15.5, 9.0), (13.0, 28.0), (4.0, 28.0), (1.5, 9.0)]
LID_K = 0.42                             # foreshortening of the open lid (0.33.0)
TILT = 5.0                               # 0.45.0: the coffin leans (degrees, top away from the exit)
LID_TILT = 9.0                           # and the lid slumps against the wall
INNER = [(5.2, 3.5), (11.8, 3.5), (13.9, 9.3), (11.8, 26.4), (5.2, 26.4), (3.1, 9.3)]

WOOD = np.array((74, 52, 36), np.float32)          # 0.45.0: darker, rotten
WOOD_DARK = np.array((22, 15, 11), np.float32)
WOOD_LIGHT = np.array((122, 98, 72), np.float32)
IRON = np.array((80, 66, 56), np.float32)            # rusty
IRON_LIGHT = np.array((140, 124, 110), np.float32)
BRASS = np.array((196, 146, 62), np.float32)
COPPER = np.array((176, 96, 50), np.float32)
LEATHER = np.array((92, 52, 30), np.float32)
CLOTH = np.array((70, 22, 28), np.float32)


def _noise(shape, sig, rng):
    n = ndimage.gaussian_filter(rng.random(shape).astype(np.float32), sig)
    return (n - n.mean()) / (n.std() + 1e-6)


class _Canvas:
    def __init__(self, sc):
        self.U = sc * 2
        self.sc = sc
        self.rgb = np.zeros((H * self.U, W * self.U, 3), np.float32)
        self.a = np.zeros((H * self.U, W * self.U), np.float32)
        yy, xx = np.mgrid[0:H * self.U, 0:W * self.U].astype(np.float32)
        self.x = (xx + 0.5) / self.U - OX            # original-image coordinates
        self.y = (yy + 0.5) / self.U - OY

    def P(self, pts, dx=0.0, dy=0.0):
        return [((px + OX + dx) * self.U, (py + OY + dy) * self.U) for px, py in pts]

    def mask(self, pts, dx=0.0, dy=0.0):
        im = Image.new('L', (W * self.U, H * self.U), 0)
        ImageDraw.Draw(im).polygon(self.P(pts, dx, dy), fill=255)
        return np.asarray(im, np.float32) / 255

    def lines(self, segs, width):
        im = Image.new('L', (W * self.U, H * self.U), 0)
        d = ImageDraw.Draw(im)
        for s in segs:
            d.line(self.P(s), fill=255, width=max(1, int(width * self.U)), joint='curve')
        return np.asarray(im, np.float32) / 255

    def paint(self, m, col, alpha=True):
        m = np.clip(m, 0, 1)[..., None]
        c = col if np.ndim(col) == 3 else np.broadcast_to(col, self.rgb.shape)
        self.rgb = self.rgb * (1 - m) + c * m
        if alpha:
            self.a = np.maximum(self.a, m[..., 0])


def _wood(cv, u, v, rng, mul, plank=2.6, seed=0):
    """Planks along v (grain), split every `plank` px along u; worn and scratched."""
    r = np.random.default_rng(seed)
    pid = np.floor(u / plank)
    table = 0.82 + 0.3 * np.random.default_rng(seed * 101).random(512)
    tint = table[pid.astype(np.int64) % 512]
    grain = _noise(u.shape, (cv.U * 1.6, cv.U * 0.12), rng)            # long along v
    col = WOOD[None, None] * tint[..., None] * (1 + 0.12 * grain)[..., None]
    fu = (u / plank) % 1.0
    seam = np.clip(1 - np.minimum(fu, 1 - fu) * plank / 0.16, 0, 1)
    col = col * (1 - 0.6 * seam)[..., None]
    # scratches and worn spots (lighter), knots and dirt (darker)
    scr = _noise(u.shape, (cv.U * 0.06, cv.U * 0.9), rng) > 2.9
    col[scr] = col[scr] * 0.5 + WOOD_LIGHT * 0.5
    dirt = _noise(u.shape, cv.U * 1.2, rng)
    col *= (1 + 0.1 * dirt)[..., None]
    return col * mul


def _rivets(cv, pts, r=0.32):
    out = np.zeros(cv.x.shape, np.float32); hi = np.zeros_like(out)
    for px, py in pts:
        d = np.hypot(cv.x - px, cv.y - py)
        out = np.maximum(out, np.clip((r - d) * cv.U / 1.5, 0, 1))
        hi = np.maximum(hi, np.clip((r * 0.45 - np.hypot(cv.x - px + r * 0.3, cv.y - py + r * 0.3)) * cv.U / 1.5, 0, 1))
    return out, hi


def _hex_edges(poly):
    return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]


def _lid(cv, side, rng):
    """The lid leaning against the wall beside the coffin (seen from the front, a little tilted)."""
    # 0.33.0: the lid is swung open towards the viewer, so it is seen foreshortened (LID_K of
    # its width) close to the coffin; full width it read as a second coffin and covered the end
    # of the walkway beside it in rooms with coffins stacked in a column
    if side < 0:                                      # left of the coffin, top leaning right
        base = (-1.0, 25.6); ang = np.radians(-LID_TILT)
    else:                                             # right of the coffin, behind its side
        base = (20.2, 25.6); ang = np.radians(LID_TILT)
    cx = (OUTER[0][0] + OUTER[1][0]) / 2
    pts = []
    for px, py in OUTER:
        lx, ly = (px - cx) * LID_K, py - 28.0
        pts.append((base[0] + lx * np.cos(ang) - ly * np.sin(ang), base[1] + lx * np.sin(ang) + ly * np.cos(ang)))
    # its thickness: an edge up-right of it, dark
    edge = cv.mask(pts, 1.2 * -side, -0.5)            # thickness, on the side away from the coffin
    cv.paint(edge, WOOD_DARK * 1.2 if side > 0 else WOOD * 0.8)
    m = cv.mask(pts)
    # lid coordinates (u across, v along)
    ca, sa = np.cos(-ang), np.sin(-ang)
    u = (cv.x - base[0]) * ca - (cv.y - base[1]) * sa
    v = (cv.x - base[0]) * sa + (cv.y - base[1]) * ca
    col = _wood(cv, u + 10, v, rng, 0.9, 2.4, seed=5)
    col *= (1.05 - 0.25 * np.clip((v + 26) / 26, 0, 1))[..., None]     # darker towards the floor
    cv.paint(m, col)
    # iron rim band with rivets (inset hexagon outline)
    inset = [(base[0] + (px - cx) * 0.78 * LID_K * np.cos(ang) - (py - 28.0) * 0.9 * np.sin(ang) + 0,
              base[1] + (px - cx) * 0.78 * LID_K * np.sin(ang) + ((py - 28.0) * 0.9 - 1.3) * np.cos(ang)) for px, py in OUTER]
    band = cv.mask(pts) - cv.mask(inset)
    cv.paint(np.clip(band, 0, 1), IRON * (1 + 0.15 * _noise(cv.x.shape, cv.U * 0.5, rng))[..., None])
    rv = []
    for (p0, p1) in _hex_edges(pts):
        for t in (0.25, 0.75):
            rv.append((p0[0] + (p1[0] - p0[0]) * t + (cx - p0[0]) * 0.0, p0[1] + (p1[1] - p0[1]) * t))
    # rivets just inside the outline
    cxp = sum(p[0] for p in pts) / 6; cyp = sum(p[1] for p in pts) / 6
    rv = [(px + (cxp - px) * 0.09, py + (cyp - py) * 0.09) for px, py in rv]
    rm, rh = _rivets(cv, rv, 0.3)
    cv.paint(rm * m, IRON_LIGHT * 0.8); cv.paint(rh * m, (235, 238, 240))
    # brass plate with two terminals near the top
    tx, ty = base[0] - 21.5 * np.sin(ang), base[1] - 21.5 * np.cos(ang)
    plate = (np.abs((cv.x - tx) * ca - (cv.y - ty) * sa) < 2.0 * LID_K) & (np.abs((cv.x - tx) * sa + (cv.y - ty) * ca) < 1.2)
    cv.paint(plate.astype(np.float32) * m, BRASS * 0.85)
    tm, th = _rivets(cv, [(tx, ty)], 0.5)
    cv.paint(tm, BRASS * 1.1); cv.paint(th, (250, 226, 160))
    # a long crack in the wood
    cr = cv.lines([[(base[0] - 0.4, base[1] - 4), (base[0] - 0.1, base[1] - 9), (base[0] - 0.5, base[1] - 13)]], 0.18)
    cv.paint(cr * m, WOOD_DARK * 0.6, alpha=False)
    return m


def coffin(state, sc):
    """-> (behind, front) RGBA float32 images (H*sc, W*sc, 4)."""
    rng = np.random.default_rng(31 + state)
    cv = _Canvas(sc)
    x, y = cv.x, cv.y
    exit_side = 1 if state == 0 else -1          # where Frankenstein walks out (the floor)
    lid_side = exit_side                            # the lid leans on the wall there, behind

    # shadow cast on the wall, up and right of the coffin
    sh = ndimage.gaussian_filter(cv.mask(OUTER, D + 1.6, -D - 0.6), cv.U * 1.0)
    shadow_a = sh * 0.55

    lid_m = _lid(cv, lid_side, rng)

    # exterior faces seen beyond the front (top, upper right, lower right), oblique depth D
    faces = []
    for (p0, p1) in _hex_edges(OUTER):
        nx, ny = p1[1] - p0[1], -(p1[0] - p0[0])          # outward normal (clockwise polygon in y-down)
        if nx * 1 + ny * -1 <= 0:
            continue
        quad = [p0, p1, (p1[0] + D, p1[1] - D), (p0[0] + D, p0[1] - D)]
        n = np.hypot(nx, ny); nx, ny = nx / n, ny / n
        shade = 0.55 + 0.55 * max(0.0, -ny) + 0.1 * max(0.0, -nx)
        faces.append((quad, shade, p0, p1))
    for quad, shade, p0, p1 in sorted(faces, key=lambda f: -f[1]):
        m = cv.mask(quad)
        ex, ey = p1[0] - p0[0], p1[1] - p0[1]; L = np.hypot(ex, ey)
        u = ((x - p0[0]) * ex + (y - p0[1]) * ey) / L
        v = (x - p0[0]) - (y - p0[1])                      # depth coordinate
        col = _wood(cv, v * 1.4, u, rng, shade, 1.4, seed=int(shade * 100))
        cv.paint(m, col)
        # 0.45.0: rotten planks, some missing (a dark gap) or split
        pid = np.floor(v * 1.4 / 1.4)
        gap = np.zeros(x.shape, bool)
        for k, (u0, u1) in {1: (3.0, 9.0), 2: (12.0, 16.5)}.items():
            gap |= (pid == k) & (u > u0) & (u < u1)
        cv.paint(m * gap, WOOD_DARK * 0.45, alpha=False)
        # edges of the faces: a lit back edge, a dark seam
        back = cv.lines([[(p0[0] + D, p0[1] - D), (p1[0] + D, p1[1] - D)]], 0.22)
        cv.paint(back * m, WOOD_LIGHT * shade * 0.9, alpha=False)

    # copper coil wound on the right side, brass gauge above it
    coil = cv.lines([[(15.9 + k * 0.25, 13.0 + k * 1.0), (17.6 + k * 0.25, 11.6 + k * 1.0)] for k in range(0, 7)], 0.32)
    cv.paint(coil, COPPER * (1 + 0.25 * _noise(x.shape, cv.U * 0.2, rng))[..., None])
    gx, gy = 17.2, 19.6
    g = np.hypot(x - gx, (y - gy) * 1.15)
    cv.paint(np.clip((1.25 - g) * cv.U / 2, 0, 1), BRASS * 0.9)
    cv.paint(np.clip((0.95 - g) * cv.U / 2, 0, 1), (222, 210, 176))
    needle = cv.lines([[(gx, gy), (gx + 0.6, gy - 0.55)]], 0.14)
    cv.paint(needle, (150, 30, 20))

    # front rim: wood with iron corner plates and rivets, chipped
    rim = np.clip(cv.mask(OUTER) - cv.mask(INNER), 0, 1)
    chips = (_noise(x.shape, cv.U * 0.35, rng) > 1.25) & (rim > 0)
    outer_edge = (rim > 0) & (ndimage.binary_erosion(cv.mask(OUTER) > 0.5, iterations=int(cv.U * 0.35)) == 0)
    broken = (np.hypot(x - 13.6, y - 4.2) < 2.1) | (np.hypot(x - 2.6, y - 21.5) < 1.5)    # 0.45.0: pieces broken off
    rim_a = rim * ~(chips & outer_edge) * ~broken
    col = _wood(cv, (x + y) * 0.7, y, rng, 1.08, 1.2, seed=9)
    cv.paint(rim_a, col)
    # light from the upper left: lit top-left edges of the rim, darker lower right
    lit = (x < 8.5) & (y < 9.5) | (y < 3.2)
    cv.paint((rim_a * lit) * 0.35, WOOD_LIGHT, alpha=False)
    plates = np.zeros(x.shape, np.float32)
    for (px, py) in OUTER:
        plates = np.maximum(plates, (np.abs(x - px) < 1.5) & (np.abs(y - py) < 1.5))
    plates *= rim_a
    cv.paint(plates, IRON * (1 + 0.12 * _noise(x.shape, cv.U * 0.4, rng))[..., None])
    cx, cy = 8.5, 15.0
    rv = [(px + (cx - px) * 0.06, py + (cy - py) * 0.06) for px, py in OUTER]
    for (p0, p1) in _hex_edges(OUTER):
        for t in (0.33, 0.66):
            q = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
            rv.append((q[0] + (cx - q[0]) * 0.05, q[1] + (cy - q[1]) * 0.05))
    rm, rh = _rivets(cv, rv, 0.3)
    cv.paint(rm * rim_a, IRON_LIGHT * 0.7); cv.paint(rh * rim_a, (230, 232, 236))

    # interior: inner walls (left and bottom are seen), back panel shifted by DI
    opening = cv.mask(INNER)
    walls = np.zeros(x.shape, np.float32)
    for (p0, p1) in _hex_edges(INNER):
        nx, ny = p1[1] - p0[1], -(p1[0] - p0[0])
        n = np.hypot(nx, ny); nx, ny = nx / n, ny / n
        quad = [p0, p1, (p1[0] + DI, p1[1] - DI), (p0[0] + DI, p0[1] - DI)]
        m = cv.mask(quad) * opening
        # inner face normal = -outward: the floor (facing up) is lit, the left walls are in shade
        shade = 0.28 + 0.5 * max(0.0, ny) + 0.05 * max(0.0, nx)
        col = _wood(cv, (x - y) * 1.2, x + y, rng, shade, 1.3, seed=int(shade * 77) + 3)
        cv.paint(m, col)
        walls = np.maximum(walls, m)
    back = cv.mask(INNER, DI, -DI) * opening
    bc = _wood(cv, x - DI, y, rng, 0.24, 2.0, seed=13)
    bc *= (0.55 + 0.45 * np.clip((y - 2) / 22, 0, 1))[..., None]        # dark under the top
    glow = np.exp(-(((x - 8.5 - DI) / 4.0) ** 2 + ((y - 13.0 + DI) / 8.0) ** 2))
    bc = bc + np.array((18, 34, 26), np.float32) * glow[..., None]     # cold light behind him
    cv.paint(back, bc)
    # a broken plank: a dark hole with splinters
    hole = cv.lines([[(10.2, 15.0), (10.8, 17.2), (10.1, 19.4), (10.9, 21.6)], [(6.4, 18.0), (6.9, 21.0), (6.5, 24.0)]], 0.45)
    cv.paint(hole * back, (12, 8, 6), alpha=False)
    # torn red lining at the top and leather straps with buckles across the back
    cloth = (y < 8.5 + 0.9 * np.sin(x * 2.3)) & (_noise(x.shape, (cv.U * 0.8, cv.U * 0.15), rng) > -0.6)
    cv.paint(cloth * back * 0.85, CLOTH * (0.7 + 0.3 * np.clip((y - 4) / 4, 0, 1))[..., None])
    straps = cv.lines([[(5.0 + DI, 12.0 - DI), (12.5 + DI, 13.6 - DI)], [(5.0 + DI, 21.0 - DI), (12.0 + DI, 22.4 - DI)]], 0.7)
    cv.paint(straps * opening, LEATHER)
    bk, bh = _rivets(cv, [(8.6 + DI, 12.8 - DI), (8.4 + DI, 21.7 - DI)], 0.42)
    cv.paint(bk * opening, BRASS * 0.8)
    # contact shadow of the rim inside the opening (from the upper left light)
    sh_in = ndimage.gaussian_filter(1 - cv.mask(INNER, 0.6, 0.6), cv.U * 0.5) * opening
    cv.rgb *= (1 - 0.5 * sh_in)[..., None]

    # brass terminals on top with cables going to the wall behind
    tops = [(7.0 + D * 0.5, 2.0 - D * 0.5), (10.5 + D * 0.5, 2.0 - D * 0.5)]
    cab = cv.lines([[(tops[0][0], tops[0][1] - 0.6), (tops[0][0] - 0.8, tops[0][1] - 3.0), (tops[0][0] + 1.8, tops[0][1] - 4.4), (tops[0][0] + 6.0, tops[0][1] - 4.0)],
                    [(tops[1][0], tops[1][1] - 0.6), (tops[1][0] + 0.6, tops[1][1] - 2.4), (tops[1][0] + 3.6, tops[1][1] - 2.8), (tops[1][0] + 7.5, tops[1][1] - 1.6)]], 0.42)
    cv.paint(cab, (34, 30, 30))
    for tx, ty in tops:
        post = (np.abs(x - tx) < 0.5) & (y > ty - 1.2) & (y < ty)
        cv.paint(post.astype(np.float32), BRASS)
        tm, th = _rivets(cv, [(tx, ty - 1.2)], 0.55)
        cv.paint(tm, BRASS * 1.1); cv.paint(th, (252, 230, 170))

    # cobwebs in the upper corner of the opening and dust on the sill
    web = cv.lines([[(5.3, 6.0), (7.4, 3.6)], [(5.3, 4.6), (6.2, 3.6)], [(5.3, 7.4), (6.4, 5.6), (8.6, 3.6)],
                    [(11.8, 6.2), (10.6, 3.6)], [(11.0, 7.6), (12.6, 5.0)], [(0.5, 9.0), (2.0, 7.0), (2.5, 3.5)]], 0.1)
    cv.paint(web * 0.6, (200, 200, 210), alpha=False)

    # front layer: bottom sill and the rim on the side of the lid
    front = rim_a * ((y > 25.6) | ((x < 8.5) if exit_side > 0 else (x > 8.5)))

    # 0.45.0: grim grade (darker, less saturated) to fit the horror rooms
    lum = cv.rgb.mean(axis=2, keepdims=True)
    cv.rgb = (cv.rgb * 0.6 + lum * 0.4) * 0.72

    def out(mask_a):
        o = np.zeros(cv.rgb.shape[:2] + (4,), np.float32)
        o[..., :3] = cv.rgb
        o[..., 3] = np.clip(mask_a, 0, 1) * 255
        img = Image.fromarray(np.dstack([o[..., :3] * o[..., 3:] / 255, o[..., 3:]]).clip(0, 255).astype(np.uint8), 'RGBA')
        # crooked: the whole coffin leans on its bottom corner, top away from the exit
        pivot = ((8.5 + OX) * cv.U, (28.0 + OY) * cv.U)
        img = img.rotate(TILT * exit_side, resample=Image.BICUBIC, center=pivot)
        img = img.resize((W * sc, H * sc), Image.LANCZOS)
        r = np.asarray(img, np.float32).copy()
        a = np.maximum(r[..., 3:4] / 255, 1e-3)
        r[..., :3] = np.clip(r[..., :3] / a, 0, 255)
        return r

    behind_a = np.maximum(cv.a, shadow_a * (1 - cv.a))
    cv.rgb = cv.rgb * (cv.a[..., None] > 0) + 0 * (cv.a[..., None] == 0)    # the shadow is black
    return out(behind_a), out(front)


# ---------------------------------------------------------------------------------------------
# (0.49.0) AI coffin (SpriteCook, sorgenti_ai/bara_*_hd.png): a ruined, crooked coffin in three
# quarter view, turned towards the exit, with Frankenstein asleep inside, the same coffin empty
# and the monster with his eyes open (user, 12/12/2026). The three images share the framing.
# Layers, all behind the sprites (the sleeping sprite 143 is left empty: the renderer draws the
# "pieno" layer while it is there, state + 2):
#   vuota  - the empty coffin (states 0/1)
#   pieno  - the coffin with the monster asleep (states 2/3)
#   occhi  - the head and shoulders with the eyes open, shown now and then (states 2/3)
AI_H = 30.0                              # coffin height, engine px
AI_BOTTOM = 36.0                         # its base, box px (the feet of the sprite are at 33)
AI_CX = 28.5                             # its centre, box px (the old coffin's axis)


def _load(path):
    return np.asarray(Image.open(path).convert('RGBA'), np.float32)


def coffin_ai(src, state, sc):
    """-> dict name -> RGBA float image of the W x H box at scale sc (state 0 = exit on the
    right, as drawn; state 1 mirrored)."""
    import os
    full = _load(os.path.join(src, 'bara_frankie_hd.png'))
    empty = _load(os.path.join(src, 'bara_vuota_hd.png'))
    awake = _load(os.path.join(src, 'bara_frankie_sveglio_hd.png'))
    # the eyes-open layer: only where the face and the bolts changed, feathered
    d = np.abs(awake[..., :3] - full[..., :3]).max(2)
    m = ndimage.binary_opening(d > 40, iterations=2)
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=12))
    sizes = ndimage.sum(m, lab, range(1, n + 1)) if n else []
    lab[int(lab.shape[0] * 0.40):] = 0                   # the head and shoulders only
    sizes = ndimage.sum(m, lab, range(1, n + 1)) if n else [0]
    keep = lab == (int(np.argmax(sizes)) + 1)            # the face (the biggest change)
    soft = ndimage.gaussian_filter(ndimage.binary_dilation(keep, iterations=10).astype(np.float32), 6)
    eyes = awake.copy()
    eyes[..., 3] *= np.clip(soft, 0, 1)
    a = np.maximum(full[..., 3], empty[..., 3]) > 24
    ys, xs = np.nonzero(a)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    k = AI_H * sc / (y1 - y0)
    out = {}
    for name, img in (('vuota', empty), ('pieno', full), ('occhi', eyes)):
        im = img[y0:y1, x0:x1].copy()
        im[..., :3] *= 0.86                               # a little darker, as the rooms
        pil = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA')
        pil = pil.resize((max(1, int(round(pil.size[0] * k))), max(1, int(round(pil.size[1] * k)))), Image.LANCZOS)
        o = np.asarray(pil, np.float32)
        canvas = np.zeros((H * sc, W * sc, 4), np.float32)
        if name != 'occhi':                                # soft contact shadow on the floor
            yy, xx = np.mgrid[0:H * sc, 0:W * sc].astype(np.float32)
            e = ((xx - AI_CX * sc) / (o.shape[1] * 0.62)) ** 2 + ((yy - (AI_BOTTOM - 0.6) * sc) / (1.6 * sc)) ** 2
            canvas[..., 3] = np.clip(1 - e, 0, 1) ** 1.5 * 150
        h, w = o.shape[:2]
        x = int(round(AI_CX * sc - w / 2)); y = int(round(AI_BOTTOM * sc - h))
        dst = canvas[y:y + h, x:x + w]
        al = o[..., 3:] / 255.0
        dst[..., :3] = o[..., :3] * al + dst[..., :3] * (1 - al)
        dst[..., 3:] = o[..., 3:] + dst[..., 3:] * (1 - al)
        if state == 1:
            canvas = canvas[:, ::-1].copy()
        out[name] = canvas
    return out
