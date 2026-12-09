"""
Lightning machine as animated layered objects ("strato" lines in hd.txt):

  tubo_plasma   one 8-pixel segment of the glass tube that feeds the sphere (original image 50,
                drawn once per segment): green plasma flows down while the machine is on
                (layer "presenza": the game pings the object every frame while it runs), a dim
                still glow when it is off ("assenza"). All segments animate in phase
                ("sincrono") and the pattern repeats every 8 pixels, so the flow is seamless.
  sfera_plasma  the plasma sphere under the tube (original image 51, 24x15): violet filaments
                from the central electrode to the glass, moving while the machine is on.

Style: riferimenti/OBIETTIVO-GRAFICO.md - glass tubes with an inner green glow and brass caps,
glass bell jars, violet electric light.
"""
import math
import numpy as np
from props import Canvas, BRASS, BRASS_LIGHT, BRASS_DARK, _rrect
from teleport import _field, _light, OUTLINE

GREEN = (90, 255, 120)
VIOLET = (200, 110, 255)
FLOW_FRAMES = 12
ORB_FRAMES = 10

# tube segment: box 12x8 placed 2 left of the original 8x8 image, tube centred on x 6
TUBE_W, TUBE_H, TUBE_DX, TUBE_DY = 12, 8, -2, 0
TX, TR = 6.0, 2.6           # tube axis, glass radius
# sphere: box 32x28 placed 4 left and 4 above the original 24x15 image
ORB_W, ORB_H, ORB_DX, ORB_DY = 32, 28, -4, -4
OX, OY, OR = 16.0, 11.5, 7.2


def tube_glass(sc):
    """Normal layer: the dark glass tube (back wall seen through it) and the brass collar at the
    joint of two segments."""
    W, H = TUBE_W, TUBE_H
    x, y = _field(W, H, sc)
    u = (x - TX) / TR
    inside = np.abs(u) < 1
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    shade = 0.55 + 0.45 * np.clip(1 - u * u, 0, 1)
    out[..., 0] = 20 * shade; out[..., 1] = 60 * shade; out[..., 2] = 36 * shade
    out[..., 3] = np.where(inside, 150 + 90 * np.abs(u) ** 2, 0)
    c = Canvas(W, H, sc)
    # collar: 1.4 px of brass at the top of each segment, a little wider than the glass
    _rrect(c, TX - TR - 0.5, -0.1, TX + TR + 0.5, 0.9, 0.25, BRASS_DARK, outline=OUTLINE, width=0.15)
    c.line([(TX - TR - 0.3, 0.25), (TX + TR + 0.3, 0.25)], BRASS, 0.3)
    col = c.result()
    a = col[..., 3:] / 255
    res = out.copy()
    res[..., :3] = col[..., :3] * a + out[..., :3] * (1 - a)
    res[..., 3] = 255 * (a[..., 0] + out[..., 3] / 255 * (1 - a[..., 0]))
    return res


def tube_highlight(sc):
    """Normal layer over the plasma: reflections on the glass."""
    W, H = TUBE_W, TUBE_H
    x, y = _field(W, H, sc)
    u = (x - TX) / TR
    a = 0.65 * np.exp(-((u + 0.55) / 0.12) ** 2) + 0.25 * np.exp(-((u - 0.6) / 0.08) ** 2)
    a *= (np.abs(u) < 1) * np.clip((y - 0.9) / 0.4, 0, 1)
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    out[..., :3] = (235, 255, 240)
    out[..., 3] = np.clip(a, 0, 1) * 255
    return out


