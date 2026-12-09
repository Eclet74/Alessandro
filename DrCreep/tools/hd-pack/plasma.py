"""
Lightning machine as animated layered objects ("strato" lines in hd.txt), modelled on the big
green tube and the violet plasma sphere of riferimenti/obiettivo-1.webp (right side):

  tubo_plasma   one 8-pixel segment of the glass tube that feeds the sphere (original image 50,
                drawn once per segment): a glass cylinder full of glowing green liquid with
                jagged electric arcs running through it while the machine is on (layer
                "presenza": the game pings the object every frame while it runs); dimmer liquid
                and no arcs when it is off ("assenza"). Thick riveted brass bands only at the top
                and every third segment, as in the reference.
                state = KIND * 4 + VARIANT  (KIND 0 plain, 1 top flange, 2 band; VARIANT 0..2 =
                segment number mod 3: three different arc drawings, so that the arcs do not
                repeat every 8 pixels). All segments animate in phase ("sincrono") and every arc
                frame crosses the segment borders at the same point: the arcs are continuous.
  sfera_plasma  the plasma sphere under the tube (original image 51, 24x15): translucent violet
                glass with a copper neck, white-hot core and moving filaments while the machine
                is on.
"""
import math
import numpy as np
from props import Canvas, BRASS, BRASS_LIGHT, BRASS_DARK, _rrect
from teleport import _field, _light, OUTLINE, COPPER, COPPER_LIGHT, COPPER_DARK

GREEN = (110, 255, 90)
LIME = (235, 255, 150)
VIOLET = (200, 110, 255)
ARC_FRAMES = 8
ORB_FRAMES = 10

# tube segment: box 16x8 placed 4 left of the original 8x8 image, tube centred on x 8
TUBE_W, TUBE_H, TUBE_DX, TUBE_DY = 16, 8, -4, 0
TX, TR = 8.0, 3.3           # tube axis, glass radius
BAND = TR + 1.3             # half width of the brass bands
# sphere: box 32x28 placed 4 left and 4 above the original 24x15 image
ORB_W, ORB_H, ORB_DX, ORB_DY = 32, 28, -4, -4
OX, OY, OR = 16.0, 11.5, 7.2


def _over(base, top):
    """Alpha-composite two non-premultiplied float RGBA images."""
    a = top[..., 3:] / 255
    b = base[..., 3:] / 255
    oa = a + b * (1 - a)
    out = np.zeros_like(base)
    out[..., :3] = np.where(oa > 1e-4, (top[..., :3] * a + base[..., :3] * b * (1 - a)) / np.maximum(oa, 1e-4), 0)
    out[..., 3:] = oa * 255
    return out


def _seg(x, y, p, q, width):
    vx, vy = q[0] - p[0], q[1] - p[1]
    L2 = vx * vx + vy * vy + 1e-6
    t = np.clip(((x - p[0]) * vx + (y - p[1]) * vy) / L2, 0, 1)
    d = np.hypot(x - (p[0] + t * vx), y - (p[1] + t * vy))
    return np.exp(-(d / width) ** 2)


# --- tube ----------------------------------------------------------------------------------
def tube_body(sc):
    """Normal layer: glass cylinder with the green liquid (as seen when the machine is off),
    darker towards the walls, light rim on both edges."""
    W, H = TUBE_W, TUBE_H
    x, y = _field(W, H, sc)
    u = (x - TX) / TR
    inside = np.abs(u) < 1
    depth = np.sqrt(np.clip(1 - u * u, 0, 1))
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    out[..., 0] = 20 + 30 * depth
    out[..., 1] = 70 + 70 * depth
    out[..., 2] = 24 + 20 * depth
    rim = np.exp(-((np.abs(u) - 0.93) / 0.06) ** 2)
    out[..., :3] = out[..., :3] * (1 - rim[..., None] * 0.6) + np.array([170, 230, 160]) * rim[..., None] * 0.6
    out[..., 3] = np.where(inside, 235, 0)
    return out


