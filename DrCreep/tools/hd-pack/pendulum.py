"""(0.71.0, user) The library's grandfather clock with a swinging pendulum.

The painted clock (roomkit sheet biblioteca_oggetti3.jpg, cell 'pendola', 222 x 676) has the
pendulum hanging still in its glass case: rod at x ~106.5 from the top of the case (y 283)
down to the brass bob (x 88-129, y 436-492). split() paints the rod and the bob out of the
case (each row filled from the case on either side) and cuts them out as a sprite; frames()
swings that sprite about its pivot. The weight on its chain (x ~117) stays in the clock.
"""
import numpy as np
from scipy import ndimage

PIVOT = (106.5, 283.0)              # top of the rod, sprite px
CASE = (70, 280, 150, 500)          # the glass case: x0, y0, x1, y1 (the event box)
ROD = (103, 110, 283, 440)          # band holding the rod: x0, x1, y0, y1
BOB = (108.5, 464.0, 24.0)          # centre and radius of the bob (with its ring)


def _mask(shape):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w]
    rod = (xx >= ROD[0]) & (xx < ROD[1]) & (yy >= ROD[2]) & (yy < ROD[3])
    bob = (xx - BOB[0]) ** 2 + (yy - BOB[1]) ** 2 <= BOB[2] ** 2
    return rod, bob


def _brass(img):
    """Brass pixels of the bob and of its glow on the floor of the case."""
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = (r > 70) & (r - b > 30) & (g > 45) & (yy >= 430) & (yy < 506) & (xx >= 80) & (xx < 140)
    return ndimage.binary_dilation(m, iterations=1)


def split(spr):
    """(clock without pendulum, pendulum sprite of the same size)."""
    img = spr.astype(np.float32).copy()
    lum = img[..., :3].mean(-1)
    rod, bob = _mask(lum.shape)
    # the pendulum itself: the bob whole, from the rod band only what stands out of the case
    bg = np.median(np.concatenate([img[:, ROD[0] - 6:ROD[0] - 1, :3], img[:, ROD[1] + 1:ROD[1] + 3, :3]], 1), 1)
    diff = np.abs(img[..., :3] - bg[:, None, :]).max(-1)
    a_rod = np.clip((diff - 6) / 18, 0, 1) * rod
    a_bob = ndimage.gaussian_filter(bob.astype(np.float32), 0.7)
    pend = img.copy()
    pend[..., 3] = np.maximum(a_rod, a_bob) * 255
    # the case behind it: each row filled across from its two sides
    clean = img.copy()
    hole = ndimage.binary_dilation(rod | bob, iterations=2) | ndimage.binary_dilation(_brass(img), iterations=2)
    rng = np.random.default_rng(7)
    for y in np.nonzero(hole.any(1))[0]:
        xs = np.nonzero(hole[y])[0]
        x0, x1 = xs.min() - 1, xs.max() + 1
        left, right = img[y, x0 - 2:x0 + 1, :3].mean(0), img[y, x1:x1 + 3, :3].mean(0)
        if y < 430:
            right = left            # the thin rod: the weight is just right of it
        t = np.linspace(0, 1, x1 - x0 + 1)[:, None]
        fill = left * (1 - t) + right * t
        fill += rng.normal(0, 1.5, fill.shape)            # the grain of the dark wood
        clean[y, x0:x1 + 1, :3] = np.where(hole[y, x0:x1 + 1, None], fill, img[y, x0:x1 + 1, :3])
    # soft dark back of the case where the bob hung (no ghost of it)
    clean[..., :3] = ndimage.uniform_filter(clean[..., :3], (3, 3, 1)) * hole[..., None] + clean[..., :3] * ~hole[..., None]
    return clean, pend


def frames(pend, n=32, amp=4.5):
    """n frames of a full swing (amp degrees each side), cut to the case box, transparent
    around the pendulum. Frame i: angle amp * sin(2 pi i / n)."""
    x0, y0, x1, y1 = CASE
    px, py = PIVOT
    out = []
    for i in range(n):
        ang = np.radians(amp * np.sin(2 * np.pi * i / n))
        c, s = np.cos(ang), np.sin(ang)
        # output (y, x) -> input (y, x): rotate about the pivot
        m = np.array([[c, s], [-s, c]])
        off = np.array([py, px]) - m @ np.array([py, px])
        f = np.stack([ndimage.affine_transform(pend[..., k], m, offset=off, order=1, mode='constant')
                      for k in range(4)], -1)
        # a soft shadow on the back of the case, a little right and below
        sh = ndimage.shift(ndimage.gaussian_filter(f[..., 3], 2.0), (3, 4), order=1) * 0.45
        g = np.zeros_like(f)
        g[..., 3] = sh
        a = f[..., 3:4] / 255
        rgb = f[..., :3] * a
        alpha = f[..., 3] + sh * (1 - f[..., 3] / 255)
        g[..., :3] = np.where(alpha[..., None] > 0, rgb / np.maximum(alpha[..., None] / 255, 1e-3), 0)
        g[..., 3] = alpha
        out.append(g[y0:y1, x0:x1].copy())
    return out
