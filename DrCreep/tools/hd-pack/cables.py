"""Loose cables of the laboratories (0.48.0): rubber-covered cables hanging in a catenary
between two ceramic insulators on iron wall brackets ("joints"). Drawn in code; cable()
returns (rgba float32 array, x0, y0) with the top-left corner in engine px of the room."""
import numpy as np
from scipy import ndimage

SC = 8
IVORY = np.array((206, 192, 160), np.float32)
IRON = np.array((70, 70, 76), np.float32)
RUBBER = np.array((34, 30, 32), np.float32)


def catenary(xa, ya, xb, yb, sag, n=64):
    t = np.linspace(0, 1, n)
    x = xa + (xb - xa) * t
    y = ya + (yb - ya) * t + sag * 4 * t * (1 - t)
    return np.stack([x, y], 1)


def _dist_poly(X, Y, pts):
    """Distance of every pixel to a polyline (engine px)."""
    d = np.full(X.shape, 1e9, np.float32)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        vx, vy = x1 - x0, y1 - y0
        L2 = vx * vx + vy * vy + 1e-9
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / L2, 0, 1)
        d = np.minimum(d, np.hypot(X - x0 - t * vx, Y - y0 - t * vy))
    return d


def _put(img, cov, col):
    a = np.clip(cov, 0, 1)[..., None]
    img[..., :3] = img[..., :3] * (1 - a) + np.asarray(col, np.float32) * a
    img[..., 3] = np.maximum(img[..., 3], a[..., 0] * 255)


def _insulator(img, X, Y, x, y, up=True):
    """Ribbed ceramic knob on a small iron bracket bolted to the wall; the cable is tied at
    (x, y), the knob's neck."""
    k = 1 if up else -1
    # bracket: a short bar to the wall plate
    _put(img, np.clip(0.5 - (np.maximum(np.abs(X - x) - 0.45, np.abs(Y - (y + k * 2.2)) - 1.6)) * SC, 0, 1), IRON * 0.8)
    plate = np.maximum(np.abs(X - x) - 1.6, np.abs(Y - (y + k * 3.6)) - 0.7)
    _put(img, np.clip(0.5 - plate * SC, 0, 1), IRON)
    for bx in (x - 1.1, x + 1.1):
        _put(img, np.clip(0.5 - (np.hypot(X - bx, Y - (y + k * 3.6)) - 0.35) * SC, 0, 1), IRON * 1.6)
    # the knob: three ribs of glazed ceramic
    for i, w in enumerate((1.5, 1.25, 1.0)):
        yc = y - k * (0.2 + i * 0.85) + k * 0.9
        d = np.hypot((X - x) / w, (Y - yc) / 0.55) - 1
        lit = 0.6 + 0.6 * np.clip(-(X - x) / w - (Y - yc), -0.8, 1)
        _put(img, np.clip(0.5 - d * SC * 0.6, 0, 1), IVORY[None, None, :] * lit[..., None] * 0.9)


def cable(xa, ya, xb, yb, sag, seed=0, coil=False):
    """A cable between insulators at a and b. coil=True: it also drops in a few loose turns
    along the way (a spare coil hung on the line)."""
    pts = catenary(xa, ya, xb, yb, sag)
    m = 6
    x0, y0 = min(xa, xb) - m, min(ya, yb) - m
    x1, y1 = max(xa, xb) + m, max(ya, yb) + sag + m + (8 if coil else 0)
    H, W = int((y1 - y0) * SC), int((x1 - x0) * SC)
    yy, xx = np.mgrid[:H, :W]
    X, Y = x0 + (xx + 0.5) / SC, y0 + (yy + 0.5) / SC
    img = np.zeros((H, W, 4), np.float32)
    r = 0.72
    if coil:
        # a hanging coil: loops round the lowest point
        rng = np.random.default_rng(seed)
        mid = len(pts) // 2 + int(rng.integers(-8, 8))
        cx, cy = pts[mid]
        loops = []
        for t in np.linspace(0, 2 * np.pi * 2.5, 90):
            loops.append((cx + np.sin(t) * 2.2, cy + 1.6 + t * 0.45 + np.cos(t) * 0.9))
        loops = np.array(loops)
        pts = np.concatenate([pts[:mid], loops, loops[::-1][1:], pts[mid:]])
    d = _dist_poly(X, Y, pts)
    # shadow on the wall
    sh = ndimage.shift(ndimage.gaussian_filter(np.clip(0.5 - (d - r) * SC, 0, 1), SC * 0.5), (SC * 1.0, SC * 0.7), order=1)
    img[..., 3] = sh * 140
    # rubber, with a thin highlight along the top of the cable
    _put(img, np.clip(0.5 - (d - r) * SC, 0, 1), RUBBER)
    hl = _dist_poly(X, Y - 0.22 * np.ones_like(Y) * 0 + 0.25, pts)
    _put(img, np.clip(0.5 - (hl - 0.16) * SC, 0, 1) * 0.55, (120, 116, 118))
    _insulator(img, X, Y, xa, ya)
    _insulator(img, X, Y, xb, yb)
    img[..., :3] = np.clip(img[..., :3] * 0.9, 0, 255)
    return img, x0, y0