def tube_liquid(sc):
    """Additive green layer while running: the liquid glows."""
    W, H = TUBE_W, TUBE_H
    x, y = _field(W, H, sc)
    u = (x - TX) / TR
    depth = np.sqrt(np.clip(1 - u * u, 0, 1))
    a = (0.18 + 0.22 * depth) * (np.abs(u) < 1)
    a = a + 0.30 * np.exp(-((x - TX) / (TR + 2.0)) ** 2) * (np.abs(u) >= 1)     # light on the wall
    return _light(W, H, sc, a, GREEN)


def _arc_path(k, variant, branches=True):
    """Jagged path from the top to the bottom of the segment. Entry and exit x depend only on
    the frame, so consecutive segments join up."""
    rng = np.random.default_rng(1000 + k * 7 + variant * 131)
    xe = TX + 1.4 * math.sin(k * 2.3 + 0.7)            # crossing point of the segment borders
    pts = [(xe, 0.0)]
    n = 5
    for i in range(1, n):
        yy = 8.0 * i / n
        pts.append((TX + rng.uniform(-TR * 0.75, TR * 0.75), yy))
    pts.append((xe, 8.0))
    extra = []
    if branches:
        for _ in range(2):
            i = int(rng.integers(1, n))
            px, py = pts[i]
            extra.append(((px, py), (px + rng.choice([-1, 1]) * rng.uniform(1.0, TR * 0.8), py + rng.uniform(0.6, 1.8))))
    return pts, extra


def tube_arcs(k, variant, sc):
    """Additive lime layer: an electric arc (with small branches) and its glow, frame k."""
    W, H = TUBE_W, TUBE_H
    x, y = _field(W, H, sc)
    pts, extra = _arc_path(k, variant)
    a = np.zeros(x.shape, np.float32)
    glow = np.zeros(x.shape, np.float32)
    for p, q in zip(pts[:-1], pts[1:]):
        a = np.maximum(a, _seg(x, y, p, q, 0.30))
        glow = np.maximum(glow, _seg(x, y, p, q, 1.2))
    for p, q in extra:
        a = np.maximum(a, _seg(x, y, p, q, 0.14) * 0.7)
    u = (x - TX) / TR
    a = (a + glow * 0.45) * (np.abs(u) < 1)
    return _light(W, H, sc, a * 1.2, LIME)


def tube_glass_front(sc):
    """Normal layer over the liquid: reflections on the glass."""
    W, H = TUBE_W, TUBE_H
    x, y = _field(W, H, sc)
    u = (x - TX) / TR
    a = 0.55 * np.exp(-((u + 0.58) / 0.10) ** 2) + 0.22 * np.exp(-((u - 0.62) / 0.07) ** 2)
    a *= (np.abs(u) < 1)
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    out[..., :3] = (235, 255, 230)
    out[..., 3] = np.clip(a, 0, 1) * 255
    return out


def _band(c, y0, h):
    """Riveted brass band around the tube, from y0, h pixels tall."""
    _rrect(c, TX - BAND, y0, TX + BAND, y0 + h, 0.4, BRASS, outline=BRASS_DARK, width=0.25)
    c.line([(TX - BAND + 0.4, y0 + 0.45), (TX + BAND - 0.4, y0 + 0.45)], BRASS_LIGHT, 0.35)
    c.line([(TX - BAND + 0.4, y0 + h - 0.35), (TX + BAND - 0.4, y0 + h - 0.35)], BRASS_DARK, 0.3)
    for xx in np.linspace(TX - BAND + 1.0, TX + BAND - 1.0, 4):
        c.circle(xx, y0 + h / 2, 0.38, BRASS_DARK)
        c.circle(xx - 0.12, y0 + h / 2 - 0.12, 0.15, BRASS_LIGHT)


def tube_band(sc):
    c = Canvas(TUBE_W, TUBE_H, sc)
    _band(c, 0.0, 2.2)
    return c.result()


def tube_flange(sc):
    """Top of the tube: copper pipe coming from the ceiling and a big brass flange."""
    c = Canvas(TUBE_W, TUBE_H, sc)
    c.poly([(TX - 2.0, 0.0), (TX + 2.0, 0.0), (TX + 2.0, 1.6), (TX - 2.0, 1.6)], COPPER, outline=COPPER_DARK, width=0.25)
    c.line([(TX - 1.3, 0.0), (TX - 1.3, 1.6)], COPPER_LIGHT, 0.35)
    _band(c, 1.4, 2.6)
    return c.result()


