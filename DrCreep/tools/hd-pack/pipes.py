"""Wall pipes drawn by code (0.35.0, boiler room): seen straight from the front like the wall,
so the perspective matches the room. A pipe is a path of straight runs joined by elbows
bending in the wall plane; where it goes into the wall the elbow turns towards the wall and is
seen end-on (a round bend) on a bolted collar plate. Shading: a cylinder lit from the upper
left (and the front), soft cast shadow on the wall to the lower right.

Options of a pipe:
  material  rame (copper), ferro (black iron), ottone (brass)
  ends      muro (into the wall), libero (just stops: hidden behind a walkway)
  flange    flanged joints, at given arc lengths or automatic next to the elbows
  straps    clamps holding the pipe to the wall
  vent      a short stub on top with a cap (steam comes out of it now and then)
  grilles   grilled windows (on a wide flue) with the fire glowing behind
"""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

SC = 8
MATERIALS = {
    'rame': dict(base=(178, 96, 56), dark=(70, 34, 20), patina=(70, 120, 96), spec=0.55),
    'ferro': dict(base=(92, 88, 84), dark=(34, 30, 28), patina=(120, 66, 36), spec=0.30),
    'ottone': dict(base=(186, 148, 76), dark=(74, 54, 22), patina=(96, 110, 70), spec=0.60),
    'cavo': dict(base=(46, 42, 40), dark=(16, 14, 14), patina=(60, 52, 44), spec=0.35),   # rubber cable
}
L = np.array([-0.50, -0.60, 0.62]); L /= np.linalg.norm(L)
HV = L + np.array([0, 0, 1.0]); HV /= np.linalg.norm(HV)


def centreline(pts, bend):
    """Dense samples (engine px) of a path of axis-aligned runs with rounded corners.
    -> positions (N, 2), unit tangents (N, 2), arc length (N)."""
    pts = [np.array(p, float) for p in pts]
    out = []
    step = 0.06
    cur = pts[0]
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        d = (b - a) / np.linalg.norm(b - a)
        r_in = bend if i > 1 else 0.0
        r_out = bend if i < len(pts) - 1 else 0.0
        s0, s1 = a + d * r_in, b - d * r_out
        if i > 1:                                   # elbow from the previous run into this one
            dp = (a - pts[i - 2]) / np.linalg.norm(a - pts[i - 2])
            c = a - dp * bend + d * bend            # centre of the arc
            p0 = a - dp * bend
            v0, v1 = p0 - c, s0 - c
            a0, a1 = np.arctan2(v0[1], v0[0]), np.arctan2(v1[1], v1[0])
            da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
            n = max(2, int(abs(da) * bend / step))
            for t in np.linspace(0, 1, n, endpoint=False):
                ang = a0 + da * t
                out.append(c + bend * np.array([np.cos(ang), np.sin(ang)]))
        n = max(2, int(np.linalg.norm(s1 - s0) / step))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(s0 + (s1 - s0) * t)
    out.append(pts[-1])
    P = np.array(out)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return P, T, arc


def _noise(shape, sig, seed):
    rng = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(rng.standard_normal(shape), sig)
    return n / (n.std() + 1e-9)


def _shade(N, mat, extra_dark=None):
    """N: (..., 3) unit normals -> RGB."""
    diff = np.clip(N @ L, 0, 1)
    spec = np.clip(N @ HV, 0, 1) ** 28 * mat['spec']
    base = np.array(mat['base'], float)
    rgb = base * (0.22 + 0.95 * diff)[..., None] + 255 * spec[..., None]
    # reflected warm bounce from below (boiler room) on the lower side
    rgb += np.array([40, 18, 6]) * np.clip(N[..., 1], 0, 1)[..., None] * 0.5
    return rgb


class Canvas:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.W, self.H = int((x1 - x0) * SC), int((y1 - y0) * SC)
        self.rgb = np.zeros((self.H, self.W, 3), np.float32)
        self.a = np.zeros((self.H, self.W), np.float32)
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32) + 0.5
        self.X = xx / SC + x0; self.Y = yy / SC + y0

    def over(self, rgb, a):
        a = np.clip(a, 0, 1)
        self.rgb = self.rgb * (1 - a[..., None]) + rgb * a[..., None]
        self.a = self.a + a * (1 - self.a)


def _aa(dist_in):
    """Antialiased coverage from a signed distance in engine px (> 0 inside)."""
    return np.clip(dist_in * SC + 0.5, 0, 1)


