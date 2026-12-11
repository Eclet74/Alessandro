"""
Walkway materials by room colour (0.21.0).

The castles use 12 room colours. Each one gets its own walkway material, in the colour of the
room, so rooms differ by more than the tint: purple keeps the tinted stone slab; the others get

    0 black      basalto     dark basalt columns
    3 cyan       piastrelle  glazed laboratory tiles
    5 green      rame        copper plates with verdigris
    6 blue       acciaio     blued steel tread plate with rivets
    7 yellow     ottone      embossed brass plates with rivets
    8 orange     legno       wooden boards with nails
    10 light red mattoni     bricks
    12 grey      ciottoli    cobblestones
    13 lt green  muschio     old stone overgrown with moss
    14 lt blue   marmo       veined marble slabs
    15 lt grey   grata       iron grating over a dark gap

The textures are drawn in their final colours (the renderer does not tint them: "materiale C
NAME" in hd.txt). The patterns are periodic every 8 engine px along the walkway (u = x + y on
the walking surface, the oblique projection); slabs.py draws whole slabs with them (one design
per slab, decorations, tone) and folds them into the walkway pieces.
"""
import numpy as np
from scipy import ndimage


TOP_H = 6.0
LEGNO_N, LEGNO_BW = 6, 1.0                        # parquet boards across the walkway, width
LEGNO_ENDS = (0.6, 4.6, 2.4, 6.6, 1.5, 5.4)          # joint of each board (u, period 8)
MATERIALS = {0: 'basalto', 3: 'piastrelle', 5: 'rame', 6: 'acciaio', 7: 'ottone', 8: 'legno',
             10: 'mattoni', 12: 'ciottoli', 13: 'muschio', 14: 'marmo', 15: 'grata'}


def _smooth_mask(m, sigma):
    pad = int(sigma * 3) + 2
    mp = np.pad(m.astype(np.float32), pad, mode='edge')
    sm = ndimage.gaussian_filter(mp, sigma)[pad:-pad, pad:-pad]
    return np.clip((sm - 0.5) * 3.0 + 0.5, 0, 1)


def _pnoise(u, v, cell, seed, period=8.0):
    """Value noise periodic in u (period engine px), smooth, in [0, 1]."""
    rng = np.random.default_rng(seed)
    nu = max(1, int(round(period / cell)))
    nv = int(np.ceil(12.0 / cell)) + 2
    g = rng.random((nv, nu)).astype(np.float32)
    fu = (u % period) / period * nu
    fv = (v + 3.0) / cell
    i0 = np.floor(fu).astype(int); j0 = np.clip(np.floor(fv).astype(int), 0, nv - 2)
    tu = fu - i0; tv = np.clip(fv - j0, 0, 1)
    tu = tu * tu * (3 - 2 * tu); tv = tv * tv * (3 - 2 * tv)
    i1 = (i0 + 1) % nu; i0 = i0 % nu
    a = g[j0, i0] * (1 - tu) + g[j0, i1] * tu
    b = g[j0 + 1, i0] * (1 - tu) + g[j0 + 1, i1] * tu
    return a * (1 - tv) + b * tv


def _fbm(u, v, seed, cells=(0.5, 1.0, 2.0)):
    n = 0; w = 0
    for k, c in enumerate(cells):
        n = n + _pnoise(u, v, c, seed + k * 7) * (1.0 / (k + 1)); w += 1.0 / (k + 1)
    return n / w


def _dist_lines(t, period, offset=0.0):
    """Distance to the nearest of the lines t = offset + k * period."""
    d = (t - offset) % period
    return np.minimum(d, period - d)


def _rivet(x, y, px, py, r):
    d = np.hypot(x - px, (y - py) * 1.25)
    body = np.clip((r - d) * 6, 0, 1)
    hi = np.clip((r * 0.5 - np.hypot(x - px + r * 0.3, (y - py + r * 0.3) * 1.25)) * 6, 0, 1)
    return body, hi