def tube_flow(k, sc, on=True):
    """Additive green layer, frame k: blobs of plasma moving down, period 8 px (= one segment)."""
    W, H = TUBE_W, TUBE_H
    x, y = _field(W, H, sc)
    u = (x - TX) / TR
    t = k / FLOW_FRAMES if on else 0.0
    core = np.exp(-(u / 0.55) ** 2)
    a = 0.16 * core if on else 0.14 * core
    if on:
        # two blobs per period, travelling down; a thin wavy filament along the axis
        for j, (amp, off, wob) in enumerate(((0.95, 0.0, 0.25), (0.55, 0.5, -0.3))):
            yc = ((t + off) % 1.0) * 8.0
            for rep in (-8.0, 0.0, 8.0):
                dy = y - (yc + rep)
                a = a + amp * np.exp(-((u - wob * math.sin(2 * math.pi * (t + off))) / 0.7) ** 2 - (dy / 1.6) ** 2)
        fil = np.exp(-((u - 0.35 * np.sin(2 * math.pi * (y / 8.0 - t))) / 0.18) ** 2) * 0.35
        a = a + fil
    inside = (np.abs(u) < 1) * np.clip((y - 0.8) / 0.4, 0, 1)
    a = a * inside
    if on:                                                                  # glow around the tube
        a = a + 0.22 * np.exp(-((x - TX) / (TR + 1.8)) ** 2) * (np.abs(u) >= 1)
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    out[..., :3] = GREEN
    out[..., 3] = np.clip(a, 0, 1) * 255
    return out


def _filaments(sc, seed, n, wobble):
    """Alpha field of n jagged filaments from the electrode to the glass."""
    W, H = ORB_W, ORB_H
    x, y = _field(W, H, sc)
    rng = np.random.default_rng(seed)
    a = np.zeros(x.shape, np.float32)
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        px, py = OX, OY
        steps = 9
        for s in range(steps):
            r1 = 1.0 + (OR - 1.2) * (s + 1) / steps
            ang += rng.normal(0, wobble)
            qx, qy = OX + math.cos(ang) * r1, OY + math.sin(ang) * r1
            # segment p->q as a soft line
            vx, vy = qx - px, qy - py
            L2 = vx * vx + vy * vy + 1e-6
            tt = np.clip(((x - px) * vx + (y - py) * vy) / L2, 0, 1)
            d = np.hypot(x - (px + tt * vx), y - (py + tt * vy))
            a = np.maximum(a, np.exp(-(d / 0.22) ** 2) * (0.55 + 0.45 * s / steps))
            px, py = qx, qy
        # bright spot where the filament touches the glass
        a = np.maximum(a, np.exp(-(np.hypot(x - px, y - py) / 0.6) ** 2))
    return a


def orb_base(sc):
    """Normal layer: brass cap joining the tube, dark glass globe, electrode, brass tip below
    (where the lightning leaves)."""
    W, H = ORB_W, ORB_H
    x, y = _field(W, H, sc)
    d = np.hypot(x - OX, y - OY) / OR
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    shade = np.clip(1.0 - 0.5 * d, 0, 1)
    out[..., 0] = 34 * shade + 10; out[..., 1] = 14 * shade + 6; out[..., 2] = 60 * shade + 14
    out[..., 3] = np.clip((1 - d) * OR * sc * 0.4, 0, 1) * 225
    c = Canvas(W, H, sc)
    # cap on top (joins the tube, whose axis is x 16)
    c.poly([(OX - 3.4, OY - OR - 0.2), (OX + 3.4, OY - OR - 0.2), (OX + 2.4, OY - OR - 2.4), (OX - 2.4, OY - OR - 2.4)],
           BRASS, outline=BRASS_DARK, width=0.25)
    _rrect(c, OX - 3.0, OY - OR - 4.4, OX + 3.0, OY - OR - 2.4, 0.4, BRASS_DARK, outline=OUTLINE, width=0.2)
    c.line([(OX - 2.6, OY - OR - 3.9), (OX + 2.6, OY - OR - 3.9)], BRASS_LIGHT, 0.3)
    # bottom emitter tip
    c.poly([(OX - 2.6, OY + OR - 0.4), (OX + 2.6, OY + OR - 0.4), (OX + 1.0, OY + OR + 2.4), (OX - 1.0, OY + OR + 2.4)],
           BRASS, outline=BRASS_DARK, width=0.25)
    c.circle(OX, OY + OR + 2.7, 0.8, (190, 196, 210, 255), outline=(70, 70, 80, 255), width=0.15)
    # equator ring of the globe
    c.d.arc(c.P([(OX - OR, OY - 1.4), (OX + OR, OY + 1.4)]), 0, 180, fill=BRASS_DARK, width=max(1, int(0.45 * c.U)))
    # electrode in the middle
    c.circle(OX, OY, 1.5, (120, 110, 140, 255), outline=(40, 30, 50, 255), width=0.2)
    c.circle(OX - 0.5, OY - 0.5, 0.5, (230, 220, 255, 255))
    col = c.result()
    a = col[..., 3:] / 255
    res = out.copy()
    res[..., :3] = col[..., :3] * a + out[..., :3] * (1 - a)
    res[..., 3] = 255 * (a[..., 0] + out[..., 3] / 255 * (1 - a[..., 0]))
    return res


