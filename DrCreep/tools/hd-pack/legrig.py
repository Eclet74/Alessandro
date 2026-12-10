"""2D leg rig: turns a side-view stride sprite (facing right) into a 'passing' pose.

The image generators always draw a walking figure mid-stride, so a 3-frame walk cycle made
only from their output has no frame with the legs together and looks like a slide. Here the
two legs below the hips are cut apart along the line crotch -> midpoint of the feet and
rotated about the hip joint: the front leg swings back to vertical (supporting leg), the back
leg swings forward and bends at the knee with its foot lifted behind (passing leg).
"""
import numpy as np
from scipy import ndimage


def _rows(alpha, y):
    xs = np.nonzero(alpha[y] > 0.5)[0]
    if xs.size == 0:
        return []
    runs, start = [], xs[0]
    for a, b in zip(xs[:-1], xs[1:]):
        if b != a + 1:
            runs.append((start, a)); start = b
    runs.append((start, xs[-1]))
    return runs


def _warp(layer, pivot, angle_of_r):
    """Rotate 'layer' about pivot by an angle that depends on the distance from the pivot."""
    H, W = layer.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - pivot[0], yy - pivot[1]
    r = np.hypot(dx, dy)
    a = -angle_of_r(r, dy)                          # inverse mapping: rotate the output back
    sx = pivot[0] + dx * np.cos(a) - dy * np.sin(a)
    sy = pivot[1] + dx * np.sin(a) + dy * np.cos(a)
    out = np.zeros_like(layer)
    for c in range(layer.shape[2]):
        out[..., c] = ndimage.map_coordinates(layer[..., c], [sy, sx], order=1, mode='constant')
    return out


def _over(dst, src):
    a = src[..., 3:4] / 255.0
    out = dst.copy()
    out[..., :3] = src[..., :3] * a + dst[..., :3] * (1 - a)
    out[..., 3:4] = src[..., 3:4] + dst[..., 3:4] * (1 - a)
    return out


def passing_pose(img, hip_frac=0.52, swing=1.0, lift=0.10):
    """img: RGBA float32 (H, W, 4), a figure facing right mid-stride, cropped tight.
    Returns an image of the same size, feet on the same ground line (the body rises)."""
    pad = img.shape[0] // 6                     # room for the body to rise
    img = np.concatenate([np.zeros((pad,) + img.shape[1:], img.dtype), img], 0)
    H, W = img.shape[:2]
    alpha = img[..., 3] / 255.0
    ys = np.nonzero(alpha.max(1) > 0.5)[0]
    top, bot = ys[0], ys[-1]
    start_y = int(top + (bot - top) * hip_frac)
    yy0 = np.arange(H)[:, None]
    below0 = (alpha > 0.05) & (yy0 > start_y)
    lab0, _ = ndimage.label(below0)
    ids0 = set(np.unique(lab0[int(bot - (bot - top) * 0.08):bot + 1])) - {0}
    legs0 = np.isin(lab0, list(ids0)).astype(np.float32)
    # crotch: first row where the legs are two separate runs
    crotch_y = None
    for y in range(start_y, bot):
        if len([r for r in _rows(legs0, y) if r[1] - r[0] > 2]) >= 2:
            crotch_y = y; break
    if crotch_y is None:
        return img.copy()
    runs = [r for r in _rows(legs0, crotch_y + 2) if r[1] - r[0] > 2]
    crotch_x = (runs[0][1] + runs[-1][0]) / 2
    # feet: leftmost and rightmost blobs in the lowest 8% of the figure
    foot = legs0[int(bot - (bot - top) * 0.08):bot + 1].max(0) > 0.5
    fx = np.nonzero(foot)[0]
    lab, n = ndimage.label(foot)
    cents = [np.nonzero(lab == k)[0].mean() for k in range(1, n + 1)]
    back_x, front_x = (min(cents), max(cents)) if n >= 2 else (fx.min(), fx.max())
    mid_foot_x = (back_x + front_x) / 2
    hip_y = int(crotch_y - (bot - crotch_y) * 0.22)
    hip = np.array([crotch_x, hip_y], np.float32)

    # split the legs: below the hips, left of the line crotch -> mid foot = back leg
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((yy - crotch_y) / max(1, bot - crotch_y), 0, 1)
    split_x = crotch_x + (mid_foot_x - crotch_x) * t
    # legs = the parts below the hips that reach the feet (hands hanging low are not legs)
    below = (alpha > 0.05) & (yy > hip_y)
    lab, n = ndimage.label(below)
    feet_ids = set(np.unique(lab[int(bot - (bot - top) * 0.08):bot + 1])) - {0}
    legs = np.isin(lab, list(feet_ids))
    back = legs & (xx < split_x)
    front = legs & ~back
    body = img.copy(); body[legs] = 0
    lb = img.copy(); lb[~back] = 0
    lf = img.copy(); lf[~front] = 0

    leg_len = bot - hip_y
    a_front = np.arctan2(front_x - hip[0], bot - hip[1]) * swing      # swing back to vertical
    a_back = np.arctan2(back_x - hip[0], bot - hip[1]) * swing        # (negative) -> forward
    r0 = max(1.0, crotch_y - hip_y)                                   # thighs blend in smoothly

    def ramp(r, dy):
        t = np.clip(dy / (r0 * 1.6), 0, 1)               # by height below the hip: no seam
        return t * t * (3 - 2 * t)

    # front leg: rotate about the hip so its foot comes under the body
    f2 = _warp(lf, hip, lambda r, dy: a_front * ramp(r, dy))
    # back leg: thigh forward to vertical, then the shin bends back from the knee (foot lifted)
    # back leg: forward to slightly behind vertical, then raised: its foot leaves the ground
    b2 = _warp(lb, hip, lambda r, dy: a_back * 0.85 * ramp(r, dy))
    up = int(leg_len * lift)
    t2 = np.clip((yy - hip_y) / max(1, leg_len), 0, 1)                # raise more towards the foot
    sy = yy + up * t2 ** 1.5
    b2 = np.stack([ndimage.map_coordinates(b2[..., c], [sy, xx], order=1, mode='constant')
                   for c in range(4)], -1)

    # the whole figure rises a little (both feet are no longer spread)
    out = np.zeros_like(img)
    out = _over(out, b2)
    out = _over(out, body)
    out = _over(out, f2)
    # raise the figure: legs together are longer vertically than a stride
    a2 = out[..., 3] > 127
    nb = np.nonzero(a2.any(1))[0][-1]
    shift = bot - nb                                                   # put the foot back on the ground
    if shift > 0:
        out = np.concatenate([np.zeros((shift, W, 4), out.dtype), out[:H - shift]], 0)
    elif shift < 0:
        out = np.concatenate([out[-shift:], np.zeros((-shift, W, 4), out.dtype)], 0)
    return out[pad:]


