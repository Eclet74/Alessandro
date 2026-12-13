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



# --- AI textures (0.56.0) -------------------------------------------------------------------
# Painted top-down textures (Magnific, sorgenti_ai/materiali/*.jpg) for the materials that the
# code-drawn patterns could not make recognisable (light blue marble, grey cobbles). They are
# sampled in floor coordinates (u along the walkway, v across it), so they follow the oblique
# projection of the slabs, at SC = 8 texture px per engine px.
import os
from PIL import Image
_AI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorgenti_ai', 'materiali')
_AI_CACHE = {}


def _ai_tex(name, px_per_unit):
    """Texture resized so one engine px = px_per_unit / 8 ... in canvas px: returns float RGB
    array scaled to 8 canvas px per engine px."""
    key = (name, px_per_unit)
    if key not in _AI_CACHE:
        im = Image.open(os.path.join(_AI_DIR, name + '.jpg')).convert('RGB')
        s = 8.0 / px_per_unit
        im = im.resize((max(8, round(im.width * s)), max(8, round(im.height * s))), Image.LANCZOS)
        _AI_CACHE[key] = np.asarray(im, np.float32)
    return _AI_CACHE[key]


def _periodic_strip(tex, period, ov):
    """A strip `period` px wide, seamless when repeated along u: the overlap between its right
    end and its left start is joined along the vertical cut of least difference (quilting)."""
    S = tex[:, :period + ov]
    err = ((S[:, period:period + ov] - S[:, :ov]) ** 2).sum(-1)
    H = err.shape[0]
    cost = err.copy(); back = np.zeros_like(err, int)
    for r in range(1, H):
        for j in range(ov):
            lo, hi = max(0, j - 1), min(ov, j + 2)
            k = lo + int(np.argmin(cost[r - 1, lo:hi]))
            back[r, j] = k; cost[r, j] += cost[r - 1, k]
    cut = np.zeros(H, int); cut[-1] = int(np.argmin(cost[-1]))
    for r in range(H - 1, 0, -1):
        cut[r - 1] = back[r, cut[r]]
    out = S[:, :period].copy()
    for r in range(H):
        out[r, :cut[r]] = S[r, period:period + cut[r]]
    return out


def _sample(tex, cx, cy):
    """Bilinear sample with wrap-around (cx, cy in texture px)."""
    H, W = tex.shape[:2]
    x0 = np.floor(cx).astype(int); y0 = np.floor(cy).astype(int)
    fx = (cx - x0)[..., None]; fy = (cy - y0)[..., None]
    x0 %= W; y0 %= H; x1 = (x0 + 1) % W; y1 = (y0 + 1) % H
    a = tex[y0, x0] * (1 - fx) + tex[y0, x1] * fx
    b = tex[y1, x0] * (1 - fx) + tex[y1, x1] * fx
    return a * (1 - fy) + b * fy


_STRIPS = {}