def orb_plasma(k, sc, on=True):
    W, H = ORB_W, ORB_H
    x, y = _field(W, H, sc)
    d = np.hypot(x - OX, y - OY)
    if on:
        a = _filaments(sc, 100 + k, 6, 0.35) * 0.95
        a = a + np.exp(-(d / 2.4) ** 2) * 0.9                               # hot electrode
        a = a + np.exp(-(d / OR) ** 2) * 0.25                               # glowing gas
        flick = 0.85 + 0.15 * math.sin(k * 2.1)
        halo = np.exp(-(np.maximum(d - OR, 0) / 4.0) ** 2) * 0.35 * flick * (d > OR)
        a = a * (d < OR) + halo
    else:
        a = _filaments(sc, 7, 3, 0.2) * 0.25 * (d < OR) + np.exp(-(d / 2.0) ** 2) * 0.35
    return _light(W, H, sc, a, VIOLET)


def orb_glass(sc):
    """Normal layer: glass reflections over the plasma."""
    W, H = ORB_W, ORB_H
    c = Canvas(W, H, sc)
    c.d.ellipse(c.P([(OX - OR * 0.70, OY - OR * 0.80), (OX - OR * 0.15, OY - OR * 0.35)]), fill=(255, 255, 255, 170))
    c.d.arc(c.P([(OX - OR + 0.6, OY - OR + 0.6), (OX + OR - 0.6, OY + OR - 0.6)]), 20, 80, fill=(255, 255, 255, 110),
            width=max(1, int(0.4 * c.U)))
    c.d.ellipse(c.P([(OX - OR, OY - OR), (OX + OR, OY + OR)]), outline=(150, 120, 190, 200), width=max(1, int(0.3 * c.U)))
    return c.result()


def build(out_dir, sc, save):
    import os
    def put(name, img):
        save(img, os.path.join(out_dir, name + '.png'))
    put('tubo_plasma_vetro', tube_glass(sc))
    for k in range(FLOW_FRAMES):
        put(f'tubo_plasma_flusso_f{k}', tube_flow(k, sc, True))
    put('tubo_plasma_quieto', tube_flow(0, sc, False))
    put('tubo_plasma_riflesso', tube_highlight(sc))
    put('sfera_plasma_base', orb_base(sc))
    for k in range(ORB_FRAMES):
        put(f'sfera_plasma_scariche_f{k}', orb_plasma(k, sc, True))
    put('sfera_plasma_quieta', orb_plasma(0, sc, False))
    put('sfera_plasma_vetro', orb_glass(sc))
    return [
        '# macchina dei fulmini: "presenza" = macchina accesa (il gioco la segnala a ogni fotogramma)',
        f'oggetto tubo_plasma {TUBE_W} {TUBE_H} {TUBE_DX} {TUBE_DY}',
        f'oggetto sfera_plasma {ORB_W} {ORB_H} {ORB_DX} {ORB_DY}',
        'sincrono tubo_plasma',
        'strato tubo_plasma vetro normale 0 1 0 dietro *',
        f'strato tubo_plasma flusso additivo 0 {FLOW_FRAMES} 16 dietro * presenza',
        'strato tubo_plasma quieto additivo 0 1 0 dietro * assenza',
        'strato tubo_plasma riflesso normale 0 1 0 dietro *',
        'strato sfera_plasma base normale 0 1 0 dietro *',
        f'strato sfera_plasma scariche additivo 0 {ORB_FRAMES} 14 dietro * presenza',
        'strato sfera_plasma quieta additivo 0 1 0 dietro * assenza',
        'strato sfera_plasma vetro normale 0 1 0 dietro *',
    ]