# --- surface patterns: (u along the walkway, v across it 0..6) -> rgb, relief (-1..1) --------
def top_pattern(name, u, v, x, y, ds=0):
    """ds: design seed (0.31.0). Materials with a joint on every slab edge (JOINT) change their
    noise, tones and veins with it, so every slab of a walkway looks different; the others keep
    the same periodic pattern (their variation is blended in by slabs.py)."""
    z = np.zeros_like(u)
    if name == 'pietra':
        # rough stone slab, neutral grey (tinted with the room colour by the engine)
        n = _fbm(u, v, 61 + ds, (0.35, 0.8, 1.8))
        pits = np.clip((_pnoise(u, v, 0.22, 67 + ds) - 0.8) * 5, 0, 1)
        lum = 0.64 + (n - 0.5) * 0.5 - pits * 0.22
        seam = np.exp(-(_dist_lines(u, 8.0) / 0.3) ** 2)
        lum = lum * (1 - 0.42 * seam)
        col = (lum * 255)[..., None] * np.array([1.0, 1.0, 1.02], np.float32)
        return col, -seam * 0.45 + (n - 0.5) * 0.4 - pits * 0.3
    if name == 'legno':
        # (0.39.2) parquet strips: six narrow boards running along the walkway (u), one joint
        # per board every 8 px, staggered so no joints line up (the 3 wide boards read as tiles)
        board = np.clip(np.floor(v / LEGNO_BW), 0, LEGNO_N - 1).astype(int)
        ends = np.array(LEGNO_ENDS)[board]
        d_end = _dist_lines(u, 8.0, ends)
        side = ((u - ends) % 8.0) < 4.0                    # which board of the row (left/right of the joint)
        tone = 0.76 + 0.38 * ((board * 37 + side * 19 + 11) % 9) / 8.0
        tone = tone * (0.92 + 0.16 * _fbm(u * 0.5, board * 3.0, 9))
        wob = _fbm(u, v, 3) * 3.0
        grain = np.sin(v * 21.0 + wob + u * 0.15) * 0.5 + 0.5
        fine = np.sin(v * 57.0 + wob * 2.0) * 0.5 + 0.5
        col = np.array((150, 92, 52), np.float32) * (tone * (0.84 + 0.14 * grain + 0.06 * fine))[..., None]
        gap = np.exp(-(_dist_lines(v, LEGNO_BW) / 0.09) ** 2) * (v > 0.3) * (v < TOP_H - 0.3)
        endgap = np.exp(-(d_end / 0.07) ** 2)
        rel = -np.maximum(gap, endgap) * 0.35
        col *= (1 - 0.8 * np.maximum(gap, endgap))[..., None]
        # a waxed sheen along each board, brighter in the middle of its width
        bv = (v % LEGNO_BW) / LEGNO_BW
        col *= (0.97 + 0.06 * np.sin(bv * np.pi))[..., None]
        return col, rel
    if name == 'ottone':
        plate = _dist_lines(u, 8.0)
        seam = np.exp(-(plate / 0.14) ** 2)
        dia = np.abs(((u * 0.9 + v * 1.1) % 1.2) - 0.6) + np.abs(((u * 0.9 - v * 1.1) % 1.2) - 0.6)
        emb = np.clip(0.55 - dia, 0, 1) * 0.6
        col = np.array((204, 158, 66), np.float32) * (0.9 + 0.25 * emb + 0.12 * _fbm(u, v, 5 + ds))[..., None]
        col *= (1 - 0.6 * seam)[..., None]
        riv = z.copy(); rhi = z.copy()
        for pu in (0.55, 4.0, 7.45):
            for vv in (0.7, 5.3):
                for k in (-8, 0, 8):
                    bd, hi = _rivet(x, y, pu + k - vv, vv, 0.26)
                    riv = np.maximum(riv, bd); rhi = np.maximum(rhi, hi)
        col = col * (1 - riv[..., None]) + np.array((150, 108, 40)) * riv[..., None]
        col = col * (1 - rhi[..., None]) + np.array((255, 236, 170)) * rhi[..., None]
        return col, emb * 0.4 - seam
    if name == 'acciaio':
        bars = np.abs(((u * 1.0 + (np.floor(v / 1.0) % 2) * 0.5) % 1.0) - 0.5) < 0.22
        bars = bars & (np.abs((v % 1.0) - 0.5) < 0.18)
        b = bars.astype(np.float32)
        col = np.array((96, 108, 140), np.float32) * (0.9 + 0.12 * _fbm(u, v, 9 + ds))[..., None]
        col = col * (1 + 0.35 * b)[..., None]
        seam = np.exp(-(_dist_lines(u, 8.0) / 0.14) ** 2)
        col *= (1 - 0.6 * seam)[..., None]
        riv = z.copy(); rhi = z.copy()
        for pu in (0.5, 2.5, 4.5, 6.5):
            for vv in (0.45, 5.55):
                for k in (-8, 0, 8):
                    bd, hi = _rivet(x, y, pu + k - vv, vv, 0.22)
                    riv = np.maximum(riv, bd); rhi = np.maximum(rhi, hi)
        col = col * (1 - riv[..., None]) + np.array((70, 78, 100)) * riv[..., None]
        col = col * (1 - rhi[..., None]) + np.array((210, 220, 240)) * rhi[..., None]
        return col, b * 0.4 - seam
    if name == 'rame':
        seam = np.exp(-(_dist_lines(u, 8.0) / 0.14) ** 2)
        n = _fbm(u, v, 13 + ds)
        # verdigris all over (a green room), the copper showing where the plate edges are worn
        wear = np.exp(-((_dist_lines(u, 8.0) - 0.35) / 0.45) ** 2)
        amount = 0.9 - 0.3 * ((ds * 7) % 5) / 4.0
        patina = np.clip(amount - wear * 0.85 + (n - 0.5) * 0.7, 0, 1)
        copper = np.array((178, 104, 62), np.float32) * (0.85 + 0.3 * _fbm(u, v, 14 + ds, (0.3, 0.8)))[..., None]
        verd = np.array((86, 164, 128), np.float32) * (0.9 + 0.2 * n)[..., None]
        col = copper * (1 - patina[..., None]) + verd * patina[..., None]
        col *= (1 - 0.45 * seam)[..., None]
        riv = z.copy()
        for pu in (0.5, 7.5):
            for vv in (0.8, 3.0, 5.2):
                for k in (-8, 0, 8):
                    bd, hi = _rivet(x, y, pu + k - vv, vv, 0.22)
                    riv = np.maximum(riv, bd)
        col = col * (1 - riv[..., None]) + np.array((120, 70, 44)) * riv[..., None]
        return col, -seam
    if name == 'piastrelle':
        du, dv = _dist_lines(u, 4.0), _dist_lines(v, 3.0)
        grout = np.exp(-(np.minimum(du, dv) / 0.16) ** 2)
        iu = (np.floor(u / 4.0).astype(int)) % 2; iv = np.floor(v / 3.0).astype(int)
        tile = (iu + iv) % 2
        tid = ((iu * 7 + iv * 13 + ds * 29) % 11) / 10.0          # each tile its own glaze
        col = np.array((116, 186, 196), np.float32) * (0.88 + 0.08 * tile + 0.1 * tid + 0.08 * _fbm(u, v, 17 + ds))[..., None]
        gloss = np.clip(1 - np.hypot((u % 4.0) - 1.2, (v % 3.0) - 0.8) / 0.9, 0, 1) ** 2
        col = col + (255 - col) * (gloss * 0.45)[..., None]
        col = col * (1 - grout[..., None]) + np.array((48, 58, 62)) * grout[..., None]
        return col, -grout
    if name == 'mattoni':
        row = np.floor(v / 1.5)
        off = (row % 2) * 2.0
        du = _dist_lines(u, 4.0, off); dv = _dist_lines(v, 1.5)
        mortar = np.exp(-(np.minimum(du, dv) / 0.15) ** 2)
        bid = (np.floor((u - off) / 4.0) * 13 + row * 7) % 5
        col = np.array((172, 82, 62), np.float32) * (0.84 + 0.06 * bid + 0.14 * _fbm(u, v, 19, (0.4, 1.0)))[..., None]
        col = col * (1 - mortar[..., None]) + np.array((132, 118, 104)) * mortar[..., None]
        return col, -mortar * 0.45 + (_fbm(u, v, 21, (0.3, 0.7)) - 0.5) * 0.3
    if name == 'ciottoli':
        # cobbles: cells of a jittered grid, periodic in u
        rng = np.random.default_rng(23)
        pts = []
        for j in range(4):
            for i in range(4):
                pts.append((i * 2.0 + j * 0.9 + 0.2 + rng.random() * 1.0, j * 1.5 + 0.2 + rng.random() * 0.9))
        d1 = np.full(u.shape, 99.0); d2 = np.full(u.shape, 99.0); cid = np.zeros(u.shape, int)
        for k, (pu, pv) in enumerate(pts):
            for s in (-8, 0, 8):
                d = np.hypot((u % 8.0) - pu - s, (v - pv) * 1.15)     # round on the floor
                closer = d < d1
                d2 = np.where(closer, d1, np.minimum(d2, d))
                cid = np.where(closer, k, cid); d1 = np.where(closer, d, d1)
        edge = np.clip(1 - (d2 - d1) / 0.22, 0, 1)
        dome = np.clip(1 - d1 / 1.0, 0, 1) ** 1.5
        tone = 0.82 + 0.25 * ((cid * 29) % 9) / 8.0
        col = np.array((132, 128, 124), np.float32) * (tone * (0.82 + 0.22 * dome + 0.12 * _fbm(u, v, 24, (0.3, 0.7))))[..., None]
        col = col * (1 - edge[..., None] * 0.8) + np.array((60, 54, 48)) * (edge * 0.8)[..., None]
        return col, dome * 0.18 - edge * 0.7 + (_fbm(u, v, 25, (0.25, 0.6)) - 0.5) * 0.35
    if name == 'marmo':
        n = _fbm(u, v, 29 + ds, (0.6, 1.5, 3.0))
        rng = np.random.default_rng(900 + ds)
        a, b, ph = 0.4 + rng.random() * 0.6, (rng.random() - 0.5) * 2.4, rng.random() * 6.3
        vein = np.exp(-((np.sin((u * a + v * b + n * 5.0 + ph))) / 0.12) ** 2)
        seam = np.exp(-(_dist_lines(u, 8.0) / 0.12) ** 2)
        col = np.array((198, 206, 224), np.float32) * (0.92 + 0.1 * n)[..., None]
        col = col * (1 - vein[..., None] * 0.55) + np.array((96, 108, 150)) * (vein * 0.55)[..., None]
        col *= (1 - 0.5 * seam)[..., None]
        gloss = np.clip(1 - np.abs(v - 1.4) / 0.9, 0, 1) * 0.18
        col = col + (255 - col) * gloss[..., None]
        return col, -seam
    if name == 'grata':
        bu = _dist_lines(u, 1.0) < 0.17
        bv = _dist_lines(v, 1.5) < 0.2
        frame = (v < 0.4) | (v > 5.6) | (_dist_lines(u, 8.0) < 0.25)
        metal = (bu | bv | frame).astype(np.float32)
        col = np.array((150, 152, 158), np.float32) * (0.85 + 0.2 * _fbm(u, v, 31 + ds))[..., None]
        hole = np.array((22, 22, 26), np.float32) * (0.8 + 0.4 * (v / 6.0))[..., None]
        col = col * metal[..., None] + hole * (1 - metal[..., None])
        return col, metal * 0.5 - (1 - metal) * 0.6
    if name == 'basalto':
        # hexagonal column tops (approximate with offset rows of cells)
        row = np.floor(v / 1.5)
        off = (row % 2) * 1.0
        du = _dist_lines(u, 2.0, off); dv = _dist_lines(v, 1.5)
        crack = np.exp(-(np.minimum(du, dv * 1.2) / 0.13) ** 2)
        cid = (np.floor((u - off) / 2.0) * 7 + row * 3) % 5
        col = np.array((58, 54, 64), np.float32) * (0.85 + 0.08 * cid + 0.12 * _fbm(u, v, 37))[..., None]
        sheen = np.clip(1 - np.hypot((u - off) % 2.0 - 0.6, (v % 1.5) - 0.4) / 0.6, 0, 1) * 0.25
        col = col + np.array((120, 100, 150)) * sheen[..., None]
        col = col * (1 - crack[..., None]) + np.array((16, 14, 20)) * crack[..., None]
        return col, -crack
    if name == 'muschio':
        n = _fbm(u, v, 41 + ds)
        seam = np.exp(-(_dist_lines(u, 8.0) / 0.3) ** 2)
        stone = np.array((128, 136, 120), np.float32) * (0.85 + 0.25 * n)[..., None]
        moss = np.clip((_fbm(u, v, 43 + ds, (0.4, 1.0, 2.0)) - 0.42) * 4.0 + seam, 0, 1)
        mcol = np.array((78, 128, 44), np.float32) * (0.85 + 0.3 * _fbm(u, v, 47 + ds, (0.25, 0.6)))[..., None]
        col = stone * (1 - moss[..., None]) + mcol * moss[..., None]
        col *= (1 - 0.4 * seam)[..., None]
        return col, moss * 0.3 - seam * 0.5
    raise ValueError(name)


