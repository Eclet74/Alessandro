"""
Walkway end pieces (gfx 27 left, 29 right): straight oblique ends (0.28.0). The slabs
themselves are drawn by slabs.py (0.31.0), which replaced the per-piece variants of 0.21.0.
"""
import numpy as np

def crisp_end(img, piece, sc):
    """Walkway end pieces (gfx 27 left, 29 right) with straight oblique edges (x + y = const,
    the depth of the walkways) instead of the rounded edges of the smoothed C64 staircase.
    Left end: the top starts at the line from the front corner (0, 6) to the back (6, 0), with a
    lit rim along it; right end: the top ends at x + y = 7 and the side face at x + y = 9."""
    out = np.asarray(img, np.float32).copy()
    H, W = out.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s = (xx + yy + 1.0) / sc                       # x + y in engine px (pixel centres)
    a0 = out[..., 3] / 255.0
    rgb = out[..., :3]
    top = yy < 6 * sc
    if piece == 27:
        d = s - 6.0                                # distance inside the top, along x + y
        alpha = np.where(top, np.clip(d * sc / 1.4 + 0.5, 0, 1), np.where(a0 > 0.02, 1.0, 0.0))
        # where the C64 mask had been smoothed away, borrow the colour of the nearest solid pixel
        fill = np.where((a0 < 0.6) & (alpha > 0), 1, 0).astype(bool)
        if fill.any():
            idx = ndimage_nearest(a0 >= 0.6)
            rgb = np.where(fill[..., None], rgb[idx[0], idx[1]], rgb)
        rim = top & (d >= 0) & (d < 0.7)
        rgb = np.where(rim[..., None], np.clip(rgb * 1.35 + 18, 0, 255), rgb)
        dark = top & (d >= -0.1) & (d < 0.18)
        rgb = np.where(dark[..., None], rgb * 0.45, rgb)
        # front face: a clean vertical end with a shaded corner
        face = ~top
        rgb = np.where((face & (xx < 0.45 * sc))[..., None], rgb * 0.6, rgb)
    else:
        dtop, dface = 7.0 - s, 9.0 - s
        alpha = np.clip(dface * sc / 1.4 + 0.5, 0, 1) * np.where(top | (s < 9), 1.0, 0.0)
        alpha = np.where(yy >= 8 * sc, 0, alpha)
        fill = (a0 < 0.6) & (alpha > 0)
        if fill.any():
            idx = ndimage_nearest(a0 >= 0.6)
            rgb = np.where(fill[..., None], rgb[idx[0], idx[1]], rgb)
        edge = (dtop > -0.15) & (dtop < 0.25)
        rgb = np.where((edge & (yy < 6 * sc))[..., None], np.clip(rgb * 1.3 + 12, 0, 255), rgb)
        rgb = np.where(((dface > 0) & (dface < 0.3))[..., None], rgb * 0.5, rgb)
    out[..., :3] = rgb
    out[..., 3] = alpha * 255
    return out


def ndimage_nearest(solid):
    from scipy import ndimage
    _, idx = ndimage.distance_transform_edt(~solid, return_indices=True)
    return idx
