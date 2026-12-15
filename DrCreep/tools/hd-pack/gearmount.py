"""Mechanisms around the turning wall gears (0.48.0): drive shafts running into the wall,
bolted brackets holding the axle, hub nuts. Drawn in code at the pack scale; every function
returns (rgba float32 array, x0, y0) with the top-left corner in engine px of the room."""
import numpy as np
from scipy import ndimage

SC = 8
IRON = np.array((84, 86, 92), np.float32)
BRASS = np.array((176, 132, 52), np.float32)


class Canvas:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = np.floor(x0), np.floor(y0)
        W, H = int(np.ceil((x1 - self.x0) * SC)), int(np.ceil((y1 - self.y0) * SC))
        self.img = np.zeros((H, W, 4), np.float32)
        yy, xx = np.mgrid[:H, :W]
        self.X = self.x0 + (xx + 0.5) / SC          # engine px of every pixel
        self.Y = self.y0 + (yy + 0.5) / SC

    def put(self, mask_a, rgb):
        """Paint rgb (H, W, 3 or 3) with coverage mask_a (0..1) over the canvas."""
        a = np.clip(mask_a, 0, 1)[..., None]
        rgb = np.broadcast_to(np.asarray(rgb, np.float32), self.img[..., :3].shape)
        self.img[..., :3] = self.img[..., :3] * (1 - a) + rgb * a
        self.img[..., 3] = np.maximum(self.img[..., 3], a[..., 0] * 255)

    def cover(self, d):
        """Anti-aliased coverage of a signed distance (engine px, < 0 inside)."""
        return np.clip(0.5 - d * SC, 0, 1)

    def result(self, shadow=True):
        img = self.img
        if shadow:      # soft shadow on the wall, light from the upper left
            sh = ndimage.shift(ndimage.gaussian_filter(img[..., 3], SC * 0.5), (SC * 0.7, SC * 0.6), order=1)
            out = np.zeros_like(img)
            out[..., 3] = sh * 0.6
            a = img[..., 3:] / 255
            out[..., :3] = img[..., :3]
            out[..., 3] = img[..., 3] + out[..., 3] * (1 - a[..., 0])
            img = out
        img[..., :3] = np.clip(img[..., :3], 0, 255)
        return img, self.x0, self.y0


def _metal(c, base, shade):
    return base[None, None, :] * shade[..., None]


def _bolt(c, x, y, r, base=IRON):
    d = np.hypot(c.X - x, c.Y - y)
    lit = 0.75 + 0.55 * np.clip(((x - r * 0.35 - c.X) + (y - r * 0.35 - c.Y)) / (r * 1.6), -1, 1)
    c.put(c.cover(d - r * 1.25), base * 0.35)
    c.put(c.cover(d - r), _metal(c, base, lit))


def _plate(c, x0, y0, x1, y1, base=IRON, bolts=True, rnd=1.2):
    # rounded rectangle, bevelled: lighter top/left edge, darker bottom/right
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    qx, qy = np.abs(c.X - cx) - hx + rnd, np.abs(c.Y - cy) - hy + rnd
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rnd
    edge = np.clip(-d / 0.9, 0, 1)
    tl = np.clip(((c.X - x0) + (c.Y - y0)) / (hx + hy) - 1, -1, 1)
    shade = 0.92 - 0.10 * tl + 0.25 * (1 - edge) * np.sign(-tl) * 0.8
    noise = ndimage.gaussian_filter(np.random.default_rng(int(x0 * 13 + y0 * 7)).random(c.X.shape), SC * 0.4)
    c.put(c.cover(d + 0.0) , base * 0.30)
    c.put(c.cover(d + 0.45), _metal(c, base, shade * (0.88 + 0.5 * (noise - 0.5))))
    if bolts:
        k = min(hx, hy) * 0.45
        for bx, by in ((x0 + k, y0 + k), (x1 - k, y0 + k), (x0 + k, y1 - k), (x1 - k, y1 - k)):
            _bolt(c, bx, by, min(0.9, k * 0.55))


def _bar(c, xa, ya, xb, yb, w, base=IRON):
    """A forged bar from a to b, w wide, lit across its width."""
    vx, vy = xb - xa, yb - ya
    L = np.hypot(vx, vy); ux, uy = vx / L, vy / L
    t = (c.X - xa) * ux + (c.Y - ya) * uy
    s = -(c.X - xa) * uy + (c.Y - ya) * ux
    d = np.maximum(np.abs(s) - w / 2, np.maximum(-t, t - L))
    across = s / (w / 2)
    lit = 0.95 + 0.35 * np.clip(-across * np.sign(uy - ux + 1e-6), -1, 1) - 0.25 * across ** 2
    c.put(c.cover(d - 0.35), base * 0.30)
    c.put(c.cover(d), _metal(c, base, lit))