def narrow_stride(img, spread_px, hip_frac=0.52):
    """Close a side-view stride (figure facing right, cropped tight): both legs rotate about
    the hip towards the vertical until the feet are `spread_px` image pixels apart, so the
    step matches the few pixels the game moves the sprite per frame (a wide stride on a slow
    sprite makes the feet slide). The figure is lowered back onto the ground line."""
    pad = img.shape[0] // 6
    img = np.concatenate([np.zeros((pad,) + img.shape[1:], img.dtype), img], 0)
    H, W = img.shape[:2]
    alpha = img[..., 3] / 255.0
    ys = np.nonzero(alpha.max(1) > 0.5)[0]
    top, bot = ys[0], ys[-1]
    start_y = int(top + (bot - top) * hip_frac)
    yy0 = np.arange(H)[:, None]
    below0 = (alpha > 0.05) & (yy0 > start_y)
    lab0, _ = ndimage.label(below0)
    ids0 = set(np.unique(lab0[int(bot - (bot - top) * 0.08):bot + 1])) - {0}
    legs0 = np.isin(lab0, list(ids0)).astype(np.float32)
    crotch_y = None
    for y in range(start_y, bot):
        if len([r for r in _rows(legs0, y) if r[1] - r[0] > (bot - top) * 0.035]) >= 2:
            crotch_y = y; break
    if crotch_y is None:
        return img[pad:].copy()
    runs = [r for r in _rows(legs0, crotch_y + 2) if r[1] - r[0] > (bot - top) * 0.035]
    crotch_x = (runs[0][1] + runs[-1][0]) / 2
    hip_y = int(crotch_y - (bot - crotch_y) * 0.22)
    hip = np.array([crotch_x, hip_y], np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    below = (alpha > 0.05) & (yy > hip_y)
    lab, n = ndimage.label(below)
    feet_ids = set(np.unique(lab[int(bot - (bot - top) * 0.08):bot + 1])) - {0}
    legs = np.isin(lab, list(feet_ids))
    # split line: from the crotch to the middle of the leg mass near the ground
    low = legs & (yy > bot - (bot - crotch_y) * 0.25)
    mid_foot_x = xx[low].mean() if low.any() else crotch_x
    t = np.clip((yy - crotch_y) / max(1, bot - crotch_y), 0, 1)
    split_x = crotch_x + (mid_foot_x - crotch_x) * t
    back = legs & (xx < split_x)
    front = legs & ~back
    # each foot: centre of the lowest quarter of its leg (robust to a heel or a toe raised)
    def foot_x(m):
        ys_ = np.nonzero(m.any(1))[0]
        if not len(ys_): return mid_foot_x
        lo = m & (yy > ys_[-1] - (bot - crotch_y) * 0.25)
        return xx[lo].mean()
    back_x, front_x = foot_x(back), foot_x(front)
    if front_x - back_x <= spread_px:
        return img[pad:].copy()
    body = img.copy(); body[legs] = 0
    lb = img.copy(); lb[~back] = 0
    lf = img.copy(); lf[~front] = 0
    # targets: the feet symmetric about the point below the middle of the current feet
    c = mid_foot_x
    tf, tb = c + spread_px / 2, c - spread_px / 2
    d = bot - hip[1]
    a_front = np.arctan2(front_x - hip[0], d) - np.arctan2(tf - hip[0], d)
    a_back = np.arctan2(back_x - hip[0], d) - np.arctan2(tb - hip[0], d)
    r0 = max(1.0, crotch_y - hip_y)

    def ramp(r, dy):
        t = np.clip(dy / (r0 * 1.6), 0, 1)
        return t * t * (3 - 2 * t)

    f2 = _warp(lf, hip, lambda r, dy: a_front * ramp(r, dy))
    b2 = _warp(lb, hip, lambda r, dy: a_back * ramp(r, dy))
    out = np.zeros_like(img)
    out = _over(out, b2)
    out = _over(out, body)
    out = _over(out, f2)
    a2 = out[..., 3] > 127
    nb = np.nonzero(a2.any(1))[0][-1]
    shift = bot - nb
    if shift > 0:
        out = np.concatenate([np.zeros((shift, W, 4), out.dtype), out[:H - shift]], 0)
    elif shift < 0:
        out = np.concatenate([out[-shift:], np.zeros((-shift, W, 4), out.dtype)], 0)
    out = out[pad:]
    ys, xs = np.nonzero(out[..., 3] > 8)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def walk_cycle(stride_a, stride_b):
    """3 frames (stride, passing, other stride) on one canvas, feet on the bottom line."""
    p = passing_pose(stride_a)
    frames = [stride_a, p, stride_b]
    H = max(f.shape[0] for f in frames); W = max(f.shape[1] for f in frames)
    out = []
    for f in frames:
        c = np.zeros((H, W, 4), np.float32)
        x = (W - f.shape[1]) // 2
        c[H - f.shape[0]:, x:x + f.shape[1]] = f
        out.append(c)
    return out


def relight(img, k=0.35, width=0.06, L=(-0.6, -0.8)):
    """Volume shading, light from the upper left: the edges facing the light a little lighter,
    those facing away darker, fading towards the inside, and a soft overall gradient from the
    top left to the bottom right (the AI figures are drawn almost flat)."""
    a = img[..., 3] / 255.0
    H, W = a.shape
    sig = max(1.0, H * width)
    b = ndimage.gaussian_filter(a, sig)
    gy, gx = np.gradient(b)
    n = np.hypot(gx, gy) + 1e-6
    lam = (-gx / n) * L[0] + (-gy / n) * L[1]        # outward normal . light: > 0 faces it
    w = np.exp(-ndimage.distance_transform_edt(a > 0.5) / sig)
    yy, xx = np.mgrid[0:H, 0:W] / max(H, W)
    f = (1 + k * lam * w) * (1 + 0.10 * (0.5 - (xx * 0.4 + yy * 0.6)))
    out = img.copy()
    out[..., :3] = np.clip(img[..., :3] * f[..., None], 0, 255)
    return out


def gait8(a4, a2, b4, b2, hip_frac=0.52):
    """8-pose walk cycle from two closed strides (a4, b4: opposite legs in front) and their
    half-closed versions: stride, closing, passing (rig), opening into the other stride, and
    back. The poses differ little from one to the next, so the walk reads as smooth when the
    renderer advances one pose per pixel walked."""
    pa = passing_pose(a4, hip_frac=hip_frac)
    pb = passing_pose(b4, hip_frac=hip_frac)
    return [a4, a2, pa, b2, b4, b2, pb, a2]     # unlit: relight() after any mirroring
