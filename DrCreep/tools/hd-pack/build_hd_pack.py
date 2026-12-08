#!/usr/bin/env python3
"""
Costruisce il pacchetto grafico HD di "The Castles of Dr. Creep" (cartella data/hd).

  python3 build_hd_pack.py <drcreep.d64> <cartella_uscita> [--preview anteprima.png]

Fonti:
  * sorgenti_ai/   immagini generate con Magnific (oggetti, personaggi, sfondo, titolo)
  * il .D64 originale: forme e ingombri esatti di ogni immagine, usati per
      - adattare gli oggetti AI esattamente all'ingombro originale (collisioni identiche)
      - ridisegnare in HD i pezzi a tessera (passerelle, scale, pali, nastri, raggi...)

Ogni PNG prodotto e' a scala 8 rispetto ai pixel del motore (il motore lo riduce alla
scala impostata in hd.txt). Il file hd.txt contiene le regole di tinta dinamica.
"""
import sys, os, argparse
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legrig
import props

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sorgenti_ai')
SC = 8                       # output scale (engine surface pixels -> PNG pixels)

PAL = np.array([
    (0x00,0x00,0x00),(0xFF,0xFF,0xFF),(0x68,0x37,0x2b),(0x70,0xa4,0xb2),
    (0x6f,0x3d,0x86),(0x58,0x8d,0x43),(0x35,0x28,0x79),(0xb8,0xc7,0x6f),
    (0x6f,0x4f,0x25),(0x43,0x39,0x00),(0x9a,0x67,0x59),(0x44,0x44,0x44),
    (0x6c,0x6c,0x6c),(0x9a,0xd2,0x84),(0x6c,0x5e,0xb5),(0x95,0x95,0x95)], dtype=np.float32)

# Richer "material" versions of the 16 C64 colours used by the redrawn tile pieces
MAT = np.array([
    (22,20,26),(226,224,214),(156,52,40),(92,172,194),(126,72,156),(78,150,72),(62,62,156),(214,202,112),
    (176,112,48),(104,72,34),(196,124,104),(72,72,78),(116,116,122),(150,212,128),(124,112,206),(168,168,174)],
    dtype=np.float32)

# ---------------------------------------------------------------------------
# D64 / OBJECT
# ---------------------------------------------------------------------------
def d64_read(path, name):
    d = open(path, 'rb').read()
    spt = lambda t: 21 if t <= 17 else 19 if t <= 24 else 18 if t <= 30 else 17
    off = lambda t, s: sum(spt(i) for i in range(1, t)) * 256 + s * 256
    t, s = 18, 1
    while t:
        sec = d[off(t, s):off(t, s) + 256]
        for e in range(8):
            ent = sec[e * 32:e * 32 + 32]
            if ent[2] & 7 and ent[5:21].rstrip(b'\xa0').decode('latin-1') == name:
                out, ft, fs = b'', ent[3], ent[4]
                while ft:
                    ss = d[off(ft, fs):off(ft, fs) + 256]
                    out += ss[2:(ss[1] + 1 if ss[0] == 0 else 256)]
                    ft, fs = ss[0], ss[1]
                return out
        t, s = sec[0], sec[1]
    raise SystemExit(f'{name} non trovato nel D64')

ROOM_ADDRS = [0x6481,0x648E,0x649B,0x65CC,0x65CE,0x6EAE,0x6EAF,0x6EB0,0x6EC6,0x6EC7,0x6EC8,0x6EDB,0x6EDC,0x6EDD,
              0x6EED,0x6EEE,0x6EEF,0x6EFC,0x6EFD,0x6EFE,0x6F08,0x6F09,0x6F0A] + \
             [a + y for a in (0x6FB2, 0x6FF5, 0x7038, 0x707B) for y in range(8)]

class GameData:
    def __init__(self, d64):
        obj = d64_read(d64, 'OBJECT')
        self.mem = bytearray(0x10000)
        load = obj[0] | obj[1] << 8
        self.mem[load:load + len(obj) - 2] = obj[2:]
        # neutral light grey where the game puts the room colour: the engine tints it at runtime
        c = 0xFF
        for a in ROOM_ADDRS: self.mem[a] = c
        self.mem[0x6584] = 0x1F; self.mem[0x659B] = self.mem[0x65CD] = 0xF1

    def info(self, i):
        p = self.mem[0x603B + 2 * i] | self.mem[0x603C + 2 * i] << 8
        return p, self.mem[p], self.mem[p + 1], self.mem[p + 2]

    def is_sprite(self, i):
        p, w, h, f = self.info(i)
        return f != 0 and w <= 3 and h <= 21

    def box(self, i):
        """Size in engine surface pixels (sprites include the double width/height flags)."""
        p, w, h, f = self.info(i)
        if self.is_sprite(i):
            return w * 8 * (2 if f & 0x80 else 1), h * (2 if f & 0x40 else 1)
        return w * 8, h

    def decode(self, i):
        """-> colour index array (h, w*8) with -1 = transparent, at engine surface resolution."""
        p, w, h, f = self.info(i)
        pix = self.mem[p + 3:p + 3 + w * h]
        out = -np.ones((h, w * 8), dtype=np.int16)
        if self.is_sprite(i):
            mc, col = f & 0x10, f & 15
            for y in range(h):
                for bx in range(w):
                    d = pix[y * w + bx]
                    if mc:
                        for q in range(4):
                            b = (d >> (6 - 2 * q)) & 3
                            if b: out[y, bx * 8 + q * 2:bx * 8 + q * 2 + 2] = (0x0A, col, 0x0D)[b - 1]
                    else:
                        for q in range(8):
                            if d & (0x80 >> q): out[y, bx * 8 + q] = col
            if f & 0x80: out = np.repeat(out, 2, axis=1)
            if f & 0x40: out = np.repeat(out, 2, axis=0)
            return out
        cr = ((h - 1) >> 3) + 1
        scr = self.mem[p + 3 + w * h:p + 3 + w * h + w * cr]
        ram = self.mem[p + 3 + w * h + w * cr:p + 3 + w * h + 2 * w * cr]
        for y in range(h):
            for cx in range(w):
                d = pix[y * w + cx]; ci = (y >> 3) * w + cx
                for q in range(4):
                    b = (d >> (6 - 2 * q)) & 3
                    if b:
                        out[y, cx * 8 + q * 2:cx * 8 + q * 2 + 2] = (scr[ci] >> 4, scr[ci] & 15, ram[ci] & 15)[b - 1]
        return out

    def bbox(self, i):
        idx = self.decode(i)
        ys, xs = np.nonzero(idx >= 0)
        if not len(xs): return 0, 0, idx.shape[1], idx.shape[0]
        return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

