"""
Walkway slabs (0.31.0).

The game builds a walkway from 8x8 pieces (gfx 27 left end, 28 middle, 29 right end). On the
walking surface the slab joints are oblique (x + y = const, the depth of the oblique
projection), so one slab is NOT one piece: the slab whose head is in a piece ends in the next
one. Varying the texture per piece (0.21.0) cut the slabs with vertical lines, which broke the
depth of the walkways.

Now every variant ("design") is a whole slab, drawn on a canvas two pieces wide, in floor
coordinates: u = x + y along the walkway (the slab spans u = 8..16 on the canvas), v = y across
it (0 at the back, 6 at the front edge), and on the front face x along the walkway (the slab
spans x = 2..10, below the top joints) and w = y - 6 down it. A piece texture is folded from the
canvas: its part right of the joint (x + y >= 8 on the top, x >= 2 on the face) is the head of
the slab, the part left of it the tail (canvas x + 8). The renderer ("lastra gfx ID MODE" in
hd.txt) picks one design per slab and draws a middle piece with the tail of the previous design
and the head of its own, cut along the joint, so a change of design always falls on a joint.

Materials with a real joint on every slab edge (materials.JOINT) change freely from slab to
slab; the others (planks, bricks, cobbles, basalt) keep a periodic pattern and their variation
(tone, grime, decorations) fades out towards the slab edges.

The decorations are drawn in floor coordinates too: cracks run across the walkway (towards the
front, i.e. down and to the left on the screen) or along it, never straight down; round things
on the floor (stains, puddles, pebbles, a worn hollow) are ellipses of the floor, slanted like
the slab.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import materials
import walkways

TOP_H = 6.0
N_DESIGNS = 16


# --- floor noise (not periodic: a design is one slab) --------------------------------------
def fnoise(u, v, cell, seed):
    rng = np.random.default_rng(seed)
    nu, nv = int(np.ceil(36 / cell)) + 3, int(np.ceil(20 / cell)) + 3
    g = rng.random((nv, nu)).astype(np.float32)
    fu, fv = (u + 6.0) / cell, (v + 6.0) / cell
    i0 = np.clip(np.floor(fu).astype(int), 0, nu - 2); j0 = np.clip(np.floor(fv).astype(int), 0, nv - 2)
    tu, tv = np.clip(fu - i0, 0, 1), np.clip(fv - j0, 0, 1)
    tu = tu * tu * (3 - 2 * tu); tv = tv * tv * (3 - 2 * tv)
    a = g[j0, i0] * (1 - tu) + g[j0, i0 + 1] * tu
    b = g[j0 + 1, i0] * (1 - tu) + g[j0 + 1, i0 + 1] * tu
    return a * (1 - tv) + b * tv


def ffbm(u, v, seed, cells=(0.5, 1.2, 2.6)):
    n, w = 0, 0
    for k, c in enumerate(cells):
        n = n + fnoise(u, v, c, seed + 31 * k) / (k + 1); w += 1 / (k + 1)
    return n / w


class Slab:
    """Canvas two pieces wide (16 x 8 engine px) holding one slab: u 8..16 on the top,
    x 2..10 on the face."""

    def __init__(self, img, sc, seed, joint):
        self.img, self.sc = img, sc
        self.H, self.W = img.shape[:2]
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.x, self.y = (xx + 0.5) / sc, (yy + 0.5) / sc
        self.u = self.x + self.y
        self.ul = self.u - 8.0                       # along the slab, 0..8
        self.v = self.y                              # across, 0 back .. 6 front edge
        self.top = self.y < TOP_H
        self.face = ~self.top
        self.fx = self.x - 2.0                       # along the face of the slab, 0..8
        self.w = self.y - TOP_H                      # down the face, 0..2
        self.rng = np.random.default_rng(seed)
        self.seed = seed
        d = np.where(self.top, np.minimum(self.ul, 8 - self.ul), np.minimum(self.fx, 8 - self.fx))
        # decorations: hard at a joint, faded out where the pattern runs on into the next slab
        self.fade = np.ones_like(d) if joint else np.clip(d / 1.2, 0, 1)

    # floor point (ul along, v across) -> canvas (x, y)
    def P(self, ul, v):
        return (ul + 8.0 - v, v)

    def mask_poly(self, pts, width=None):
        im = Image.new('L', (self.W, self.H), 0)
        d = ImageDraw.Draw(im)
        P = [(px * self.sc, py * self.sc) for px, py in pts]
        if width is None:
            d.polygon(P, fill=255)
        else:
            d.line(P, fill=255, width=max(1, int(round(width * self.sc))), joint='curve')
        return np.asarray(im, np.float32) / 255

    def floor_poly(self, pts, width=None):
        return self.mask_poly([self.P(a, b) for a, b in pts], width)

    def ellipse(self, cu, cv, ru, rv):
        """Ellipse on the floor (slanted on the screen), 1 inside, soft edge."""
        d = np.hypot((self.ul - cu) / ru, (self.v - cv) / rv)
        return d

    def paint(self, m, col, k=1.0):
        m = np.clip(m * k, 0, 1) * self.fade
        self.img[..., :3] = self.img[..., :3] * (1 - m[..., None]) + np.asarray(col, np.float32) * m[..., None]

    def blend(self, m, col):
        """Per-pixel colour array."""
        m = np.clip(m, 0, 1) * self.fade
        self.img[..., :3] = self.img[..., :3] * (1 - m[..., None]) + col * m[..., None]

    def mul(self, m, f):
        f = 1 + (f - 1) * np.clip(m, 0, 1) * self.fade
        self.img[..., :3] *= f[..., None]

    def fn(self, cell, k=0):
        return fnoise(self.u, self.v, cell, self.seed + 101 + k)


# --- decorations ---------------------------------------------------------------------------
def _crack_line(t, pts_floor, face_tail=None, width=0.3):
    pts = [t.P(a, b) for a, b in pts_floor]
    if face_tail:
        pts = pts + face_tail
    dark = t.mask_poly(pts, width)
    sh = int(round(t.sc * 0.2))
    light = np.roll(np.roll(t.mask_poly(pts, width * 0.7), sh, 1), sh, 0)
    t.paint(np.clip(light - dark, 0, 1), (205, 205, 210), 0.32)
    t.paint(dark, (24, 24, 28), 0.9)


def crack(t, kind=0):
    """kind 0: across the walkway, from the back to the front edge and down the face (on the
    screen: down and to the left, like the joints). kind 1: along the walkway."""
    r = t.rng
    if kind == 0:
        ul, v = 2.0 + r.random() * 4.0, 0.1
        pts = [(ul, v)]
        while v < TOP_H:
            v = min(TOP_H, v + 0.7 + r.random() * 0.9)
            ul = min(7.3, max(0.7, ul + (r.random() - 0.5) * 1.2))
            pts.append((ul, v))
        fx = t.P(*pts[-1])[0]
        tail = [(fx + (r.random() - 0.5) * 0.5, 6.9), (fx + (r.random() - 0.5) * 0.7, 7.95)]
        _crack_line(t, pts, tail)
        # a branch along the walkway
        k = 1 + int(r.random() * (len(pts) - 2))
        s = 1 if pts[k][0] < 4 else -1
        br = [pts[k], (pts[k][0] + s * (0.9 + r.random()), pts[k][1] + (r.random() - 0.3) * 0.8),
              (pts[k][0] + s * (1.8 + r.random()), pts[k][1] + (r.random() - 0.3) * 1.2)]
        _crack_line(t, br, None, 0.2)
        side = (t.ul > np.interp(t.v, [p[1] for p in pts], [p[0] for p in pts])) & t.top
    else:
        v, ul = 1.4 + r.random() * 3.2, 0.3
        pts = [(ul, v)]
        while ul < 7.7:
            ul = min(7.7, ul + 0.7 + r.random() * 0.8)
            v = min(5.5, max(0.5, v + (r.random() - 0.5) * 0.9))
            pts.append((ul, v))
        _crack_line(t, pts)
        k = 1 + int(r.random() * (len(pts) - 2))
        br = [pts[k], (pts[k][0] - 0.3, min(5.9, pts[k][1] + 0.9 + r.random()))]
        _crack_line(t, br, None, 0.2)
        side = (t.v > np.interp(t.ul, [p[0] for p in pts], [p[1] for p in pts])) & t.top
    t.mul(side.astype(np.float32), 0.92)


def plate(t, col=(128, 74, 44), hi=(214, 150, 100)):
    """Riveted iron plate patching the slab (a parallelogram of the floor)."""
    r = t.rng
    u0 = 1.0 + r.random() * 1.6
    u1 = min(7.2, u0 + 3.2 + r.random() * 1.4)
    v0 = 0.7 + r.random() * 0.8
    v1 = min(5.4, v0 + 2.4 + r.random() * 1.2)
    m = t.floor_poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]) * t.top
    base = np.array(col, np.float32)
    n = t.fn(0.6)
    c = base[None, None] * (0.84 + 0.32 * n)[..., None]
    spots = t.fn(0.3, 1) > 0.72
    c[spots] = c[spots] * 0.55 + np.array((70, 70, 74)) * 0.45
    t.blend(m, c)
    t.paint(t.floor_poly([(u0, v0), (u1, v0)], 0.28) * m, hi, 0.6)              # lit back edge
    t.paint(t.floor_poly([(u0, v1), (u1, v1)], 0.4) * (1 - m * 0.5), (40, 26, 20), 0.7)
    t.paint(t.floor_poly([(u1, v0), (u1, v1)], 0.3) * (1 - m * 0.5), (40, 26, 20), 0.5)
    for (pu, pv) in ((u0 + 0.5, v0 + 0.5), (u1 - 0.5, v0 + 0.5), (u0 + 0.5, v1 - 0.5), (u1 - 0.5, v1 - 0.5)):
        d = t.ellipse(pu, pv, 0.36, 0.36)
        t.paint(np.clip((1 - d) * 3, 0, 1), (60, 36, 24))
        t.paint(np.clip((1 - t.ellipse(pu - 0.1, pv - 0.1, 0.18, 0.18)) * 3, 0, 1), hi)


def hatch(t):
    """Inspection hatch: a darker plate of the same metal with a hinge and a handle."""
    r = t.rng
    u0 = 1.6 + r.random() * 1.4; u1 = u0 + 3.2; v0 = 1.0; v1 = 4.6
    m = t.floor_poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]) * t.top
    t.mul(m, 0.78)
    t.paint(t.floor_poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], 0.22), (30, 30, 34), 0.75)
    t.paint(t.floor_poly([(u0 + 0.2, v0 + 0.15), (u1 - 0.2, v0 + 0.15)], 0.16), (255, 245, 220), 0.35)
    for hu in (u0 + 0.7, u1 - 0.7):                                   # hinges at the back
        t.paint(t.floor_poly([(hu - 0.35, v0 + 0.1), (hu + 0.35, v0 + 0.1)], 0.35), (40, 40, 44), 0.8)
    cu = (u0 + u1) / 2                                                 # handle at the front
    t.paint(t.floor_poly([(cu - 0.7, v1 - 0.6), (cu + 0.7, v1 - 0.6)], 0.28), (36, 34, 34), 0.85)
    t.paint(t.floor_poly([(cu - 0.6, v1 - 0.75), (cu + 0.6, v1 - 0.75)], 0.12), (230, 220, 200), 0.5)


def chip(t):
    """The front edge broken off: rough darker stone where the chunk is missing, rubble."""
    r = t.rng
    c = 2.6 + r.random() * 2.8
    fl = [(c - 2.0, TOP_H), (c - 1.2, TOP_H - 1.0), (c - 0.2, TOP_H - 1.5), (c + 1.0, TOP_H - 1.1),
          (c + 1.8, TOP_H - 0.4), (c + 2.2, TOP_H)]
    pts = [t.P(a, b) for a, b in fl]
    xr, xl = t.P(c + 2.2, TOP_H)[0], t.P(c - 2.0, TOP_H)[0]
    pts += [(xr - 0.5, 7.1), (xl + 0.6, 7.0)]
    m = t.mask_poly(pts)
    rough = 0.6 + 0.2 * (t.fn(0.2, 2) - 0.5) * 2
    t.img[..., :3] *= (1 - m * t.fade * (1 - rough))[..., None]
    t.paint(t.mask_poly(pts[:6], 0.16), (30, 30, 34), 0.75)
    lit = np.roll(np.roll(t.mask_poly(pts[1:5], 0.14), -int(t.sc * 0.18), 0), int(t.sc * 0.1), 1)
    t.paint(lit * (1 - m), (235, 235, 240), 0.35)
    pebbles(t, 3, c - 2.4, c + 2.4, 1.0, 4.0)


def pebbles(t, n=5, u0=0.6, u1=7.4, v0=0.8, v1=5.2, col=(150, 150, 156)):
    r = t.rng
    for k in range(n):
        rr = 0.28 + r.random() * 0.25
        pu, pv = u0 + r.random() * (u1 - u0), v0 + r.random() * (v1 - v0)
        sh = np.clip((1 - t.ellipse(pu + 0.25, pv + 0.2, rr, rr)) * 4, 0, 1)
        body = np.clip((1 - t.ellipse(pu, pv, rr, rr)) * 4, 0, 1)
        t.mul(sh * t.top * (1 - body), 0.65)
        t.paint(body * t.top, np.array(col) * (0.85 + 0.3 * r.random()))
        t.paint(np.clip((1 - t.ellipse(pu - rr * 0.3, pv - rr * 0.3, rr * 0.5, rr * 0.5)) * 4, 0, 1) * t.top,
                (210, 210, 214), 0.8)


def debris(t):
    pebbles(t, 6)


def grate(t):
    """Brass drain grate set in the slab, dark below."""
    u0, u1, v0, v1 = 2.0, 6.0, 1.4, 4.4
    m = t.floor_poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]) * t.top
    t.paint(m, (14, 12, 10))
    inner = t.floor_poly([(u0 + 0.45, v0 + 0.45), (u1 - 0.45, v0 + 0.45), (u1 - 0.45, v1 - 0.45), (u0 + 0.45, v1 - 0.45)])
    bars = np.zeros_like(m)
    for k in range(1, 5):
        u = u0 + (u1 - u0) * k / 5
        bars = np.maximum(bars, t.floor_poly([(u, v0), (u, v1)], 0.26))
    metal = np.clip(np.clip(m - inner, 0, 1) + bars * m, 0, 1)
    col = np.array((186, 138, 58), np.float32)[None, None] * (0.8 + 0.4 * t.fn(0.25, 3))[..., None]
    t.blend(metal, col)
    t.paint(t.floor_poly([(u0, v0), (u1, v0)], 0.2) * m, (246, 214, 140), 0.7)


def moss(t):
    """Green moss along the joints and in a damp patch, a dark wet stain."""
    j = np.minimum(t.ul, 8 - t.ul)
    joint = np.exp(-(j / 0.6) ** 2) * t.top
    blot = t.fn(0.9, 4)
    m = np.clip(joint * (blot > 0.4) + np.clip((blot - 0.68) * 5, 0, 1), 0, 1)
    m = m * np.clip((t.fn(0.2, 5) - 0.25) * 3, 0, 1)
    col = np.array((72, 112, 40), np.float32)[None, None] * (0.8 + 0.4 * t.fn(0.15, 6))[..., None]
    t.blend(m * 0.88, col)
    t.mul(np.clip((t.fn(1.2, 7) - 0.55) * 3, 0, 1) * t.top, 0.82)


def worn(t):
    """A hollow worn by footsteps: darker, smooth, a lit rim at the back."""
    cu, cv = 3.4 + t.rng.random() * 1.2, 3.0
    d = t.ellipse(cu, cv, 2.4, 1.7)
    hollow = np.clip(1 - d, 0, 1) * t.top
    t.mul(hollow, 0.86)
    t.mul(np.clip(1 - np.abs(d - 1.0) / 0.2, 0, 1) * (t.v < cv) * t.top, 1.08)
    blur = ndimage.gaussian_filter(t.img[..., :3], (t.sc * 0.4, t.sc * 0.4, 0))
    h = (hollow * 0.7 * t.fade)[..., None]
    t.img[..., :3] = t.img[..., :3] * (1 - h) + blur * h


def scratch(t):
    """Light scratches along the walkway (the way people walk)."""
    r = t.rng
    m = np.zeros(t.x.shape, np.float32)
    for k in range(6):
        L = 1.2 + r.random() * 2.4
        u0, v0 = 0.5 + r.random() * (7.0 - L), 0.6 + r.random() * 4.8
        m = np.maximum(m, t.floor_poly([(u0, v0), (u0 + L, v0 + (r.random() - 0.5) * 0.5)], 0.12))
    t.paint(m * t.top, (236, 232, 222), 0.42)


def rust(t, big=False):
    """Rust stains (saturated orange-brown: not tinted) on metal, a streak down the face."""
    r = t.rng
    n = t.fn(1.0 if big else 0.55, 8)
    m = np.clip((n - (0.5 if big else 0.66)) * 4, 0, 1)
    col = np.array((142, 70, 32), np.float32)[None, None] * (0.8 + 0.4 * t.fn(0.15, 9))[..., None]
    t.blend(m * 0.8, col)
    sx = 3.0 + r.random() * 5.0
    t.paint(t.mask_poly([(sx, TOP_H - 0.2), (sx + 0.1, 8.0)], 0.5) * t.face, (120, 60, 30), 0.6)


def patina(t):
    m = np.clip((t.fn(0.8, 10) - 0.5) * 3.5, 0, 1)
    col = np.array((84, 160, 124), np.float32)[None, None] * (0.85 + 0.3 * t.fn(0.2, 11))[..., None]
    t.blend(m * 0.75, col)


def stain(t):
    """Dark damp stain with a lighter dry ring."""
    r = t.rng
    cu, cv = 3.0 + r.random() * 2.0, 2.0 + r.random() * 2.0
    d = t.ellipse(cu, cv, 1.9, 1.4) * (0.85 + 0.35 * t.fn(0.5, 12))
    t.mul(np.clip(1 - d, 0, 1) * t.top, 0.72)
    t.mul(np.clip(1 - np.abs(d - 1.0) / 0.12, 0, 1) * t.top, 1.06)


def puddle(t):
    """A puddle: dark, smooth, the lamp light reflected along it."""
    r = t.rng
    cu, cv = 3.0 + r.random() * 2.0, 2.6 + r.random() * 1.4
    d = t.ellipse(cu, cv, 2.2, 1.3) * (0.85 + 0.3 * t.fn(0.6, 13))
    m = np.clip((1 - d) * 4, 0, 1) * t.top
    blur = ndimage.gaussian_filter(t.img[..., :3], (t.sc * 0.5, t.sc * 0.5, 0)) * 0.55
    t.blend(m, blur)
    refl = np.clip(1 - t.ellipse(cu - 0.5, cv - 0.35, 1.2, 0.22), 0, 1) * m
    t.paint(refl, (235, 240, 255), 0.5)
    t.paint(np.clip(1 - np.abs(d - 1.0) / 0.1, 0, 1) * t.top * (t.v > cv), (10, 10, 14), 0.35)


def bones(t):
    """A small bone and a fragment lying on the slab (ivory, with a shadow)."""
    r = t.rng
    for k in range(2):
        cu, cv = 1.8 + r.random() * 4.4, 1.2 + r.random() * 3.6
        L = (1.3 if k == 0 else 0.7) + r.random() * 0.4
        a = r.random() * np.pi
        du, dv = np.cos(a) * L / 2, np.sin(a) * L / 2 * 0.7
        p0, p1 = (cu - du, cv - dv), (cu + du, cv + dv)
        t.mul(t.floor_poly([(p0[0] + 0.25, p0[1] + 0.2), (p1[0] + 0.25, p1[1] + 0.2)], 0.4) * t.top, 0.62)
        shaft = t.floor_poly([p0, p1], 0.26)
        knob = np.zeros_like(shaft)
        if k == 0:
            for p in (p0, p1):
                knob = np.maximum(knob, np.clip((1 - t.ellipse(p[0], p[1], 0.3, 0.3)) * 4, 0, 1))
        m = np.maximum(shaft, knob) * t.top
        t.paint(m, (214, 204, 176))
        t.paint(t.floor_poly([(p0[0] - 0.05, p0[1] - 0.08), (p1[0] - 0.05, p1[1] - 0.08)], 0.1) * m, (250, 246, 230), 0.8)


def drip(t):
    """Dark wet streaks running down the face from the front edge."""
    r = t.rng
    m = np.zeros(t.x.shape, np.float32)
    for k in range(3):
        sx = 2.6 + r.random() * 6.8
        L = 0.8 + r.random() * 1.2
        m = np.maximum(m, t.mask_poly([(sx, TOP_H), (sx + 0.05, TOP_H + L)], 0.3 + r.random() * 0.2))
    m = ndimage.gaussian_filter(m, t.sc * 0.15)
    t.mul(m * t.face, 0.62)


def dent(t):
    """A dent in metal: lit on the far side, dark on the near side."""
    r = t.rng
    cu, cv = 2.5 + r.random() * 3.0, 2.0 + r.random() * 2.0
    d = t.ellipse(cu, cv, 1.1, 0.8)
    inside = np.clip(1 - d, 0, 1) * t.top
    t.mul(inside * (t.v < cv), 0.75)
    t.mul(inside * (t.v >= cv), 1.18)
    t.mul(np.clip(1 - np.abs(d - 1.0) / 0.15, 0, 1) * t.top * (t.v >= cv), 0.8)


def weld(t):
    """A welded seam across the slab: a bead of small lit ridges."""
    r = t.rng
    ul = 2.0 + r.random() * 4.0
    m = np.zeros(t.x.shape, np.float32); hi = np.zeros_like(m)
    v = 0.3
    while v < TOP_H - 0.3:
        m = np.maximum(m, np.clip((1 - t.ellipse(ul, v, 0.32, 0.22)) * 3, 0, 1))
        hi = np.maximum(hi, np.clip((1 - t.ellipse(ul - 0.08, v - 0.06, 0.14, 0.09)) * 3, 0, 1))
        v += 0.32
        ul += (r.random() - 0.5) * 0.12
    t.mul(t.floor_poly([(ul + 0.3, 0.3), (ul + 0.3, TOP_H - 0.3)], 0.25) * t.top, 0.75)
    t.mul(m * t.top, 0.82)
    t.paint(hi * t.top, (240, 236, 226), 0.55)


def knot(t):
    """A knot in a plank: rings round a dark centre, flattened like the floor."""
    r = t.rng
    cu, cv = 1.6 + r.random() * 4.8, 0.9 + 2.0 * int(r.random() * 3)
    d = t.ellipse(cu, cv, 0.9, 0.45)
    rings = (np.sin(d * 11) * 0.5 + 0.5) * np.clip(1 - d / 1.3, 0, 1)
    t.mul(rings * t.top, 0.78)
    t.paint(np.clip((1 - d / 0.35) * 3, 0, 1) * t.top, (60, 34, 20), 0.9)


def board(t):
    """One plank replaced: a different wood, darker and redder, with new nails."""
    r = t.rng
    b = int(r.random() * 3)
    u0, u1 = 0.8 + r.random() * 1.2, 0
    u1 = min(7.4, u0 + 4.0 + r.random() * 1.5)
    m = t.floor_poly([(u0, b * 2.0 + 0.15), (u1, b * 2.0 + 0.15), (u1, b * 2.0 + 1.85), (u0, b * 2.0 + 1.85)]) * t.top
    grain = np.sin(t.v * 13 + t.fn(0.5, 14) * 5 + t.ul * 0.2) * 0.5 + 0.5
    col = np.array((118, 62, 40), np.float32)[None, None] * (0.8 + 0.25 * grain)[..., None]
    t.blend(m, col)
    for pu in (u0 + 0.4, u1 - 0.4):
        d = t.ellipse(pu, b * 2.0 + 1.0, 0.2, 0.2)
        t.paint(np.clip((1 - d) * 4, 0, 1), (200, 200, 206))


def burn(t):
    """A scorch mark (soot, darker in the middle)."""
    r = t.rng
    cu, cv = 2.6 + r.random() * 2.8, 2.2 + r.random() * 1.6
    d = t.ellipse(cu, cv, 2.0, 1.3) * (0.75 + 0.5 * t.fn(0.4, 15))
    t.mul(np.clip(1 - d, 0, 1) * t.top, 0.45)
    t.paint(np.clip(1 - d * 1.6, 0, 1) * t.top, (24, 18, 14), 0.6)


def missing_tile(t):
    """A glazed tile missing: the rough mortar bed below, broken edges."""
    r = t.rng
    i = int(r.random() * 2); j = int(r.random() * 2)
    u0, v0 = i * 4.0 + 0.12, j * 3.0 + 0.12
    m = t.floor_poly([(u0, v0), (u0 + 3.76, v0), (u0 + 3.76, v0 + 2.76), (u0, v0 + 2.76)]) * t.top
    bed = np.array((92, 90, 84), np.float32)[None, None] * (0.75 + 0.4 * t.fn(0.2, 16))[..., None]
    t.blend(m, bed)
    t.paint(t.floor_poly([(u0, v0), (u0 + 3.76, v0)], 0.35) * m, (30, 30, 30), 0.7)       # the back wall of the hole
    t.paint(t.floor_poly([(u0 + 3.76, v0), (u0 + 3.76, v0 + 2.76)], 0.25) * m, (40, 40, 40), 0.5)
    pebbles(t, 2, u0 + 0.6, u0 + 3.2, v0 + 0.6, v0 + 2.2, (150, 200, 208))


DECOR = {'crack': crack, 'crack2': lambda t: crack(t, 1), 'plate': plate, 'hatch': hatch, 'chip': chip,
         'grate': grate, 'moss': moss, 'worn': worn, 'scratch': scratch, 'rust': rust,
         'rust2': lambda t: rust(t, True), 'patina': patina, 'stain': stain, 'puddle': puddle,
         'bones': bones, 'debris': debris, 'drip': drip, 'dent': dent, 'weld': weld,
         'knot': knot, 'board': board, 'burn': burn, 'tile': missing_tile}

# decorations that suit each material
DECO = {
    'pietra':     ['crack', 'chip', 'stain', 'crack2', 'moss', 'puddle', 'bones', 'worn', 'drip', 'debris'],
    'basalto':    ['crack', 'chip', 'stain', 'puddle', 'debris', 'crack2', 'bones', 'worn', 'drip'],
    'piastrelle': ['crack', 'tile', 'stain', 'puddle', 'grate', 'chip', 'crack2', 'drip', 'debris'],
    'rame':       ['patina', 'dent', 'scratch', 'hatch', 'weld', 'drip', 'worn', 'plate', 'puddle'],
    'acciaio':    ['rust', 'dent', 'scratch', 'weld', 'hatch', 'rust2', 'grate', 'puddle', 'drip'],
    'ottone':     ['worn', 'scratch', 'patina', 'dent', 'hatch', 'grate', 'weld', 'stain', 'drip'],
    'legno':      ['knot', 'board', 'worn', 'crack2', 'burn', 'scratch', 'stain', 'plate', 'knot'],
    'mattoni':    ['crack', 'chip', 'moss', 'worn', 'stain', 'puddle', 'debris', 'drip', 'crack2'],
    'ciottoli':   ['moss', 'puddle', 'stain', 'chip', 'debris', 'worn', 'bones', 'drip', 'moss'],
    'muschio':    ['moss', 'crack', 'puddle', 'chip', 'worn', 'drip', 'debris', 'stain', 'crack2'],
    'marmo':      ['crack', 'crack2', 'chip', 'stain', 'worn', 'grate', 'puddle', 'bones', 'drip'],
    'grata':      ['rust', 'rust2', 'scratch', 'stain', 'dent', 'weld', 'debris', 'puddle', 'drip'],
}


# --- a whole slab ---------------------------------------------------------------------------
def _schedule(name, d):
    """Design d -> (tone, decorations). 0: plain base; 1-6 plain, other tones and grime;
    7-15 decorated, the last ones with two decorations."""
    if d == 0:
        return 1.0, []
    if d <= 6:
        return (0.93, 1.06, 0.97, 1.09, 0.9, 1.03)[d - 1], []
    lst = DECO[name]
    k = d - 7
    decos = [lst[k % len(lst)]]
    if d >= 13:
        decos.append(lst[(k + 4) % len(lst)])
    return (1.0, 0.96, 1.04, 0.98, 1.02, 0.95, 1.03, 0.99, 1.01)[k], decos


def canvas(name, sc, d):
    """RGBA canvas (8 x 16 engine px) of design d of material name ('pietra': the neutral stone
    tinted by the engine)."""
    joint = name in materials.JOINT
    H, W = 8 * sc, 16 * sc
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (xx + 0.5) / sc, (yy + 0.5) / sc
    u, v = x + y, y
    top = y < TOP_H
    ds = d * 13 + 1 if (joint and d) else 0
    tcol, rel = materials.top_pattern(name, u, v, x, y, ds)
    # light from the upper left: relief lit on its back edge
    g = ndimage.gaussian_filter(rel, sc * 0.25)
    gy, gx = np.gradient(g)
    shade = np.clip(1 + (-gy - gx * 0.5) * sc * 0.9, 0.6, 1.4)
    # depth: the back of the walking surface (against the wall) darker, the front a little lighter
    depth = 0.8 + 0.2 * np.clip(v / 2.4, 0, 1) + 0.06 * v / TOP_H
    tcol = tcol * (shade * depth)[..., None]
    fcol = materials.face_pattern(name, x, y - TOP_H, tcol, ds)
    col = np.where(top[..., None], tcol, fcol)
    # the front edge: a lit lip on the top, a dark line under it, the face darker downwards
    lip = np.clip(1 - (TOP_H - v) / 0.45, 0, 1) * top
    col = col + (255 - col) * (lip * 0.22)[..., None]
    under = np.exp(-((y - TOP_H - 0.1) / 0.12) ** 2) * (~top)
    col = col * (1 - 0.35 * under)[..., None]
    col = col * (1 - 0.2 * np.clip((y - TOP_H) / 2.0, 0, 1) * (~top))[..., None]
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = col
    out[..., 3] = 255
    t = Slab(out, sc, 7000 + d * 97 + len(name) * 5, joint)
    tone, decos = _schedule(name, d)
    if d:
        # tone and grime of this slab (faded towards the edges where the pattern runs on)
        grime = tone * (0.92 + 0.16 * ffbm(t.u, np.where(top, v, 6 + (y - TOP_H) * 0.5), t.seed + 5))
        t.img[..., :3] *= (1 + (grime - 1) * t.fade)[..., None]
    for k in decos:
        DECOR[k](t)
    t.img[..., :3] = np.clip(t.img[..., :3], 0, 255)
    return t.img


def piece(cv, sc, which):
    """Piece texture (8 x 8 engine px) folded from a slab canvas.
    28: head of the slab right of the joint, its tail left of it (drawn by the renderer with the
        previous slab's tail); 27: the left end, the whole piece of this slab (the bit left of
        the joint mirrored from the slab, so the first slab has no extra joint); 29: the right
        end, the tail of the slab (the renderer draws it with the previous piece's design)."""
    H = W = 8 * sc
    yy, xx = np.mgrid[0:H, 0:W]
    ex, ey = (xx + 0.5) / sc, (yy + 0.5) / sc
    top = ey < TOP_H
    if which == 28:
        head = np.where(top, ex + ey >= 8.0, ex >= 2.0)
        sx = np.where(head, xx, xx + W)
    elif which == 29:
        sx = xx + W
    else:
        s = ex + ey
        mx = np.where(top & (s < 8.6), (17.2 - s) - ey, np.where(~top & (ex < 2.6), 5.2 - ex, ex))
        sx = np.clip(np.round(mx * sc - 0.5).astype(int), 0, 2 * W - 1)
    img = cv[yy, sx].copy()
    if which == 29:
        # the side face at the right end (x + y > 7): the face material, in shadow
        s = ex + ey
        side = s > 7.0
        fy = (TOP_H * sc + (yy % (2 * sc))).astype(int)
        img[..., :3] = np.where(side[..., None], cv[fy, xx + W, :3] * (0.62 - 0.08 * ey / 8)[..., None], img[..., :3])
    if which in (27, 29):
        img = walkways.crisp_end(img, which, sc)
    return img


SLAB_MODES = {27: 0, 28: 1, 29: 2}         # hd.txt "lastra gfx ID MODE": own design, split, previous


def build(save_fn, sc, names):
    """Saves gfx_ID[_NAME][_vK].png for 27/28/29 and every material; -> hd.txt lines and the
    design-0 middle pieces {name: image} (the slab behind ladders)."""
    base = {}
    for name in names:
        suffix = '' if name == 'pietra' else '_' + name
        for d in range(N_DESIGNS):
            cv = canvas(name, sc, d)
            for i in (27, 28, 29):
                img = piece(cv, sc, i)
                save_fn(img, f'gfx_{i}{suffix}' + (f'_v{d}' if d else ''))
                if d == 0 and i == 28:
                    base[name] = img
    lines = [f'varianti gfx {i} {N_DESIGNS}' for i in (27, 28, 29)] + \
            [f'lastra gfx {i} {m}' for i, m in SLAB_MODES.items()]
    return lines, base