def _shaft_h(c, xa, xb, y, r, base=IRON):
    """Horizontal round shaft from xa to xb at height y, radius r: a cylinder lit from above."""
    x0, x1 = min(xa, xb), max(xa, xb)
    d = np.maximum(np.abs(c.Y - y) - r, np.maximum(x0 - c.X, c.X - x1))
    v = np.clip((c.Y - y) / r, -1, 1)
    lit = 0.55 + 0.75 * np.clip(1 - (v + 0.45) ** 2 * 1.6, 0, 1) - 0.25 * np.clip(v, 0, 1)
    c.put(c.cover(d - 0.3), base * 0.28)
    c.put(c.cover(d), _metal(c, base, lit))


def _collar(c, x, y, r, w, base=IRON):
    _shaft_h(c, x - w / 2, x + w / 2, y, r, base)
    for xx in (x - w / 2, x + w / 2):
        c.put(c.cover(np.maximum(np.abs(c.X - xx) - 0.18, np.abs(c.Y - y) - r)), base * 0.3)


def hub_nut(R, base=IRON):
    """Nut and washer on the gear axle (drawn over the turning gear, it does not turn).
    Returns the image centred on the hub, side 2*R*0.42 engine px."""
    s = R * 0.42
    c = Canvas(-s, -s, s, s)
    d = np.hypot(c.X, c.Y)
    lit = 0.8 + 0.45 * np.clip(-(c.X + c.Y) / (s * 1.2), -1, 1)
    c.put(c.cover(d - s * 0.80), base * 0.30)
    c.put(c.cover(d - s * 0.72), _metal(c, base * 0.9 + IRON * 0.1, lit * 0.9))
    # hexagonal nut
    ang = np.arctan2(c.Y, c.X)
    hexd = d * np.cos((ang % (np.pi / 3)) - np.pi / 6) - s * 0.42
    face = np.clip(np.cos(np.round(ang / (np.pi / 3)) * (np.pi / 3) + 2.36) * 0.5 + 0.9, 0.5, 1.3)
    c.put(c.cover(hexd + 0.25), IRON * 0.25)
    c.put(c.cover(hexd + 0.55), _metal(c, IRON, face))
    # the threaded end of the axle
    c.put(c.cover(d - s * 0.17), _metal(c, IRON, 0.7 + 0.5 * np.clip(-(c.X + c.Y) / s * 3, -1, 1)))
    img, _, _ = c.result(shadow=False)
    return img


def shaft(cx, cy, R, side, length, base=IRON):
    """A drive shaft leaving the gear axle sideways (side -1 left, +1 right), held by a pillow
    block and running into the wall through a bolted iron flange."""
    r = max(0.9, R * 0.11)
    xe = cx + side * length
    fl = r * 3.4                                   # flange half size
    c = Canvas(min(cx, xe) - fl - 2, cy - fl - 2, max(cx, xe) + fl + 2, cy + fl + 3)
    # the flange on the wall, with the dark hole the shaft goes into
    _plate(c, xe - fl * 0.55, cy - fl, xe + fl * 0.55, cy + fl, base, bolts=False, rnd=1.0)
    for by in (cy - fl * 0.72, cy + fl * 0.72):
        _bolt(c, xe, by, 0.75)
    hole = np.hypot((c.X - xe) / 1.0, (c.Y - cy)) - r * 1.45
    c.put(c.cover(hole), np.array((14, 12, 14), np.float32))
    c.put(np.clip(1 - np.abs(hole + 0.35) * 2.2, 0, 1) * 0.6, base * 0.5)     # lip
    _shaft_h(c, cx, xe - side * r * 0.4, cy, r, base)
    # shadow of the shaft going into the hole
    c.put(c.cover(np.maximum(np.hypot(c.X - xe, c.Y - cy) - r * 1.4, -(c.Y - cy))) * 0.5, np.zeros(3))
    # pillow block half way, bolted to the wall
    xm = cx + side * max(R * 1.25, length * 0.55)
    if abs(xm - xe) > fl * 0.8 + 2:
        _plate(c, xm - r * 2.4, cy - r * 1.6, xm + r * 2.4, cy + r * 3.2, base, bolts=False, rnd=0.6)
        _bolt(c, xm - r * 1.6, cy + r * 2.3, 0.6); _bolt(c, xm + r * 1.6, cy + r * 2.3, 0.6)
        _collar(c, xm, cy, r * 1.45, r * 2.2, base)
    # collar where the shaft meets the gear hub
    _collar(c, cx + side * (R * 0.98), cy, r * 1.3, r * 1.6, base)
    return c.result()


