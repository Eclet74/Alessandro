"""Wall board of glowing tubes (0.48.0): replaces the second electrical panel of the
laboratories, which looked the same as the first one. A dark wooden board bolted to the wall
holds three glass tubes of glowing liquid (green, amber, blue) in brass clamps, joined at the
top by a copper manifold with a rubber cable. Drawn in code; the renderer adds rising bubbles
and coloured light (roomkit.effects_for, 'provette')."""
import numpy as np
from scipy import ndimage

WOOD = np.array((78, 46, 26), np.float32)
BRASS = np.array((190, 142, 60), np.float32)
COPPER = np.array((176, 96, 52), np.float32)
GLASS = np.array((150, 175, 175), np.float32)
FLUIDS = [np.array(c, np.float32) for c in ((110, 230, 90), (240, 170, 60), (90, 170, 250))]

# tube geometry, fractions of the image width / height (also used for the effects)
TUBES_X = (0.27, 0.50, 0.73)
TUBE_HW = 0.075            # half width
TUBE_Y0, TUBE_Y1 = 0.17, 0.86
FLUID_Y0 = (0.34, 0.27, 0.42)


def _cyl(xn):
    return np.clip(0.45 + 0.8 * np.clip(1 - (xn + 0.4) ** 2 * 1.3, 0, 1), 0.3, 1.3)


def board(H=400):
    W = int(H * 0.82)
    img = np.zeros((H, W, 4), np.float32)
    yy, xx = np.mgrid[:H, :W]
    X, Y = xx / W, yy / H

    def put(mask, col):
        a = np.clip(mask, 0, 1)[..., None]
        img[..., :3] = img[..., :3] * (1 - a) + col * a
        img[..., 3] = np.maximum(img[..., 3], a[..., 0] * 255)

    # wooden board with bevel and grain
    bx0, bx1, by0, by1 = 0.04, 0.96, 0.10, 0.95
    inb = (X > bx0) & (X < bx1) & (Y > by0) & (Y < by1)
    g = ndimage.gaussian_filter(np.random.default_rng(4).random((H, W)), (12, 0.8))
    wood = WOOD[None, None, :] * (0.8 + 0.7 * (g[..., None] - 0.5))
    bev = np.minimum.reduce([X - bx0, bx1 - X, (Y - by0) * H / W, (by1 - Y) * H / W])
    wood *= (0.75 + 0.35 * np.clip(bev / 0.025, 0, 1))[..., None]
    wood *= np.where(((X - bx0) < 0.02) | ((Y - by0) < 0.015), 1.3, 1.0)[..., None]
    put(inb.astype(np.float32), wood)
    # brass screws in the corners
    for cx, cy in ((0.09, 0.14), (0.91, 0.14), (0.09, 0.91), (0.91, 0.91)):
        d = np.hypot((X - cx) * W, (Y - cy) * H)
        put(np.clip(H * 0.017 - d, 0, 1), BRASS * (0.7 + 0.5 * np.clip(-((X - cx) * W + (Y - cy) * H) / (H * 0.02), -1, 1))[..., None])
    for i, tx in enumerate(TUBES_X):
        xn = (X - tx) / TUBE_HW
        side = np.abs(xn) <= 1
        ty0, ty1 = TUBE_Y0, TUBE_Y1
        body = side & (Y > ty0) & (Y < ty1)
        # rounded bottom
        bot = np.hypot(xn, (Y - ty1) * H / (TUBE_HW * W)) <= 1
        tube = body | bot
        sh = _cyl(np.clip(xn, -1, 1))
        # the liquid, glowing: brighter in the middle
        fl = tube & (Y > FLUID_Y0[i])
        glow = (0.55 + 0.45 * np.clip(1 - np.abs(xn), 0, 1))[..., None]
        put(fl.astype(np.float32), FLUIDS[i] * glow)
        # empty glass above the liquid: dark, see-through
        em = tube & ~fl
        put(em.astype(np.float32) * 0.85, GLASS[None, None, :] * 0.30 * sh[..., None])
        # meniscus
        men = side & (np.abs(Y - FLUID_Y0[i]) * H < 1.5)
        put(men.astype(np.float32), np.minimum(FLUIDS[i] * 1.5, 255))
        # glass rim and highlight
        rim = tube & (np.abs(xn) > 0.80)
        put(rim.astype(np.float32) * 0.8, GLASS * 0.6)
        hl = tube & (np.abs(xn + 0.45) < 0.12) & (Y > ty0 + 0.03) & (Y < ty1 - 0.02)
        put(hl.astype(np.float32) * 0.55, np.array((255, 255, 255), np.float32))
        # brass clamps
        for cy in (0.30, 0.74):
            cl = (np.abs(xn) <= 1.35) & (np.abs(Y - cy) * H < H * 0.018)
            put(cl.astype(np.float32), BRASS * (0.7 + 0.5 * _cyl(np.clip(xn / 1.35, -1, 1)) * 0.6)[..., None])
            for sx in (-1.55, 1.55):
                d = np.hypot((X - (tx + sx * TUBE_HW)) * W, (Y - cy) * H)
                put(np.clip(H * 0.014 - d, 0, 1), BRASS * 0.8)
        # stopper and copper pipe up to the manifold
        st = (np.abs(xn) <= 0.95) & (Y > ty0 - 0.03) & (Y <= ty0 + 0.01)
        put(st.astype(np.float32), np.array((40, 36, 38), np.float32) * sh[..., None] * 1.4)
        pp = (np.abs(xn) <= 0.28) & (Y > 0.06) & (Y <= ty0 - 0.03)
        put(pp.astype(np.float32), COPPER * _cyl(np.clip(xn / 0.28, -1, 1))[..., None])
    # copper manifold across the top, rubber cable leaving it to the right
    mf = (X > TUBES_X[0] - 0.05) & (X < TUBES_X[2] + 0.05) & (np.abs(Y - 0.06) * H < H * 0.022)
    vn = np.clip((Y - 0.06) * H / (H * 0.022), -1, 1)
    put(mf.astype(np.float32), COPPER * (0.55 + 0.7 * np.clip(1 - (vn + 0.4) ** 2, 0, 1))[..., None])
    t = np.linspace(0, 1, 80)
    cxs = TUBES_X[2] + 0.05 + t * 0.2
    cys = 0.06 + 0.10 * np.sin(t * np.pi) * t
    for cx, cy in zip(cxs, cys):
        d = np.hypot((X - cx) * W, (Y - cy) * H)
        put(np.clip(H * 0.012 - d, 0, 1), np.array((32, 28, 30), np.float32))
    # dark outline, as on the painted sprites
    a = img[..., 3] > 100
    edge = a & ~ndimage.binary_erosion(a, iterations=max(1, H // 180))
    img[..., :3][edge] *= 0.3
    img[..., :3] = np.clip(img[..., :3] * 0.92, 0, 255)
    return img