def collar(cv, cx, cy, r, mat, seed):
    """Bolted plate on the wall where a pipe goes into it, and the elbow seen end-on."""
    R = r * 1.75
    dx, dy = cv.X - cx, cv.Y - cy
    d = np.hypot(dx, dy)
    plate = _aa(R - d)
    # flat plate with a bevelled rim
    rim = np.clip((d - (R - 0.45)) / 0.45, 0, 1)
    nz = np.sqrt(np.clip(1 - (rim * 0.8) ** 2, 0, 1))
    N = np.dstack([dx / (d + 1e-6) * rim * 0.8, dy / (d + 1e-6) * rim * 0.8, nz])
    iron = MATERIALS['ferro']
    rgb = _shade(N, iron) * 0.8
    rgb *= (1 + 0.08 * _noise(d.shape, SC * 0.5, seed))[..., None]
    cv.over(rgb, plate)
    for k in range(4):                                  # bolts
        ang = np.pi / 4 + k * np.pi / 2
        bx, by = cx + np.cos(ang) * (R - 0.65), cy + np.sin(ang) * (R - 0.65)
        bd = np.hypot(cv.X - bx, cv.Y - by)
        br = 0.32
        nb = np.dstack([(cv.X - bx) / br, (cv.Y - by) / br, np.sqrt(np.clip(1 - (bd / br) ** 2, 0, 1))])
        cv.over(_shade(nb, iron) * 0.9, _aa(br - bd))
    # the elbow turning into the wall, seen end-on: a round bend
    q = np.clip(d / r, 0, 1)
    N = np.dstack([dx / r, dy / r, np.sqrt(np.clip(1 - q ** 2, 0, 1))])
    rgb = _shade(N, mat)
    cv.over(rgb, _aa(r - d))


def pipe(cv, pts, r, material='rame', ends=('muro', 'muro'), flanges='auto', straps=(),
         seed=0, grilles=()):
    mat = MATERIALS[material]
    bend = max(2.0 * r, 2.5)
    P, T, arc = centreline(pts, bend)
    total = arc[-1]
    for e, p in zip(ends, (pts[0], pts[-1])):
        if e == 'muro':
            collar(cv, p[0], p[1], r, mat, seed + int(p[0]))
    tree = cKDTree(P)
    Q = np.dstack([cv.X, cv.Y]).reshape(-1, 2)
    dist, idx = tree.query(Q, distance_upper_bound=r * 1.6 + 0.5)
    ok = np.isfinite(dist)
    idx = np.where(ok, idx, 0)
    t = T[idx]; p = P[idx]; s_arc = arc[idx]
    dv = Q - p
    along = (dv * t).sum(1)
    s = t[:, 0] * dv[:, 1] - t[:, 1] * dv[:, 0]          # signed offset across the pipe
    # radius along the pipe: flanges, straps
    if flanges == 'auto':                                # both sides of every elbow
        fl = []
        for i in range(1, len(pts) - 1):
            c = np.array(pts[i], float)
            dp = c - np.array(pts[i - 1], float); dp /= np.linalg.norm(dp)
            dn = np.array(pts[i + 1], float) - c; dn /= np.linalg.norm(dn)
            for q in (c - dp * (bend + 0.7), c + dn * (bend + 0.7)):
                fl.append(arc[int(np.argmin(np.hypot(*(P - q).T)))])
        if len(pts) == 2 and total > 30: fl.append(total / 2)
        flanges = [f for f in fl if 1.0 < f < total - 1.0]
    rr = np.full(s_arc.shape, r)
    fmask = np.zeros(s_arc.shape, bool)
    for f in flanges:
        m = np.abs(s_arc - f) < 0.45
        rr[m] = r * 1.3; fmask |= m
    smask = np.zeros(s_arc.shape, bool)
    for f in straps:
        m = np.abs(s_arc - f) < 0.35
        rr[m] = r * 1.1; smask |= m
    endcut = np.ones(s_arc.shape, np.float32)
    endcut[(idx == 0) & (along < 0)] = 0
    endcut[(idx == len(P) - 1) & (along > 0)] = 0
    inside = ok & (np.abs(s) <= rr + 0.2) & (endcut > 0)
    cov = np.where(inside, _aa((rr - np.abs(s)).reshape(-1))[...], 0).astype(np.float32)
    n = np.clip(s / rr, -1, 1)
    px, py = -t[:, 1], t[:, 0]
    N = np.stack([px * n, py * n, np.sqrt(np.clip(1 - n ** 2, 0, 1))], 1)
    rgb = _shade(N, mat)
    # wear: patina / rust blotches along the pipe, soot darker towards the top
    nz = _noise((cv.H, cv.W), SC * 1.2, seed).reshape(-1)
    pat = np.clip(nz - 0.9, 0, 1)[:, None] * 0.7
    rgb = rgb * (1 - pat) + np.array(mat['patina'], float) * (0.3 + 0.6 * np.clip(N @ L, 0, 1))[:, None] * pat
    rgb *= (1 + 0.06 * _noise((cv.H, cv.W), SC * 0.25, seed + 1).reshape(-1))[:, None]
    rgb[fmask] *= 0.82                                    # flanges: cast, a little darker
    rgb[smask] = rgb[smask] * 0.45                        # iron straps
    # bolts on the flange rims
    for f in flanges:
        k = int(np.argmin(np.abs(arc - f)))
        c, tt = P[k], T[k]
        pp = np.array([-tt[1], tt[0]])
        for side in (-1, 1):
            b = c + pp * side * r * 1.15
            bd = np.hypot(Q[:, 0] - b[0], Q[:, 1] - b[1])
            m = bd < 0.28
            rgb[m] = rgb[m] * 0.6 + 70
    # grilled windows: fire behind bars
    for (g0, g1) in grilles:
        m = inside & (s_arc > g0) & (s_arc < g1) & (np.abs(s) < r * 0.72)
        u = (s_arc[m] - g0) / (g1 - g0)
        v = s[m] / (r * 0.72)
        heat = np.clip(1 - (np.abs(v) ** 2 + (2 * u - 1) ** 2) * 0.55, 0, 1)
        fire = np.array([90, 18, 4]) + np.array([165, 130, 40]) * heat[:, None] ** 1.5
        fire *= (0.85 + 0.25 * _noise((cv.H, cv.W), SC * 0.35, seed + 7).reshape(-1)[m])[:, None]
        bars = (np.abs(((v + 1) * 2.5) % 1 - 0.5) < 0.17)          # bars along the pipe axis
        cross = np.abs(u - 0.5) < 0.06
        fire[bars | cross] = np.array([30, 22, 18])
        rim = (u < 0.08) | (u > 0.92) | (np.abs(v) > 0.88)
        fire[rim] = np.array([22, 18, 16])
        rgb[m] = fire
    cov2 = cov.reshape(cv.H, cv.W)
    cv.over(rgb.reshape(cv.H, cv.W, 3), cov2)
    return P, T, arc


