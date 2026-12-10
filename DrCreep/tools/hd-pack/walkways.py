"""
Walkway tile variants (0.21.0): the walkways are built by the game from one repeated 8x8 piece
(gfx 28, with the ends 27 and 29). The renderer picks one of N textures per position ("varianti
gfx ID N" in hd.txt), so the same slab is not repeated all along the walkway.

The variants decorate the plain stone slab of build_hd_pack.walkway_piece without changing its
outline, so the pieces still join: cracks, a rusty riveted iron plate, a chipped front edge with
rubble, a brass drain grate, moss in the joints, a hollow worn by footsteps. Stone stays neutral
grey (tinted with the room colour by the engine); rust, brass and moss are saturated colours, so
the tint leaves them as they are.

Geometry of a piece (engine px): the walking surface is rows 0-6 (depth: back at the top, front
at the bottom), the front face rows 6-8. On the surface the slab joints are oblique
(x + y = const), so a point on it is u = x + y along the walkway and v = y across it.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

TOP_H = 6.0                                  # rows of the walking surface


def _noise(shape, sig, rng):
    n = ndimage.gaussian_filter(rng.random(shape).astype(np.float32), sig)
    return (n - n.mean()) / (n.std() + 1e-6)


class _Tile:
    def __init__(self, base, sc, seed):
        self.img = base.copy()
        self.sc = sc
        self.H, self.W = base.shape[:2]
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.x, self.y = (xx + 0.5) / sc, (yy + 0.5) / sc       # engine px
        self.a = base[..., 3] / 255.0
        self.top = (self.y < TOP_H) & (self.a > 0.5)
        self.face = (self.y >= TOP_H) & (self.a > 0.5)
        self.rng = np.random.default_rng(seed)

    def mask_poly(self, pts, width=None):
        im = Image.new('L', (self.W, self.H), 0)
        d = ImageDraw.Draw(im)
        P = [(px * self.sc, py * self.sc) for px, py in pts]
        if width is None:
            d.polygon(P, fill=255)
        else:
            d.line(P, fill=255, width=max(1, int(round(width * self.sc))), joint='curve')
        return np.asarray(im, np.float32) / 255

    def edge(self, fade=1.4):
        """1 in the middle of the tile, 0 at its left and right edges: noise-shaped decorations
        fade out there, or the next tile (plain) cuts them with a vertical line."""
        w = self.W / self.sc
        return np.clip(np.minimum(self.x, w - self.x) / fade, 0, 1)

    def paint(self, m, col, k=1.0):
        m = np.clip(m * k, 0, 1)[..., None] * (self.a[..., None] > 0)
        self.img[..., :3] = self.img[..., :3] * (1 - m) + np.asarray(col, np.float32) * m

    def mul(self, m, f):
        f = 1 + (f - 1) * np.clip(m, 0, 1)
        self.img[..., :3] *= f[..., None]


def _plate(t, u0, u1, v0, v1):
    """Parallelogram on the walking surface: u along the walkway (oblique edges), v across."""
    return [(u0 - v0, v0), (u1 - v0, v0), (u1 - v1, v1), (u0 - v1, v1)]


def crack(t, variant=0):
    r = t.rng
    # a jagged line from the back of the surface to the front edge, then down the face
    x0 = 2.0 + r.random() * 4.0 + variant
    pts = [(x0, 0.2)]
    y = 0.2
    while y < TOP_H:
        y = min(TOP_H, y + 0.8 + r.random() * 0.9)
        pts.append((pts[-1][0] + (r.random() - 0.62) * 1.4, y))
    pts.append((pts[-1][0] + (r.random() - 0.5) * 0.6, 7.9))
    pts = [(min(7.5, max(0.5, px)), py) for px, py in pts]   # inside the tile
    dark = t.mask_poly(pts, 0.32)
    light = np.roll(np.roll(t.mask_poly(pts, 0.22), int(t.sc * 0.22), 1), int(t.sc * 0.18), 0)
    t.paint(np.clip(light - dark, 0, 1), (200, 200, 204), 0.35)
    t.paint(dark, (26, 26, 30), 0.9)
    # a branch
    k = 1 + int(r.random() * (len(pts) - 2))
    bx = pts[k][0] + (1.4 + r.random()) * (1 if pts[k][0] < 4 else -1)
    br = [pts[k], (bx, pts[k][1] + 0.6 + r.random() * 0.8)]
    t.paint(t.mask_poly(br, 0.2), (30, 30, 34), 0.8)
    # one side of the crack slightly sunk
    side = (t.x > np.interp(t.y, [p[1] for p in pts], [p[0] for p in pts])) & t.top
    t.mul(side.astype(np.float32), 0.93)


def plate(t):
    """Rusty riveted iron plate patching the slab."""
    # x spans [u0 - v1, u1 - v0]: kept inside the 8 px tile, or the tile edge cuts it
    u0, u1, v0, v1 = 4.8, 8.6, 1.0, 4.4
    m = t.mask_poly(_plate(t, u0, u1, v0, v1)) * t.top
    rust = np.array((128, 74, 44), np.float32)
    n = _noise(t.x.shape, t.sc * 0.6, t.rng)
    col = rust[None, None] * (1 + 0.16 * n)[..., None]
    spots = _noise(t.x.shape, t.sc * 0.3, t.rng) > 1.0
    col[spots] = col[spots] * 0.55 + np.array((70, 70, 74)) * 0.45
    t.img[..., :3] = t.img[..., :3] * (1 - m[..., None]) + col * m[..., None]
    # bevel: lit back edge, dark front edge, a shadow on the stone in front of it
    back = t.mask_poly([(u0 - v0, v0), (u1 - v0, v0)], 0.28) * m
    t.paint(back, (214, 150, 100), 0.6)
    front = t.mask_poly([(u0 - v1, v1), (u1 - v1, v1)], 0.4)
    t.paint(front * (1 - m * 0.5), (40, 26, 20), 0.7)
    for (pu, pv) in ((u0 + 0.6, v0 + 0.6), (u1 - 0.6, v0 + 0.6), (u0 + 0.6, v1 - 0.6), (u1 - 0.6, v1 - 0.6)):
        px, py = pu - pv, pv
        d = np.hypot(t.x - px, (t.y - py) * 1.3)
        t.paint(np.clip((0.42 - d) * t.sc, 0, 1), (60, 36, 24))
        t.paint(np.clip((0.22 - np.hypot(t.x - px + 0.1, (t.y - py + 0.1) * 1.3)) * t.sc, 0, 1), (226, 176, 120))


def chip(t):
    """The front edge broken off: rough darker stone where the chunk is missing, rubble on top."""
    r = t.rng
    cx = 2.5 + r.random() * 3.0
    pts = [(cx - 2.0, TOP_H), (cx - 1.2, TOP_H - 1.1), (cx - 0.2, TOP_H - 1.6), (cx + 1.0, TOP_H - 1.2),
           (cx + 1.8, TOP_H - 0.4), (cx + 2.2, TOP_H), (cx + 1.6, 7.0), (cx - 1.4, 7.0)]
    m = t.mask_poly(pts) * (t.a > 0.5)
    rough = 0.62 + 0.18 * _noise(t.x.shape, t.sc * 0.18, r)
    t.img[..., :3] = t.img[..., :3] * (1 - m[..., None]) + (t.img[..., :3] * rough[..., None]) * m[..., None]
    t.paint(t.mask_poly(pts[:6], 0.25), (36, 36, 40), 0.8)
    # rubble: three small stones near the break
    for k in range(3):
        rr = 0.35 + r.random() * 0.25
        px, py = min(7.6 - rr, max(0.4 + rr, cx - 2.5 + r.random() * 4.0)), 1.2 + r.random() * 2.8
        d = np.hypot(t.x - px, (t.y - py) * 1.4)
        t.paint(np.clip((rr - d) * t.sc, 0, 1) * t.top, (150, 150, 156))
        t.paint(np.clip((rr * 0.6 - np.hypot(t.x - px + rr * 0.3, (t.y - py + rr * 0.3) * 1.4)) * t.sc, 0, 1) * t.top,
                (205, 205, 210))
        sh = np.clip((rr - np.hypot(t.x - px - 0.25, (t.y - py - 0.2) * 1.4)) * t.sc, 0, 1)
        t.mul(sh * t.top * (1 - np.clip((rr - d) * t.sc, 0, 1)), 0.7)


def grate(t):
    """Brass drain grate set in the slab, dark below."""
    u0, u1, v0, v1 = 4.9, 8.9, 1.4, 4.4                    # x 0.5..7.5: inside the tile
    m = t.mask_poly(_plate(t, u0, u1, v0, v1)) * t.top
    t.paint(m, (14, 12, 10))
    brass = np.array((186, 138, 58), np.float32)
    frame = np.clip(m - t.mask_poly(_plate(t, u0 + 0.45, u1 - 0.45, v0 + 0.45, v1 - 0.45)), 0, 1)
    bars = np.zeros_like(m)
    for k in range(1, 5):
        u = u0 + (u1 - u0) * k / 5
        bars = np.maximum(bars, t.mask_poly([(u - v0, v0), (u - v1, v1)], 0.26))
    metal = np.clip(frame + bars * m, 0, 1)
    shade = 1 + 0.25 * _noise(t.x.shape, t.sc * 0.25, t.rng)
    col = brass[None, None] * shade[..., None]
    t.img[..., :3] = t.img[..., :3] * (1 - metal[..., None]) + col * metal[..., None]
    t.paint(t.mask_poly([(u0 - v0, v0), (u1 - v0, v0)], 0.2) * m, (246, 214, 140), 0.7)


def moss(t):
    """Green moss along the joints and in a damp patch, a dark wet stain."""
    r = t.rng
    j = (t.x + t.y) % (t.W / t.sc)
    joint = np.exp(-(np.minimum(j, t.W / t.sc - j) / 0.55) ** 2)
    blot = _noise(t.x.shape, t.sc * 0.7, r)
    m = np.clip(joint * (blot > -0.2) + (blot > 1.1) * 0.9, 0, 1) * (t.a > 0.5)
    m *= np.clip(_noise(t.x.shape, t.sc * 0.15, r) + 1.2, 0, 1) * t.edge()
    col = np.array((72, 112, 40), np.float32)[None, None] * (1 + 0.3 * _noise(t.x.shape, t.sc * 0.12, r))[..., None]
    t.img[..., :3] = t.img[..., :3] * (1 - m[..., None] * 0.85) + col * m[..., None] * 0.85
    wet = np.clip(_noise(t.x.shape, t.sc * 1.0, r) - 0.4, 0, 1) * t.top * t.edge()
    t.mul(wet, 0.8)


def worn(t):
    """A hollow worn by footsteps in the middle of the slab: darker, smooth, a lit rim behind."""
    cu, cv = 4.0, 3.0                    # centred, small enough not to reach the tile edges
    d = np.hypot((t.x + t.y - cu - cv) / 2.2, (t.y - cv) / 1.6)
    hollow = np.clip(1 - d, 0, 1) * t.top
    t.mul(hollow, 0.86)
    rim = np.clip(1 - np.abs(d - 1.0) / 0.2, 0, 1) * (t.y < cv) * t.top
    t.mul(rim, 1.08)
    # polished: less grain inside
    blur = ndimage.gaussian_filter(t.img[..., :3], (t.sc * 0.4, t.sc * 0.4, 0))
    h = hollow[..., None] * 0.7
    t.img[..., :3] = t.img[..., :3] * (1 - h) + blur * h


def scratch(t):
    """Light scratches and scuffs on a metal or wooden surface."""
    r = t.rng
    m = np.zeros(t.x.shape, np.float32)
    for k in range(5):
        L = 1.0 + r.random() * 2.2
        x0, y0 = 0.5 + r.random() * (7.0 - L), 0.6 + r.random() * 4.6
        m = np.maximum(m, t.mask_poly([(x0, y0), (x0 + L, y0 + (r.random() - 0.5) * 0.6)], 0.12))
    t.paint(m * t.top, (236, 232, 222), 0.45)


def rust(t, big=False):
    """Rust stains (saturated orange-brown: not tinted) on metal."""
    r = t.rng
    n = _noise(t.x.shape, t.sc * (0.9 if big else 0.5), r)
    m = np.clip((n - (0.6 if big else 1.1)) * 1.5, 0, 1) * (t.a > 0.5) * t.edge()
    col = np.array((142, 70, 32), np.float32)[None, None] * (1 + 0.3 * _noise(t.x.shape, t.sc * 0.15, r))[..., None]
    t.img[..., :3] = t.img[..., :3] * (1 - m[..., None] * 0.8) + col * m[..., None] * 0.8
    # a streak running down the face
    sx = 1.5 + r.random() * 5
    streak = t.mask_poly([(sx, TOP_H - 0.3), (sx + 0.1, 8.0)], 0.5) * t.face
    t.paint(streak, (120, 60, 30), 0.6)


def patina(t):
    """Green patina (verdigris) spreading from the joints."""
    r = t.rng
    n = _noise(t.x.shape, t.sc * 0.7, r)
    m = np.clip((n - 0.4) * 1.4, 0, 1) * (t.a > 0.5) * t.edge()
    col = np.array((84, 160, 124), np.float32)[None, None] * (1 + 0.25 * _noise(t.x.shape, t.sc * 0.2, r))[..., None]
    t.img[..., :3] = t.img[..., :3] * (1 - m[..., None] * 0.75) + col * m[..., None] * 0.75


def stain(t):
    """Dark damp stain with a lighter dry ring."""
    r = t.rng
    cx, cy = 3.6 + r.random() * 0.8, 1.8 + r.random() * 2.4
    d = np.hypot((t.x + t.y - cx - cy) / 1.9, (t.y - cy) / 1.3) * np.maximum(0.85, 1 + 0.25 * _noise(t.x.shape, t.sc * 0.4, r))
    m = np.clip(1 - d, 0, 1) * t.top
    t.mul(m, 0.72)
    ring = np.clip(1 - np.abs(d - 1.0) / 0.12, 0, 1) * t.top
    t.mul(ring, 1.06)


def tone(t, k):
    """Plain slab, a little lighter or darker than the base."""
    t.img[..., :3] *= k


def variants(make_base, idx, sc, seed, n_plain=4):
    """-> list of variant images (the base not included), for a piece whose shape is idx.
    make_base(idx, seed) draws the plain slab (build_hd_pack.walkway_piece)."""
    full = (idx.shape[1] == 8 and (idx >= 0).all())          # the middle piece (28)
    out = []
    tones = (1.0, 0.94, 1.05, 0.97, 1.02, 0.95, 1.03, 0.98)
    plain = [(seed + 101 * (k + 1), tones[k % len(tones)]) for k in range(n_plain)]
    for s, k in plain:
        t = _Tile(make_base(idx, s), sc, s); tone(t, k); out.append(t.img)
    deco = [crack, lambda t: crack(t, 1)]
    if full:
        deco += [plate, chip, grate, moss, worn]
    for n, f in enumerate(deco):
        s = seed + 1000 + n * 17
        t = _Tile(make_base(idx, s), sc, s)
        f(t)
        out.append(t.img)
    return [np.clip(o, 0, 255) for o in out]


DECOR = {'crack': crack, 'crack2': lambda t: crack(t, 1), 'plate': plate, 'chip': chip, 'grate': grate,
         'moss': moss, 'worn': worn, 'scratch': scratch, 'rust': rust, 'rust2': lambda t: rust(t, True),
         'patina': patina, 'stain': stain}


def crisp_end(img, piece, sc):
    """Walkway end pieces (gfx 27 left, 29 right) with straight oblique edges (x + y = const,
    the depth of the walkways) instead of the rounded edges of the smoothed C64 staircase.
    Left end: the top starts at the line from the front corner (0, 6) to the back (6, 0), with a
    lit rim along it; right end: the top ends at x + y = 7 and the side face at x + y = 9."""
    out = np.asarray(img, np.float32).copy()
    H, W = out.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s = (xx + yy + 1.0) / sc                       # x + y in engine px (pixel centres)
    a0 = out[..., 3] / 255.0
    rgb = out[..., :3]
    top = yy < 6 * sc
    if piece == 27:
        d = s - 6.0                                # distance inside the top, along x + y
        alpha = np.where(top, np.clip(d * sc / 1.4 + 0.5, 0, 1), np.where(a0 > 0.02, 1.0, 0.0))
        # where the C64 mask had been smoothed away, borrow the colour of the nearest solid pixel
        fill = np.where((a0 < 0.6) & (alpha > 0), 1, 0).astype(bool)
        if fill.any():
            idx = ndimage_nearest(a0 >= 0.6)
            rgb = np.where(fill[..., None], rgb[idx[0], idx[1]], rgb)
        rim = top & (d >= 0) & (d < 0.7)
        rgb = np.where(rim[..., None], np.clip(rgb * 1.35 + 18, 0, 255), rgb)
        dark = top & (d >= -0.1) & (d < 0.18)
        rgb = np.where(dark[..., None], rgb * 0.45, rgb)
        # front face: a clean vertical end with a shaded corner
        face = ~top
        rgb = np.where((face & (xx < 0.45 * sc))[..., None], rgb * 0.6, rgb)
    else:
        dtop, dface = 7.0 - s, 9.0 - s
        alpha = np.clip(dface * sc / 1.4 + 0.5, 0, 1) * np.where(top | (s < 9), 1.0, 0.0)
        alpha = np.where(yy >= 8 * sc, 0, alpha)
        fill = (a0 < 0.6) & (alpha > 0)
        if fill.any():
            idx = ndimage_nearest(a0 >= 0.6)
            rgb = np.where(fill[..., None], rgb[idx[0], idx[1]], rgb)
        edge = (dtop > -0.15) & (dtop < 0.25)
        rgb = np.where((edge & (yy < 6 * sc))[..., None], np.clip(rgb * 1.3 + 12, 0, 255), rgb)
        rgb = np.where(((dface > 0) & (dface < 0.3))[..., None], rgb * 0.5, rgb)
    out[..., :3] = rgb
    out[..., 3] = alpha * 255
    return out


def ndimage_nearest(solid):
    from scipy import ndimage
    _, idx = ndimage.distance_transform_edt(~solid, return_indices=True)
    return idx
