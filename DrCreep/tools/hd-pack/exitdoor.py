"""
Castle exit (gfx 150, the "porta_uscita" object): the same stone arch as the doors between
rooms, made recognisable as the castle gate, with a massive wooden double door in place of the
portcullis.

  exit_frame(frame, sc)        the arch of gfx_6 with warm flame lanterns (instead of the green
                               ones) and a small carved skull on the keystone
  door_leaves(mask, sc, e)     the two oak leaves with iron straps, studs and ring handles,
                               closed (e = 0) or swung into the tunnel (e = 1)

The leaves open inwards: each one turns on its jamb hinge, so it gets narrower, its free edge
recedes (a little shorter) and it turns away from the light (darker).
Style (riferimenti/OBIETTIVO-GRAFICO.md): painted look, light from the upper left, warm
lanterns against the cold blue-violet stone.
"""
import math
import numpy as np

from props import Canvas

OAK = np.array([96, 60, 34], np.float32)
OAK_DARK = np.array([46, 28, 16], np.float32)
IRON = np.array([58, 56, 58], np.float32)
IRON_LIGHT = np.array([150, 146, 140], np.float32)
IRON_DARK = np.array([18, 17, 18], np.float32)


def _hash(a, b, seed=0):
    a = np.asarray(a, np.int64); b = np.asarray(b, np.int64)
    h = (a * 374761393 + b * 668265263 + seed * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def exit_frame(frame, sc):
    """frame: gfx_6 HD (H, W, 4) float. Returns the exit frame."""
    out = frame.copy()
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    green = np.clip((g - np.maximum(r, b) + 4) / 24.0, 0, 1) * (out[..., 3] > 0)
    lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255.0
    warm = np.stack([np.clip(lum * 1.9, 0, 1) * 255, np.clip(lum * 1.25, 0, 1) * 200,
                     np.clip(lum * 0.6, 0, 1) * 120], -1)
    neutral = np.stack([lum * 255 * 0.95, lum * 255 * 0.92, lum * 255 * 1.05], -1)
    # strong green (the lantern glass and flame) -> flame colours; the green glow on the stone
    # -> warm light; the rest stays as it is
    strong = np.clip((g - np.maximum(r, b) - 50) / 60.0, 0, 1)
    tgt = warm * strong[..., None] + (neutral * 0.55 + warm * 0.45) * (1 - strong[..., None])
    out[..., :3] = out[..., :3] * (1 - green[..., None]) + tgt * green[..., None]

    # carved skull on the keystone (engine px: keystone around x 18..22, y 0..6)
    c = Canvas(40, 32, sc)
    cx, cy = 20.0, 2.9
    bone, shade, hole = (170, 164, 176, 255), (108, 102, 122, 255), (24, 20, 30, 255)
    c.circle(cx + 0.15, cy + 0.2, 1.55, (40, 34, 52, 160))                 # cut shadow
    c.circle(cx, cy, 1.5, shade)
    c.circle(cx - 0.12, cy - 0.15, 1.32, bone)
    c.poly([(cx - 0.8, cy + 0.6), (cx + 0.8, cy + 0.6), (cx + 0.6, cy + 1.95), (cx - 0.6, cy + 1.95)], bone, outline=shade, width=0.12)
    c.circle(cx - 0.55, cy + 0.05, 0.42, hole)
    c.circle(cx + 0.55, cy + 0.05, 0.42, hole)
    c.poly([(cx, cy + 0.55), (cx - 0.2, cy + 0.95), (cx + 0.2, cy + 0.95)], hole)
    for k in (-0.4, 0.0, 0.4):
        c.line([(cx + k, cy + 1.35), (cx + k, cy + 1.9)], shade, 0.1)
    sk = c.result()
    a = sk[..., 3:4] / 255.0
    out[..., :3] = out[..., :3] * (1 - a) + sk[..., :3] * a
    out[..., 3] = np.maximum(out[..., 3], sk[..., 3])
    return out


def _door_texture(mask, sc):
    """Closed door, full frame size: oak planks, iron straps, studs, ring handles."""
    H, W = mask.shape
    ys, xs = np.nonzero(mask > 0.5)
    x0, x1, top, bot = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cx = (x0 + x1) / 2.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    e = sc                                         # one engine pixel
    # planks: 6 per leaf, a dark seam between them, wood grain along them
    pw = (cx - x0) / 6.0
    side = np.where(xx < cx, xx - x0, xx - cx)
    k = np.floor(side / pw)
    f = side / pw - k
    grain = (0.75 * _hash(k + (xx >= cx) * 50, np.floor(yy / (e * 0.6)), 3) +
             0.25 * _hash(np.floor(xx / (e * 0.35)), np.floor(yy / (e * 2.2)), 5))
    tone = 0.82 + 0.22 * _hash(k + (xx >= cx) * 50, 0, 7) + 0.16 * (grain - 0.5)
    col = OAK[None, None] * tone[..., None]
    seam = np.clip(1 - np.minimum(f, 1 - f) * pw / (0.22 * e), 0, 1)
    col = col * (1 - 0.65 * seam[..., None])
    col += np.clip(1 - np.abs(f - 0.12) * pw / (0.18 * e), 0, 1)[..., None] * 18     # lit plank edge
    # light from the upper left, dark at the bottom; recess shadow inside the arch
    v = (yy - top) / (bot - top)
    col *= (1.08 - 0.35 * v - 0.12 * (xx - x0) / (x1 - x0))[..., None]
    # straps: two horizontal iron bands on each leaf, with studs
    for sv in (0.32, 0.78):
        sy = top + sv * (bot - top)
        band = np.clip(1 - np.abs(yy - sy) / (0.75 * e), 0, 1) > 0
        bandc = IRON + (IRON_LIGHT - IRON) * np.clip((sy - yy) / (0.75 * e), 0, 1)[..., None] * 0.6
        hinge_gap = np.abs(xx - cx) < 0.35 * e
        m = band & ~hinge_gap
        col = np.where(m[..., None], bandc, col)
        edge = (np.abs(np.abs(yy - sy) - 0.75 * e) < 0.18 * e) & ~hinge_gap
        col = np.where(edge[..., None], IRON_DARK, col)
        for n in range(12):
            sx = x0 + (n + 0.5) * (x1 - x0) / 12
            if abs(sx - cx) < 0.8 * e:
                continue
            r = np.hypot(xx - sx, yy - sy)
            d = r < 0.42 * e
            hl = np.hypot(xx - sx + 0.13 * e, yy - sy + 0.13 * e) < 0.16 * e
            col = np.where(d[..., None], IRON_DARK + 30, col)
            col = np.where((d & hl)[..., None], IRON_LIGHT, col)
    # rows of studs on the planks between the straps
    for sv in (0.12, 0.55):
        sy = top + sv * (bot - top)
        for n in range(6):
            sx = x0 + (n + 0.5) * (x1 - x0) / 6
            r = np.hypot(xx - sx, yy - sy)
            col = np.where((r < 0.32 * e)[..., None], IRON_DARK + 24, col)
            col = np.where((np.hypot(xx - sx + 0.1 * e, yy - sy + 0.1 * e) < 0.12 * e)[..., None], IRON_LIGHT, col)
    # central seam between the leaves
    col = np.where((np.abs(xx - cx) < 0.22 * e)[..., None], OAK_DARK * 0.5, col)
    # ring handles
    for hx in (cx - 1.4 * e, cx + 1.4 * e):
        hy = top + 0.6 * (bot - top)
        r = np.hypot(xx - hx, (yy - hy - 0.5 * e) * 1.1)
        ring = np.abs(r - 0.8 * e) < 0.2 * e
        plate = np.hypot(xx - hx, yy - hy) < 0.42 * e
        col = np.where(plate[..., None], IRON, col)
        col = np.where(ring[..., None], IRON_LIGHT * (0.7 + 0.3 * np.clip((hx - xx) / e, -1, 1))[..., None], col)
    # inner shadow along the arch (the door is set back in the masonry)
    inner = np.clip(mask * 1.0, 0, 1)
    from PIL import Image, ImageFilter
    blur = np.asarray(Image.fromarray((inner * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(e * 0.9)),
                      np.float32) / 255
    col *= (0.45 + 0.55 * np.clip((blur - 0.5) * 2.2, 0, 1))[..., None]
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = np.clip(col, 0, 255)
    out[..., 3] = mask * 255
    # a thread of light at the central seam and under the door (closed door: the luce_chiusa
    # layer behind shows through)
    out[..., 3] *= np.where(np.abs(xx - cx) < 0.12 * e, 0.4, 1.0)
    return out, (x0, x1, top, bot, cx)


def door_leaves(mask, sc, e):
    """Door opened by e (0 closed .. 1 open): the leaves turned into the tunnel."""
    tex, (x0, x1, top, bot, cx) = _door_texture(mask, sc)
    if e <= 0:
        return tex
    H, W = mask.shape
    th = math.radians(84 * e)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    out = np.zeros_like(tex)
    floor = bot - 1
    for left in (True, False):
        hinge = x0 if left else x1
        lw = cx - x0 if left else x1 - cx
        # screen x -> u (0 at the hinge, 1 at the free edge)
        u = (xx - hinge) / (lw * math.cos(th)) * (1 if left else -1)
        s = 1 - 0.22 * np.clip(u, 0, 1) * math.sin(th)          # the free edge recedes
        ys = floor - (floor - yy) / s
        xs = hinge + (1 if left else -1) * u * lw
        ok = (u >= 0) & (u <= 1) & (ys >= 0) & (ys < H)
        xi = np.clip(xs.astype(np.int32), 0, W - 1)
        yi = np.clip(ys.astype(np.int32), 0, H - 1)
        smp = tex[yi, xi]
        shade = 1 - 0.6 * math.sin(th) - 0.15 * np.clip(u, 0, 1) * math.sin(th)
        smp = smp.copy()
        smp[..., :3] *= shade[..., None] if np.ndim(shade) else shade
        smp[..., 3] *= ok
        a = smp[..., 3:4] / 255
        out[..., :3] = out[..., :3] * (1 - a) + smp[..., :3] * a
        out[..., 3] = np.maximum(out[..., 3], smp[..., 3])
    out[..., 3] *= mask
    return out
