"""
Doors between rooms drawn as a layered object ("porta", "porta_uscita"; see teleport.py for the
"strato" lines): behind the open gate there is a real tunnel in perspective, lit by the colour of
the room it leads to.

  fondo        the tunnel stone in neutral greys (a little ambient light, not coloured)
  luce         the light of the next room on the walls, floor and vault (white art: the renderer
               multiplies it by the room colour, so the colour is the ambient light of the tunnel)
  bagliore     animated: fog, dust motes and the glow at the far end (room colour)
  nucleo       white-hot core of the far opening (not coloured)
  cancello     the closed portcullis; sale = the portcullis rising (once, when the door opens)
  apertura     flash of light when the door opens

The tunnel is ray cast: a vaulted corridor (vertical walls, flat floor, round vault) that starts
exactly at the arch of the door frame and ends with the bright opening of the next room. Stone
blocks, flagstones and arch ribs follow the perspective.

Also the walking figures (from sorgenti_ai/door_walk_hd.png, 0.34.1): the explorer seen from behind
(entering a door) and from the front (coming out of a door); the renderer scales them along the
tunnel (cHDRenderer::doorWalkDraw).

Style (riferimenti/OBIETTIVO-GRAFICO.md): blue-violet cold stone, coloured light, painted look.
"""
import math
import numpy as np
from PIL import Image, ImageFilter

import exitdoor

FRAME_W, FRAME_H = 40, 32          # door frame (gfx 6 / 150), engine pixels
GATE_X, GATE_Y, GATE_W, GATE_H = 8, 16, 24, 15     # the original gate / opening (gfx 7 / 8)
FAR = 4.6                          # depth of the tunnel (opening = 1)
GLOW_FRAMES, GLOW_FPS = 12, 8
RISE_FRAMES, RISE_FPS = 12, 15
FIG_W, FIG_H, FIG_FEET = 16, 24, 23    # walking figure box (engine px), feet row
FIG_STAND = 20.5                       # figure height, as the player sprite