def vent(cv, x, y_top_of_pipe, r, material='rame', height=4.0, seed=0):
    """A short stub standing on a horizontal pipe, with a cap; returns its mouth (x, y)."""
    top = y_top_of_pipe - height
    pipe(cv, [(x, y_top_of_pipe + r * 0.5), (x, top)], r, material, ends=('libero', 'libero'),
         flanges=[height * 0.55], seed=seed)
    # cap: a small cone-like hood
    mat = MATERIALS[material]
    dx, dy = cv.X - x, cv.Y - (top - 0.3)
    w = r * 1.8
    m = (np.abs(dx) < w) & (dy > -0.9) & (dy < 0.3) & (np.abs(dx) < w * (0.55 + (dy + 0.9) / 1.2 * 0.45))
    n = np.clip(dx / w, -1, 1)
    N = np.dstack([n, np.full(n.shape, -0.4), np.sqrt(np.clip(1 - n ** 2, 0.05, 1))])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    cv.over(_shade(N, mat) * 0.85, m.astype(np.float32))
    return x, top - 0.9


def shadow_and_result(cv):
    """Soft shadow cast on the wall to the lower right, under the pipes -> RGBA at SC."""
    sh = ndimage.shift(cv.a, (1.1 * SC, 0.9 * SC), order=1)
    sh = ndimage.gaussian_filter(sh, SC * 0.55) * 0.6
    # ambient occlusion right around the pipes
    ao = ndimage.gaussian_filter(cv.a, SC * 0.35) * 0.35
    sa = np.clip(np.maximum(sh, ao), 0, 1)
    out_a = cv.a + sa * (1 - cv.a)
    rgb = cv.rgb * (cv.a / np.maximum(out_a, 1e-4))[..., None]
    img = np.zeros((cv.H, cv.W, 4), np.float32)
    img[..., :3] = np.clip(rgb, 0, 255)
    img[..., 3] = np.clip(out_a, 0, 1) * 255
    return img