# ---------------------------------------------------------------------------
# AI sources: chroma key and object extraction
# ---------------------------------------------------------------------------
def load_rgb(name):
    return np.asarray(Image.open(os.path.join(SRC, name)).convert('RGB'), dtype=np.float32)

def key_magenta(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = np.minimum(r, b) - g
    cand = (m > 70) & (np.abs(r - b) < 110)
    lab, n = ndimage.label(cand)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    bgc0 = rgb[bg].mean(axis=0) if bg.any() else np.array([240, 30, 230], np.float32)
    # enclosed holes (inside key rings, between rungs...) with the background colour
    for li, sl in enumerate(ndimage.find_objects(lab), 1):
        if li in border or sl is None: continue
        reg = lab[sl] == li
        mean = rgb[sl][reg].mean(axis=0)
        small_magenta = reg.sum() < 0.002 * m.size and m[sl][reg].mean() > 90
        if np.linalg.norm(mean - bgc0) < 75 or small_magenta:
            bg[sl] |= reg
    alpha = (~bg).astype(np.float32)
    edge = ndimage.binary_dilation(bg, iterations=3) & ~bg
    soft = np.clip((140 - m) / 110, 0, 1)
    alpha[edge] = soft[edge]
    bgc = rgb[bg].mean(axis=0) if bg.any() else np.array([240, 30, 230], np.float32)
    a = np.maximum(alpha[..., None], 0.05)
    clean = np.clip((rgb - (1 - alpha[..., None]) * bgc) / a, 0, 255)
    # remove residual magenta cast on the rim
    rim = ndimage.binary_dilation(bg, iterations=5) & ~bg
    cm = clean[rim]
    cm[:, 0] = np.minimum(cm[:, 0], np.maximum(cm[:, 1] + 40, (cm[:, 0] + cm[:, 1]) / 2))
    cm[:, 2] = np.minimum(cm[:, 2], np.maximum(cm[:, 1] + 40, (cm[:, 2] + cm[:, 1]) / 2))
    clean[rim] = cm
    return np.dstack([clean, alpha * 255]).astype(np.float32)

def components(rgba, merge=12, min_frac=0.002):
    mask = rgba[..., 3] > 128
    lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=merge))
    objs = []
    for sl in ndimage.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) * (x1 - x0) < min_frac * mask.size: continue
        objs.append((x0, y0, x1, y1))
    objs.sort(key=lambda b: (b[0] + b[2]) / 2)
    return objs

def crop(rgba, box):
    x0, y0, x1, y1 = box
    sub = rgba[y0:y1, x0:x1].copy()
    ys, xs = np.nonzero(sub[..., 3] > 8)
    if len(xs): sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return sub

def resize(rgba, w, h):
    w, h = max(1, int(round(w))), max(1, int(round(h)))
    a = rgba[..., 3:4] / 255.0
    pm = np.dstack([rgba[..., :3] * a, rgba[..., 3:4]]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(pm, 'RGBA').resize((w, h), Image.LANCZOS)
    out = np.asarray(im, dtype=np.float32).copy()
    a2 = np.maximum(out[..., 3:4] / 255.0, 1e-3)
    out[..., :3] = np.clip(out[..., :3] / a2, 0, 255)
    out[..., 3] = np.clip(out[..., 3], 0, 255)
    return out

def place(obj, box_wh, rect, mode='contain', anchor='bc'):
    """Fit obj into rect (engine px, inside a box of box_wh engine px) -> canvas at SC."""
    W, H = box_wh[0] * SC, box_wh[1] * SC
    canvas = np.zeros((H, W, 4), np.float32)
    rx0, ry0, rx1, ry1 = [v * SC for v in rect]
    rw, rh = rx1 - rx0, ry1 - ry0
    oh, ow = obj.shape[:2]
    if mode == 'fill':
        nw, nh = rw, rh
    else:
        s = min(rw / ow, rh / oh)
        nw, nh = ow * s, oh * s
    o = resize(obj, nw, nh)
    nh, nw = o.shape[:2]
    if anchor == 'bc':
        x, y = rx0 + (rw - nw) // 2, ry1 - nh
    elif anchor == 'bl':
        x, y = rx0, ry1 - nh
    else:
        x, y = rx0 + (rw - nw) // 2, ry0 + (rh - nh) // 2
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + nw), min(H, y + nh)
    canvas[y0:y1, x0:x1] = o[y0 - y:y1 - y, x0 - x:x1 - x]
    return canvas

def mirror(img):
    if isinstance(img, bob): return bob(img.img[:, ::-1].copy())
    return img[:, ::-1].copy()

class bob:
    """Marks the 'passing' frame of a walk cycle: fit_id raises it by one original pixel."""
    def __init__(self, img): self.img = img
    def __getitem__(self, k): return self.img[k]

def rotate90(img, k=1):
    return np.rot90(img, k).copy()

def tint(img, c64):
    """Bake the same tint the engine applies at runtime (for objects with a fixed colour)."""
    out = img.copy()
    t = PAL[c64] / 255.0
    tl = 0.3 * t[0] + 0.59 * t[1] + 0.11 * t[2]
    if tl < 0.25: t = t + (0.25 - tl)
    rgb = out[..., :3] / 255.0
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 1e-3, (mx - mn) / np.maximum(mx, 1e-3), 0)
    w = np.clip((0.30 - sat) / 0.12, 0, 1)
    lum = rgb @ np.array([0.3, 0.59, 0.11])
    k = np.minimum(1, lum * 1.7)[..., None]
    hi = np.clip((lum - 0.72) * 2.5, 0, 1)[..., None]
    new = t * k * (1 - hi) + hi
    out[..., :3] = np.clip((rgb * (1 - w[..., None]) + new * w[..., None]) * 255, 0, 255)
    return out

# ---------------------------------------------------------------------------
# Redraw of tile pieces from the original shapes
# ---------------------------------------------------------------------------
def value_noise(h, w, cell, seed, wrap_x=True):
    rng = np.random.RandomState(seed)
    gh, gw = h // cell + 2, max(1, w // cell)
    g = rng.rand(gh, gw + (0 if wrap_x else 1))
    if wrap_x: g = np.concatenate([g, g[:, :1]], axis=1)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((g.shape[1] * cell, gh * cell), Image.BICUBIC),
                      np.float32)[:h, :w] / 255.0