# --- sphere --------------------------------------------------------------------------------
def orb_base(sc):
    """Normal layer: translucent violet glass globe, copper neck with a riveted band joining the
    tube, copper emitter tip below (where the lightning leaves)."""
    W, H = ORB_W, ORB_H
    x, y = _field(W, H, sc)
    d = np.hypot(x - OX, y - OY) / OR
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    shade = np.clip(1.0 - 0.6 * d, 0, 1)
    out[..., 0] = 60 + 60 * shade; out[..., 1] = 18 + 20 * shade; out[..., 2] = 90 + 80 * shade
    rim = np.exp(-((d - 0.95) / 0.06) ** 2)
    out[..., :3] = out[..., :3] * (1 - rim[..., None] * 0.5) + np.array([220, 170, 255]) * rim[..., None] * 0.5
    out[..., 3] = np.clip((1 - d) * OR * sc * 0.4, 0, 1) * 200
    c = Canvas(W, H, sc)
    # copper neck + riveted band (the tube ends just above)
    c.poly([(OX - 2.6, OY - OR - 3.6), (OX + 2.6, OY - OR - 3.6), (OX + 3.4, OY - OR + 0.6), (OX - 3.4, OY - OR + 0.6)],
           COPPER, outline=COPPER_DARK, width=0.25)
    c.line([(OX - 1.8, OY - OR - 3.4), (OX - 2.4, OY - OR + 0.4)], COPPER_LIGHT, 0.35)
    _rrect(c, OX - 4.0, OY - OR - 1.4, OX + 4.0, OY - OR + 0.6, 0.4, BRASS, outline=BRASS_DARK, width=0.25)
    for xx in np.linspace(OX - 3.0, OX + 3.0, 4):
        c.circle(xx, OY - OR - 0.4, 0.33, BRASS_DARK)
    # bottom emitter tip
    c.poly([(OX - 2.4, OY + OR - 0.5), (OX + 2.4, OY + OR - 0.5), (OX + 0.9, OY + OR + 2.4), (OX - 0.9, OY + OR + 2.4)],
           COPPER, outline=COPPER_DARK, width=0.25)
    c.circle(OX, OY + OR + 2.7, 0.8, (200, 196, 220, 255), outline=(70, 60, 80, 255), width=0.15)
    return _over(out, c.result())


def _filaments(sc, seed, n, wobble):
    """Alpha field of n jagged filaments from the core to the glass."""
    W, H = ORB_W, ORB_H
    x, y = _field(W, H, sc)
    rng = np.random.default_rng(seed)
    a = np.zeros(x.shape, np.float32)
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        px, py = OX, OY
        steps = 8
        for s in range(steps):
            r1 = 1.2 + (OR - 1.4) * (s + 1) / steps
            ang += rng.normal(0, wobble)
            qx, qy = OX + math.cos(ang) * r1, OY + math.sin(ang) * r1
            a = np.maximum(a, _seg(x, y, (px, py), (qx, qy), 0.2) * (0.6 + 0.4 * s / steps))
            px, py = qx, qy
        a = np.maximum(a, np.exp(-(np.hypot(x - px, y - py) / 0.6) ** 2))
    return a


def orb_plasma(k, sc, on=True):
    W, H = ORB_W, ORB_H
    x, y = _field(W, H, sc)
    d = np.hypot(x - OX, y - OY)
    if on:
        a = _filaments(sc, 100 + k, 7, 0.4) * 0.95
        a = a + np.exp(-(d / OR) ** 2) * 0.35                               # glowing gas
        flick = 0.85 + 0.15 * math.sin(k * 2.1)
        halo = np.exp(-(np.maximum(d - OR, 0) / 4.5) ** 2) * 0.45 * flick * (d > OR)
        a = a * (d < OR) + halo
    else:
        a = _filaments(sc, 7, 3, 0.2) * 0.22 * (d < OR) + np.exp(-(d / 2.0) ** 2) * 0.3
    return _light(W, H, sc, a, VIOLET)


