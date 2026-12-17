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
import controls
import tomb
import teleport
import plasma
import deaths

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sorgenti_ai')
LAMP_RGB = [(40, 40, 44), (255, 255, 255), (255, 60, 44), (60, 230, 255), (214, 84, 255), (70, 255, 90),
            (70, 110, 255), (255, 236, 60), (255, 146, 32), (200, 120, 50), (255, 140, 150), (130, 130, 140),
            (180, 180, 190), (170, 255, 150), (140, 170, 255), (222, 222, 232)]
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

def largest_part(img):
    """Only the largest connected figure of a cut (drops loose props next to it)."""
    a = ndimage.binary_dilation(img[..., 3] > 40, iterations=2)
    lab, n = ndimage.label(a)
    if n > 1:
        sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
        img = img.copy(); img[lab != 1 + int(np.argmax(sizes))] = 0
    ys, xs = np.nonzero(img[..., 3] > 8)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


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
    """Marks the 'passing' frame of a walk cycle: fit_id raises it by one original pixel
    (n pixels: the hop of the cheering player)."""
    def __init__(self, img, n=1): self.img, self.n = img, n
    def __getitem__(self, k): return self.img[k]

def rotate90(img, k=1):
    return np.rot90(img, k).copy()

def tint(img, c64, min_lum=0.25):
    """Bake the same tint the engine applies at runtime (for objects with a fixed colour)."""
    out = img.copy()
    t = PAL[c64] / 255.0
    tl = 0.3 * t[0] + 0.59 * t[1] + 0.11 * t[2]
    if tl < min_lum: t = t + (min_lum - tl)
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