# materials whose slabs are separated by a joint every 8 px along the walkway (u = 0 mod 8 on
# the top, x = 2 mod 8 on the front face, where the top joint reaches the front edge)
JOINT = {'pietra', 'marmo', 'rame', 'ottone', 'acciaio', 'muschio', 'piastrelle', 'grata'}


def face_pattern(name, x, w, top_col, ds=0):
    """Front (and side) faces, a vertical plane: x along the walkway, w = 0..2 down the face.
    Their own frontal pattern (never the top pattern continued), with the slab joints at
    x = 2 mod 8, below the joints of the top."""
    z = np.zeros_like(x)
    joint = np.exp(-(_dist_lines(x, 8.0, 2.0) / 0.16) ** 2)
    fx = x - 2.0
    if name == 'pietra':
        n = _fbm(fx, w + 6, 71 + ds, (0.35, 0.8))
        lum = 0.36 + (n - 0.5) * 0.3 - w * 0.03
        col = (lum * 255)[..., None] * np.array([1.0, 1.0, 1.02], np.float32)
        return col * (1 - 0.5 * joint)[..., None]
    if name == 'legno':
        # the edge of the floor: a board seen from the front, grain along it
        grain = np.sin(w * 14 + _fbm(x, w + 3, 7) * 3.0) * 0.5 + 0.5
        return np.array((112, 70, 40), np.float32) * (0.8 + 0.2 * grain)[..., None]
    if name in ('ottone', 'acciaio', 'rame'):
        c = {'ottone': (190, 146, 58), 'acciaio': (78, 88, 116), 'rame': (150, 90, 56)}[name]
        col = np.array(c, np.float32) * (0.75 + 0.35 * np.clip(1 - np.abs(w - 0.6) / 0.6, 0, 1))[..., None]
        col = col * (0.92 + 0.16 * _fbm(fx, w + 6, 75 + ds, (0.4, 1.0)))[..., None]
        riv = z.copy()
        for k in range(-1, 9):
            bd, hi = _rivet(x, w, k * 2.0 + 1.0, 1.0, 0.24)
            riv = np.maximum(riv, bd)
        col = col * (1 - riv[..., None] * 0.4) + np.array((230, 220, 200)) * (riv * 0.25)[..., None]
        return col * (1 - 0.55 * joint)[..., None]
    if name == 'mattoni':
        mort = np.exp(-(np.minimum(_dist_lines(x + (np.floor(w) % 2) * 1.0, 2.0), _dist_lines(w, 1.0)) / 0.12) ** 2)
        return np.array((140, 64, 50), np.float32) * (1 - mort * 0.5)[..., None]
    if name == 'piastrelle':
        g = np.exp(-(np.minimum(_dist_lines(x, 2.0), _dist_lines(w, 2.0)) / 0.12) ** 2)
        return np.array((86, 150, 160), np.float32) * (1 - g * 0.6)[..., None]
    if name == 'ciottoli':
        # a curb of cut stone blocks
        j = np.exp(-(_dist_lines(x, 4.0, 1.0) / 0.12) ** 2)
        col = np.array((110, 106, 102), np.float32) * (0.85 + 0.2 * _fbm(x, w + 9, 53, (0.4, 1.0)))[..., None]
        return col * (1 - j * 0.55)[..., None]
    if name == 'grata':
        # angle iron with rivets
        col = np.array((110, 112, 118), np.float32) * (0.8 + 0.3 * (w < 0.5))[..., None]
        riv = z.copy()
        for k in range(-1, 9):
            bd, hi = _rivet(x, w, k * 2.0 + 1.0, 1.1, 0.22)
            riv = np.maximum(riv, bd)
        col = col * (1 - riv[..., None] * 0.3) + np.array((200, 200, 206)) * (riv * 0.3)[..., None]
        return col * (1 - 0.45 * joint)[..., None]
    if name == 'marmo':
        n = _fbm(fx, w + 6, 81 + ds, (0.6, 1.5))
        vein = np.exp(-(np.sin(fx * 0.8 + w * 1.7 + n * 4.0 + ds) / 0.14) ** 2)
        col = np.array((150, 158, 178), np.float32) * (0.92 + 0.12 * n)[..., None]
        col = col * (1 - vein[..., None] * 0.45) + np.array((80, 90, 128)) * (vein * 0.45)[..., None]
        return col * (1 - 0.5 * joint)[..., None]
    if name == 'muschio':
        n = _fbm(fx, w + 6, 85 + ds)
        stone = np.array((88, 94, 84), np.float32) * (0.85 + 0.3 * n)[..., None]
        # moss hanging over the front edge
        hang = np.clip((0.5 + _fbm(fx, w + 4, 87 + ds, (0.3, 0.7)) * 1.2 - w) * 3.0, 0, 1)
        col = stone * (1 - hang[..., None]) + np.array((64, 104, 38), np.float32) * hang[..., None]
        return col * (1 - 0.5 * joint)[..., None]
    if name == 'basalto':
        # the sides of the columns: vertical facets
        d = _dist_lines(x, 2.0, 1.0)
        cid = (np.floor((x - 1.0) / 2.0) * 7) % 5
        col = np.array((50, 46, 56), np.float32) * (0.8 + 0.08 * cid + 0.2 * (_dist_lines(x, 2.0, 0.0) / 1.0))[..., None]
        return col * (1 - 0.7 * np.exp(-(d / 0.12) ** 2))[..., None]
    return top_col * 0.58