def _ai_periodic(name, px_per_unit, u, v, period=8.0, ov_units=1.5):
    key = (name, px_per_unit)
    if key not in _STRIPS:
        tex = _ai_tex(name, px_per_unit)
        _STRIPS[key] = _periodic_strip(tex, int(period * 8), int(ov_units * 8))
    st = _STRIPS[key]
    return _sample(st, (u % period) * 8 - 0.5, v * 8 + 4 - 0.5)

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
        # (0.56.0) cobbles from the AI texture (sorgenti_ai/materiali/ciottoli.jpg), made
        # seamless every 8 px along the walkway: rounded stones of several sizes, earth between
        col = _ai_periodic('ciottoli', 44, u, v) * 1.15
        lum = col.mean(-1) / 255
        return col, (lum - 0.35) * 0.25
    if name == 'marmo':
        # (0.56.0) light blue polished marble from the AI texture: every slab its own window
        # of the stone, a crisp joint and a soft gloss at the back (code-drawn it read as ice)
        tex = _ai_tex('marmo', 20)
        ox, oy = (ds * 37 + 11) % tex.shape[1], (ds * 53 + 7) % tex.shape[0]
        col = _sample(tex, u * 8 + ox, v * 8 + oy)
        col = col * np.array((0.9, 0.95, 1.0), np.float32)
        seam = np.exp(-(_dist_lines(u, 8.0) / 0.12) ** 2)
        col *= (1 - 0.55 * seam)[..., None]
        gloss = np.clip(1 - np.abs(v - 1.2) / 1.2, 0, 1) * 0.08
        col = col + (255 - col) * gloss[..., None]
        return col, -seam * 0.45
    if name == 'grata':
        # (0.56.0) light grey iron floor grating: a riveted frame, bevelled bars lit from the
        # upper left, through the holes the dark pit with the bars of a lower grid and dust
        du, dv = _dist_lines(u, 1.0), _dist_lines(v, 1.5)
        bu, bv = du < 0.17, dv < 0.2
        frame = (v < 0.4) | (v > 5.6) | (_dist_lines(u, 8.0) < 0.25)
        metal = (bu | bv | frame).astype(np.float32)
        base = np.array((176, 178, 186), np.float32) * (0.86 + 0.2 * _fbm(u, v, 31 + ds))[..., None]
        # bevel: the back / left side of each bar lit, the front / right side darker
        pu = ((u % 1.0) - 0.5); pv = ((v % 1.5) - 0.75)
        bev = np.where(bu & ~bv, np.where(pu < 0, 1.12, 0.82), np.where(bv, np.where(pv < 0, 1.15, 0.8), 1.0))
        col = base * np.where(frame, 1.0, bev)[..., None]
        rust = np.clip((_fbm(u, v, 35 + ds, (0.3, 0.8)) - 0.66) * 4, 0, 1)
        col = col * (1 - rust[..., None] * 0.6) + np.array((126, 74, 40)) * (rust * 0.6)[..., None]
        low = (_dist_lines(u + 0.5, 1.0) < 0.12) | (_dist_lines(v + 0.4, 1.5) < 0.12)
        hole = np.array((20, 20, 24), np.float32) * (0.8 + 0.5 * (v / 6.0))[..., None]
        hole = hole + np.array((34, 34, 38)) * low[..., None] * 0.9
        col = col * metal[..., None] + hole * (1 - metal[..., None])
        return col, metal * 0.6 - (1 - metal) * 0.7
    if name == 'basalto':
        # (0.56.0) hexagonal basalt column tops from the AI texture, embers glowing in a few
        # cracks (the code-drawn rows of cells read as dark tiles)
        col = _ai_periodic('basalto', 46, u, v) * np.array((1.12, 1.08, 1.16), np.float32)
        lum = col.mean(-1) / 255
        return col, (lum - 0.25) * 0.3
    if name == 'muschio':
        # (0.56.0) weathered stone flags with moss in the joints, from the AI texture
        col = _ai_periodic('muschio', 34, u, v) * np.array((0.95, 1.0, 0.92), np.float32)
        lum = col.mean(-1) / 255
        return col, (lum - 0.4) * 0.3
    raise ValueError(name)


# materials whose slabs are separated by a joint every 8 px along the walkway (u = 0 mod 8 on
# the top, x = 2 mod 8 on the front face, where the top joint reaches the front edge)
JOINT = {'pietra', 'marmo', 'rame', 'ottone', 'acciaio', 'piastrelle', 'grata'}



def _ai_face(name, ppu, x, w, k, v0=3.2):
    """(0.56.0) Front face of a walkway with an irregular AI texture: the same stone, darker,
    continuous along the walkway (no regular joints that cut it into segments), lit just
    under the front edge and darker downwards."""
    col = _ai_periodic(name, ppu, x - 2.0, v0 + w * 0.8) * k
    col = col * (1.18 - 0.22 * np.clip(w / 2.0, 0, 1) + 0.15 * np.exp(-(w / 0.25) ** 2))[..., None]
    return col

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
        return _ai_face('ciottoli', 44, x, w, np.array((0.62, 0.61, 0.6), np.float32))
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
        tex = _ai_tex('marmo', 20)
        col = _sample(tex, fx * 8 + (ds * 41 + 300) % tex.shape[1], w * 8 + 500) * np.array((0.66, 0.72, 0.8), np.float32)
        col = col * (1 + 0.2 * np.exp(-(w / 0.3) ** 2))[..., None]          # polished bevel
        return col * (1 - 0.5 * joint)[..., None]
    if name == 'muschio':
        # rough stone without joints (the texture's flag joints would come out as regular
        # vertical lines on the thin face), the moss hanging over the front edge
        n = _fbm(fx, w + 6, 85 + ds, (0.25, 0.6, 1.4))
        stone = np.array((80, 90, 74), np.float32) * (0.78 + 0.4 * n - 0.1 * np.clip(w / 2.0, 0, 1))[..., None]
        # moss hanging over the front edge
        hang = np.clip((_fbm(fx, w + 4, 87 + ds, (0.2, 0.5, 1.0)) * 2.2 - 0.4 - w) * 2.5, 0, 1)
        return stone * (1 - hang[..., None] * 0.8) + np.array((64, 104, 38), np.float32) * (hang * 0.8)[..., None]
    if name == 'basalto':
        return _ai_face('basalto', 46, x, w, np.array((0.72, 0.7, 0.78), np.float32))
    return top_col * 0.58