def forcefield(gd, i, seed, frame=None, part=None):
    """Force field (sprites 53 and 61, alternating every game tick): a flickering sheet of
    energy in the vertical plane that crosses the walkway in depth. In the oblique projection
    of the rooms (depth up and to the right, 1:1) the sheet is a parallelogram: vertical front
    and back edges 6 px apart (the walkway depth) and top / bottom edges at 45 degrees. Its
    middle line runs from the emitter nozzle (props.emitter: x 6, y 6 below the sprite top)
    to the lens of the receiver on the walkway below (props.field_base), so it stands on the
    walkway through the receiver. Inside: faint vertical streaks, bright diagonal bands
    (parallel to the top and bottom edges) that move down from one frame to the other,
    glowing edges and sparks. Frame 61 shifts the bands and the streaks and changes the
    brightness, so the two alternating frames flicker. Above the nozzle level the sheet fades
    into the emitter slot. The texture is wider than the original sprite (12 px instead of 8):
    the engine draws sprites on their full hardware surface."""
    W, H = 12 * SC, 28 * SC
    x_c, depth = 6.0, 6.0
    y_top = 3.1                                            # (0.59.1) under the raised emitter
    y_end = props.FIELD_BASE_DY + props.FIELD_LAND[1] - props.FIELD_LENS_H - 2
    # frame (0..7): the time-driven animation of the renderer (spr_campo_fN): the bands move down
    # by an eighth of their spacing per frame, streaks and sparks change
    ph = (0.0 if i == 53 else 0.5) if frame is None else frame / 8.0
    rng = np.random.default_rng(seed if frame is None else 1000 + frame * 17)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + 0.5) / SC; y = (yy + 0.5) / SC
    u = (x - (x_c - depth / 2)) / depth                    # 0 front edge .. 1 back edge
    yt = y_top + depth / 2 - u * depth                     # top edge at this depth
    yb = y_end + depth / 2 - u * depth                     # bottom edge
    v = (y - yt) / (yb - yt)                               # 0 top .. 1 bottom
    inside = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
    # soft coverage of the parallelogram (anti-aliased in engine px)
    du = np.minimum(u, 1 - u) * depth
    dv = np.minimum(v, 1 - v) * (yb - yt)
    cov = np.clip(np.minimum(du, dv) * SC / 1.2 + 0.5, 0, 1) * ((u > -0.2) & (u < 1.2))
    # the top of the sheet is hidden by the emitter bar (props.emitter, box = sprite + (4, 5)):
    # the field comes out of its underside, below its bottom edges
    ex0, ex1, ey0, ey1 = props.EMIT_FRONT
    bx, by = x + 4.0, y + 5.0
    bottom = np.where(bx <= ex1, ey1, ey1 - (bx - ex1))       # lower outline of the bar
    hidden = (bx >= ex0) & (bx <= ex1 + props.EMIT_DEPTH) & (by < bottom)
    cov *= np.clip((by - bottom) * SC / 1.0 + 0.5, 0, 1) * hidden + (~hidden)
    L = yb - yt
    # faint body with vertical streaks (they flicker)
    cols = rng.random(64)
    k = np.clip((u * 40 + ph * 13).astype(np.int32) % 64, 0, 63)
    streak = 0.55 + 0.45 * cols[k] * (0.6 + 0.4 * np.sin(v * 9 + cols[(k + 7) % 64] * 6 + ph * 5))
    body = 0.26 * streak
    # diagonal bands, parallel to the top and bottom edges: moving down between frames
    t = v * L                                              # engine px down the sheet
    band = (t / 5.0 + ph) % 1.0
    band = np.exp(-((band - 0.5) / 0.06) ** 2) * 0.9
    # bright edges: front and back strongest, top and bottom thinner
    e_side = np.exp(-(du / 0.35) ** 2)
    e_cap = np.exp(-(dv / 0.3) ** 2) * 0.7
    edge = np.maximum(e_side * (0.85 + 0.15 * np.sin(t * 2.3 + ph * 9)), e_cap)
    inten = np.clip(body + band + edge, 0, 1.4) * cov
    # sparks: short horizontal ticks off the front and back edges
    spark = np.zeros_like(inten)
    for _ in range(14):
        side = rng.integers(0, 2)
        vv = rng.uniform(0.05, 0.95)
        ex = (x_c - depth / 2) + side * depth
        ey = y_top + depth / 2 - side * depth + vv * L
        ln = rng.uniform(0.6, 1.6)
        dx = (x - ex) * (1 if side else -1)
        spark += np.exp(-((y - ey) / 0.12) ** 2) * ((dx > 0) & (dx < ln)) * (1 - dx / ln) * rng.uniform(0.5, 1)
    inten = inten + spark * 0.9
    flick = (1.0 if i == 53 else 0.82) if frame is None else (1.0, 0.86, 0.95, 0.78, 1.0, 0.9, 0.82, 0.97)[frame]
    inten *= flick
    glow = ndimage.gaussian_filter(inten, SC * 0.9)
    core = np.array((225, 255, 250), np.float32); halo = np.array((40, 235, 200), np.float32)
    kk = np.clip((inten - 0.5) * 1.6, 0, 1)[..., None]
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = core * kk + halo * (1 - kk)
    out[..., 3] = np.clip(np.maximum(inten, glow * 0.8), 0, 1) * 235
    fx = np.clip(np.minimum(xx, W - 1 - xx) / (SC * 0.8), 0, 1)
    out[..., 3] *= fx
    if part:
        # (0.54.0) the figures walk in the middle of the walkway depth: the front half of the
        # sheet (u < 0.5, with its glow) is drawn in front of them, the back half behind
        wf = np.clip((0.5 - u) * depth * SC / 1.0 + 0.5, 0, 1)
        out[..., 3] *= wf if part == 'davanti' else 1 - wf
    return out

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

    def put_gfx(i, img, kind='gfx', suffix=''):
        if not suffix:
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
        save(img, os.path.join(args.out, f'{kind}_{i}{suffix}.png'))

    def fit_id(i, obj, mode='contain', anchor='bc', kind=None, rect=None, suffix=''):
        kind = kind or ('spr' if gd.is_sprite(i) else 'gfx')
        box = gd.box(i)
        r = rect or gd.bbox(i)
        lift = isinstance(obj, bob)
        img = place(obj.img if lift else obj, box, r, mode, anchor)
        if lift:                                 # one original pixel higher (or obj.n)
            d = SC * obj.n
            img = np.concatenate([img[d:], np.zeros((d,) + img.shape[1:], img.dtype)], 0)
        put_gfx(i, img, kind, suffix)

    def union(ids):
        """Common box for the frames of one animation, so the figure keeps the same size."""
        bb = [gd.bbox(i) for i in ids]
        return (min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb))

    def sheet(name, merge=12):
        rgba = key_magenta(load_rgb(name))
        return rgba, components(rgba, merge)

    # --- backdrop and title ---------------------------------------------------
    # title/menu wall: one painting with room-scale bricks and single details, toned down
    import screens
    bd = screens.horror_wall(320 * SC // 2, 200 * SC // 2)
    bd.save(os.path.join(args.out, 'backdrop.png'))
    tt = Image.open(os.path.join(SRC, 'title.jpg')).convert('RGB')
    w, h = tt.size; cw = int(h * 1.6)
    tt.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((320 * SC // 2, 200 * SC // 2), Image.LANCZOS) \
      .save(os.path.join(args.out, 'title.png'))

    import screens                       # intro title background with the new logo
    screens.title_intro(os.path.join(args.out, 'titolo_intro.png'), 320 * SC // 2, 200 * SC // 2)
    screens.title_logo(os.path.join(args.out, 'titolo_logo.png'), SC / 2)
    screens.title_full(os.path.join(args.out, 'titolo_schermo.png'), 366 * SC // 2, 272 * SC // 2)
    screens.map_background(os.path.join(args.out, 'mappa_sfondo.png'), 366 * SC // 2, 272 * SC // 2)
    screens.escape_backdrop(os.path.join(args.out, 'fuga_sfondo.png'), 366 * SC // 2, 272 * SC // 2)
    # crossroads castle selection (0.75.0): background, carved boards and their lit versions
    import bivio
    bivio.build(args.out, 366 * SC // 2, 272 * SC // 2)
    screens.menu_backgrounds(os.path.join(args.out, 'menu_sfondo.png'), os.path.join(args.out, 'crediti_sfondo.png'),
                             366 * SC // 2, 272 * SC // 2)
    # (0.60.0) the photo of Ed Hobbs in the credits' dedication was removed in 0.64.0 (user):
    # screens.memorial_photo is kept but no longer called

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
    # doors.py: the door becomes a layered object (tunnel lit by the next room, rising gate) and
    # the walking figures seen from behind / from the front; the original gate and opening images
    # are left empty (the object draws them)
    import doors, players
    frame_hd = np.asarray(Image.open(os.path.join(args.out, 'gfx_6.png')).convert('RGBA'), np.float32)
    door_lines = doors.build(args.out, SC, save, frame_hd, made[('gfx', 7)], gd.decode(150),
                             players.door_figures(SRC), mirror)
    import exitdoor                                   # castle exit: the arch with warm lanterns
    put_gfx(150, exitdoor.exit_frame(frame_hd, SC))
    for i in (7, 8):
        bw, bh = gd.box(i)
        put_gfx(i, np.zeros((bh * SC, bw * SC, 4), np.float32))
    rgba, objs = sheet('doorbell2.png')
    fit_id(9, crop(rgba, objs[0]), 'contain', 'c', rect=(0, 0) + gd.box(9))

    # --- lightning machine ---------------------------------------------------------
    rgba, objs = sheet('lightning.jpg')
    fit_id(51, crop(rgba, objs[0]), 'fill')
    fit_id(54, crop(rgba, objs[-1]), 'fill')

    # --- teleport: layered objects (teleport.py, "strato" lines in hd.txt) ---------------
    teleport_lines = teleport.build(args.out, SC, save)
    teleport_lines += [''] + plasma.build(args.out, SC, save)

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
        # (0.57.1, TODO 9) dark tints (brown, dark blue) lifted and a small margin; (0.59.1,
        # user) no glow: two versions with a light or a dark outline, which the renderer uses
        # only where the key does not stand out from the wall behind it
        m = int(max(k.shape[:2]) * 0.05)
        k = np.pad(tint(k, col, 0.40), ((m, m), (m, m), (0, 0)))
        fit_id(i, k, 'contain', 'c')
        put_gfx(i, props.key_rim(made[('gfx', i)], True, SC), suffix='_bordo_chiaro')
        put_gfx(i, props.key_rim(made[('gfx', i)], False, SC), suffix='_bordo_scuro')
    # (0.46.0) castle map arrow (sprites 18-21: up, right, down, left), drawn by code in place of the blocky C64 pixels
    for i, dr in zip((18, 19, 20, 21), ('up', 'right', 'down', 'left')):
        # (0.59.1, user) one colour per player: warm gold for player 1, ice blue for player 2
        put_gfx(i, props.map_arrow(dr, SC, (255, 246, 190), (255, 180, 60)), 'spr')
        put_gfx(i, props.map_arrow(dr, SC, (200, 246, 255), (60, 190, 255)), 'spr', '_p2')
    # (0.25.2) lock: a domed boss in the key colour with a brass keyhole (props.lock_boss);
    # the AI lock (sorgenti_ai/lock.jpg) looked like a safe opening the door next to it
    put_gfx(88, props.lock_boss(SC, *gd.box(88)))

    # --- ray gun ---------------------------------------------------------------------
    rgba, objs = sheet('raygun.jpg')
    gun, rail, ctrl = [crop(rgba, b) for b in objs[:3]]
    # gun on a carriage whose gears mesh with the rack: the four frames of the original
    # (chosen by gun_y & 3: 100, 97, 98, 99) turn the gears one pixel of travel each
    import gears
    # (0.38.0) barrel on the laser row, clamp band holding the gun on the carriage plate
    gun_layer, body = gears.place_gun_aligned(gun, resize, SC)
    mount, wires = gears.gun_mount(body, SC), gears.gun_wires(body, SC)
    for j in range(4):
        frame = gears.gun_frame((j + 1) & 3, gun_layer, SC, mount, wires)
        put_gfx(97 + j, frame)
        put_gfx(101 + j, mirror(frame))
    for k in range(4):                   # main gear over the rack, moved by the game with the gun
        g = gears.gear_object(k, SC)
        save(g, os.path.join(args.out, f'ingranaggio_cannone_{k}.png'))
        save(mirror(g), os.path.join(args.out, f'ingranaggio_cannone_s_{k}.png'))
    fit_id(109, rail, 'fill')
    h2 = ctrl.shape[0] // 2
    fit_id(95, ctrl[:h2], 'fill'); fit_id(96, ctrl[h2:], 'fill')

    # --- Frankenstein coffins, ankh, timer, trapdoor switch ------------------------------
    # Frankenstein's coffin (0.20.0): the "bara" object (coffin.py), drawn behind Frankenstein
    # with its sill and one rim in front; the original images 144/145 draw nothing
    import coffin
    # (0.49.0) the AI coffin (coffin.coffin_ai): empty, with the monster asleep (state + 2,
    # set by the renderer while sprite 143 is in it) and his eyes opening now and then
    for st, nm in ((0, 'dx'), (1, 'sx')):
        lay = coffin.coffin_ai(SRC, st, SC)
        for k, img in lay.items():
            save(img, os.path.join(args.out, f'bara_{nm}_{k}.png'))
        teleport_lines += [f'strato bara {nm}_vuota normale 0 1 1 dietro {st}',
                           f'strato bara {nm}_pieno normale 0 1 1 dietro {st + 2}',
                           f'strato bara {nm}_occhi normale 0 1 1 dietro {st + 2} occhi']
    rgba, objs = sheet('ankh_timer.jpg')
    ankh, timer, lever = [crop(rgba, b) for b in objs[:3]]
    fit_id(68, ankh, 'contain', 'bc')
    put_gfx(68, props.ankh_inlay(made[('gfx', 68)], SC, *gd.box(68)))   # (0.67.6) inlaid in the wall stone, no plaque
    fit_id(63, timer, 'fill')
    fit_id(122, lever, 'contain', 'c')

    # --- characters --------------------------------------------------------------------
    # (0.34.0) both players from the SpriteCook sheets (players.py): player 1 the explorer,
    # player 2 the red-haired woman, written as NAME_p2.png (the renderer uses them when the
    # sprite has player 2's colour). (0.49.0) The skeleton, charred and mummy-wrapped death
    # figures too, one sheet per player (death_extra_p1/p2_hd.png): the woman no longer turns
    # into the man's skeleton
    import players
    ur, ul = union(range(3, 6)), union(range(0, 3))
    death_lines = None
    for suf in ('', '_p2'):
        pf = players.figures(SRC, suf, mirror)
        walk, pclimb, cheer = pf['walk'], pf['climb'], pf['cheer']
        for n in range(3):                       # engine: 3-5 = walking right, 0-2 = walking left
            fit_id(n + 3, walk[n], kind='spr', rect=ur, suffix=suf)
            fit_id(n, mirror(walk[n]), kind='spr', rect=ul, suffix=suf)
        # (0.49.0) 8-pose walk for the HD glide (spr_3_cN / spr_0_cN), picked by position
        # (0.59.1) a real 4-pose walk from SpriteCook (sorgenti_ai/player_walk_hd.png,
        # player2_walk_hd.png: stride, passing, other stride, other passing), with half-closed
        # in-betweens as for Frankenstein. The old cycle was made of the sheet's two strides,
        # which are the same pose: six of the eight poses were one wide stance, the figure
        # seemed to slide on one frame (user, 13/12/2026)
        wsheet = players.load(os.path.join(SRC, 'player_walk_hd.png' if not suf else 'player2_walk_hd.png'))
        c1, p2, c3, p4 = [players._cut(wsheet, b) for b in
                          sorted(players._parts(wsheet), key=lambda b: b[0])[:4]]
        def closed_p(f, px):
            return legrig.narrow_stride(f, px * f.shape[0] / 20.0)
        cyc = players._on_canvas([closed_p(c1, 7.0), closed_p(c1, 2.5), p2, closed_p(c3, 2.5),
                                  closed_p(c3, 7.0), closed_p(c3, 2.5), p4, closed_p(c1, 2.5)])
        # the same figure height as the game's walking frames (walk[0] on its canvas)
        hk = (walk[0][..., 3] > 128).any(1).sum() / max((c[..., 3] > 128).any(1).sum() for c in cyc)
        cyc = [resize(c, c.shape[1] * hk, c.shape[0] * hk) for c in cyc]
        Hc = walk[0].shape[0]
        cyc = [np.pad(c, ((Hc - c.shape[0], 0), (0, 0), (0, 0))) if c.shape[0] < Hc else c[-Hc:]
               for c in cyc]
        for k, f in enumerate(cyc):
            fit_id(3, f, kind='spr', rect=ur, suffix=f'_c{k}{suf}')
            fit_id(0, mirror(f), kind='spr', rect=ul, suffix=f'_c{k}{suf}')
        # climbing and cheering at the walk's scale (each pose fitted to its own box came out
        # bigger or smaller than the walking figure)
        kw = min((ur[3] - ur[1]) / walk[0].shape[0], (ur[2] - ur[0]) / walk[0].shape[1])
        def at_walk_scale(i, img):
            x0, y0, x1, y1 = gd.bbox(i)
            return (x0, max(0, y1 - img.shape[0] * kw), x1, y1)
        cr = at_walk_scale(46, pclimb[0])
        for i, img in ((38, pclimb[0]), (46, pclimb[0]), (47, pclimb[1]), (48, mirror(pclimb[0])), (49, mirror(pclimb[1]))):
            fit_id(i, img, kind='spr', rect=cr, suffix=suf)    # 38: sliding down a pole, hands up
        # cheering (escape screen, 151-154 in a loop): a little hop of joy, 0-1-2-1 pixels up
        # (it used to swap the pose with its mirror image, which jumped sideways and flickered)
        crect = at_walk_scale(151, cheer)
        for n, i in enumerate(range(151, 155)):
            lift = (0, 1, 2, 1)[n]
            fit_id(i, bob(cheer, lift) if lift else cheer, kind='spr', rect=crect, suffix=suf)
        for i in range(30, 36):                  # teleport / death shrink: the passing pose
            fit_id(i, walk[1], kind='spr', suffix=suf)
        # player deaths (deaths.py)
        ex = players.sheet_figures(os.path.join(SRC, f'death_extra_{"p2" if suf else "p1"}_hd.png'))[0]
        lines = deaths.build(args.out, SC, save, {
            'stand': players.trim(walk[1]), 'electro': pf['electro'], 'skeleton': ex[0],
            'fall': pf['fall'], 'lying': pf['ko'], 'charred': ex[1], 'mummy': ex[2],
            'ko': pf['ko'], 'electro_h': pf['electro_h'], 'ko_len': pf['ko_len'],
            # (0.50.0) Frankenstein's bear hug: grab, lift, limp (SpriteCook sheet per player)
            'hug': players.grid_figures(os.path.join(SRC, f'frankie_abbraccio_{"p2" if suf else "p1"}_hd.png'), [3])[0],
            # (0.63.0) the mummy winding its bandage round the player (4 poses per player)
            'wrap': deaths.wrap_poses(os.path.join(SRC, f'mummia_avvolge_{"p2" if suf else "p1"}.png'))},
            suffix=suf)
        death_lines = death_lines or lines
    # (0.64.0) monster deaths by lightning and laser (deaths.build_monster)
    for mname, sheet, stand in (('mummia', 'morte_mummia_mostro.png', players.sheet_figures(os.path.join(SRC, 'mummy_hd.png'))[0][3]),
                                ('frankie', 'morte_frankie_mostro.png', players.sheet_figures(os.path.join(SRC, 'frankie_hd.png'))[1][-1])):
        mf = players.sheet_figures(os.path.join(SRC, sheet))[0]
        death_lines += deaths.build_monster(args.out, SC, save, mname, mf, stand)
    teleport_lines += [''] + death_lines + door_lines
    # force field receiver: ring set into the walkway (behind the sprites), light where the beam
    # lands (additive, in front, only while the field is on)
    teleport_lines += ['', 'strato base_campo dietro_0 normale 0 1 1 dietro 0',
                       'strato base_campo dietro_1 normale 0 1 1 dietro 1',
                       # (0.54.0) the front half of the ring, over the feet of a figure on it
                       'strato base_campo davanti_0 normale 0 1 1 davanti 0',
                       'strato base_campo davanti_1 normale 0 1 1 davanti 1',
                       'strato base_campo luce additivo 0 4 14 davanti 1']

    # mummy (0.17.0): a real 3-pose walk cycle (stride, passing with the knee up, other
    # stride, arms stretched forward) from sorgenti_ai/mummy_walk.jpg, and the lying mummy
    # sliding out of its tomb from sorgenti_ai/mummy_lying.jpg
    # (0.49.0) new shaded SpriteCook sheet (sorgenti_ai/mummy_hd.png): four real walk poses
    # (stride, passing, other stride, passing) and the mummy lying on its back
    def keep_main(img):
        # only the main figure: the boxes also catch the hands of the neighbouring figures
        a = img[..., 3] > 40
        lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=5))
        if n > 1:
            sizes = ndimage.sum(a, lab, range(1, n + 1))
            img = img.copy(); img[lab != 1 + int(np.argmax(sizes))] = 0
        ys, xs = np.nonzero(img[..., 3] > 0)
        return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

    mrows = players.sheet_figures(os.path.join(SRC, 'mummy_hd.png'))
    ms1, mp1, ms2, mp2 = mrows[0]
    # (0.20.0) the mummy moves 2 pixels per frame: close its strides (the feet slid)
    def close_mummy(f):
        for _ in range(2):                   # the rig converges in two passes on these poses
            f = legrig.narrow_stride(f, 4.0 * f.shape[0] / 20.0, hip_frac=0.6)
        return f
    def half_mummy(f):
        for _ in range(2):
            f = legrig.narrow_stride(f, 2.0 * f.shape[0] / 20.0, hip_frac=0.6)
        return f
    # 8-pose cycle: stride, closing, passing (drawn), opening, other stride, ... The renderer
    # picks the pose by the distance walked (spr_ID_cN)
    mw = [close_mummy(ms1), half_mummy(ms1), mp1, half_mummy(ms2),
          close_mummy(ms2), half_mummy(ms2), mp2, half_mummy(ms1)]

    def head_x(img):
        a = img[..., 3] > 128
        ys = np.nonzero(a.any(1))[0]
        band = a[ys[0]:ys[0] + max(2, (ys[-1] - ys[0]) // 7)]
        return np.nonzero(band.any(0))[0].mean()

    # one canvas, the frames aligned on the head (the outstretched arms do not shift the body)
    hx = [head_x(f) for f in mw]
    HX = max(hx); WR = max(f.shape[1] - h for f, h in zip(mw, hx)); HM = max(f.shape[0] for f in mw)
    cyc = []
    for f, h in zip(mw, hx):
        c = np.zeros((HM, int(HX + WR) + 2, 4), np.float32)
        x = int(round(HX - h)); c[HM - f.shape[0]:, x:x + f.shape[1]] = f
        cyc.append(c)

    def put_walker(i, img, head_at, hx_img, height=20.0, suffix='', lift=0, wide=1.0, feet=20):
        """Figure height `height` engine px, feet on row 20, head column at `head_at`, on the
        full 24-pixel sprite surface (the 16-pixel boxes of the left frames cut the arms).
        `lift`: extra rows on top, for figures taller than the sprite (renderer: spr_ID_alto).
        `wide`: horizontal stretch around the head column (figures drawn too narrow)."""
        s = height * SC / img.shape[0]
        o = resize(img, img.shape[1] * s * wide, img.shape[0] * s)
        s *= wide
        canvas = np.zeros(((21 + lift) * SC, 24 * SC, 4), np.float32)
        x = int(round(head_at * SC - hx_img * s)); y = (feet + lift) * SC - o.shape[0]
        x0, x1 = max(0, x), min(canvas.shape[1], x + o.shape[1])
        canvas[y:y + o.shape[0], x0:x1] = o[:, x0 - x:x1 - x]
        put_gfx(i, canvas, 'spr', suffix)

    for n in range(8):                       # the cycle, picked by the renderer by position
        put_walker(78, cyc[n], 13.0, HX, suffix=f'_c{n}')
        put_walker(75, mirror(cyc[n]), 11.0, cyc[n].shape[1] - HX, suffix=f'_c{n}')
    cyc = [cyc[0], cyc[2], cyc[4]]           # the engine's 3 frames: stride, passing, stride
    for n in range(3):                       # engine: 78-80 = walking right, 75-77 = walking left
        put_walker(78 + n, cyc[n], 13.0, HX)
        put_walker(75 + n, mirror(cyc[n]), 11.0, cyc[n].shape[1] - HX)

    # coming out of the tomb (69-74): the original frames grow to the left by 4 pixels while
    # the sprite moves 4 pixels left, the right edge staying in the niche. The whole lying
    # mummy (head on the left) is drawn every time, cut where it is still inside the niche and
    # fading into its shadow there
    lie = mrows[1][0]                        # (0.49.0) from mummy_hd.png, head on the left
    L = 22.0                                 # length of the lying figure, engine px
    s = L * SC / lie.shape[1]
    lo = resize(lie, lie.shape[1] * s, lie.shape[0] * s)
    for i, vis in zip(range(69, 75), (8, 10, 14, 18, 22, 24)):
        canvas = np.zeros((21 * SC, 24 * SC, 4), np.float32)
        h = min(lo.shape[0], 21 * SC)
        canvas[6 * SC - h if h <= 6 * SC else 0:6 * SC if h <= 6 * SC else h, :min(lo.shape[1], 24 * SC)] = \
            lo[:h, :min(lo.shape[1], 24 * SC)]
        cut = vis * SC
        xs = np.arange(24 * SC, dtype=np.float32)
        fade = np.clip((cut - xs) / (2.5 * SC), 0, 1)                 # into the dark of the niche
        canvas[..., 3] *= fade[None, :]
        canvas[..., :3] *= (0.35 + 0.65 * fade)[None, :, None]
        put_gfx(i, canvas, 'spr')

    # (0.63.0) the mummy getting up (sorgenti_ai/mummia_alza.jpg, Magnific, from mummy_hd.png):
    # 1) sitting up, legs stretched to the right, 2) crouching on one knee, 3) half risen, all
    # facing right. Frames 73-74 of the slide out of the tomb become the mummy sitting up in
    # the niche and crouching on its ledge (spr_73_alto / spr_74_alto, 9 rows more on
    # top, as Frankenstein's tall images). (0.66.2) The renderer no longer follows the game's
    # steps for 72-74 (the figure hung in the air in front of the stone): from the first frame
    # of 72 it plays its own clocked sequence on the walkway, the lying mummy dropping from the
    # niche, then spr_73_alto (sitting), spr_74_alto (kneeling), spr_75/78_alza2, then the walk
    rs = key_magenta(load_rgb('mummia_alza.jpg'))
    (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = sorted(components(rs), key=lambda b: b[0])[:2]
    cs_ = (rs[ay0:ay1, ax0:ax1, 3] > 40).sum(0)
    w_ = ax1 - ax0
    split = ax0 + int(w_ * 0.5) + int(np.argmin(cs_[int(w_ * 0.5):int(w_ * 0.75)]))
    rise = [keep_main(crop(rs, (ax0, ay0, split, ay1))), keep_main(crop(rs, (split, ay0, ax1, ay1))),
            keep_main(crop(rs, (bx0, by0, bx1, by1)))]
    # the same bandage colours as the walking mummy (Magnific drew them warmer)
    ref = cyc[0]; ra = ref[..., 3] > 128
    for k, f in enumerate(rise):
        fa = f[..., 3] > 128
        g = f.copy()
        for c in range(3):
            m0, s0 = f[..., c][fa].mean(), f[..., c][fa].std() + 1e-3
            m1, s1 = ref[..., c][ra].mean(), ref[..., c][ra].std()
            g[..., c] = np.clip((f[..., c] - m0) * (s1 / s0) + m1, 0, 255)
        rise[k] = g
    # scale: the half-risen pose is about 3/4 of the standing height (20 px)
    rk = (20.0 * 0.76) / rise[2].shape[0]
    rh = [f.shape[0] * rk for f in rise]
    rhx = [head_x(f) for f in rise]
    # the niche's floor is on row 7 of these sprites (the lying mummy fills rows 0-6)
    put_walker(73, rise[0], 4.0, rhx[0], height=rh[0], suffix='_alto', lift=9, feet=7)
    put_walker(74, mirror(rise[1]), 6.0, rise[1].shape[1] - rhx[1], height=rh[1], suffix='_alto',
               lift=9, feet=7)
    for k in (1, 2):
        put_walker(78, rise[k], 13.0, rhx[k], height=rh[k], suffix=f'_alza{k}')
        put_walker(75, mirror(rise[k]), 11.0, rise[k].shape[1] - rhx[k], height=rh[k], suffix=f'_alza{k}')

    # Frankenstein (0.20.0): bulky green monster with a stiff, shuffling walk
    # (sorgenti_ai/frankie_*.jpg). The game moves him 2 pixels per frame with 3 frames per
    # cycle, so the strides are closed to a few pixels (legrig.narrow_stride): wide steps on
    # a slow sprite make the feet slide
    def fig(name, k=0):
        r = key_magenta(load_rgb(name))
        return keep_main(crop(r, sorted(components(r), key=lambda b: b[0])[k]))
    FH = 20.0                                # figure height, engine px (the whole sprite)
    def closed(img, px=4.0):
        return legrig.narrow_stride(img, px * img.shape[0] / FH)
    # (0.25.0) 8-pose cycle as for the mummy: the AI passing pose (a high kick) is replaced by
    # rig poses (legrig.gait8)
    # (0.49.0) new SpriteCook sheet (sorgenti_ai/frankie_hd.png): a huge, hunched, lopsided
    # brute (user, 12/12/2026); four real walk poses, two climbing poses and the pole from
    # behind, asleep from the front
    frows = players.grid_figures(os.path.join(SRC, 'frankie_hd.png'), [4, 4])
    fs1, fp1, fs2, fp2 = [resize(f, f.shape[1] * 600 / f.shape[0], 600) for f in frows[0]]
    # (0.49.1) real strides (about 6 px between the feet, the AI poses as drawn) and half-closed
    # in-betweens: the 2-4 px strides made him shuffle stiffly; the renderer now glides him
    # smoothly and spreads the cycle over 12 px, so the feet do not slide
    fw = [closed(fs1, 7.0), closed(fs1, 2.5), fp1, closed(fs2, 2.5),
          closed(fs2, 7.0), closed(fs2, 2.5), fp2, closed(fs1, 2.5)]
    fx = [head_x(f) for f in fw]
    FX = max(fx); FWR = max(f.shape[1] - h for f, h in zip(fw, fx)); FHM = max(f.shape[0] for f in fw)
    fcyc = []
    for f, h in zip(fw, fx):
        c = np.zeros((FHM, int(FX + FWR) + 2, 4), np.float32)
        x = int(round(FX - h)); c[FHM - f.shape[0]:, x:x + f.shape[1]] = f
        fcyc.append(c)
    for n in range(8):
        put_walker(132, fcyc[n], 9.0, FX, FH, suffix=f'_c{n}')
        put_walker(135, mirror(fcyc[n]), 12.0, fcyc[n].shape[1] - FX, FH, suffix=f'_c{n}')
    fcyc = [fcyc[0], fcyc[2], fcyc[4]]
    for n in range(3):                       # engine: 132-134 = walking right, 135-137 = left
        put_walker(132 + n, fcyc[n], 9.0, FX, FH)
        put_walker(135 + n, mirror(fcyc[n]), 12.0, fcyc[n].shape[1] - FX, FH)
    # 138: sliding down a pole (seen from behind, both hands up on it)
    pole = frows[1][2]
    put_walker(138, pole, 7.5, head_x(pole), FH)
    # 139-142: climbing a ladder, chosen by the height (two poses and their mirror images)
    ca, cb = frows[1][0], frows[1][1]
    # (0.53.1) the ladder poses are drawn narrower than his walk (user: a little wider) and were
    # placed by their top row, a raised hand, which cut the body at the sprite's left edge:
    # stretched by FWIDE and centred on their whole width (about 16 px, column 8.5: inside the
    # 24-pixel surface, as the original frames, columns 0-14)
    FWIDE = 1.15
    def body_x(img):
        c = np.nonzero((img[..., 3] > 128).any(0))[0]
        return (c[0] + c[-1] + 1) / 2.0
    for i, img in zip(range(139, 143), (ca, cb, mirror(ca), mirror(cb))):
        put_walker(i, img, 8.5, body_x(img), 20.0, wide=FWIDE)
    # (0.49.2) the same at the scale of his walk (the sheet draws all the poses at one scale):
    # upright with his arms up he is about 29 px tall and shrank when fitted into 20; these
    # taller images (9 more rows on top) are used by the renderer instead
    k_walk = FH / frows[0][0].shape[0]
    put_walker(138, pole, 7.5, head_x(pole), min(29.0, pole.shape[0] * k_walk), suffix='_alto', lift=9)
    for i, img in zip(range(139, 143), (ca, cb, mirror(ca), mirror(cb))):
        put_walker(i, img, 8.5, body_x(img), min(29.0, img.shape[0] * k_walk), suffix='_alto', lift=9,
                   wide=FWIDE)
    # 143: asleep, standing in his coffin (front view, eyes closed)
    # (0.49.0) drawn by the coffin itself (bara_*_pieno): the sprite is left empty
    put_gfx(143, np.zeros((21 * SC, 24 * SC, 4), np.float32), 'spr')

    # --- tile pieces redrawn from the original shapes -------------------------------------------
    # walkways (slabs.py, 0.31.0): 16 designs of a whole slab per material (the neutral stone
    # "pietra" is tinted with the room colour by the engine; the others: "materiale C NAME"),
    # picked per slab by the renderer and changed only on the oblique joints ("lastra" in hd.txt)
    import slabs, materials
    slab_lines, slab_base = slabs.build(lambda im, n: save(im, os.path.join(args.out, n + '.png')), SC,
                                        ['pietra'] + list(materials.MATERIALS.values()))
    put_gfx(28, slab_base['pietra'])
    material_lines = slab_lines + [f'materiale {c} {name}' for c, name in sorted(materials.MATERIALS.items())]
    # ladders and poles (climb.py): copper ladders in front of whole walkways, steel poles
    import climb
    for i in (40, 43):
        put_gfx(i, climb.ladder(gd.decode(i), SC))
    # a ladder crossing a walkway (41 at the bottom, 44 through it): the whole slab behind
    # (the same piece 28, tinted with the room colour), the ladder in front
    slab = made[('gfx', 28)]
    for i, base in ((41, slab[:gd.box(41)[1] * SC]), (44, np.concatenate([slab] * 3, axis=1))):
        lad = climb.ladder(gd.decode(i), SC)
        a = lad[..., 3:] / 255
        img = base.copy()
        img[..., :3] = lad[..., :3] * a + img[..., :3] * (1 - a)
        img[..., 3:] = np.maximum(img[..., 3:], lad[..., 3:])
        put_gfx(i, img)
        for c, name in materials.MATERIALS.items():          # the same on each material
            ms = slab_base[name]
            mb = ms[:gd.box(41)[1] * SC] if i == 41 else np.concatenate([ms] * 3, axis=1)
            mi = mb.copy()
            mi[..., :3] = lad[..., :3] * a + mi[..., :3] * (1 - a)
            mi[..., 3:] = np.maximum(mi[..., 3:], lad[..., 3:])
            save(mi, os.path.join(args.out, f'gfx_{i}_{name}.png'))
    put_gfx(36, climb.pole(8, 8, 2, 4, SC), 'gfx')
    # where a pole goes through a walkway the game erases this mask (37): slot with a collar
    save(climb.pole_slot(gd.decode(37), 10, 12, SC), os.path.join(args.out, 'buco_37.png'))
    # where a pole stands on a walkway (its bottom end) and its free top end (objects set by
    # obj_SlidingPole_Prepare)
    save(climb.pole_foot(gd.decode(37), 10, 12, SC), os.path.join(args.out, 'piede_palo_0.png'))
    save(climb.pole_cap(24, 8, 10, 12, SC), os.path.join(args.out, 'cima_palo_0.png'))
    # (0.57.1) top end of a ladder: the rails bend into a hoop (object set by obj_Ladder_Prepare)
    save(climb.ladder_hoop(SC), os.path.join(args.out, 'cima_scala_0.png'))
    # the erase masks around a ladder crossing a walkway (42, 45): the walkway stays whole
    for i in (42, 45):
        bw, bh = gd.box(i)
        save(np.zeros((bh * SC, bw * SC, 4), np.float32), os.path.join(args.out, f'buco_{i}.png'))
    for i in (39, 52, 50, 112, 121, 110):                     # small bars
        if (('gfx', i) in made) or gd.info(i)[1] == 0: continue
        put_gfx(i, reskin(gd.decode(i), 'metal', seed=i), 'spr' if gd.is_sprite(i) else 'gfx')
    for i in (125, 126, 127, 128, 129, 130, 131):             # conveyor belt and controls
        put_gfx(i, reskin(gd.decode(i), 'metal', neutral=(15,), seed=i))
    for i in (62, 66, 67):                                    # small machine parts
        put_gfx(i, reskin(gd.decode(i), 'metal', neutral=(15,), seed=i), 'spr' if gd.is_sprite(i) else 'gfx')
    # electric / energy effects
    for i in (57, 58, 59, 60):                                # lightning machine bolts (random frames)
        put_gfx(i, lightning(gd, i, seed=i * 7), 'spr')
    for i in (53, 61):                                        # force field (two alternating frames)
        put_gfx(i, forcefield(gd, i, seed=i * 3), 'spr')
    for k in range(8):                                        # flickering animation (renderer, by time)
        put_gfx(53, forcefield(gd, 53, 0, frame=k), 'spr', f'_f{k}')        # spr_53_fN (padded as the sprite)
        for part in ('dietro', 'davanti'):                    # (0.54.0) halves around the figures
            put_gfx(53, forcefield(gd, 53, 0, frame=k, part=part), 'spr', f'_f{k}_{part}')
    put_gfx(108, reskin(gd.decode(108), 'solid', seed=108, glow=(255, 80, 60), smooth=0.25), 'spr')

    # --- fonts for the texts of the game (Google Fonts, SIL OFL) --------------------------
    import shutil
    os.makedirs(os.path.join(args.out, 'font'), exist_ok=True)
    for fn in ('Cinzel-Bold.ttf', 'JosefinSans-SemiBold.ttf', 'UnifrakturMaguntia-Book.ttf',
               'OFL-Cinzel.txt', 'OFL-josefinsans.txt', 'OFL-unifrakturmaguntia.txt'):
        shutil.copy(os.path.join(HERE, 'font', fn), os.path.join(args.out, 'font', fn))

    # --- scene objects with a state (props.py; positions in the "oggetto" lines below) ----
    for st in range(8):
        save(props.trapdoor(st, SC), os.path.join(args.out, f'botola_{st}.png'))
    for st in (0, 1):
        save(controls.trapdoor_control(st, SC), os.path.join(args.out, f'comando_botola_{st}.png'))
        save(controls.knife_switch(st, SC), os.path.join(args.out, f'leva_fulmini_{st}.png'))
        save(controls.doorbell(st, SC), os.path.join(args.out, f'campanello_{st}.png'))
    for st in range(9):
        save(controls.forcefield_timer(st, SC), os.path.join(args.out, f'timer_campo_{st}.png'))
    for st in range(3):
        save(controls.raygun_control(st, SC), os.path.join(args.out, f'comando_cannone_{st}.png'))
        save(controls.conveyor_control(st, SC), os.path.join(args.out, f'comando_nastro_{st}.png'))
    for st in (0, 1):
        save(props.emitter(st, SC), os.path.join(args.out, f'emettitore_{st}.png'))
        # receiver where the beam lands on the walkway below (object "base_campo")
        save(props.field_base('dietro', st, SC), os.path.join(args.out, f'base_campo_dietro_{st}.png'))
        save(props.field_base('davanti', st, SC), os.path.join(args.out, f'base_campo_davanti_{st}.png'))
    for k in range(4):
        save(props.field_base('luce', 1, SC, k), os.path.join(args.out, f'base_campo_luce_f{k}.png'))
    for st in (0, 1):                        # mummy tomb: closed, open
        save(tomb.tomb(st, SC), os.path.join(args.out, f'tomba_{st}.png'))
    # images replaced by procedural pieces with the same box
    # conveyor belt: the "nastro" object (tank track with arrows), state = direction * 4 + frame;
    # the original frames draw nothing
    import belt
    for d in range(3):
        for k in range(4):
            save(belt.belt(d, k, SC), os.path.join(args.out, f'nastro_{d * 4 + k}.png'))
    for k in range(4):
        put_gfx(126 + k, np.zeros((6 * SC, 64 * SC, 4), np.float32))
    put_gfx(95, gears.rack_tile(False, SC)); put_gfx(96, gears.rack_tile(True, SC))
    # the original images of these objects are replaced by the objects: empty textures,
    # empty holes (the trapdoor masks no longer break the HD walkway)
    for i in (9, 50, 51, 52, 54, 55, 56, 62, 63, 64, 66, 67, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 130, 131, 144, 145):
        bw, bh = gd.box(i)
        put_gfx(i, np.zeros((bh * SC, bw * SC, 4), np.float32))
    for i in (66, 115, 116, 117, 118, 119, 120, 123, 124):
        bw, bh = gd.box(i)
        save(np.zeros((bh * SC, bw * SC, 4), np.float32), os.path.join(args.out, f'buco_{i}.png'))

    # --- configuration ----------------------------------------------------------------
    tints = ['tinta gfx 88 2     # serratura: colore della chiave',
             ]
    for i in (27, 28, 29, 44):
        tints.append(f'tinta gfx {i} 2')
    tints.append('tinta gfx 41 1     # piede della scala: la lastra e\' nel nibble alto')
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
                'oggetto ingranaggio_cannone 16 11 -8 0\n'
                'oggetto ingranaggio_cannone_s 16 11 8 0\n'
                'oggetto nastro 76 20 -6 0\n'
                'oggetto comando_nastro 24 12 0 0\n'
                'oggetto piede_palo 24 5 0 -2\n'
                'oggetto cima_palo 24 8 0 -3\n'
                'oggetto cima_scala 8 4 0 -4\n'
                'oggetto emettitore 20 16 -4 -3\n'
                f'oggetto base_campo {props.FIELD_BASE_W} {props.FIELD_BASE_H} {props.FIELD_BASE_DX} {props.FIELD_BASE_DY}\n'
                'oggetto tomba 48 32 -2 -8\n' + 'oggetto bara 56 40 -20 -6\n\n' + '\n'.join(material_lines) + '\n\n' + '\n'.join(teleport_lines) + '\n\n'
                '# colore_luce C R G B : colore delle luci (stesso colore = stessa luce, es. cabina e ricevitore)\n'
                + ''.join(f'colore_luce {i} {r} {g} {b}\n' for i, (r, g, b) in enumerate(LAMP_RGB))
                + '\n' + '\n'.join(tints) + '\n')

    # --- room backdrops from the modular kit (roomkit.py, layouts in stanze/) ----------------
    import roomkit
    with open(os.path.join(args.out, 'stanze.txt'), 'w') as f:
        f.write('\n'.join(roomkit.build(args.out, args.d64)) + '\n')

    import shrink                        # duplicate room pieces stored once, palette PNGs
    shrink.shrink(args.out)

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
