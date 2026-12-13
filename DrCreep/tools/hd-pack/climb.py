"""
Ladders and sliding poles (riferimenti/obiettivo-1.webp, obiettivo-2.webp).

  ladders  copper / brass: two round rails and round rungs, warm highlight on the left, dark
           outline, a soft shadow on the wall behind; where a ladder crosses a walkway it simply
           passes in front of the stone (the walkway stays whole: the erase masks 42 and 45 of
           the original game get empty HD holes)
  poles    polished steel tube with a sharp highlight and a cold reflection; where a pole goes
           through a walkway: a slot with a riveted iron collar, the pole going down into it

Every piece is the same on every row, so the stacked 8-pixel pieces join without seams.
"""
import numpy as np
from scipy import ndimage

COPPER = np.array((186, 102, 50), np.float32)
COPPER_HI = np.array((255, 196, 128), np.float32)
COPPER_DK = np.array((84, 38, 18), np.float32)
OUTLINE = np.array((22, 14, 12), np.float32)
STEEL = np.array((128, 134, 150), np.float32)
STEEL_HI = np.array((246, 250, 255), np.float32)
STEEL_DK = np.array((34, 36, 46), np.float32)
STEEL_REF = np.array((110, 120, 170), np.float32)   # cold reflection of the castle stone
IRON = np.array((58, 56, 64), np.float32)
IRON_HI = np.array((132, 128, 140), np.float32)


def _cyl(u):
    """Shading of a cylinder seen from the front, u in -1..1 across it (light from upper left)."""
    nz = np.sqrt(np.clip(1 - u * u, 0, 1))
    diff = np.clip(0.35 + 0.65 * (nz * 0.75 - u * 0.55), 0, 1)
    spec = np.exp(-((u + 0.38) / 0.16) ** 2)
    rim = np.exp(-((u - 0.78) / 0.14) ** 2)           # reflected light on the shadow side
    return diff, spec, rim


def _blend(dst, rgb, a):
    a = np.clip(a, 0, 1)[..., None]
    dst[..., :3] = rgb * a + dst[..., :3] * (1 - a)
    dst[..., 3] = np.maximum(dst[..., 3], a[..., 0] * 255)


def _metal(diff, spec, rim, base, hi, dk, ref=None):
    col = dk + (base - dk) * diff[..., None] * 1.25
    col = col + (hi - col) * np.clip(spec, 0, 1)[..., None]
    if ref is not None:
        col = col + (ref - col) * (0.45 * np.clip(rim, 0, 1))[..., None]
    return np.clip(col, 0, 255)


def _ladder_geometry(idx):
    """Rails (columns) and rungs (rows) of an original ladder piece (colour 1)."""
    one = idx == 1
    h, w = idx.shape
    colcount = one.sum(0)
    rails = [x for x in range(w) if colcount[x] >= h - 1]
    # group adjacent rail columns
    groups = []
    for x in rails:
        if groups and x == groups[-1][-1] + 1:
            groups[-1].append(x)
        else:
            groups.append([x])
    railc = [(g[0] + g[-1] + 1) / 2 for g in groups]
    rungs = []
    if len(railc) >= 2:
        x0, x1 = int(railc[0]) + 1, int(railc[-1]) - 1
        for y in range(h):
            if one[y, x0:x1].all():
                rungs.append(y + 0.5)
    return railc, rungs