def _hash(a, b, seed=0):
    h = (a * 374761393 + b * 668265263 + seed * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def _hash_arr(a, b, seed=0):
    a = a.astype(np.int64); b = b.astype(np.int64)
    h = (a * 374761393 + b * 668265263 + seed * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def _flood(allowed, seed_yx):
    m = np.zeros_like(allowed)
    m[seed_yx] = True
    while True:
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        g &= allowed
        if (g == m).all():
            return m
        m = g


def _soft(mask, r):
    im = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, np.float32) / 255.0


def arch_mask(frame_rgba, sc):
    """Inside of the HD arch (gfx_6): the dark opening, flood filled from the bottom centre."""
    a = frame_rgba[..., 3]
    lum = 0.3 * frame_rgba[..., 0] + 0.59 * frame_rgba[..., 1] + 0.11 * frame_rgba[..., 2]
    dark = (a > 100) & (lum < 16)
    H, W = dark.shape
    # erode first, so thin dark outlines of the stones do not connect the opening to the outside
    core = dark.copy()
    for _ in range(sc // 2 + 1):
        g = core.copy()
        g[1:] &= core[:-1]; g[:-1] &= core[1:]; g[:, 1:] &= core[:, :-1]; g[:, :-1] &= core[:, 1:]
        core = g
    sy = max(y for y in range(H) if core[y, W // 2])
    m = _flood(core, (sy, W // 2))
    for _ in range(sc // 2 + 1):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = g & dark
    # keep it convex row by row (no holes left by dark specks of the stone)
    out = np.zeros_like(m)
    for y in range(H):
        xs = np.nonzero(m[y])[0]
        if len(xs):
            out[y, xs.min():xs.max() + 1] = True
    return _soft(out.astype(np.float32), sc * 0.18)


def exit_mask(orig_idx, sc):
    """Castle exit (gfx 150, original pixels): the open space between the columns.
    (unused since the exit has the HD arch of exitdoor.py)"""
    free = orig_idx < 0
    h, w = free.shape
    sy = max(y for y in range(h) if free[y, w // 2])
    m = _flood(free, (sy, w // 2))
    big = np.kron(m.astype(np.float32), np.ones((sc, sc), np.float32))
    return _soft(big, sc * 0.15)


# ---------------------------------------------------------------------------------------------
def _tunnel(mask, sc, ss=2):
    """Ray cast the vaulted tunnel. Returns albedo (grey), light (0..1), depth, far-mask, uv info."""
    H, W = mask.shape
    ys, xs = np.nonzero(mask > 0.02)
    x0, x1, yt = xs.min(), xs.max() + 1, ys.min()
    hw = (x1 - x0) / 2.0
    cx = (x0 + x1) / 2.0
    yf = -1.0                                  # floor, walls at X = +-1
    h = (H - yt) / hw - 1.0 + yf               # top of the walls (the vault starts there)
    cyv = H + yf * hw                          # row of the vanishing point (v = 0)

    Hs, Ws = H * ss, W * ss
    py, px = np.mgrid[0:Hs, 0:Ws].astype(np.float64)
    u = ((px + 0.5) / ss - cx) / hw
    v = (cyv - (py + 0.5) / ss) / hw
    INF = 1e9
    z = np.full(u.shape, INF); kind = np.zeros(u.shape, np.int8)

    au = np.maximum(np.abs(u), 1e-6)
    zw = 1.0 / au; Yw = v * zw
    ok = (Yw >= yf) & (Yw <= h)
    z = np.where(ok & (zw < z), zw, z); kind = np.where(ok & (zw <= z), 1, kind)

    zf = np.where(v < 0, yf / np.minimum(v, -1e-6), INF); Xf = u * zf
    ok = (v < 0) & (np.abs(Xf) <= 1.0001)
    kind = np.where(ok & (zf < z), 2, kind); z = np.where(ok & (zf < z), zf, z)

    A = u * u + v * v
    B = v * h
    disc = B * B - A * (h * h - 1)
    zv = (B + np.sqrt(np.maximum(disc, 0))) / np.maximum(A, 1e-9)
    ok = (disc >= 0) & (v * zv >= h - 1e-6)
    kind = np.where(ok & (zv < z), 3, kind); z = np.where(ok & (zv < z), zv, z)

    z = np.maximum(z, 1.0)
    far = z >= FAR
    zc = np.minimum(z, FAR)
    X, Y = u * zc, v * zc

    # --- stone pattern -------------------------------------------------------------------
    alb = np.full(u.shape, 0.55)
    mort = np.zeros(u.shape)
    fade = np.clip(1.25 - zc * 0.18, 0.35, 1.0)          # far mortar lines melt together
    # walls: courses of blocks
    row = np.floor((Y - yf) / 0.34)
    off = np.mod(row, 2) * 0.5
    col = np.floor(zc / 0.62 + off)
    fy = np.mod((Y - yf) / 0.34, 1.0); fz = np.mod(zc / 0.62 + off, 1.0)
    mw = np.minimum(np.minimum(fy, 1 - fy) * 0.34, np.minimum(fz, 1 - fz) * 0.62)
    wall_m = np.clip(1 - mw / 0.022, 0, 1)
    wall_a = 0.42 + 0.28 * _hash_arr(row, col, 1) + 0.06 * np.sin(Y * 23 + zc * 17)
    # floor: flagstones
    fr = np.floor(zc / 0.5); fc = np.floor((X + 1) / 0.5 + np.mod(fr, 2) * 0.5)
    gx = np.mod((X + 1) / 0.5 + np.mod(fr, 2) * 0.5, 1.0); gz = np.mod(zc / 0.5, 1.0)
    mf = np.minimum(np.minimum(gx, 1 - gx) * 0.5, np.minimum(gz, 1 - gz) * 0.5)
    floor_m = np.clip(1 - mf / 0.02, 0, 1)
    floor_a = 0.38 + 0.22 * _hash_arr(fr, fc, 2)
    # vault: voussoirs along the arc
    ang = np.arctan2(Y - h, X)                         # 0 .. pi
    arc = ang / 0.36
    vr = np.floor(arc); voff = np.mod(vr, 2) * 0.5
    vc = np.floor(zc / 0.62 + voff)
    fa = np.mod(arc, 1.0); fz2 = np.mod(zc / 0.62 + voff, 1.0)
    mv = np.minimum(np.minimum(fa, 1 - fa) * 0.36, np.minimum(fz2, 1 - fz2) * 0.62)
    vault_m = np.clip(1 - mv / 0.022, 0, 1)
    vault_a = 0.40 + 0.26 * _hash_arr(vr, vc, 3)

    alb = np.select([kind == 1, kind == 2, kind == 3], [wall_a, floor_a, vault_a], 0.5)
    mort = np.select([kind == 1, kind == 2, kind == 3], [wall_m, floor_m, vault_m], 0.0) * fade
    # arch ribs every 1.15 units: a lighter band with a dark joint behind it
    rib_z = np.mod(zc - 1.35, 1.15)
    rib = (rib_z < 0.16) & (kind != 2)
    rib_shadow = (rib_z >= 0.16) & (rib_z < 0.24) & (kind != 2)
    alb = np.where(rib, alb * 0.75 + 0.22, alb)
    alb = alb * (1 - 0.75 * mort)
    alb = np.where(rib_shadow, alb * 0.45, alb)

    # --- light: from the far opening (next room) and a little from our own room ---------------
    d_end = FAR - zc
    light = 0.95 * np.exp(-d_end * 0.62) + 0.10 * np.exp(-(zc - 1) * 1.6)
    light = np.where(kind == 2, light * 1.15, light)          # the floor catches the light
    light = np.where(kind == 3, light * 0.8, light)
    light = np.where(rib, light * 1.15, light)
    # the light pours along the centre of the floor
    light = np.where(kind == 2, light * (0.75 + 0.35 * np.exp(-X * X * 3)), light)
    light = np.where(far, 1.0, light)
    alb = np.where(far, 1.0, alb)

    def down(a):
        return a.reshape(H, ss, W, ss).mean(axis=(1, 3))
    geo = dict(cx=cx, hw=hw, cyv=cyv, yf=yf, h=h)
    # centre of the far opening (pixels)
    geo['end_x'] = cx
    geo['end_y'] = cyv - ((yf + h + 1) / 2) / FAR * hw
    geo['end_r'] = hw / FAR
    return down(alb), down(light), down(zc), down(far.astype(np.float64)), geo


def _layer(grey, alpha):
    out = np.zeros(alpha.shape + (4,), np.float32)
    out[..., :3] = np.clip(grey, 0, 255)[..., None]
    out[..., 3] = np.clip(alpha, 0, 1) * 255
    return out


def _additive(intensity, mask):
    """Additive layer: brightness in the colour channels, full alpha where it is not black."""
    v = np.clip(intensity * mask, 0, 1)
    out = np.zeros(mask.shape + (4,), np.float32)
    out[..., :3] = (v * 255)[..., None]
    out[..., 3] = (v > 0.002) * 255
    return out


def gate_image(gfx7, sc, W, H):
    """Portcullis with see-through gaps, placed in the frame box."""
    g = np.asarray(gfx7, np.float32).copy()
    lum = 0.3 * g[..., 0] + 0.59 * g[..., 1] + 0.11 * g[..., 2]
    a = np.clip((lum - 28) / 30.0, 0, 1)
    g[..., 3] = a * 255
    out = np.zeros((H, W, 4), np.float32)
    out[GATE_Y * sc:GATE_Y * sc + g.shape[0], GATE_X * sc:GATE_X * sc + g.shape[1]] = g
    return out


def _shift_up(img, dy):
    out = np.zeros_like(img)
    if dy < img.shape[0]:
        out[:img.shape[0] - dy] = img[dy:]
    return out


def build_door(name, mask, gate, sc, save, out_dir, leaves=None):
    """leaves(mask, sc, e): door image opened by e (0..1) in place of the rising portcullis."""
    H, W = mask.shape
    alb, light, depth, far, geo = _tunnel(mask, sc)
    m = mask
    # fondo: dim neutral stone (ambient), darker deep inside where only the coloured light reaches
    amb = alb * (0.30 * np.exp(-(depth - 1) * 0.55) + 0.06)
    amb = np.where(far > 0.5, 0.0, amb)
    save(_layer(amb * 255, m), f'{out_dir}/{name}_fondo.png')
    # luce: the coloured light of the next room on the stone (white art x room colour)
    lit = np.clip(alb * light * 1.05, 0, 1)
    save(_additive(lit, m), f'{out_dir}/{name}_luce.png')
    # door closed: only a thin light through the bars
    save(_additive(lit * 0.28, m), f'{out_dir}/{name}_luce_chiusa.png')
    # nucleo: white-hot far opening
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.hypot((xx - geo['end_x']) / geo['end_r'], (yy - geo['end_y']) / geo['end_r'])
    core = np.clip(far * 0.85 + 0.25 * np.exp(-rr * rr * 0.8), 0, 1) * np.clip(1.25 - rr * 0.5, 0, 1)
    save(_additive(core * 0.8, m), f'{out_dir}/{name}_nucleo.png')
    # bagliore: fog and dust motes in the light (animated, room colour)
    rng = np.random.default_rng(len(name))
    motes = [(rng.uniform(-0.9, 0.9), rng.uniform(-0.9, geo['h'] + 0.6), rng.uniform(1.1, FAR - 0.2),
              rng.uniform(0, 1), rng.uniform(0.5, 1.0)) for _ in range(26)]
    for k in range(GLOW_FRAMES):
        ph = k / GLOW_FRAMES
        fog = 0.22 * (1 - 1 / depth) * (0.85 + 0.15 * np.sin(2 * math.pi * (ph + yy / H * 0.7)))
        glow = 0.55 * np.exp(-rr * rr * 0.18) * (0.9 + 0.1 * math.sin(2 * math.pi * ph))
        img = fog + glow
        for (X, Y, Z, p0, br) in motes:
            t = (ph + p0) % 1.0
            Yk = Y + 0.25 * math.sin(2 * math.pi * t)          # slow drift up and down
            Xk = X + 0.12 * math.sin(2 * math.pi * (t + 0.3))
            px = geo['cx'] + Xk / Z * geo['hw']
            py = geo['cyv'] - Yk / Z * geo['hw']
            r = max(0.6, 2.2 / Z) * sc / 8
            tw = 0.5 + 0.5 * math.sin(2 * math.pi * (t * 2 + p0))  # twinkle
            lightz = math.exp(-(FAR - Z) * 0.6)
            img = img + br * tw * (0.25 + lightz) * np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (2 * r * r))
        save(_additive(np.clip(img, 0, 1) * 0.85, m), f'{out_dir}/{name}_bagliore_f{k}.png')
    # cancello: closed gate, clipped by the arch; sale: the gate rising into the masonry
    if leaves:
        save(leaves(m, sc, 0.0), f'{out_dir}/{name}_cancello.png')
    else:
        gm = gate.copy(); gm[..., 3] *= m
        save(gm, f'{out_dir}/{name}_cancello.png')
    ys = np.nonzero(m.max(axis=1) > 0.05)[0]
    travel = GATE_Y * sc + gate[GATE_Y * sc:, :, 3].nonzero()[0].max() - ys.min() if gate[..., 3].any() else H
    for k in range(RISE_FRAMES):
        t = (k + 1) / RISE_FRAMES
        e = t * t * (3 - 2 * t)
        if leaves:
            g2 = leaves(m, sc, e)
        else:
            g2 = _shift_up(gate, int(e * travel)); g2[..., 3] *= m
        save(g2, f'{out_dir}/{name}_sale_f{k}.png')
        # flash: the light floods out while the gate goes up
        fl = (0.55 * math.sin(math.pi * t)) * np.clip(1 - (yy - ys.min()) / (H - ys.min()) * 0.2, 0, 1)
        save(_additive(np.full((H, W), fl) * (0.5 + 0.5 * np.exp(-rr * rr * 0.05)), m), f'{out_dir}/{name}_apertura_f{k}.png')
    return geo


def build_figures(figs, mirror, sc, save, out_dir, suffix=''):
    """Walking figures: back (entering) and front (coming out), 4 frames each.
    figs: back left step, back right step, ..., front left step, front right step."""
    back = [figs[0], figs[1]]
    front = [figs[-2], figs[-1]]

    def fit(fig):
        h, w = fig.shape[:2]
        ys = np.nonzero(fig[..., 3].max(axis=1) > 40)[0]
        fh = ys.max() - ys.min() + 1
        k = FIG_STAND * sc / fh
        im = Image.fromarray(np.clip(fig, 0, 255).astype(np.uint8), 'RGBA')
        im = im.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
        a = np.asarray(im, np.float32)
        out = np.zeros((FIG_H * sc, FIG_W * sc, 4), np.float32)
        ys2 = np.nonzero(a[..., 3].max(axis=1) > 40)[0]
        bottom = ys2.max()
        oy = int(FIG_FEET * sc - bottom); ox = int((FIG_W * sc - a.shape[1]) / 2)
        y0, x0 = max(0, oy), max(0, ox)
        y1, x1 = min(out.shape[0], oy + a.shape[0]), min(out.shape[1], ox + a.shape[1])
        out[y0:y1, x0:x1] = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        return out
    for name, pair in (('spalle', back), ('fronte', front)):
        frames = [fit(pair[0]), fit(pair[1]), fit(mirror(pair[0])), fit(mirror(pair[1]))]
        for k, f in enumerate(frames):
            save(f, f'{out_dir}/porta_{name}_f{k}{suffix}.png')


def build(out_dir, sc, save, frame_hd, gfx7_hd, exit_idx, figures, mirror):
    """figures: {suffix: [figures for build_figures]} ('' player 1, '_p2' player 2)."""
    W, H = FRAME_W * sc, FRAME_H * sc
    gate = gate_image(gfx7_hd, sc, W, H)
    geos = {'porta': build_door('porta', arch_mask(frame_hd, sc), gate, sc, save, out_dir),
            'porta_uscita': build_door('porta_uscita', arch_mask(exitdoor.exit_frame(frame_hd, sc), sc), gate, sc,
                                       save, out_dir, leaves=exitdoor.door_leaves)}
    for suffix, figs in figures.items():
        build_figures(figs, mirror, sc, save, out_dir, suffix)
    lines = ['', '# porte tra le stanze (doors.py): tunnel illuminato dal colore della stanza di destinazione',
             '# stati: 0 chiusa, 1 si apre (cancello che sale, una volta), 2 aperta',
             f'oggetto porta {FRAME_W} {FRAME_H} 0 0',
             f'oggetto porta_uscita {FRAME_W} {FRAME_H} 0 0',
             '# porta_figura W H PIEDI FOTOGRAMMI: personaggio di spalle / di fronte (porta_spalle_fN, porta_fronte_fN)',
             '# porta_prospettiva TIPO CX CY MEZZA_LARGHEZZA PROFONDITA: punto di fuga del tunnel (pixel del motore)',
             f'porta_figura {FIG_W} {FIG_H} {FIG_FEET} 4']
    for t, g in geos.items():
        lines.append(f"porta_prospettiva {t} {g['cx'] / sc:.2f} {g['cyv'] / sc:.2f} {g['hw'] / sc:.2f} {FAR}")
    for t in ('porta', 'porta_uscita'):
        lines += [f'strato {t} fondo normale 0 1 0 dietro *',
                  f'strato {t} luce_chiusa additivo 1 1 0 dietro 0',
                  f'strato {t} luce additivo 1 1 0 dietro 1,2',
                  f'strato {t} bagliore additivo 1 {GLOW_FRAMES} {GLOW_FPS} dietro 1,2',
                  f'strato {t} nucleo additivo 0 1 0 dietro 1,2',
                  f'strato {t} cancello normale 0 1 0 dietro 0',
                  f'strato {t} sale normale 0 {RISE_FRAMES} {RISE_FPS} dietro 1 cambio',
                  f'strato {t} apertura additivo 1 {RISE_FRAMES} {RISE_FPS} dietro 1 cambio']
    return lines