def bracket(cx, cy, R, base=IRON):
    """A forged A-frame bolted to the wall under the gear, holding its axle."""
    w = max(1.4, R * 0.16)
    foot = cy + R * 1.18
    spread = R * 0.95
    c = Canvas(cx - spread - 4, cy - w * 2, cx + spread + 4, foot + 3)
    for sx in (-1, 1):
        _bar(c, cx, cy, cx + sx * spread, foot, w, base)
    _bar(c, cx - spread * 0.62, cy + (foot - cy) * 0.62, cx + spread * 0.62, cy + (foot - cy) * 0.62, w * 0.7, base)
    _plate(c, cx - spread - 2.4, foot - 1.6, cx + spread + 2.4, foot + 1.8, base, bolts=False, rnd=0.6)
    for bx in (cx - spread - 0.9, cx - spread * 0.35, cx + spread * 0.35, cx + spread + 0.9):
        _bolt(c, bx, foot + 0.1, 0.62)
    # bearing ring round the axle (behind the gear, its rim shows past the hub)
    d = np.hypot(c.X - cx, c.Y - cy)
    c.put(c.cover(d - w * 1.6), base * 0.3)
    c.put(c.cover(d - w * 1.35), _metal(c, base, 0.9 + 0.35 * np.clip(-(c.X - cx + c.Y - cy) / w, -1, 1)))
    return c.result()


def wall_flange(cx, cy, R, base=IRON):
    """A big round flange plate bolted to the wall behind the gear: its ring of bolts shows
    between the teeth and around the rim (the axle goes into the wall)."""
    fr = R * 1.16
    c = Canvas(cx - fr - 2, cy - fr - 2, cx + fr + 3, cy + fr + 3)
    d = np.hypot(c.X - cx, c.Y - cy)
    lit = 0.85 + 0.3 * np.clip(-(c.X - cx + c.Y - cy) / fr, -1, 1)
    noise = ndimage.gaussian_filter(np.random.default_rng(int(cx * 7 + cy)).random(c.X.shape), SC * 0.5)
    c.put(c.cover(d - fr), base * 0.3)
    c.put(c.cover(d - fr + 0.45), _metal(c, base * 0.8, lit * (0.85 + 0.6 * (noise - 0.5))))
    c.put(np.clip(1 - np.abs(d - fr * 0.93) * 3, 0, 1) * 0.5, base * 0.35)
    n = 12
    for k in range(n):
        a = 2 * np.pi * (k + 0.5) / n
        _bolt(c, cx + np.cos(a) * fr * 0.965 * 0.99, cy + np.sin(a) * fr * 0.965 * 0.99, 0.7)
    return c.result()


def repair_teeth(g):
    """(0.67.5, user) The big brass gear of the clockwork sheet lost its top teeth (cut by the
    sheet edge and by the pink light leak): the wheel is made square around its axle and the
    missing outer ring is taken from the same wheel turned half round (its teeth are even)."""
    from scipy import ndimage
    a = g[..., 3]
    ys, xs = np.nonzero(a > 128)
    x0, x1, y1 = xs.min(), xs.max(), ys.max()
    R = (x1 - x0 + 1) / 2
    cx, cy = (x0 + x1) / 2, y1 - R + 0.5
    n = int(np.ceil(2 * R)) + 4
    out = np.zeros((n, n, 4), np.float32)
    ox, oy = int(round(n / 2 - cx)), int(round(n / 2 - cy))
    sy0, sx0 = max(0, -oy), max(0, -ox)
    h, w = min(g.shape[0] - sy0, n - oy - sy0), min(g.shape[1] - sx0, n - ox - sx0)
    out[oy + sy0:oy + sy0 + h, ox + sx0:ox + sx0 + w] = g[sy0:sy0 + h, sx0:sx0 + w]
    rot = out[::-1, ::-1]
    yy, xx = np.mgrid[:n, :n]
    r = np.hypot(xx - (n - 1) / 2, yy - (n - 1) / 2)
    take = (rot[..., 3] > out[..., 3] + 20) & (r > R * 0.7)
    take = ndimage.binary_dilation(take, iterations=1) & (rot[..., 3] > 0)
    out[take] = rot[take]
    return out
