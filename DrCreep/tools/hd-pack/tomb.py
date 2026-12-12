"""
Mummy tomb (0.17.0): a block of yellow limestone ashlar like the pyramids, seen in the same
oblique projection as the walkways (depth going up and to the right): front face, top face and
right side, each made of bevelled, pitted blocks with staggered joints, carved hieroglyphs on
the front blocks, a recessed niche in the middle of the front where the mummy lies.

state 0 = closed: the painted gold sarcophagus lid fills the niche;
state 1 = open: the niche is a dark recess (inner floor and left wall visible), cobwebs.

Box 48x32, placed 2 left and 8 above the original image (66: 40x24): the front face covers
the original image, the top and the side are drawn above / to the right of it.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W, H = 48, 32
FX0, FX1, FY0, FY1 = 2.0, 42.0, 8.0, 31.6      # front face
D = 6.0                                         # depth (up and right)
NX0, NX1, NY0, NY1 = 10.0, 34.0, 15.4, 23.4     # niche opening in the front

# 0.45.0: older, weathered limestone (greyer and darker), sand and dust
STONE = np.array((176, 150, 108), np.float32)
STONE_LIGHT = np.array((214, 192, 150), np.float32)
STONE_DARK = np.array((88, 70, 48), np.float32)
JOINT = np.array((52, 40, 28), np.float32)
SAND = np.array((196, 164, 112), np.float32)


def _noise(shape, sigma, rng):
    n = ndimage.gaussian_filter(rng.random(shape).astype(np.float32), sigma)
    return (n - n.mean()) / (n.std() + 1e-6)


def _blocks(u, v, rows, seed, glyph_rows=()):
    """Ashlar pattern in face coordinates (u across, v down, engine pixels).
    -> block id map, distance to the nearest joint along u and v (signed for the bevel)."""
    rng = np.random.default_rng(seed)
    bid = np.zeros(u.shape, np.int32)
    du = np.full(u.shape, 99.0, np.float32)     # distance to the left/right joints
    dv = np.full(u.shape, 99.0, np.float32)
    side = np.zeros(u.shape, np.float32)        # +1 near a top/left edge (lit), -1 bottom/right
    y = 0.0
    for r, h in enumerate(rows):
        inrow = (v >= y) & (v < y + h)
        # block widths for this row, staggered
        xs = [-rng.random() * 6 - (3 if r % 2 else 0)]
        while xs[-1] < u.max() + 1:
            xs.append(xs[-1] + 7 + rng.random() * 6)
        for k in range(len(xs) - 1):
            m = inrow & (u >= xs[k]) & (u < xs[k + 1])
            bid[m] = r * 100 + k + 1
            dl, dr, dt, db = u - xs[k], xs[k + 1] - u, v - y, y + h - v
            e = np.minimum(np.minimum(dl, dr), np.minimum(dt, db))
            du[m] = e[m]
            s = np.where(np.minimum(dl, dt) < np.minimum(dr, db), 1.0, -1.0)
            side[m] = s[m]
        y += h
    return bid, du, side


def _shade_face(u, v, mask, rows, seed, base_mul, sc, rng):
    """Colour of one face of ashlar: per-block tint, bevel, pits, joints."""
    bid, e, side = _blocks(u, v, rows, seed)
    out = np.zeros(u.shape + (3,), np.float32)
    ids = np.unique(bid[mask])
    tint = {i: 0.88 + 0.22 * np.random.default_rng(seed * 1000 + int(i)).random() for i in ids}
    hue = {i: np.random.default_rng(seed * 7 + int(i)).normal(0, 0.018, 3) for i in ids}
    col = np.zeros_like(out)
    for i in ids:
        m = bid == i
        col[m] = STONE * tint[i] * (1 + hue[i])
    # surface: soft mottling and pits
    mott = _noise(u.shape, sc * 1.4, rng)
    fine = _noise(u.shape, sc * 0.35, rng)
    col *= (1 + 0.07 * mott + 0.05 * fine)[..., None]
    pits = ndimage.gaussian_filter((rng.random(u.shape) < 0.0025).astype(np.float32), sc * 0.18)
    col *= (1 - np.clip(pits * 6, 0, 0.35))[..., None]
    # bevel: lit top/left edges, dark bottom/right edges
    bev = np.clip(1 - e / 0.7, 0, 1)
    col = col + (STONE_LIGHT - col) * (bev * (side > 0) * 0.65)[..., None]
    col = col + (STONE_DARK - col) * (bev * (side < 0) * 0.6)[..., None]
    # joints (mortar lines)
    j = np.clip(1 - e / 0.22, 0, 1)
    col = col + (JOINT - col) * j[..., None]
    col *= base_mul
    out[mask] = col[mask]
    return out, bid


def _glyph(d, U, x, y, kind, col):
    w = max(1, int(0.32 * U))
    P = lambda pts: [(a * U, b * U) for a, b in pts]
    if kind == 0:                                                    # eye of Horus
        d.ellipse(P([(x - 1.5, y - 0.7), (x + 1.5, y + 0.7)]), outline=col, width=w)
        d.ellipse(P([(x - 0.4, y - 0.4), (x + 0.4, y + 0.4)]), fill=col)
        d.line(P([(x, y + 0.7), (x - 0.6, y + 1.9)]), fill=col, width=w)
        d.line(P([(x + 0.5, y + 0.7), (x + 1.4, y + 1.6)]), fill=col, width=w)
    elif kind == 1:                                                  # ankh
        d.ellipse(P([(x - 0.65, y - 2.0), (x + 0.65, y - 0.6)]), outline=col, width=w)
        d.line(P([(x, y - 0.6), (x, y + 2.0)]), fill=col, width=w)
        d.line(P([(x - 1.1, y - 0.2), (x + 1.1, y - 0.2)]), fill=col, width=w)
    elif kind == 2:                                                  # bird
        d.line(P([(x - 1.4, y + 1.2), (x - 0.2, y - 0.2), (x + 1.0, y - 0.4)]), fill=col, width=w)
        d.line(P([(x - 0.2, y - 0.2), (x - 0.4, y + 1.6)]), fill=col, width=w)
        d.ellipse(P([(x + 0.7, y - 1.3), (x + 1.4, y - 0.6)]), fill=col)
    else:                                                            # scarab
        d.ellipse(P([(x - 0.9, y - 1.0), (x + 0.9, y + 1.2)]), outline=col, width=w)
        d.line(P([(x, y - 1.0), (x, y + 1.2)]), fill=col, width=w)
        for s in (-1, 1):
            d.line(P([(x + s * 0.9, y), (x + s * 1.7, y - 0.6)]), fill=col, width=w)
            d.line(P([(x + s * 0.9, y + 0.7), (x + s * 1.7, y + 1.3)]), fill=col, width=w)


def tomb(state, sc):
    U = sc * 4                                       # supersampling
    HH, WW = H * U, W * U
    yy, xx = np.mgrid[0:HH, 0:WW].astype(np.float32)
    x, y = (xx + 0.5) / U, (yy + 0.5) / U
    rng = np.random.default_rng(17)
    out = np.zeros((HH, WW, 4), np.float32)

    front = (x >= FX0) & (x < FX1) & (y >= FY0) & (y < FY1)
    # top face: points (x, y) with y = FY0 - t, x in FX0 + t .. FX1 + t, t in 0..D
    t = FY0 - y
    top = (t > 0) & (t <= D) & (x >= FX0 + t) & (x < FX1 + t)
    # right side: x = FX1 + t, y in FY0 - t .. FY1 - t
    ts = x - FX1
    side = (ts >= 0) & (ts <= D) & (y >= FY0 - ts) & (y < FY1 - ts)

    rows_front = [5.2, 6.0, 6.2, 6.2]                 # courses (last one is the plinth row)
    col_f, bid_f = _shade_face(x - FX0, y - FY0, front, rows_front, 3, 1.0, U, rng)
    # the top: blocks seen from above, receding (u along the edge, v = depth)
    col_t, _ = _shade_face(x - t - FX0, (D - t) * 1.6, top, [D * 1.6 / 2] * 2, 5, 1.12, U, rng)
    col_s, _ = _shade_face((FY1 - ts - y) * 1.0, ts * 1.6, side, [D * 1.6 / 2] * 2, 7, 0.62, U, rng)
    # the side face uses the courses of the front (v = height): redo it so the joints line up
    col_s, _ = _shade_face(ts * 1.4, y + ts - FY0, side, rows_front, 3, 0.6, U, rng)

    rgb = np.zeros((HH, WW, 3), np.float32)
    rgb[front] = col_f[front]
    rgb[top] = col_t[top]
    rgb[side] = col_s[side]
    a = (front | top | side).astype(np.float32)
    # light falling from the upper left: darker towards the bottom of the front, top edge lit
    rgb[front] *= (1.04 - 0.16 * ((y[front] - FY0) / (FY1 - FY0)))[..., None]
    edge_top = front & (y < FY0 + 0.35)
    rgb[edge_top] = rgb[edge_top] * 0.6 + STONE_LIGHT * 0.4
    edge_side = (side | front) & (np.abs(x - FX1) < 0.25)
    rgb[edge_side] *= 0.8

    # hieroglyphs carved in the front blocks (not on the niche row)
    gl = Image.new('L', (WW, HH), 0)
    d = ImageDraw.Draw(gl)
    for (gx, gy), k in zip([(6.0, 10.6), (16.0, 11.0), (27.0, 10.6), (38.0, 11.0), (6.0, 19.6), (38.0, 19.4),
                            (6.5, 27.6), (17.0, 27.8), (28.0, 27.6), (38.0, 27.8)], [0, 1, 2, 3, 2, 0, 1, 3, 0, 2]):
        _glyph(d, U, gx, gy, k, 255)
    g = np.asarray(gl, np.float32) / 255
    g *= np.clip(0.75 + 0.6 * _noise(g.shape, U * 0.9, np.random.default_rng(41)), 0, 1)   # worn away in places
    g_hi = np.roll(np.roll(g, U // 3, 0), U // 3, 1)            # lit lower-right lip of the cut
    rgb = rgb * (1 - 0.32 * g[..., None]) + STONE_LIGHT * (0.25 * np.clip(g_hi - g, 0, 1))[..., None] * front[..., None]
    rgb = np.where(front[..., None], rgb, rgb)

    # the niche: a lintel shadow, then the recess
    n = (x >= NX0) & (x < NX1) & (y >= NY0) & (y < NY1)
    lint = (x >= NX0 - 0.6) & (x < NX1 + 0.6) & (np.abs(y - (NY0 - 0.5)) < 0.5)
    rgb[lint] = rgb[lint] * 0.7 + STONE_LIGHT * 0.3
    if state == 0:
        # gold lid in the opening, a thin dark gap around it
        rgb[n] = (24, 16, 10)
        lid = (x >= NX0 + 0.5) & (x < NX1 - 0.5) & (y >= NY0 + 0.5) & (y < NY1 - 0.4)
        rgb[lid] = _lid(x[lid], y[lid], rng, U)
    else:
        # recess: back wall (dark), inner floor and left wall lit a little
        r = np.zeros(n.shape + (3,), np.float32)
        depth = 2.2
        back = (x >= NX0 + depth) & (y < NY1 - depth * 0.6)
        r[:] = (14, 10, 8)
        lw = n & (x < NX0 + depth) & (y > NY0 + (x - NX0) * 0.0)
        r[lw] = np.array((92, 64, 36)) * (0.55 + 0.45 * ((x[lw] - NX0) / depth))[..., None] * 0.7
        fl = n & (y >= NY1 - depth * 0.6) & ~lw
        r[fl] = np.array((120, 88, 50)) * 0.55
        top_in = n & (y < NY0 + 1.0)
        r[top_in] *= 0.4
        r[n & back & ~fl & ~top_in] = (12, 9, 8)
        rgb[n] = r[n]
        # cobwebs in the corners
        web = Image.new('L', (WW, HH), 0)
        dw = ImageDraw.Draw(web)
        P = lambda pts: [(a2 * U, b2 * U) for a2, b2 in pts]
        for pts in ([(NX0 + 0.2, NY0 + 3.2), (NX0 + 3.0, NY0 + 0.2)], [(NX0 + 0.2, NY0 + 1.6), (NX0 + 1.5, NY0 + 0.2)],
                    [(NX1 - 0.2, NY0 + 3.6), (NX1 - 3.2, NY0 + 0.2)], [(NX0 + 0.2, NY0 + 2.4), (NX0 + 1.3, NY0 + 1.1), (NX0 + 2.2, NY0 + 0.2)]):
            dw.line(P(pts), fill=150, width=max(1, U // 6))
        wv = np.asarray(web, np.float32)[..., None] / 255
        rgb = rgb * (1 - wv) + np.array((210, 210, 220), np.float32) * wv

    # plinth: a darker band at the bottom of the front (on the walkway)
    pl = front & (y > FY1 - 1.2)
    rgb[pl] *= 0.75

    # 0.45.0: ruin. Cracks across the blocks, grime running down, sand drifted against the
    # base and on the top, chipped edges and a corner broken off
    wr = np.random.default_rng(23)
    cr = Image.new('L', (WW, HH), 0)
    dc = ImageDraw.Draw(cr)
    P = lambda pts: [(a2 * U, b2 * U) for a2, b2 in pts]
    for pts in ([(13.0, 8.0), (13.8, 10.5), (12.9, 12.4), (14.1, 15.0)],
                [(30.5, 23.5), (31.4, 26.0), (30.6, 28.0), (31.8, 31.6)],
                [(39.5, 8.0), (38.4, 10.0), (39.2, 12.5)],
                [(4.0, 22.0), (6.0, 23.4), (7.2, 25.8)],
                [(22.0, 23.4), (21.2, 25.5), (22.4, 27.4)]):
        dc.line(P(pts), fill=255, width=max(1, U // 5))
    c = np.asarray(cr, np.float32)[..., None] / 255 * a[..., None]
    rgb = rgb * (1 - 0.55 * c)
    # grime streaks from the top edge down the front and the side
    streak = np.clip(_noise((HH, WW), (U * 3.0, U * 0.25), wr), 0, None)
    streak *= np.clip(1 - (y - FY0) / 18, 0, 1)
    rgb *= (1 - 0.22 * np.clip(streak, 0, 1) * (front | side))[..., None]
    # sand: piled at the base (higher at the corners), dusting the top
    pile = FY1 - (1.6 + 1.6 * np.exp(-((x - FX0 - 2) / 5) ** 2) + 1.2 * np.exp(-((x - FX1 + 6) / 6) ** 2)
                  + 0.5 * _noise((HH, WW), U * 0.8, wr))
    sand = ((front | side) & (y > pile)).astype(np.float32)
    sand += top * np.clip(0.35 + 0.5 * _noise((HH, WW), U * 1.2, wr), 0, 1)
    sand = np.clip(sand, 0, 1)
    grain = 1 + 0.12 * _noise((HH, WW), U * 0.12, wr)
    rgb = rgb * (1 - 0.8 * sand[..., None]) + (SAND * grain[..., None] * (0.95 if True else 1)) * (0.8 * sand[..., None])
    # chipped silhouette: bites out of the outer edges, a broken top-right corner
    edge = (a > 0) & ~ndimage.binary_erosion(a > 0, iterations=int(U * 0.9))
    bites = edge & (_noise((HH, WW), U * 0.45, wr) > 1.1)
    corner = np.hypot(x - (FX1 + D - 0.5), y - (FY0 - D + 0.5)) < 3.2
    corner2 = np.hypot(x - (FX0 + 0.2), y - (FY0 + 0.2)) < 1.4
    gone = bites | corner | corner2
    # only bites open to the outside (no holes inside the stone)
    outside = ~(a > 0)
    gone = ndimage.binary_propagation(outside, mask=gone | outside) & ~outside
    # the broken faces show a darker, rough stone just inside the break
    rim = ndimage.binary_dilation(gone, iterations=int(U * 0.35)) & ~gone & (a > 0)
    rgb[rim] *= 0.62
    a = a * ~gone
    # overall: a little darker and duller, as old stone in a dark room
    lum = rgb.mean(axis=2, keepdims=True)
    rgb = (rgb * 0.8 + lum * 0.2) * 0.9
    # contact shadow on the wall behind the right side and above the top
    shadow = np.zeros((HH, WW), np.float32)
    sm = ((x > FX1 + 0.5) & (x < FX1 + D + 1.5) & (y > FY0 - D + 1.0) & (y < FY1 - 0.5)).astype(np.float32)
    shadow = ndimage.gaussian_filter(sm, U * 0.8) * 0.45
    out[..., 3] = np.maximum(a, shadow * (1 - a)) * 255
    out[..., :3] = rgb * a[..., None]
    out = np.clip(out, 0, 255)
    img = Image.fromarray(out.astype(np.uint8), 'RGBA').resize((W * sc, H * sc), Image.LANCZOS)
    return np.asarray(img, np.float32)


def _lid(x, y, rng, U):
    """Painted gold sarcophagus lid lying in the niche (head on the left)."""
    GOLD = np.array((224, 172, 62), np.float32)
    BLUE = np.array((40, 70, 150), np.float32)
    col = np.tile(GOLD, (len(x), 1))
    v = (y - NY0) / (NY1 - NY0)
    col *= (1.22 - 1.5 * (v - 0.38) ** 2)[:, None]                  # rounded lid: lit ridge
    # blue bands of the wrapping across the body
    bands = ((x > NX0 + 8) & (x < NX1 - 2) & (((x - NX0) % 2.0) < 0.7))
    col[bands] = col[bands] * 0.3 + BLUE * 0.7
    # the head (left): face and striped headdress
    hx, hy = NX0 + 4.2, (NY0 + NY1) / 2
    head = (x - hx) ** 2 / 9 + (y - hy) ** 2 / 9 < 1
    stripes = head & (((y - NY0) % 1.2) < 0.5)
    col[stripes] = col[stripes] * 0.35 + BLUE * 0.65
    face = (x - hx - 0.6) ** 2 / 2.2 + (y - hy) ** 2 / 3.2 < 1
    col[face] = (206, 150, 82)
    eyes = face & (np.abs(y - hy + 0.5) < 0.25) & ((np.abs(x - hx - 0.1) < 0.3) | (np.abs(x - hx - 1.2) < 0.3))
    col[eyes] = (20, 20, 30)
    # crossed arms (crook and flail)
    arms = (np.abs(x - (NX0 + 9.5)) < 0.6) | (np.abs(x - (NX0 + 10.8)) < 0.5)
    col[arms & (np.abs(y - hy) < 2.8)] = col[arms & (np.abs(y - hy) < 2.8)] * 0.5 + np.array((150, 40, 30)) * 0.5
    # wear (0.45.0: faded paint, gold rubbed down to the grey gesso in patches)
    col *= (0.92 + 0.12 * rng.random(len(x)))[:, None]
    lum = col.mean(axis=1, keepdims=True)
    col = col * 0.6 + lum * 0.4
    rub = (np.sin(x * 2.1 + y * 0.7) + np.sin(x * 0.9 - y * 1.9) + np.cos(x * 3.3)) > 1.6
    col[rub] = col[rub] * 0.3 + np.array((150, 138, 118)) * 0.7
    return np.clip(col * 0.85, 0, 255)