def ladder(idx, sc):
    h, w = idx.shape
    H, W = h * sc, w * sc
    railc, rungs = _ladder_geometry(idx)
    out = np.zeros((H, W, 4), np.float32)
    if len(railc) < 2:
        return out
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xe, ye = (xx + 0.5) / sc, (yy + 0.5) / sc           # engine pixel coordinates
    rr, gr = 0.85, 0.68                                 # rail and rung half thickness
    xl, xr = railc[0], railc[-1]
    # soft shadow on the wall (to the right, the light comes from the upper left)
    sh = np.zeros((H, W), np.float32)
    for c in (xl, xr):
        sh = np.maximum(sh, np.clip(1 - np.abs(xe - c - 0.9) / 1.2, 0, 1))
    for y in rungs:
        rung_y = ((ye - y - 0.6) % h)
        d = np.minimum(rung_y, h - rung_y)
        sh = np.maximum(sh, np.clip(1 - d / 0.9, 0, 1) * ((xe > xl) & (xe < xr + 0.9)))
    out[..., 3] = sh * 0.38 * 255
    # rungs (behind the rails), rows repeat every piece
    for y in rungs:
        dy = ye - y
        u = dy / gr
        m = (np.abs(u) < 1.25) & (xe > xl) & (xe < xr)
        diff, spec, rim = _cyl(np.clip(u, -1, 1))
        # a rung is lit from above: highlight on its upper half, darker towards the rails
        endk = np.clip(np.minimum(xe - xl, xr - xe) / 1.4, 0.55, 1)
        col = _metal(diff * endk, spec * 0.9, rim, COPPER, COPPER_HI, COPPER_DK)
        a = np.clip(1.25 - np.abs(u), 0, 1) * m
        edge = np.clip((np.abs(u) - 0.85) / 0.4, 0, 1)
        col = col * (1 - edge[..., None]) + OUTLINE * edge[..., None]
        _blend(out, col, a)
    # rails
    for c in (xl, xr):
        u = (xe - c) / rr
        diff, spec, rim = _cyl(np.clip(u, -1, 1))
        col = _metal(diff, spec, rim, COPPER, COPPER_HI, COPPER_DK)
        # rivets where the rungs meet the rail
        for y in rungs:
            dy = (ye - y)
            col = col + (COPPER_HI - col) * (np.exp(-((xe - c + 0.2) ** 2 + dy ** 2) / 0.12) * 0.55)[..., None]
        edge = np.clip((np.abs(u) - 0.8) / 0.4, 0, 1)
        col = col * (1 - edge[..., None]) + OUTLINE * edge[..., None]
        _blend(out, col, np.clip(1.25 - np.abs(u), 0, 1))
    return out