def orb_core(k, sc):
    """White-hot core (additive, not coloured) while running."""
    W, H = ORB_W, ORB_H
    x, y = _field(W, H, sc)
    d = np.hypot(x - OX, y - OY)
    return _light(W, H, sc, np.exp(-(d / (1.6 + 0.3 * math.sin(k * 1.7))) ** 2) * 0.95)


def orb_glass(sc):
    """Normal layer: glass reflections over the plasma."""
    W, H = ORB_W, ORB_H
    c = Canvas(W, H, sc)
    c.d.ellipse(c.P([(OX - OR * 0.72, OY - OR * 0.78), (OX - OR * 0.20, OY - OR * 0.38)]), fill=(255, 255, 255, 160))
    c.d.arc(c.P([(OX - OR + 0.6, OY - OR + 0.6), (OX + OR - 0.6, OY + OR - 0.6)]), 20, 80, fill=(255, 255, 255, 110),
            width=max(1, int(0.4 * c.U)))
    return c.result()


def build(out_dir, sc, save):
    import os
    def put(name, img):
        save(img, os.path.join(out_dir, name + '.png'))
    put('tubo_plasma_corpo', tube_body(sc))
    put('tubo_plasma_liquido', tube_liquid(sc))
    for v, nm in enumerate('abc'):
        for k in range(ARC_FRAMES):
            put(f'tubo_plasma_arco_{nm}_f{k}', tube_arcs(k, v, sc))
    put('tubo_plasma_riflesso', tube_glass_front(sc))
    put('tubo_plasma_fascia', tube_band(sc))
    put('tubo_plasma_flangia', tube_flange(sc))
    put('sfera_plasma_base', orb_base(sc))
    for k in range(ORB_FRAMES):
        put(f'sfera_plasma_scariche_f{k}', orb_plasma(k, sc, True))
        put(f'sfera_plasma_nucleo_f{k}', orb_core(k, sc))
    put('sfera_plasma_quieta', orb_plasma(0, sc, False))
    put('sfera_plasma_vetro', orb_glass(sc))
    st = lambda v: ','.join(str(kind * 4 + v) for kind in range(3))
    return [
        '# macchina dei fulmini: "presenza" = macchina accesa (il gioco la segnala a ogni fotogramma)',
        '# tubo_plasma: stato = TIPO*4 + VARIANTE (TIPO 0 semplice, 1 flangia in cima, 2 fascia; VARIANTE = segmento mod 3)',
        f'oggetto tubo_plasma {TUBE_W} {TUBE_H} {TUBE_DX} {TUBE_DY}',
        f'oggetto sfera_plasma {ORB_W} {ORB_H} {ORB_DX} {ORB_DY}',
        'sincrono tubo_plasma',
        'strato tubo_plasma corpo normale 0 1 0 dietro *',
        'strato tubo_plasma liquido additivo 0 1 0 dietro * presenza',
        f'strato tubo_plasma arco_a additivo 0 {ARC_FRAMES} 14 dietro {st(0)} presenza',
        f'strato tubo_plasma arco_b additivo 0 {ARC_FRAMES} 14 dietro {st(1)} presenza',
        f'strato tubo_plasma arco_c additivo 0 {ARC_FRAMES} 14 dietro {st(2)} presenza',
        'strato tubo_plasma riflesso normale 0 1 0 dietro *',
        'strato tubo_plasma fascia normale 0 1 0 dietro 8,9,10',
        'strato tubo_plasma flangia normale 0 1 0 dietro 4,5,6',
        'strato sfera_plasma base normale 0 1 0 dietro *',
        f'strato sfera_plasma scariche additivo 0 {ORB_FRAMES} 14 dietro * presenza',
        f'strato sfera_plasma nucleo additivo 0 {ORB_FRAMES} 14 dietro * presenza',
        'strato sfera_plasma quieta additivo 0 1 0 dietro * assenza',
        'strato sfera_plasma vetro normale 0 1 0 dietro *',
    ]