def reskin(idx, style='solid', neutral=(), seed=1, glow=None, smooth=0.35):
    """idx: colour index array at engine px. Returns RGBA at SC with rounded shapes, bevel and texture.
       neutral: C64 colours rendered as neutral grey (tinted by the engine at runtime)."""
    h, w = idx.shape
    H, W = h * SC, w * SC
    big = np.repeat(np.repeat(idx, SC, 0), SC, 1)
    solid = (big >= 0).astype(np.float32)
    # smooth silhouette; edge padding keeps tile borders continuous
    pad = SC * 2
    sp = np.pad(solid, pad, mode='edge')
    sm = ndimage.gaussian_filter(sp, SC * smooth)[pad:-pad, pad:-pad]
    alpha = np.clip((sm - 0.5) * 6 + 0.5, 0, 1)
    # colour regions extended into newly added pixels
    _, (iy, ix) = ndimage.distance_transform_edt(big < 0, return_indices=True)
    reg = big[iy, ix]
    out = np.zeros((H, W, 4), np.float32)
    base = MAT[np.clip(reg, 0, 15)].copy()
    for c in neutral:
        m = reg == c
        base[m] = (176, 176, 180)
    # bevel lighting from the blurred shape of every colour region
    shade = np.zeros((H, W), np.float32)
    for c in np.unique(reg):
        m = (reg == c).astype(np.float32)
        mp = np.pad(m, pad, mode='edge')
        f = ndimage.gaussian_filter(mp, SC * 0.6)[pad:-pad, pad:-pad]
        gy, gx = np.gradient(f)
        shade += np.where(reg == c, (-gx - gy) * SC * 0.9, 0)
    shade = np.clip(shade, -0.6, 0.6)
    tex = value_noise(H, W, max(2, SC // 2), seed) * 0.5 + value_noise(H, W, SC * 2, seed + 7) * 0.5
    if style == 'stone':
        light = 0.82 + 0.45 * shade + (tex - 0.5) * 0.35
    elif style == 'metal':
        vgrad = (np.linspace(1.15, 0.8, H)[:, None]).repeat(W, 1)
        light = vgrad * (0.85 + 0.5 * shade) + (tex - 0.5) * 0.12
    else:
        light = 0.85 + 0.45 * shade + (tex - 0.5) * 0.18
    rgb = np.clip(base * light[..., None], 0, 255)
    # dark outline for readability
    edge = alpha - ndimage.grey_erosion(alpha, size=(3, 3))
    rgb = rgb * (1 - 0.45 * np.clip(edge * 2, 0, 1))[..., None]
    out[..., :3] = rgb
    out[..., 3] = alpha * 255
    if glow is not None:
        out = add_glow(out, glow)
    return out

def _smooth_mask(m, sigma):
    """Upscaled 0/1 class mask -> smooth anti-aliased silhouette (stair steps become slopes).
    Edge padding keeps the borders of tile pieces continuous."""
    pad = int(sigma * 3) + 2
    mp = np.pad(m.astype(np.float32), pad, mode='edge')
    sm = ndimage.gaussian_filter(mp, sigma)[pad:-pad, pad:-pad]
    return np.clip((sm - 0.5) * 3.0 + 0.5, 0, 1)

def _up(idx):
    return np.repeat(np.repeat(idx, SC, 0), SC, 1)

def stone_noise(H, W, seed):
    n = (value_noise(H, W, max(2, SC // 2), seed) * 0.45 + value_noise(H, W, SC, seed + 3) * 0.35 +
         value_noise(H, W, SC * 3, seed + 9) * 0.20)
    rng = np.random.RandomState(seed + 50)
    pits = ndimage.gaussian_filter((rng.rand(H, W) > 0.985).astype(np.float32), SC * 0.15)
    return n - pits * 2.5

def walkway_piece(idx, seed, top=(15,), face=(9,), seams=True):
    """Rough stone slab. top: colours of the walking surface (neutral, tinted with the room
    colour by the engine), face: the front/side faces (darker neutral). Oblique edges are
    smoothed; every 8-pixel piece is one slab, with seams following the oblique projection
    (depth goes up and to the right)."""
    h, w = idx.shape
    H, W = h * SC, w * SC
    big = _up(idx)
    mt = _smooth_mask(np.isin(big, top), SC * 1.1)
    mf = _smooth_mask(np.isin(big, face), SC * 1.1)
    alpha = np.clip(mt + mf, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = stone_noise(H, W, seed)
    topc = 0.66 + (n - 0.5) * 0.42 + (yy / H) * 0.10          # a little lighter towards the front
    facec = 0.34 + (n - 0.5) * 0.30 - (yy / H) * 0.06
    lum = topc * mt / np.maximum(alpha, 1e-3) + facec * (alpha - mt).clip(0) / np.maximum(alpha, 1e-3)
    # front edge of the walking surface catches the light
    edge = np.clip(mt - ndimage.shift(mt, (SC * 0.5, 0), order=1, mode='nearest'), 0, 1)
    lum += edge * 0.18
    if seams:
        # slab seams: oblique on the top (x + y = const), vertical on the front face
        topH = 6 * SC
        d_top = np.abs(((xx + yy) % W) - 0) ; d_top = np.minimum(d_top, W - d_top)
        d_face = np.minimum(xx, W - xx)
        seam = np.where(yy < topH, np.exp(-(d_top / (SC * 0.35)) ** 2), np.exp(-(d_face / (SC * 0.35)) ** 2))
        lum -= seam * 0.30
        hl = np.where(yy < topH, np.exp(-((d_top - SC * 0.7) / (SC * 0.35)) ** 2), 0)
        lum += hl * 0.06
    lum = np.clip(lum, 0.05, 1.0)
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = (lum * 255)[..., None] * np.array([1.0, 1.0, 1.02])
    out[..., 3] = alpha * 255
    return out

def pole_piece(w, h, x0, x1, seed=0):
    """Vertical iron pole between engine columns x0..x1: a shaded cylinder, identical on every row
    so that the stacked pieces join without seams."""
    H, W = h * SC, w * SC
    cx, r = (x0 + x1) / 2 * SC, (x1 - x0) / 2 * SC * 1.15
    xx = np.arange(W, dtype=np.float32)
    u = (xx - cx) / r
    inside = np.clip((1 - np.abs(u)) * r * 0.8, 0, 1)
    nz = np.sqrt(np.clip(1 - u ** 2, 0, 1))
    light = 0.25 + 0.55 * np.clip(nz * 0.8 - u * 0.45, 0, 1) + 0.5 * np.exp(-((u + 0.35) / 0.18) ** 2)
    col = np.array([150, 152, 160], np.float32) * light[:, None] / 0.8
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = np.clip(col, 0, 255)[None]
    out[..., 3] = (inside * 255)[None]
    return out

def ladder_piece(idx, seed, walkway=False):
    """Wooden ladder (rails and rungs = colour 1); with walkway=True the 15/9 parts are a stone
    walkway with the opening the ladder goes through."""
    h, w = idx.shape
    H, W = h * SC, w * SC
    big = _up(idx)
    out = np.zeros((H, W, 4), np.float32)
    if walkway:
        ww = walkway_piece(np.where(np.isin(idx, (15, 9)), idx, -1), seed, seams=False)
        # the opening: dark pit inside the walkway rows
        rows = np.isin(idx, (15, 9)).any(1)
        hole = np.zeros((h, w), bool)
        for y in range(h):
            if not rows[y]: continue
            xs = np.nonzero(np.isin(idx[y], (15, 9)))[0]
            hole[y, xs.min():xs.max() + 1] |= idx[y, xs.min():xs.max() + 1] < 0
        hm = _smooth_mask(_up(hole.astype(np.int8)), SC * 0.8)
        pit = np.zeros_like(out); pit[..., :3] = 14; pit[..., 3] = hm * 255
        out = ww
        a = pit[..., 3:] / 255
        out[..., :3] = pit[..., :3] * a + out[..., :3] * (1 - a); out[..., 3:] = np.maximum(out[..., 3:], pit[..., 3:])
    m = _smooth_mask(big == 1, SC * 0.45)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = value_noise(H, W, SC, seed) * 0.6 + value_noise(H, W, max(2, SC // 3), seed + 1) * 0.4
    # bevel from the shape
    f = ndimage.gaussian_filter(m, SC * 0.5); gy, gx = np.gradient(f)
    shade = np.clip((-gx - gy) * SC * 1.2, -0.5, 0.5)
    wood = np.array([128, 84, 46], np.float32)
    lum = 0.9 + shade + (grain - 0.5) * 0.35
    rgb = wood * lum[..., None]
    a = m[..., None]
    out[..., :3] = rgb * a + out[..., :3] * (1 - a)
    out[..., 3] = np.maximum(out[..., 3], m * 255)
    edge = m - ndimage.grey_erosion(m, size=(3, 3))
    out[..., :3] *= (1 - 0.5 * np.clip(edge * 2, 0, 1))[..., None]
    return np.clip(out, 0, 255)

def hole_image(idx, extra_pole=None, seed=0):
    """Dark opening shaped like an erase mask (all set pixels), drawn over the HD walkway."""
    h, w = idx.shape
    H, W = h * SC, w * SC
    m = _smooth_mask(_up((idx >= 0).astype(np.int8)), SC * 0.7)
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
    out = np.zeros((H, W, 4), np.float32)
    lum = 10 + 22 * (yy / H)
    out[..., :3] = lum[..., None]
    out[..., 3] = m * 255
    if extra_pole is not None:
        p = pole_piece(w, h, *extra_pole)
        a = p[..., 3:] / 255
        out[..., :3] = p[..., :3] * a + out[..., :3] * (1 - a)
        out[..., 3:] = np.maximum(out[..., 3:], p[..., 3:])
    return out

def teleport_booth():
    """Teleport booth on the exact geometry of the original image 111 (32x32 engine pixels):
    flat front face 0..23 x 8..32 with an arched doorway, top and right side faces receding at
    45 degrees, 6 pixels deep, like the walkways. Returns (booth, lamp_overlay), RGBA at SC."""
    K = 4                                       # supersampling
    U = SC * K
    W = H = 32 * U
    from PIL import ImageDraw
    def P(pts): return [(x * U, y * U) for x, y in pts]
    def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
    base = layer(); d = ImageDraw.Draw(base)
    front = P([(0, 8), (23, 8), (23, 32), (0, 32)])
    top = P([(0, 8), (6, 2), (29, 2), (23, 8)])
    side = P([(23, 8), (29, 2), (29, 26), (23, 32)])
    d.polygon(front, fill=(226, 222, 208, 255))
    d.polygon(top, fill=(238, 236, 226, 255))
    d.polygon(side, fill=(150, 148, 142, 255))
    img = np.asarray(base, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / U
    # shading: front lit from the upper left, side in shadow, enamel noise
    n = value_noise(H // K, W // K, SC, 5) ; n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    fm = (xx < 23) & (yy >= 8)
    img[..., :3] *= (1 + (n[..., None] - 0.5) * 0.08)
    img[fm, :3] *= (1.04 - 0.10 * (yy[fm] - 8) / 24)[:, None]
    sm = (xx >= 23) & (yy > 2)
    img[sm, :3] *= (0.95 - 0.15 * (yy[sm] - 8) / 24)[:, None]
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(out)
    brass, dark_brass, line = (186, 140, 62, 255), (120, 84, 34, 255), (60, 52, 46, 255)
    # panel seams and rivets on the front
    for y in (14, 26):
        d.line(P([(0.6, y), (22.4, y)]), fill=(170, 166, 154, 255), width=K * 2)
    for x, y in [(1.3, 9.6), (21.7, 9.6), (1.3, 30.6), (21.7, 30.6), (1.3, 20), (21.7, 20)]:
        d.ellipse(P([(x - 0.45, y - 0.45), (x + 0.45, y + 0.45)]), fill=(140, 136, 126, 255))
    # brass trim: roof edge and plinth
    d.polygon(P([(0, 8), (23, 8), (23, 9), (0, 9)]), fill=brass)
    d.polygon(P([(23, 8), (29, 2), (29, 3), (23, 9)]), fill=dark_brass)
    d.polygon(P([(0, 30.6), (23, 30.6), (23, 32), (0, 32)]), fill=dark_brass)
    d.polygon(P([(23, 30.6), (29, 24.6), (29, 26), (23, 32)]), fill=(90, 62, 26, 255))
    # doorway: arch 5..18, from y 11 to the floor, brass frame
    x0, x1, yt, yb = 4.6, 18.4, 11.0, 30.6
    r = (x1 - x0) / 2
    d.rectangle(P([(x0, yt + r), (x1, yb)]), fill=brass)
    d.ellipse(P([(x0, yt), (x1, yt + 2 * r)]), fill=brass)
    f = 1.0
    d.rectangle(P([(x0 + f, yt + r), (x1 - f, yb)]), fill=(18, 16, 20, 255))
    d.ellipse(P([(x0 + f, yt + f), (x1 - f, yt + 2 * r - f)]), fill=(18, 16, 20, 255))
    # inner right wall of the doorway catches a little light (depth)
    d.polygon(P([(x1 - f - 1.6, yt + r), (x1 - f, yt + r - 0.8), (x1 - f, yb), (x1 - f - 1.6, yb)]), fill=(46, 42, 48, 255))
    # outlines
    for poly in (front, top, side):
        d.line(poly + [poly[0]], fill=line, width=K * 2, joint='curve')
    # roof beacon: brass base + glass dome (neutral, the overlay gives the colour)
    cx, cy = 14.5, 5.0
    d.ellipse(P([(cx - 3.4, cy - 0.9), (cx + 3.4, cy + 1.1)]), fill=dark_brass)
    d.ellipse(P([(cx - 2.7, cy - 3.6), (cx + 2.7, cy + 1.6)]), fill=(150, 150, 156, 255))
    d.chord(P([(cx - 2.7, cy - 3.6), (cx + 2.7, cy + 1.6)]), 0, 180, fill=(150, 150, 156, 255))
    d.ellipse(P([(cx - 1.6, cy - 3.0), (cx - 0.4, cy - 1.8)]), fill=(235, 235, 240, 255))
    booth = np.asarray(out.resize((32 * SC, 32 * SC), Image.LANCZOS), np.float32)
    # lamp overlay: glass dome glowing + halo
    lamp = layer(); dl = ImageDraw.Draw(lamp)
    dl.ellipse(P([(cx - 2.7, cy - 3.6), (cx + 2.7, cy + 1.6)]), fill=(240, 240, 240, 235))
    dl.ellipse(P([(cx - 1.6, cy - 3.0), (cx - 0.4, cy - 1.8)]), fill=(255, 255, 255, 255))
    lamp = np.asarray(lamp.resize((32 * SC, 32 * SC), Image.LANCZOS), np.float32)
    glow = ndimage.gaussian_filter(lamp[..., 3], SC * 1.6)
    lamp[..., 3] = np.clip(np.maximum(lamp[..., 3], glow * 1.4), 0, 255)
    lamp[..., :3] = np.where(lamp[..., 3:] > 0, np.maximum(lamp[..., :3], 230), 0)
    return booth, lamp

def add_glow(img, color, radius=None):
    radius = radius or SC * 1.2
    a = img[..., 3] / 255.0
    g = ndimage.gaussian_filter(a, radius)
    g = np.clip(g * 2.2, 0, 1)
    col = np.array(color, np.float32)
    out = img.copy()
    core = np.clip(img[..., :3] * 0.5 + 255 * 0.55, 0, 255)
    out[..., :3] = np.where(a[..., None] > 0.05, core, col)
    out[..., 3] = np.maximum(img[..., 3], g * 200)
    return out

def energy(W, H, paths, core, glow, width=1.2, glow_r=None):
    """Draw glowing polylines (list of [(x, y), ...] in pixels) -> RGBA float."""
    from PIL import ImageDraw
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for pts in paths:
        d.line(pts, fill=255, width=max(1, int(width * SC / 4)), joint='curve')
    a = np.asarray(m, np.float32) / 255
    a = ndimage.gaussian_filter(a, SC * 0.08)
    g = ndimage.gaussian_filter(a, glow_r or SC * 0.9)
    g = np.clip(g / max(g.max(), 1e-6), 0, 1) ** 0.8
    out = np.zeros((H, W, 4), np.float32)
    core, glow = np.array(core, np.float32), np.array(glow, np.float32)
    k = np.clip(a * 1.6, 0, 1)[..., None]
    out[..., :3] = core * k + glow * (1 - k)
    out[..., 3] = np.clip(np.maximum(a * 1.6, g * 0.75), 0, 1) * 255
    fx = np.clip(np.minimum(np.arange(W), W - 1 - np.arange(W)) / (SC * 0.8), 0, 1)
    fy = np.clip(np.minimum(np.arange(H), H - 1 - np.arange(H)) / (SC * 0.8), 0, 1)
    out[..., 3] *= np.sqrt(fy[:, None] * fx[None, :])     # no hard edges at the texture border
    return out

def bolt(rng, x0, y0, x1, y1, jag, steps):
    pts = [(x0, y0)]
    for t in range(1, steps):
        f = t / steps
        pts.append((x0 + (x1 - x0) * f + rng.uniform(-jag, jag), y0 + (y1 - y0) * f))
    pts.append((x1, y1))
    return pts

def forcefield(gd, i, seed):
    bw, bh = gd.box(i); W, H = bw * SC, bh * SC
    x0, y0, x1, y1 = gd.bbox(i)
    rng = np.random.default_rng(seed)
    paths = []
    for k in range(3):
        x = (x0 + (x1 - x0) * (k + 0.5) / 3) * SC
        paths.append(bolt(rng, x, y0 * SC, x, y1 * SC, SC * 0.5, 14))
    img = energy(W, H, paths, (235, 255, 240), (90, 255, 150), width=1.0, glow_r=SC * 0.7)
    img[..., 3] *= 0.9
    return img

def lightning(gd, i, seed):
    bw, bh = gd.box(i); W, H = bw * SC, bh * SC
    x0, y0, x1, y1 = gd.bbox(i)
    rng = np.random.default_rng(seed)
    cx = (x0 + x1) / 2 * SC
    main = bolt(rng, cx, y0 * SC, cx + rng.uniform(-1, 1) * SC, y1 * SC, SC * 2.2, 9)
    paths = [main]
    for _ in range(3):
        j = rng.integers(2, len(main) - 2)
        sx, sy = main[j]
        ex = np.clip(sx + rng.uniform(-1, 1) * (x1 - x0) * SC * 0.5, x0 * SC, x1 * SC)
        paths.append(bolt(rng, sx, sy, ex, sy + rng.uniform(0.15, 0.35) * H, SC * 1.2, 4))
    return energy(W, H, paths, (250, 245, 255), (170, 120, 255), width=1.6, glow_r=SC * 1.3)

# ---------------------------------------------------------------------------
def save(img, path):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA').save(path, optimize=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('d64'); ap.add_argument('out'); ap.add_argument('--preview')
    args = ap.parse_args()
    gd = GameData(args.d64)
    os.makedirs(args.out, exist_ok=True)
    made = {}

    def put_gfx(i, img, kind='gfx'):
        made[(kind, i)] = img
        if kind == 'spr':
            # the engine draws every sprite on a full 24x21 hardware surface (x2 when expanded):
            # pad the texture to that size, image at the top left, so it is not stretched
            f = gd.info(i)[3]
            fw, fh = 24 * (2 if f & 0x80 else 1) * SC, 21 * (2 if f & 0x40 else 1) * SC
            if img.shape[0] <= fh and img.shape[1] <= fw:
                full = np.zeros((fh, fw, 4), np.float32)
                full[:img.shape[0], :img.shape[1]] = img
                img = full
        save(img, os.path.join(args.out, f'{kind}_{i}.png'))

    def fit_id(i, obj, mode='contain', anchor='bc', kind=None, rect=None):
        kind = kind or ('spr' if gd.is_sprite(i) else 'gfx')
        box = gd.box(i)
        r = rect or gd.bbox(i)
        lift = isinstance(obj, bob)
        img = place(obj.img if lift else obj, box, r, mode, anchor)
        if lift:                                 # one original pixel higher
            img = np.concatenate([img[SC:], np.zeros((SC,) + img.shape[1:], img.dtype)], 0)
        put_gfx(i, img, kind)

    def union(ids):
        """Common box for the frames of one animation, so the figure keeps the same size."""
        bb = [gd.bbox(i) for i in ids]
        return (min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb))

    def sheet(name, merge=12):
        rgba = key_magenta(load_rgb(name))
        return rgba, components(rgba, merge)

    # --- backdrop and title ---------------------------------------------------
    bd = Image.open(os.path.join(SRC, 'backdrop.png')).convert('RGB')
    w, h = bd.size; cw = int(h * 1.6)
    bd = bd.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((320 * SC // 2, 200 * SC // 2), Image.LANCZOS)
    bd.save(os.path.join(args.out, 'backdrop.png'))
    tt = Image.open(os.path.join(SRC, 'title.jpg')).convert('RGB')
    w, h = tt.size; cw = int(h * 1.6)
    tt.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((320 * SC // 2, 200 * SC // 2), Image.LANCZOS) \
      .save(os.path.join(args.out, 'title.png'))

    import screens                       # intro title background with the new logo
    screens.title_intro(os.path.join(args.out, 'titolo_intro.png'), 320 * SC // 2, 200 * SC // 2)
    screens.title_full(os.path.join(args.out, 'titolo_schermo.png'), 366 * SC // 2, 272 * SC // 2)
    screens.map_background(os.path.join(args.out, 'mappa_sfondo.png'), 366 * SC // 2, 272 * SC // 2)
    screens.menu_backgrounds(os.path.join(args.out, 'menu_sfondo.png'), os.path.join(args.out, 'crediti_sfondo.png'),
                             366 * SC // 2, 272 * SC // 2)

    # --- doors ------------------------------------------------------------------
    rgba, objs = sheet('doorframe.jpg')
    frame = crop(rgba, max(objs, key=lambda b: (b[2] - b[0]) * (b[3] - b[1])))
    fit_id(6, frame, 'fill', rect=(0, 0) + gd.box(6))
    port = np.dstack([load_rgb('portcullis.jpg'), np.full(load_rgb('portcullis.jpg').shape[:2], 255, np.float32)])
    fit_id(7, port, 'fill', rect=(0, 0) + gd.box(7))
    # open door: light from the next room (neutral -> tinted with that room's colour)
    bw, bh = gd.box(8)
    H, W = bh * SC, bw * SC
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glowv = np.clip(1.0 - np.hypot((xx - W / 2) / (W * 0.6), (yy - H) / (H * 1.1)), 0, 1)
    od = np.zeros((H, W, 4), np.float32)
    od[..., :3] = (40 + 200 * glowv ** 1.4)[..., None]
    od[..., 3] = 255
    put_gfx(8, od)
    rgba, objs = sheet('doorbell2.png')
    fit_id(9, crop(rgba, objs[0]), 'contain', 'c', rect=(0, 0) + gd.box(9))

    # --- lightning machine ---------------------------------------------------------
    rgba, objs = sheet('lightning.jpg')
    fit_id(51, crop(rgba, objs[0]), 'fill')
    fit_id(54, crop(rgba, objs[-1]), 'fill')

    # --- teleport ------------------------------------------------------------------
    booth, light = teleport_booth()
    put_gfx(111, booth)
    # 112: a white bar the game puts on the booth front (invisible white-on-white on the C64)
    put_gfx(112, np.zeros((SC, 8 * SC, 4), np.float32))
    save(light, os.path.join(args.out, 'gfx_111_luce.png'))

    # --- keys (fixed colours of the original) and lock (runtime tint) ------------------
    rgba, objs = sheet('keys.jpg', merge=6)
    keys = [crop(rgba, b) for b in objs][:7]
    for n, i in enumerate(range(81, 88)):
        idx = gd.decode(i)
        cols, cnt = np.unique(idx[idx >= 0], return_counts=True)
        col = int(cols[np.argmax(cnt)]) if len(cols) else 1
        k = keys[n % len(keys)]
        bw, bh = gd.box(i)
        if bw > bh: k = rotate90(k, 1)          # horizontal key slot
        fit_id(i, tint(k, col), 'contain', 'c')
    rgba, objs = sheet('lock.jpg')
    fit_id(88, crop(rgba, objs[0]), 'fill')

    # --- ray gun ---------------------------------------------------------------------
    rgba, objs = sheet('raygun.jpg')
    gun, rail, ctrl = [crop(rgba, b) for b in objs[:3]]
    for i in range(97, 101): fit_id(i, gun, 'contain', 'c')
    for i in range(101, 105): fit_id(i, mirror(gun), 'contain', 'c')
    fit_id(109, rail, 'fill')
    h2 = ctrl.shape[0] // 2
    fit_id(95, ctrl[:h2], 'fill'); fit_id(96, ctrl[h2:], 'fill')

    # --- Frankenstein coffins, ankh, timer, trapdoor switch ------------------------------
    rgba, objs = sheet('coffins.jpg')
    fit_id(145, crop(rgba, objs[0]), 'fill')      # closed
    fit_id(144, crop(rgba, objs[-1]), 'fill')     # open
    rgba, objs = sheet('ankh_timer.jpg')
    ankh, timer, lever = [crop(rgba, b) for b in objs[:3]]
    fit_id(68, ankh, 'contain', 'bc')
    fit_id(63, timer, 'fill')
    fit_id(122, lever, 'contain', 'c')

    # --- characters --------------------------------------------------------------------
    rgba, objs = sheet('player.jpg')
    pl = [crop(rgba, b) for b in objs]
    # stride / legs together / stride: the passing pose is rigged from the stride (legrig.py)
    walk = legrig.walk_cycle(pl[0], pl[2]); cheer = pl[-1]
    rgba, objs = sheet('climb.jpg')
    cl = [crop(rgba, b) for b in objs]
    pclimb, fclimb = cl[:2], cl[2]
    ur, ul = union(range(3, 6)), union(range(0, 3))
    for n in range(3):                       # engine: 3-5 = walking right, 0-2 = walking left
        fit_id(n + 3, walk[n], kind='spr', rect=ur)
        fit_id(n, mirror(walk[n]), kind='spr', rect=ul)
    fit_id(38, pclimb[0], kind='spr')         # sliding down a pole: hands up, holding on
    fit_id(46, pclimb[0], kind='spr'); fit_id(47, pclimb[1], kind='spr')
    fit_id(48, mirror(pclimb[0]), kind='spr'); fit_id(49, mirror(pclimb[1]), kind='spr')
    for n, i in enumerate(range(151, 155)):
        fit_id(i, cheer if n % 2 == 0 else mirror(cheer), kind='spr')
    # teleport / death shrink: same figure, smaller and smaller
    for i in range(30, 36):
        fit_id(i, walk[1], kind='spr')

    rgba = key_magenta(load_rgb('mummy.jpg'))
    Hm, Wm = rgba.shape[:2]
    left = rgba.copy(); left[:, int(Wm * 0.655):] = 0
    mw = [crop(left, b) for b in components(left)][:3]
    lying = rgba.copy(); lying[:, :int(Wm * 0.70)] = 0; lying[:int(Hm * 0.55)] = 0
    lie = crop(lying, (0, 0, Wm, Hm))
    mw = legrig.walk_cycle(mw[0], mw[2])
    for n in range(3):                       # engine: 78-80 = walking right, 75-77 = walking left
        fit_id(78 + n, mw[n], kind='spr', rect=union(range(78, 81)))
        fit_id(75 + n, mirror(mw[n]), kind='spr', rect=union(range(75, 78)))
    for i in range(69, 75):
        fit_id(i, lie, 'contain', 'bl', kind='spr')

    rgba, objs = sheet('frankie.jpg')
    fr = [crop(rgba, b) for b in objs]
    fwalk = legrig.walk_cycle(fr[0], fr[1])  # engine: 132-134 = walking right, 135-137 = left
    for n in range(3):
        fit_id(132 + n, fwalk[n], kind='spr', rect=union(range(132, 135)))
        fit_id(135 + n, mirror(fwalk[n]), kind='spr', rect=union(range(135, 138)))
    fit_id(138, fclimb, kind='spr'); fit_id(139, mirror(fclimb), kind='spr')
    fit_id(140, fclimb, kind='spr'); fit_id(141, mirror(fclimb), kind='spr')
    fit_id(142, fr[-1], kind='spr'); fit_id(143, fr[0], kind='spr')

    # --- tile pieces redrawn from the original shapes -------------------------------------------
    for i in (27, 28, 29):                                    # walkways: stone slabs (room colour)
        put_gfx(i, walkway_piece(gd.decode(i), seed=11))
    for i in (40, 41, 43):                                    # ladders: wood
        put_gfx(i, ladder_piece(gd.decode(i), seed=i))
    put_gfx(44, ladder_piece(gd.decode(44), seed=44, walkway=True))   # ladder through a walkway
    put_gfx(36, pole_piece(8, 8, 2, 4), 'gfx')                # sliding pole: seamless cylinder
    # where a pole goes through a walkway the game erases this mask (37): draw it as an opening
    save(hole_image(gd.decode(37), extra_pole=(10, 12)), os.path.join(args.out, 'buco_37.png'))
    for i in (39, 52, 50, 112, 121, 110):                     # small bars
        if (('gfx', i) in made) or gd.info(i)[1] == 0: continue
        put_gfx(i, reskin(gd.decode(i), 'metal', seed=i), 'spr' if gd.is_sprite(i) else 'gfx')
    for i in (125, 126, 127, 128, 129, 130, 131):             # conveyor belt and controls
        put_gfx(i, reskin(gd.decode(i), 'metal', neutral=(15,), seed=i))
    for i in (62, 66, 67):                                    # small machine parts
        put_gfx(i, reskin(gd.decode(i), 'metal', neutral=(15,), seed=i), 'spr' if gd.is_sprite(i) else 'gfx')
    # teleport destination marker: one colour (bit pair 1, set by the game) -> neutral glass orb
    x0, y0, x1, y1 = gd.bbox(114); bw, bh = gd.box(114)
    H, W = bh * SC, bw * SC
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    cx, cy = (x0 + x1) / 2 * SC, (y0 + y1) / 2 * SC
    R = min(x1 - x0, y1 - y0) / 2 * SC
    d = np.hypot(xx - cx, yy - cy) / R
    orb = np.zeros((H, W, 4), np.float32)
    a = np.clip((1 - d) * R * 0.7, 0, 1)
    rim = np.clip((d - 0.78) * R * 0.7, 0, 1)                 # brass ring
    lx, ly = (xx - cx) / R + 0.35, (yy - cy) / R + 0.4
    glass = np.clip(0.55 + 0.6 * (1 - d) - 0.25 * np.hypot(lx, ly), 0.25, 1.1)
    spec = np.exp(-(((xx - cx) / R + 0.3) ** 2 + ((yy - cy) / R + 0.35) ** 2) / 0.02)
    g = np.clip(glass * 215 + spec * 60, 0, 255)
    brass = np.array([200, 150, 60], np.float32) * (0.75 + 0.35 * (-(yy - cy) / R))[..., None]
    orb[..., :3] = g[..., None] * (1 - rim[..., None]) + np.clip(brass, 0, 255) * rim[..., None]
    orb[..., 3] = a * 255
    put_gfx(114, orb.clip(0, 255).astype(np.uint8))
    # electric / energy effects
    for i in (57, 58, 59, 60):                                # lightning machine bolts (random frames)
        put_gfx(i, lightning(gd, i, seed=i * 7), 'spr')
    for i in (53, 61):                                        # force field (two alternating frames)
        put_gfx(i, forcefield(gd, i, seed=i * 3), 'spr')
    put_gfx(108, reskin(gd.decode(108), 'solid', seed=108, glow=(255, 80, 60), smooth=0.25), 'spr')

    # --- fonts for the texts of the game (Google Fonts, SIL OFL) --------------------------
    import shutil
    os.makedirs(os.path.join(args.out, 'font'), exist_ok=True)
    for fn in ('Cinzel-Bold.ttf', 'JosefinSans-SemiBold.ttf', 'OFL-Cinzel.txt', 'OFL-josefinsans.txt'):
        shutil.copy(os.path.join(HERE, 'font', fn), os.path.join(args.out, 'font', fn))

    # --- scene objects with a state (props.py; positions in the "oggetto" lines below) ----
    for st in range(8):
        save(props.trapdoor(st, SC), os.path.join(args.out, f'botola_{st}.png'))
    for st in (0, 1):
        save(props.trapdoor_control(st, SC), os.path.join(args.out, f'comando_botola_{st}.png'))
        save(props.knife_switch(st, SC), os.path.join(args.out, f'leva_fulmini_{st}.png'))
        save(props.doorbell(st, SC), os.path.join(args.out, f'campanello_{st}.png'))
    for st in range(9):
        save(props.forcefield_timer(st, SC), os.path.join(args.out, f'timer_campo_{st}.png'))
    for st in range(3):
        save(props.raygun_control(st, SC), os.path.join(args.out, f'comando_cannone_{st}.png'))
        save(props.conveyor_control(st, SC), os.path.join(args.out, f'comando_nastro_{st}.png'))
    for st in (0, 1):
        save(props.emitter(st, SC), os.path.join(args.out, f'emettitore_{st}.png'))
        save(props.tomb(st, SC), os.path.join(args.out, f'tomba_{st}.png'))
    # images replaced by procedural pieces with the same box
    for k in range(4):
        put_gfx(126 + k, props.belt_frame(k, SC))
    put_gfx(95, props.rack_tile(False, SC)); put_gfx(96, props.rack_tile(True, SC))
    # the original images of these objects are replaced by the objects: empty textures,
    # empty holes (the trapdoor masks no longer break the HD walkway)
    for i in (9, 54, 55, 56, 62, 63, 64, 66, 67, 109, 110, 115, 116, 117, 118, 119, 120, 121, 122, 130, 131):
        bw, bh = gd.box(i)
        put_gfx(i, np.zeros((bh * SC, bw * SC, 4), np.float32))
    for i in (66, 115, 116, 117, 118, 119, 120, 123):
        bw, bh = gd.box(i)
        save(np.zeros((bh * SC, bw * SC, 4), np.float32), os.path.join(args.out, f'buco_{i}.png'))

    # --- configuration ----------------------------------------------------------------
    tints = ['tinta gfx 8 2      # porta aperta: colore della stanza di destinazione',
             'tinta gfx 88 2     # serratura: colore della chiave',
             'luce gfx 111 1 1 1 # oblo\' del teletrasporto: colore vivo della cella (+1,+1)',
             'tinta gfx 114 1    # destinazione del teletrasporto']
    for i in (27, 28, 29, 44):
        tints.append(f'tinta gfx {i} 2')
    for i in list(range(0, 6)) + list(range(30, 36)) + [38] + list(range(46, 50)) + list(range(151, 155)):
        tints.append(f'tinta spr {i} 0   # giocatore: colore del giocatore 1/2')
    with open(os.path.join(args.out, 'hd.txt'), 'w') as f:
        f.write('# The Castles of Dr. Creep - grafica HD\n'
                '# scala N             : risoluzione interna (pixel originali x N), 2..8\n'
                '# sfondo_luminosita F : luminosita\' dello sfondo delle stanze (0..1)\n'
                '# tinta gfx|spr ID S  : colora le parti grigio neutro dell\'immagine ID con il colore\n'
                '#                       assegnato dal gioco (S=1,2,3 coppia di bit C64; 0 = colore sprite)\n'
                '# luce gfx ID S DX DY  : disegna gfx_ID_luce.png sopra l\'immagine ID, colorata con il colore\n'
                '#                       ATTUALE della cella (DX,DY) relativa all\'immagine (coppia di bit S)\n'
                '# oggetto TIPO W H DX DY : oggetto con stato (TIPO_STATO.png), riquadro WxH spostato di DX,DY\n'
                '# davanti gfx ID      : immagine che resta davanti agli sprite "dietro lo sfondo"\n'
                '# font_titoli / font_testo FILE, testo_minuscolo 0|1 : testi del gioco\n'
                'scala 4\nsfondo_luminosita 0.75\n'
                'font_titoli font/Cinzel-Bold.ttf\nfont_testo font/JosefinSans-SemiBold.ttf\ntesto_minuscolo 1\n\n'
                'oggetto botola 32 32 -4 -4\n'
                'oggetto comando_botola 12 26 -2 -2\n'
                'oggetto leva_fulmini 24 28 0 -8\n'
                'oggetto campanello 24 22 0 -2\n'
                'oggetto timer_campo 24 22 0 0\n'
                'oggetto comando_cannone 16 24 0 0\n'
                'oggetto comando_nastro 24 12 0 0\n'
                'oggetto emettitore 20 12 -2 -6\n'
                'oggetto tomba 44 28 -2 -4\n\n' + '\n'.join(tints) + '\n')

    print(f'{len(made)} immagini HD create in {args.out}')

    if args.preview:
        cells = sorted(made.items(), key=lambda kv: (kv[0][0], kv[0][1]))
        th = 120
        thumbs = []
        for (k, i), img in cells:
            s = th / max(img.shape[0], 1)
            if img.shape[1] * s > 220: s = 220 / img.shape[1]
            t = resize(img, img.shape[1] * s, img.shape[0] * s)
            thumbs.append(((k, i), t))
        W = 1600; x = y = 0; rowh = 0; pos = []
        for key, t in thumbs:
            w, h = t.shape[1] + 12, t.shape[0] + 20
            if x + w > W: x = 0; y += rowh; rowh = 0
            pos.append((key, t, x, y)); x += w; rowh = max(rowh, h)
        sheet_img = Image.new('RGB', (W, y + rowh), (58, 52, 70))
        from PIL import ImageDraw
        d = ImageDraw.Draw(sheet_img)
        for (k, i), t, x, y in pos:
            sheet_img.paste(Image.fromarray(t.astype(np.uint8), 'RGBA'), (x, y + 16), Image.fromarray(t.astype(np.uint8), 'RGBA'))
            d.text((x, y + 2), f'{k} {i}', fill=(255, 255, 0))
        sheet_img.save(args.preview)

if __name__ == '__main__':
    main()