def ladder_hoop(sc, xl=1.0, xr=7.0, h=4):
    """(0.57.1, TODO 12) Top end of a ladder: the two rails bend into a copper hoop (a hand hold)
    instead of stopping flat. Box 8 x h engine px, drawn just above the first piece of the
    ladder; the hoop meets the rails at the bottom row with a vertical tangent."""
    H, W = h * sc, 8 * sc
    out = np.zeros((H, W, 4), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xe, ye = (xx + 0.5) / sc, (yy + 0.5) / sc
    cx, cy, R, rr = (xl + xr) / 2, float(h), (xr - xl) / 2, 0.85
    dx, dy = xe - cx, ye - cy
    dist = np.sqrt(dx * dx + dy * dy)
    nx, ny = dx / np.maximum(dist, 1e-3), dy / np.maximum(dist, 1e-3)
    upper = ye <= cy
    # soft shadow on the wall, to the right
    ds = np.sqrt((dx - 0.9) ** 2 + dy ** 2)
    sh = np.clip(1 - np.abs(ds - R) / 1.2, 0, 1) * upper
    out[..., 3] = sh * 0.38 * 255
    # the tube: lit on the side facing the upper left, like the rails
    k = np.clip(-(nx + ny) / 1.2, -1, 1)
    u = (dist - R) / rr
    diff, spec, rim = _cyl(np.clip(-u * k, -1, 1))
    col = _metal(diff, spec, rim, COPPER, COPPER_HI, COPPER_DK)
    edge = np.clip((np.abs(u) - 0.8) / 0.4, 0, 1)
    col = col * (1 - edge[..., None]) + OUTLINE * edge[..., None]
    _blend(out, col, np.clip(1.25 - np.abs(u), 0, 1) * upper)
    # a small boss on top, where the hoop is fixed to the wall
    b = np.clip(1.2 - np.sqrt(dx ** 2 + (ye - (cy - R)) ** 2) / 0.75, 0, 1)
    bd, bs, br = _cyl(np.clip(dx / 0.75, -1, 1))
    _blend(out, _metal(bd, bs, br, COPPER, COPPER_HI, COPPER_DK), b)
    return out


def pole(w, h, x0, x1, sc):
    """Polished steel pole between engine columns x0..x1 (a little thicker than the original)."""
    H, W = h * sc, w * sc
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2 * 0.72 + 0.35
    xe = (np.arange(W, dtype=np.float32) + 0.5) / sc
    u = (xe - cx) / r
    diff, spec, rim = _cyl(np.clip(u, -1, 1))
    col = _metal(diff, spec * 1.1, rim, STEEL, STEEL_HI, STEEL_DK, STEEL_REF)
    edge = np.clip((np.abs(u) - 0.78) / 0.4, 0, 1)
    col = col * (1 - edge[:, None]) + OUTLINE * edge[:, None]
    a = np.clip(1.25 - np.abs(u), 0, 1)
    # faint shadow on the wall to the right
    sh = np.clip(1 - np.abs(xe - cx - r - 0.5) / 1.0, 0, 1) * 0.3
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = col[None]
    out[..., 3] = (np.maximum(a, sh) * 255)[None]
    out[..., :3] = np.where((a >= sh)[None, :, None], out[..., :3], 0)
    return out


def pole_slot(mask_idx, pole_x0, pole_x1, sc, pit=True):
    """Pole going through a walkway: the erase mask (37) becomes a slot with an iron collar.
    pit=False: only the riveted collar plate (the foot of a pole standing on the walkway)."""
    h, w = mask_idx.shape
    H, W = h * sc, w * sc
    full = mask_idx >= 0
    for y in range(h):                       # the original leaves the pole column out: close it
        xs = np.nonzero(full[y])[0]
        if len(xs):
            # a square slot around the pole (the original opening is twice as wide), oblique
            # like the slab top
            c = (xs.min() + xs.max() + 1) / 2 + (pole_x0 + pole_x1) / 2 - (xs.min() + xs.max() + 1) / 2 \
                + (h / 2 - 0.5 - y) * 2.0
            x0, x1 = int(round(c - 4)), int(round(c + 4))
            full[y] = False
            full[y, max(0, x0):min(w, x1)] = True
    m = np.repeat(np.repeat(full.astype(np.float32), sc, 0), sc, 1)
    m = ndimage.gaussian_filter(m, sc * 0.35)
    m = np.clip((m - 0.5) * 3 + 0.5, 0, 1)
    out = np.zeros((H, W, 4), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xe, ye = (xx + 0.5) / sc, (yy + 0.5) / sc
    # the collar: iron plate on the slab (the mask shape), the opening inside it
    inner = ndimage.binary_erosion(m > 0.5, iterations=int(sc * 0.9))
    inner = ndimage.gaussian_filter(inner.astype(np.float32), sc * 0.25)
    plate = IRON + (IRON_HI - IRON) * np.clip(0.4 + 0.6 * (1 - ye / h), 0, 1)[..., None]
    rng = np.random.default_rng(3)
    plate = plate * (0.92 + 0.08 * rng.random((H, W)))[..., None]
    # rivets along the plate
    for rx in np.arange(1.5, w - 1, 3.0):
        d2 = (xe - rx - (h - ye) * 0.65) ** 2 + (ye - h * 0.5) ** 2
        plate = plate + (IRON_HI * 1.4 - plate) * np.clip(np.exp(-d2 / 0.18) * 0.8, 0, 1)[..., None]
    _blend(out, np.clip(plate, 0, 255), m)
    if not pit:
        return np.clip(out, 0, 255)
    pit = np.array((8, 8, 12), np.float32) + np.array((18, 16, 24), np.float32) * (ye / h)[..., None]
    _blend(out, pit, inner)
    # the pole, going down into the slot
    p = pole(w, h, pole_x0, pole_x1, sc)
    pa = p[..., 3] / 255 * np.clip(m * 1.5, 0, 1)
    # (0.56.2) the pole goes down into the opening: the near rim of the collar plate, below the
    # opening, is in front of it (it was drawn down over the whole plate, as if in front of it)
    rows = np.nonzero((inner > 0.5).any(axis=1))[0]
    if len(rows):
        front = np.zeros(W)
        for x in range(W):
            ys = np.nonzero(inner[:, x] > 0.5)[0]
            front[x] = ys.max() + 1 if len(ys) else rows.max() + 1
        front = ndimage.maximum_filter1d(front, size=int(sc * 2))
        vis = np.clip((front[None, :] - yy) / (sc * 0.15), 0, 1)
        pa = pa * vis
    _blend(out, p[..., :3], pa * (p[..., :3].sum(-1) > 0))
    return np.clip(out, 0, 255)


def _disc(xe, ye, cx, cy, rx, ry):
    """Soft-edged ellipse coverage and the normalised coordinates inside it."""
    u, v = (xe - cx) / rx, (ye - cy) / ry
    d = np.sqrt(u * u + v * v)
    return np.clip((1 - d) * min(rx, ry) * 3, 0, 1), u, v


def pole_foot(mask_idx, pole_x0, pole_x1, sc, top=2):
    """Pole standing on a walkway (the bottom end of a pole): the pole goes on down onto the slab
    and stands in a riveted iron plate (the collar shape of pole_slot) with a turned steel flange
    round its foot. Box = the mask box (37) plus `top` rows above it."""
    h, w = mask_idx.shape
    H, W = (h + top) * sc, w * sc
    out = np.zeros((H, W, 4), np.float32)
    plate = pole_slot(mask_idx, pole_x0, pole_x1, sc, pit=False)
    out[top * sc:] = plate
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xe, ye = (xx + 0.5) / sc, (yy + 0.5) / sc
    cx = (pole_x0 + pole_x1) / 2
    fy = top + h * 0.5 + 0.2                          # the foot: middle of the slab depth
    # contact shadow on the plate
    sh, _, _ = _disc(xe, ye, cx + 0.6, fy + 0.25, 2.8, 1.0)
    _blend(out, np.zeros(3, np.float32), sh * 0.55 * (ye > top))
    # the pole down to the foot
    p = pole(w, top + h, pole_x0, pole_x1, sc)
    pa = p[..., 3] / 255 * (ye < fy) * (p[..., :3].sum(-1) > 0)
    _blend(out, p[..., :3], pa)
    # flange: a short turned collar (cylinder band) on a flat disc
    a, u, v = _disc(xe, ye, cx, fy, 2.1, 0.75)
    diff = np.clip(0.55 - 0.45 * u - 0.3 * v, 0, 1)
    col = STEEL_DK + (STEEL - STEEL_DK) * diff[..., None] * 1.3
    col = col + (STEEL_HI - col) * (np.exp(-((u + 0.45) ** 2 + (v + 0.4) ** 2) / 0.05) * 0.8)[..., None]
    _blend(out, np.clip(col, 0, 255), a)
    band = (np.abs(xe - cx) < 1.55) & (ye > fy - 1.1) & (ye < fy)
    u2 = np.clip((xe - cx) / 1.55, -1, 1)
    diff, spec, rim = _cyl(u2)
    col = _metal(diff, spec, rim, STEEL, STEEL_HI, STEEL_DK, STEEL_REF)
    edge = np.clip((np.abs(u2) - 0.8) / 0.3, 0, 1)
    col = col * (1 - edge[..., None]) + OUTLINE * edge[..., None]
    _blend(out, col, band.astype(np.float32))
    _blend(out, OUTLINE, ((np.abs(ye - (fy - 1.1)) < 0.12) & (np.abs(xe - cx) < 1.5)).astype(np.float32) * 0.7)
    return np.clip(out, 0, 255)


def pole_cap(w, h, pole_x0, pole_x1, sc, top=3):
    """Free top end of a pole: a domed steel cap and a clamp with an arm bolted to the wall.
    Box w x h, the pole starting at row `top`."""
    H, W = h * sc, w * sc
    out = np.zeros((H, W, 4), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xe, ye = (xx + 0.5) / sc, (yy + 0.5) / sc
    cx = (pole_x0 + pole_x1) / 2
    r = (pole_x1 - pole_x0) / 2 * 0.72 + 0.35
    cy = top + 1.6                                    # clamp row
    rng = np.random.default_rng(5)
    noise = (0.88 + 0.12 * rng.random((H, W)))[..., None]
    # wall plate (to the right) with two bolts, and its shadow
    px0, px1, py0, py1 = cx + 4.2, cx + 7.2, top - 1.2, top + 4.4
    m = ((xe > px0) & (xe < px1) & (ye > py0) & (ye < py1)).astype(np.float32)
    shm = ((xe > px0 + 0.5) & (xe < px1 + 0.6) & (ye > py0 + 0.5) & (ye < py1 + 0.6)).astype(np.float32)
    _blend(out, np.zeros(3, np.float32), shm * 0.45)
    plate = IRON + (IRON_HI - IRON) * np.clip(1 - (ye - py0) / (py1 - py0), 0, 1)[..., None] * 0.6
    _blend(out, np.clip(plate * noise, 0, 255), m)
    edge = m * ((np.abs(xe - px0) < 0.3) | (np.abs(xe - px1) < 0.3) | (np.abs(ye - py0) < 0.3) | (np.abs(ye - py1) < 0.3))
    _blend(out, OUTLINE, edge * 0.8)
    for by in (py0 + 1.0, py1 - 1.0):
        a, u, v = _disc(xe, ye, (px0 + px1) / 2, by, 0.55, 0.55)
        col = IRON + (IRON_HI * 1.5 - IRON) * np.clip(0.6 - 0.5 * (u + v), 0, 1)[..., None]
        _blend(out, np.clip(col, 0, 255), a)
    # arm from the clamp to the plate
    am = ((xe > cx) & (xe < px0 + 0.2) & (np.abs(ye - cy) < 0.65)).astype(np.float32)
    v = np.clip((ye - cy) / 0.65, -1, 1)
    col = STEEL_DK + (STEEL - STEEL_DK) * np.clip(1 - (v + 1) * 0.5, 0.2, 1)[..., None] * 1.2
    _blend(out, np.clip(col, 0, 255), am)
    _blend(out, np.zeros(3, np.float32), ((xe > cx) & (xe < px0) & (ye > cy + 0.65) & (ye < cy + 1.2)).astype(np.float32) * 0.35)
    # the pole from its top down
    p = pole(w, h, pole_x0, pole_x1, sc)
    _blend(out, p[..., :3], p[..., 3] / 255 * (ye > top) * (p[..., :3].sum(-1) > 0))
    # domed cap
    a, u, v = _disc(xe, ye, cx, top, r + 0.35, 0.9)
    a = a * (ye < top + 0.4)
    diff, spec, rim = _cyl(np.clip(u, -1, 1))
    col = _metal(diff, spec, rim, STEEL, STEEL_HI, STEEL_DK, STEEL_REF)
    _blend(out, col, a)
    # clamp band round the pole
    cm = (np.abs(xe - cx) < r + 0.45) & (np.abs(ye - cy) < 0.8)
    u = np.clip((xe - cx) / (r + 0.45), -1, 1)
    diff, spec, rim = _cyl(u)
    col = _metal(diff * 0.85, spec * 0.6, rim, IRON_HI, STEEL_HI, STEEL_DK)
    edge = np.clip((np.abs(u) - 0.8) / 0.3, 0, 1) + (np.abs(np.abs(ye - cy) - 0.8) < 0.15)
    col = col * (1 - np.clip(edge, 0, 1)[..., None]) + OUTLINE * np.clip(edge, 0, 1)[..., None]
    _blend(out, col, cm.astype(np.float32))
    return np.clip(out, 0, 255)
