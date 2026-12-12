"""Tesla coil column (0.48.0): replaces the second Jacob's ladder of the laboratories, which
looked the same as the first one. Drawn in code: a wooden plinth with brass trim, a tall stack
of silver discs on a dark core, brass collars and a glass bulb on top with a warm filament.
Every now and then the bulb flares and small blue arcs crawl over it (tesla_frames)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

WOOD = np.array((92, 52, 28), np.float32)
BRASS = np.array((190, 142, 60), np.float32)
SILVER = np.array((206, 192, 160), np.float32)     # glazed ivory ceramic
IRON = np.array((60, 60, 66), np.float32)


def _cyl(xn):
    """Light across a cylinder seen from the front (xn -1..1), lit from the upper left."""
    return np.clip(0.42 + 0.85 * np.clip(1 - (xn + 0.38) ** 2 * 1.3, 0, 1) - 0.12 * np.clip(xn, 0, 1), 0.25, 1.35)


def column(H=420):
    """RGBA float32 image (H high, about 0.42 H wide) of the coil, front view."""
    W = int(H * 0.42)
    img = np.zeros((H, W, 4), np.float32)
    yy, xx = np.mgrid[:H, :W]
    cx = (W - 1) / 2
    u = 1 - (yy + 0.5) / H                     # 0 at the bottom, 1 at the top

    def band(u0, u1, half, base, light=None, rough=0.0):
        xn = (xx - cx) / half
        m = (u >= u0) & (u < u1) & (np.abs(xn) <= 1)
        # soft anti-aliased sides
        cov = np.clip((1 - np.abs(xn)) * half + 0.5, 0, 1) * m
        sh = _cyl(np.clip(xn, -1, 1)) if light is None else light(xn)
        col = base[None, None, :] * sh[..., None]
        if rough:
            col *= 1 + rough * (np.random.default_rng(int(u0 * 1000)).random((H, W, 1)) - 0.5)
        a = cov[..., None]
        img[..., :3] = img[..., :3] * (1 - a) + col * a
        img[..., 3] = np.maximum(img[..., 3], cov * 255)

    def line(u_, half, col, th=1.0):
        m = (np.abs(u - u_) * H < th) & (np.abs(xx - cx) <= half)
        img[..., :3][m] = col

    # plinth: two steps of dark polished wood with brass trim
    band(0.0, 0.045, W * 0.49, WOOD * 0.8, rough=0.18)
    band(0.045, 0.075, W * 0.42, WOOD, rough=0.18)
    line(0.045, W * 0.49, BRASS * 0.9, H * 0.004)
    line(0.075, W * 0.42, BRASS * 1.05, H * 0.004)
    # wood grain on the plinth
    g = ndimage.gaussian_filter(np.random.default_rng(3).random((H, W)), (0.6, 9))
    m = u < 0.075
    img[..., :3][m] *= (0.85 + 0.6 * (g[m] - 0.5))[:, None]
    # brass foot and iron collar
    band(0.075, 0.105, W * 0.30, BRASS)
    band(0.105, 0.125, W * 0.24, IRON)
    # dark core behind the coil
    band(0.125, 0.66, W * 0.16, IRON * 0.6)
    # the stack of discs: thin ellipses seen slightly from above
    n = 17
    for i in range(n):
        uc = 0.135 + (0.645 - 0.135) * (i + 0.5) / n
        taper = 1 - 0.22 * (i / (n - 1)) ** 1.4
        a_ = W * 0.40 * taper                     # half width
        b_ = H * 0.0075                           # half height of the ellipse
        th = H * 0.006                            # disc thickness
        yc = (1 - uc) * H
        xn = (xx - cx) / a_
        top = ((xx - cx) / a_) ** 2 + ((yy - yc) / b_) ** 2 <= 1
        side = (np.abs(xn) <= 1) & (yy >= yc) & (yy <= yc + th + b_ * np.sqrt(np.clip(1 - xn ** 2, 0, 1)))
        sh = _cyl(np.clip(xn, -1, 1))
        for msk, col in ((side, SILVER * 0.50), (top, SILVER * 0.92)):
            c = col[None, None, :] * sh[..., None]
            img[..., :3][msk] = c[msk]
            img[..., 3][msk] = 255
        # dark rim line under each disc
        rim = (np.abs(xn) <= 1) & (np.abs(yy - (yc + th + b_ * np.sqrt(np.clip(1 - xn ** 2, 0, 1)))) < 1.2)
        img[..., :3][rim] = SILVER * 0.25
    # brass collar, glass neck
    band(0.655, 0.69, W * 0.26, BRASS)
    line(0.672, W * 0.26, BRASS * 0.55, H * 0.003)
    band(0.69, 0.705, W * 0.20, IRON)
    r, by = bulb(H, W)
    band(0.705, 1 - (by + r * 0.85) / H, W * 0.10, np.array((120, 150, 150), np.float32))
    # the bulb
    d = np.hypot(xx - cx, yy - by)
    glass = d <= r
    a = np.clip(r - d + 0.5, 0, 1)
    rim = np.clip(1 - np.abs(d - r * 0.93) / (r * 0.10), 0, 1)
    body = np.array((150, 175, 170), np.float32)
    col = body * (0.35 + 0.5 * rim[..., None])
    al = (0.55 + 0.4 * rim) * a
    img[..., :3] = np.where(glass[..., None], img[..., :3] * (1 - al[..., None]) + col * al[..., None], img[..., :3])
    img[..., 3] = np.maximum(img[..., 3], al * 255)
    # warm filament and its glow inside the glass
    gl = np.exp(-(d / (r * 0.45)) ** 2) * glass
    img[..., :3] += np.array((255, 190, 110), np.float32) * gl[..., None] * 0.55
    fil = (np.abs(yy - by - np.sin((xx - cx) / r * 9) * r * 0.06) < 1.3) & (np.abs(xx - cx) < r * 0.35)
    img[..., :3][fil] = (255, 230, 170)
    # highlight on the glass
    hl = np.exp(-(((xx - cx + r * 0.42) / (r * 0.16)) ** 2 + ((yy - by + r * 0.45) / (r * 0.26)) ** 2))
    img[..., :3] += 255 * 0.6 * hl[..., None] * glass[..., None]
    # top terminal: a small brass cap and ball
    band((1 - (by - r * 0.95) / H), (1 - (by - r * 1.15) / H), W * 0.05, BRASS)
    d2 = np.hypot(xx - cx, yy - (by - r * 1.28))
    m2 = d2 <= r * 0.17
    img[..., :3][m2] = (BRASS * (0.6 + 0.7 * np.clip(-(xx - cx + yy - (by - r * 1.28)) / (r * 0.2), 0, 1)[..., None]))[m2]
    img[..., 3][m2] = 255
    # dark outline, as on the painted sprites
    a = img[..., 3] > 100
    edge = a & ~ndimage.binary_erosion(a, iterations=max(1, H // 160))
    img[..., :3][edge] *= 0.25
    out_ = ndimage.binary_dilation(a, iterations=max(1, H // 200)) & ~a
    img[..., :3][out_] = (18, 14, 16); img[..., 3][out_] = 255
    img[..., :3] = np.clip(img[..., :3] * 0.9, 0, 255)
    return img


def bulb(H, W):
    r = min(H * 0.085, W * 0.40)
    return r, r * 1.6


def tesla_frames(s, SC, n=12, seed=5):
    """Frames (sprite size): the bulb flares and thin blue arcs crawl from its top ball and
    over the glass, then die out."""
    H, W = s.shape[:2]
    r, by = bulb(H, W)
    cx = (W - 1) / 2
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[:H, :W]
    d = np.hypot(xx - cx, yy - by)
    out = []
    for f in range(n):
        env = np.sin(np.pi * (f + 0.5) / n) ** 0.8
        im = np.zeros((H, W, 4), np.float32)
        glow = np.exp(-(d / (r * 1.25)) ** 2) * env
        im[..., :3] = (255, 225, 170)
        im[..., 3] = glow * 170
        pim = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(pim)
        for k in range(2 if f % 3 else 3):
            a0 = rng.uniform(-0.15, 0.55) * np.pi if rng.random() < 0.5 else rng.uniform(0.45, 1.15) * np.pi
            x0, y0 = cx, by - r * 1.28
            pts = [(x0, y0)]
            L = r * rng.uniform(0.9, 1.9) * env
            for t in np.linspace(0.2, 1, 5):
                pts.append((x0 + np.cos(a0) * L * t + rng.normal() * r * 0.12,
                            y0 + np.sin(a0) * L * t * 0.7 + rng.normal() * r * 0.12))
            w = max(1, int(SC * 0.30))
            dr.line(pts, fill=(140, 150, 255, 120), width=w * 3)
            dr.line(pts, fill=(225, 230, 255, 255), width=w)
        arc = np.asarray(pim, np.float32)
        aa = arc[..., 3:] / 255
        im[..., :3] = im[..., :3] * (1 - aa) + arc[..., :3] * aa
        im[..., 3] = np.maximum(im[..., 3], arc[..., 3])
        out.append(im)
    return out
