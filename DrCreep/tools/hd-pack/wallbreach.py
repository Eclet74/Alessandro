"""Wall breach for the crypt roots (0.48.0): the root sprite is cut flat at the top (edge of the
AI sheet). Here the wall has given way above it: a ragged hole of dark earth framed by broken
bricks, the roots coming out of the soil, a few clods and crumbs falling over them."""
import numpy as np
from scipy import ndimage

STONE = np.array((104, 112, 98), np.float32)
EARTH = np.array((52, 38, 26), np.float32)


def _over(dst, src_rgb, a):
    a = np.clip(a, 0, 1)[..., None]
    dst[..., :3] = dst[..., :3] * (1 - a) + src_rgb * a
    dst[..., 3] = np.maximum(dst[..., 3], a[..., 0] * 255)


def breach(roots, seed=7):
    h, w = roots.shape[:2]
    P = int(h * 0.20)                                 # room for the hole above the cut
    H, W = h + P, w
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    # ragged outline of the hole: an ellipse with low-frequency noise on its radius
    cx, cy, rx, ry = W * 0.5, P + h * 0.08, W * 0.47, P + h * 0.06
    ang = np.arctan2((yy - cy) / ry, (xx - cx) / rx)
    wob = np.zeros_like(ang)
    for k, amp in ((3, 0.06), (5, 0.05), (9, 0.035), (17, 0.02)):
        wob += amp * np.sin(k * ang + rng.uniform(0, 6.28))
    r = np.hypot((xx - cx) / rx, (yy - cy) / ry) - (1 + wob)
    out = np.zeros((H, W, 4), np.float32)
    # 1) broken bricks round the hole: a band of chunky blocks (cells of a jittered grid)
    band = (r > -0.03) & (r < 0.24)
    bw, bh = W * 0.12, h * 0.055
    row = np.floor(yy / bh)
    col = np.floor((xx + (row % 2) * bw / 2) / bw)
    cid = (row * 97 + col).astype(np.int64)
    tone = 0.75 + 0.45 * ((cid * 2654435761) % 1000) / 1000
    gx = (xx + (row % 2) * bw / 2) % bw; gy = yy % bh
    mortar = (gx < 2.5) | (gy < 2.5)
    lit = np.where(gy < 6, 1.25, np.where(gy > bh - 6, 0.7, 1.0))
    # bricks bitten away irregularly at the outer edge
    keep = band & (r < 0.05 + 0.19 * (((cid * 40503) % 1000) / 1000))
    stone = STONE[None, None, :] * (tone * lit)[..., None]
    stone[mortar] = STONE * 0.35
    _over(out, stone, keep.astype(np.float32))
    # 2) the hole: dark soil, darker deep inside, with pebbles
    hole = r <= 0
    n = ndimage.gaussian_filter(rng.random((H, W)), 3)
    depth = np.clip(-r * 3, 0, 1)
    soil = EARTH[None, None, :] * (0.95 - 0.55 * depth[..., None]) * (0.75 + 0.6 * (n[..., None] - 0.5))
    _over(out, soil, hole.astype(np.float32))
    for _ in range(26):
        px, py = rng.uniform(cx - rx * 0.85, cx + rx * 0.85), rng.uniform(cy - ry * 0.85, cy - ry * 0.1)
        pr = rng.uniform(1.5, 3.2) * W / 400
        d = np.hypot((xx - px) / 1.5, yy - py)
        m = (d < pr) & hole
        _over(out, np.array((74, 68, 60), np.float32) * np.where(yy < py - pr * 0.3, 1.2, 0.85)[..., None], m.astype(np.float32))
    # inner shadow under the broken rim
    rim_sh = np.clip(1 - np.abs(r + 0.04) / 0.08, 0, 1) * hole
    _over(out, np.zeros(3, np.float32), rim_sh * 0.6)
    # 3) the roots, coming out of the soil
    rt = np.zeros((H, W, 4), np.float32); rt[P:] = roots
    _over(out, rt[..., :3], rt[..., 3] / 255)
    # 4) a mound of clods over the cut: overlapping lumps along the top of the roots
    xs = np.nonzero(roots[:6, :, 3].max(axis=0) > 60)[0]
    x0, x1 = (xs.min(), xs.max()) if len(xs) else (W * 0.2, W * 0.8)
    for _ in range(120):
        px = rng.uniform(x0 - 6, x1 + 6)
        py = P + rng.normal(0, h * 0.022)
        rr = rng.uniform(0.012, 0.032) * h
        d = np.hypot((xx - px) / 1.3, yy - py)
        m = np.clip(rr - d, 0, 1) * (r < 0.0)
        shade = 0.65 + 0.55 * np.clip((py - yy) / rr, -1, 1)
        n2 = 0.85 + 0.3 * rng.random()
        _over(out, EARTH[None, None, :] * (shade * n2)[..., None], m)
    # crumbs falling over the roots
    for _ in range(25):
        px = rng.uniform(cx - rx * 0.8, cx + rx * 0.8)
        py = rng.uniform(P, P + h * 0.25)
        d = np.hypot(xx - px, yy - py)
        m = d < rng.uniform(1.2, 2.6) * W / 400
        _over(out, EARTH * 1.2, m.astype(np.float32))
    # outline on the outer edge of the bricks
    a = out[..., 3] > 100
    e = a & ~ndimage.binary_erosion(a, iterations=2)
    out[..., :3][e] *= 0.35
    return np.clip(out, 0, 255)
