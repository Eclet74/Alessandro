"""
Teleport booth and receivers drawn as layers ("strato" lines in hd.txt, see
cHDRenderer::objectLayers): every layer is a PNG blended by the renderer in its own way.

  normale     ordinary alpha blending (body, shadows, reflections)
  additivo    light: added to what is below (glows, energy, flashes)
  moltiplica  darkens what is below (not used here)

Layers marked "colour" are drawn in white/greys: the renderer multiplies them by the LAMP
colour of the object (the same vivid table for every light), so the beacon on the booth and the
lamp of the matching receiver have exactly the same colour. The bulb is the same drawing, at the
same size, on both objects.

Style (riferimenti/OBIETTIVO-GRAFICO.md): 1950s laboratory machinery, riveted brass and copper,
dark iron, glass tubes with an inner glow, warm metal highlights, coloured electric light.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from props import Canvas, BRASS, BRASS_LIGHT, BRASS_DARK, _rrect

COPPER = (184, 100, 52, 255)
COPPER_LIGHT = (236, 158, 96, 255)
COPPER_DARK = (88, 40, 20, 255)
IRON = (52, 50, 56, 255)
IRON_LIGHT = (96, 92, 100, 255)
IRON_DARK = (20, 19, 24, 255)
OUTLINE = (16, 12, 10, 255)

BULB_R = 4.0            # beacon / receiver bulb radius (engine pixels)
FRAMES = 8              # energy frames
PULSE = 6               # halo frames

# Booth: box 40x48 placed 4 left and 16 above the original image 111 (32x32): the original front
# face (0..23 x 8..32) becomes 4..27 x 24..48, the side face recedes 6 pixels up-right.
BOOTH_W, BOOTH_H, BOOTH_DX, BOOTH_DY = 40, 48, -4, -16
BEACON = (15.5, 16.6)     # (0.32.0: lowered onto a flat dome, it overlapped the walkway above)
# glass chamber (where the player stands); 0.32.0: wider and taller, the player fits inside it
CH_X0, CH_X1, CH_Y0, CH_Y1 = 7.0, 24.0, 25.0, 45.8
PLINTH = 46.0
# Receiver: box 32x40 placed 8 left and 8 above the original image 114 (orb centre at 7,8)
REC_W, REC_H, REC_DX, REC_DY = 32, 40, -8, -8
REC_C = (15.0, 16.0)


def _np(c):
    return c.result()


def _field(w, h, sc):
    yy, xx = np.mgrid[0:h * sc, 0:w * sc].astype(np.float32)
    return (xx + 0.5) / sc, (yy + 0.5) / sc


def _light(w, h, sc, alpha, rgb=(255, 255, 255)):
    """RGBA layer of a light (alpha = intensity 0..1): white unless rgb is given."""
    out = np.zeros((h * sc, w * sc, 4), np.float32)
    out[..., 0], out[..., 1], out[..., 2] = rgb
    # fade out towards the border of the box: no visible square edge
    x, y = _field(w, h, sc)
    edge = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 4.0, 0, 1) ** 1.5
    out[..., 3] = np.clip(alpha * edge, 0, 1) * 255
    return out


def _blur(img, sc, r):
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA')
    # blur premultiplied, then unpremultiply
    a = np.asarray(im, np.float32)
    pm = a.copy(); pm[..., :3] *= a[..., 3:] / 255
    out = np.stack([np.asarray(Image.fromarray(pm[..., k].astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(r * sc)), np.float32) for k in range(4)], -1)
    al = np.maximum(out[..., 3:], 1e-3)
    out[..., :3] = np.where(out[..., 3:] > 0.5, out[..., :3] * 255 / al, 0)
    return out


# ---------------------------------------------------------------------------------------------
# The bulb (shared): glass globe in a brass cage
# ---------------------------------------------------------------------------------------------
def bulb_glass(w, h, sc, cx, cy):
    """Coloured layer: the glass globe, white in the middle (= exact lamp colour), a little
    darker towards the rim for volume."""
    x, y = _field(w, h, sc)
    d = np.hypot(x - cx, y - cy) / BULB_R
    a = np.clip((1 - d) * BULB_R * sc * 0.5, 0, 1)
    v = np.clip(1.0 - 0.38 * np.clip(d - 0.35, 0, 1) ** 1.4 - 0.18 * np.clip((y - cy) / BULB_R, 0, 1), 0, 1)
    out = np.zeros((h * sc, w * sc, 4), np.float32)
    out[..., :3] = (v * 255)[..., None]
    out[..., 3] = a * 255
    return out


def bulb_cage(c, cx, cy):
    """Normal layer over the glass: brass cap and collar, cage wires, specular highlights."""
    r = BULB_R
    # cage wires (meridians), drawn as thin brass arcs over the globe
    for k in (-0.55, 0.0, 0.55):
        pts = []
        for t in np.linspace(-1, 1, 15):
            yy = cy + t * r * 0.98
            xx = cx + k * r * math.sqrt(max(0.0, 1 - t * t))
            pts.append((xx, yy))
        c.line(pts, (120, 84, 34, 230), 0.32)
    c.line([(cx - r * 0.95, cy + 0.4), (cx + r * 0.95, cy + 0.4)], (120, 84, 34, 220), 0.3)
    # top cap and bottom collar
    c.poly([(cx - 1.6, cy - r - 0.9), (cx + 1.6, cy - r - 0.9), (cx + 2.2, cy - r + 0.6), (cx - 2.2, cy - r + 0.6)],
           BRASS, outline=BRASS_DARK, width=0.25)
    c.circle(cx, cy - r - 1.2, 0.6, BRASS_LIGHT, outline=BRASS_DARK, width=0.2)
    _rrect(c, cx - 3.4, cy + r - 1.0, cx + 3.4, cy + r + 1.2, 0.6, BRASS, outline=BRASS_DARK, width=0.25)
    c.line([(cx - 3.0, cy + r - 0.5), (cx + 3.0, cy + r - 0.5)], BRASS_LIGHT, 0.3)
    # glints on the glass (white, not coloured)
    c.d.ellipse(c.P([(cx - r * 0.62, cy - r * 0.70), (cx - r * 0.18, cy - r * 0.22)]), fill=(255, 255, 255, 235))
    c.circle(cx + r * 0.42, cy + r * 0.38, 0.32, (255, 255, 255, 150))


def bulb_halo(w, h, sc, cx, cy, k, frames, radius=10.0, strength=0.75, spill=None):
    """Coloured additive layer: soft light around the bulb, pulsing (frame k of frames)."""
    x, y = _field(w, h, sc)
    p = 0.82 + 0.18 * math.sin(2 * math.pi * k / frames)
    d = np.hypot(x - cx, y - cy)
    a = np.exp(-(d / (radius * p)) ** 2 * 2.0) * strength * p
    a += np.exp(-(d / (BULB_R * 1.25)) ** 2 * 3.0) * 0.25                  # hot core over the glass
    if spill is not None:
        a += spill * p
    return _light(w, h, sc, a)


# ---------------------------------------------------------------------------------------------
# Booth
# ---------------------------------------------------------------------------------------------
def booth_shadow(sc):
    """Soft shadow behind the booth: on the wall to the right (light from the upper left) and
    contact darkness on the floor."""
    W, H = BOOTH_W, BOOTH_H
    c = Canvas(W, H, sc)
    c.poly([(9, 22), (35, 18), (39, 22), (39, 46), (31, 48), (9, 48)], (0, 0, 0, 150))
    out = _blur(_np(c), sc, 2.2)
    x, y = _field(W, H, sc)
    out[..., 3] *= np.clip((x - 6) / 6, 0, 1)
    return out


def booth_body(sc):
    W, H = BOOTH_W, BOOTH_H
    c = Canvas(W, H, sc)
    fx0, fx1, fy0, fy1 = 4.0, 27.0, 24.0, 48.0           # front face
    dep = 6.0
    # --- side face (iron with copper pipes) and top -------------------------------------------
    c.poly([(fx1, fy0), (fx1 + dep, fy0 - dep), (fx1 + dep, fy1 - dep), (fx1, fy1)], IRON, outline=OUTLINE, width=0.35)
    for k, xx in enumerate((28.6, 30.6)):
        top = fy0 - (xx - fx1) + 1.0
        c.line([(xx, top), (xx, fy1 - (xx - fx1) - 1.0)], COPPER_DARK, 0.9)
        c.line([(xx - 0.2, top), (xx - 0.2, fy1 - (xx - fx1) - 1.0)], COPPER, 0.4)
    # gauge on the side
    c.circle(31.0, 30.0, 1.5, BRASS_DARK)
    c.circle(31.0, 30.0, 1.1, (230, 224, 200, 255), outline=BRASS, width=0.25)
    c.line([(31.0, 30.0), (31.7, 29.3)], (150, 30, 20, 255), 0.2)
    # top face: brass deck
    c.poly([(fx0, fy0), (fx0 + dep, fy0 - dep), (fx1 + dep, fy0 - dep), (fx1, fy0)], BRASS, outline=OUTLINE, width=0.35)
    # --- front: iron frame with brass pilasters -----------------------------------------------
    c.poly([(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)], IRON, outline=OUTLINE, width=0.4)
    # plinth
    c.poly([(fx0, PLINTH), (fx1, PLINTH), (fx1, fy1), (fx0, fy1)], IRON_DARK)
    c.line([(fx0 + 0.3, PLINTH + 0.2), (fx1 - 0.3, PLINTH + 0.2)], BRASS_LIGHT, 0.35)
    c.poly([(fx1, PLINTH), (fx1 + dep, PLINTH - dep), (fx1 + dep, 42.0), (fx1, fy1)], (14, 12, 16, 255))
    for xx in (6.0, 10.5, 15.5, 20.5, 25.0):
        c.circle(xx, 47.0, 0.35, (90, 86, 92, 255))
    # pilasters
    for x0, x1 in ((fx0 + 0.4, CH_X0), (CH_X1, fx1 - 0.4)):
        c.poly([(x0, fy0 + 0.4), (x1, fy0 + 0.4), (x1, PLINTH), (x0, PLINTH)], BRASS, outline=BRASS_DARK, width=0.25)
        c.line([(x0 + 0.6, fy0 + 1.0), (x0 + 0.6, PLINTH - 0.6)], BRASS_LIGHT, 0.4)
        c.line([(x1 - 0.4, fy0 + 1.0), (x1 - 0.4, PLINTH - 0.6)], BRASS_DARK, 0.4)
        for yy in (26.5, 44.5):
            c.circle((x0 + x1) / 2, yy, 0.38, BRASS_DARK)
        # copper coil bands
        for yy in np.arange(29.0, 42.5, 1.15):
            c.line([(x0 + 0.3, yy), (x1 - 0.3, yy)], COPPER_DARK, 0.75)
            c.line([(x0 + 0.3, yy - 0.18), (x1 - 0.3, yy - 0.18)], COPPER_LIGHT, 0.3)
    # --- chamber interior: dark, with copper rings on the back wall ---------------------------
    c.poly([(CH_X0, CH_Y0), (CH_X1, CH_Y0), (CH_X1, CH_Y1), (CH_X0, CH_Y1)], (12, 12, 18, 255))
    cx = (CH_X0 + CH_X1) / 2
    for yy in (29.5, 35.5, 41.5):
        c.d.ellipse(c.P([(cx - 5.2, yy - 0.9), (cx + 5.2, yy + 0.9)]), outline=COPPER_DARK, width=max(1, int(0.55 * c.U)))
        c.d.arc(c.P([(cx - 5.2, yy - 0.9), (cx + 5.2, yy + 0.9)]), 180, 360, fill=COPPER, width=max(1, int(0.3 * c.U)))
    # floor disc (emitter plate) and ceiling electrode
    c.d.ellipse(c.P([(cx - 5.6, CH_Y1 - 1.6), (cx + 5.6, CH_Y1 + 0.6)]), fill=(60, 64, 70, 255), outline=BRASS_DARK, width=max(1, int(0.3 * c.U)))
    c.d.ellipse(c.P([(cx - 4.0, CH_Y1 - 1.2), (cx + 4.0, CH_Y1 + 0.2)]), fill=(110, 116, 124, 255))
    c.poly([(cx - 3.0, CH_Y0), (cx + 3.0, CH_Y0), (cx + 1.6, CH_Y0 + 1.6), (cx - 1.6, CH_Y0 + 1.6)], BRASS_DARK)
    c.circle(cx, CH_Y0 + 1.9, 0.7, (170, 176, 186, 255))
    # --- entablature with a name plate --------------------------------------------------------
    c.poly([(fx0 - 0.6, 21.6), (fx1 + 0.6, 21.6), (fx1 + 0.6, 25.0), (fx0 - 0.6, 25.0)], BRASS, outline=BRASS_DARK, width=0.3)
    c.line([(fx0 - 0.4, 22.1), (fx1 + 0.4, 22.1)], BRASS_LIGHT, 0.4)
    _rrect(c, 11.0, 22.4, 20.0, 24.4, 0.5, (40, 32, 22, 255))
    for xx in (12.4, 14.4, 16.4, 18.4):                                 # little indicator dots
        c.circle(xx, 23.4, 0.35, (230, 190, 90, 255))
    c.poly([(fx1 + 0.6, 21.6), (fx1 + dep + 0.6, 15.6), (fx1 + dep + 0.6, 19.0), (fx1 + 0.6, 25.0)], BRASS_DARK, outline=OUTLINE, width=0.25)
    # --- copper dome and beacon post ----------------------------------------------------------
    bx, by = BEACON
    c.d.chord(c.P([(bx - 8.5, 20.2), (bx + 8.5, 27.2)]), 180, 360, fill=COPPER, outline=COPPER_DARK, width=max(1, int(0.35 * c.U)))
    c.d.arc(c.P([(bx - 7.4, 21.0), (bx + 7.4, 26.4)]), 200, 260, fill=COPPER_LIGHT, width=max(1, int(0.5 * c.U)))
    for t in (-0.6, 0.0, 0.6):                                          # dome ribs
        c.line([(bx + t * 8.0, 23.6), (bx + t * 3.0, 20.6)], COPPER_DARK, 0.3)
    c.poly([(bx - 1.6, 19.6), (bx + 1.6, 19.6), (bx + 1.3, 21.0), (bx - 1.3, 21.0)], BRASS_DARK)
    # two small insulators with spark gaps on the roof corners (Tesla flavour)
    for xx, yy in ((6.0, 21.6), (25.0, 21.6)):
        c.poly([(xx - 0.8, yy), (xx + 0.8, yy), (xx + 0.5, yy - 2.6), (xx - 0.5, yy - 2.6)], (210, 206, 196, 255), outline=(90, 86, 80, 255), width=0.2)
        for k in range(3):
            c.line([(xx - 0.7, yy - 0.7 - k * 0.7), (xx + 0.7, yy - 0.7 - k * 0.7)], (120, 116, 110, 255), 0.18)
        c.circle(xx, yy - 3.0, 0.6, (180, 186, 196, 255), outline=(70, 70, 80, 255), width=0.15)
    return _np(c)


def booth_frame(sc):
    """Normal layer in FRONT of the sprites while the player is in the booth (or being
    teleported): the whole booth except the glass chamber, so the player is seen only through
    the opening, inside it, instead of over the pilasters and the entablature."""
    img = booth_body(sc)
    x, y = _field(BOOTH_W, BOOTH_H, sc)
    hole = (x > CH_X0) & (x < CH_X1) & (y > CH_Y0) & (y < CH_Y1)
    # (0.40.1) nor the beacon: the bulb and its cage are drawn behind the sprites, over the
    # dome; redrawing the dome in front of them cut the lower half of the bulb away
    bulb = bulb_glass(BOOTH_W, BOOTH_H, sc, *BEACON)[..., 3] > 8
    cage = booth_bulb_cage(sc)[..., 3] > 8
    lamp = bulb | cage
    img[..., 3] = np.where(hole | lamp, 0, img[..., 3])
    return img


def booth_bulb_cage(sc):
    c = Canvas(BOOTH_W, BOOTH_H, sc)
    bulb_cage(c, *BEACON)
    return _np(c)


def booth_energy(k, sc):
    """Coloured additive layer, frame k: the chamber glows with the destination colour; faint
    rings rise along the back wall (the booth is always 'armed')."""
    W, H = BOOTH_W, BOOTH_H
    x, y = _field(W, H, sc)
    cx = (CH_X0 + CH_X1) / 2
    inside = ((x > CH_X0) & (x < CH_X1) & (y > CH_Y0) & (y < CH_Y1)).astype(np.float32)
    col = np.exp(-((x - cx) / 3.2) ** 2) * (0.20 + 0.10 * np.clip((y - CH_Y0) / (CH_Y1 - CH_Y0), 0, 1))
    a = col
    span = CH_Y1 - CH_Y0
    for j in range(2):
        ry = CH_Y1 - ((k / FRAMES + j / 2.0) % 1.0) * span
        ring = np.exp(-(((x - cx) / 5.0) ** 2 + ((y - ry) / 0.9) ** 2) * 1.0)
        ring *= np.clip(np.abs(x - cx) / 3.0, 0.25, 1)
        fade = math.sin(math.pi * (CH_Y1 - ry) / span)
        a = a + ring * 0.33 * fade
    a = a * inside
    # light on the floor plate
    a += np.exp(-(((x - cx) / 5.0) ** 2 + ((y - CH_Y1 + 0.4) / 0.9) ** 2)) * 0.35
    return _light(W, H, sc, a)


def booth_glass(sc):
    """Normal layer in FRONT of the sprites: the glass of the chamber, almost clear, with
    reflections, and the brass rims."""
    W, H = BOOTH_W, BOOTH_H
    x, y = _field(W, H, sc)
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    inside = (x > CH_X0) & (x < CH_X1) & (y > CH_Y0) & (y < CH_Y1)
    cx = (CH_X0 + CH_X1) / 2
    u = (x - cx) / ((CH_X1 - CH_X0) / 2)                                   # -1..1 across the tube
    a = 0.06 + 0.16 * np.abs(u) ** 3                                       # glass thicker at the edges
    a += 0.55 * np.exp(-((u + 0.62) / 0.07) ** 2)                          # long reflection on the left
    a += 0.22 * np.exp(-((u + 0.42) / 0.04) ** 2)
    a += 0.30 * np.exp(-((u - 0.70) / 0.05) ** 2)                          # thin one on the right
    # (0.40.1) a little more glass, so the player reads as shut inside a cabin: a faint
    # milky film, two slanted reflections of the room light across the front, darker at the
    # bottom where the glass meets the floor plate
    a += 0.08
    d = (x - CH_X0) + (y - CH_Y0) * 0.55                                   # slanted coordinate
    a += 0.20 * np.exp(-((d - 8.0) / 0.9) ** 2) + 0.12 * np.exp(-((d - 10.6) / 0.45) ** 2)
    a += 0.10 * np.exp(-((d - 18.0) / 0.6) ** 2)
    a *= 0.75 + 0.25 * np.clip((y - CH_Y0) / 4, 0, 1)
    out[..., 0], out[..., 1], out[..., 2] = 225, 240, 255
    out[..., 3] = np.where(inside, np.clip(a, 0, 1) * 255, 0)
    c = Canvas(W, H, sc)
    # brass rims (front halves) at the top and the bottom of the tube
    for yy in (CH_Y0 + 0.3, CH_Y1 - 0.3):
        c.d.rectangle(c.P([(CH_X0 - 0.2, yy - 0.55), (CH_X1 + 0.2, yy + 0.55)]), fill=BRASS)
        c.line([(CH_X0, yy - 0.35), (CH_X1, yy - 0.35)], BRASS_LIGHT, 0.3)
    rim = _np(c)
    ra = rim[..., 3:] / 255
    res = out.copy()
    res[..., :3] = rim[..., :3] * ra + out[..., :3] * (1 - ra)
    res[..., 3] = 255 * (ra[..., 0] + out[..., 3] / 255 * (1 - ra[..., 0]))
    return res


def booth_beam(k, sc, strong):
    """Coloured additive layer in FRONT of the sprites during a teleport: a column of light
    filling the chamber, with bright streaks running up."""
    W, H = BOOTH_W, BOOTH_H
    x, y = _field(W, H, sc)
    cx = (CH_X0 + CH_X1) / 2
    rng = np.random.default_rng(31 + k)
    a = np.exp(-((x - cx) / (4.6 if strong else 3.4)) ** 2) * (0.95 if strong else 0.55)
    for _ in range(5):
        sx = cx + rng.uniform(-4.5, 4.5)
        a += np.exp(-((x - sx) / 0.35) ** 2) * rng.uniform(0.25, 0.6) * (0.5 + 0.5 * np.sin(y * 0.9 + rng.uniform(0, 6) + k))
    vert = np.clip((y - (CH_Y0 - 3)) / 3, 0, 1) * np.clip((CH_Y1 + 2 - y) / 2, 0, 1)
    a *= vert
    # flare on the beacon and around the chamber
    bx, by = BEACON
    a += np.exp(-(np.hypot(x - bx, y - by) / 7.0) ** 2) * (0.6 if strong else 0.3)
    a += np.exp(-(((x - cx) / 13) ** 2 + ((y - (CH_Y0 + CH_Y1) / 2) / 14) ** 2)) * (0.25 if strong else 0.12)
    return _light(W, H, sc, a)


def booth_beam_core(k, sc):
    """White additive core of the beam (not coloured): the player dissolves in it."""
    W, H = BOOTH_W, BOOTH_H
    x, y = _field(W, H, sc)
    cx = (CH_X0 + CH_X1) / 2 + (0.4 if k % 2 else -0.4)
    a = np.exp(-((x - cx) / 1.5) ** 2) * 0.85
    a *= np.clip((y - CH_Y0) / 2, 0, 1) * np.clip((CH_Y1 - y) / 1.5, 0, 1)
    return _light(W, H, sc, a)


# ---------------------------------------------------------------------------------------------
# Receiver
# ---------------------------------------------------------------------------------------------
def receiver_shadow(sc):
    c = Canvas(REC_W, REC_H, sc)
    cx, cy = REC_C
    c.circle(cx + 1.6, cy + 1.8, 7.4, (0, 0, 0, 150))
    return _blur(_np(c), sc, 1.6)


def receiver_body(sc):
    """Wall lamp: riveted brass rosette with a copper ring, a bracket under the bulb."""
    c = Canvas(REC_W, REC_H, sc)
    cx, cy = REC_C
    c.circle(cx, cy, 7.4, BRASS_DARK, outline=OUTLINE, width=0.35)
    c.circle(cx, cy, 6.8, BRASS, outline=BRASS_DARK, width=0.25)
    c.d.arc(c.P([(cx - 6.6, cy - 6.6), (cx + 6.6, cy + 6.6)]), 190, 280, fill=BRASS_LIGHT, width=max(1, int(0.5 * c.U)))
    c.circle(cx, cy, 5.3, COPPER_DARK)
    c.circle(cx, cy, 4.9, (30, 22, 20, 255))
    for k in range(8):
        t = k * math.pi / 4 + math.pi / 8
        c.circle(cx + math.cos(t) * 6.1, cy + math.sin(t) * 6.1, 0.4, BRASS_DARK)
    # arrival pad under the lamp: a short brass funnel pointing down
    c.poly([(cx - 2.6, cy + 6.6), (cx + 2.6, cy + 6.6), (cx + 1.4, cy + 9.0), (cx - 1.4, cy + 9.0)], BRASS, outline=BRASS_DARK, width=0.25)
    c.circle(cx, cy + 9.2, 0.9, (170, 176, 186, 255), outline=(60, 60, 70, 255), width=0.15)
    return _np(c)


def receiver_bulb_cage(sc):
    c = Canvas(REC_W, REC_H, sc)
    bulb_cage(c, *REC_C)
    return _np(c)


def receiver_burst(k, sc, strong):
    """Coloured additive layer in FRONT of the sprites while someone arrives: a star burst on
    the lamp and a beam down to where the player appears."""
    W, H = REC_W, REC_H
    x, y = _field(W, H, sc)
    cx, cy = REC_C
    d = np.hypot(x - cx, y - cy)
    ang = np.arctan2(y - cy, x - cx)
    rays = (0.5 + 0.5 * np.cos(ang * 6 + k * 0.7)) ** 6
    a = np.exp(-(d / (9.0 if strong else 6.5)) ** 2) * (0.9 if strong else 0.5)
    a += rays * np.exp(-(d / 10.0) ** 2) * (0.6 if strong else 0.25)
    beam = np.exp(-((x - cx) / (3.2 if strong else 2.2)) ** 2) * np.clip((y - cy) / 3, 0, 1) * np.clip((H - 1 - y) / 4, 0, 1)
    a += beam * (0.75 if strong else 0.4)
    return _light(W, H, sc, a)


# ---------------------------------------------------------------------------------------------
# Interaction
# ---------------------------------------------------------------------------------------------
def booth_active(k, sc):
    """Coloured additive layer while the player stands in the booth (behind the player, who is
    seen against the light): the chamber fills with light, the beacon burns brighter."""
    W, H = BOOTH_W, BOOTH_H
    x, y = _field(W, H, sc)
    cx = (CH_X0 + CH_X1) / 2
    inside = ((x > CH_X0) & (x < CH_X1) & (y > CH_Y0) & (y < CH_Y1)).astype(np.float32)
    flick = 0.85 + 0.15 * math.sin(2 * math.pi * k / FRAMES * 2)
    a = (0.28 + 0.30 * np.exp(-((x - cx) / 4.0) ** 2)) * inside * flick
    # light leaking out of the chamber onto the pilasters and the floor
    a += np.exp(-(((x - cx) / 10.0) ** 2 + ((y - 35.0) / 11.0) ** 2)) * 0.18 * flick
    bx, by = BEACON
    a += np.exp(-(np.hypot(x - bx, y - by) / 8.0) ** 2) * 0.35 * flick
    return _light(W, H, sc, a)


def change_burst(w, h, sc, cx, cy, k, frames, r0, r1, flash=0.8):
    """Coloured additive layer, played once when the colour / selection changes: a flash on
    the lamp and a ring of light expanding from it."""
    x, y = _field(w, h, sc)
    t = k / max(1, frames - 1)
    d = np.hypot(x - cx, y - cy)
    r = r0 + (r1 - r0) * t
    a = np.exp(-((d - r) / 0.9) ** 2) * (1 - t) * 0.9
    a += np.exp(-(d / (BULB_R * 1.6)) ** 2) * flash * (1 - t) ** 1.5
    return _light(w, h, sc, a)


def receiver_selected(k, sc):
    """Coloured additive layer on the receiver chosen in the booth: a ring of light dashes
    turning around the lamp and a soft beam down to the landing point."""
    W, H = REC_W, REC_H
    x, y = _field(W, H, sc)
    cx, cy = REC_C
    d = np.hypot(x - cx, y - cy)
    ang = np.arctan2(y - cy, x - cx) - 2 * math.pi * k / FRAMES / 4
    dashes = np.clip(np.cos(ang * 8) * 2.0 - 0.6, 0, 1)
    a = np.exp(-((d - 9.2) / 0.55) ** 2) * dashes * 0.85
    a += np.exp(-((d - 9.2) / 1.6) ** 2) * 0.12
    beam = np.exp(-((x - cx) / 2.0) ** 2) * np.clip((y - cy - 9) / 3, 0, 1) * np.clip((H - 1 - y) / 4, 0, 1)
    a += beam * (0.22 + 0.08 * math.sin(2 * math.pi * k / FRAMES))
    return _light(W, H, sc, a)


# ---------------------------------------------------------------------------------------------
def build(out_dir, sc, save):
    """Writes every layer PNG and returns the hd.txt lines."""
    import os
    def put(name, img):
        save(img, os.path.join(out_dir, name + '.png'))

    W, H = BOOTH_W, BOOTH_H
    put('cabina_ombra', booth_shadow(sc))
    put('cabina_corpo', booth_body(sc))
    for k in range(FRAMES):
        put(f'cabina_energia_f{k}', booth_energy(k, sc))
    put('cabina_lampada', bulb_glass(W, H, sc, *BEACON))
    put('cabina_gabbia', booth_bulb_cage(sc))
    x, y = _field(W, H, sc)
    # the beacon also lights the copper dome and the deck below it
    spill = np.exp(-(((x - BEACON[0]) / 8.0) ** 2 + ((y - 22.0) / 2.5) ** 2)) * 0.25
    for k in range(PULSE):
        put(f'cabina_alone_f{k}', bulb_halo(W, H, sc, *BEACON, k, PULSE, radius=11.0, strength=0.85, spill=spill))
    put('cabina_vetro', booth_glass(sc))
    put('cabina_cornice', booth_frame(sc))
    for k in range(FRAMES):
        put(f'cabina_attivo_f{k}', booth_active(k, sc))
    for k in range(6):
        put(f'cabina_cambio_f{k}', change_burst(W, H, sc, *BEACON, k, 6, 3.0, 14.0))
    for k in range(4):
        put(f'cabina_lampo_f{k}', booth_beam(k, sc, True))
        put(f'cabina_lampo2_f{k}', booth_beam(k, sc, False))
        put(f'cabina_nucleo_f{k}', booth_beam_core(k, sc))

    W, H = REC_W, REC_H
    put('ricevitore_ombra', receiver_shadow(sc))
    put('ricevitore_corpo', receiver_body(sc))
    put('ricevitore_lampada', bulb_glass(W, H, sc, *REC_C))
    put('ricevitore_gabbia', receiver_bulb_cage(sc))
    x, y = _field(W, H, sc)
    # light on the brass rosette around the bulb
    spill = np.exp(-(np.hypot(x - REC_C[0], y - REC_C[1]) / 6.5) ** 2) * 0.25
    for k in range(PULSE):
        put(f'ricevitore_alone_f{k}', bulb_halo(W, H, sc, *REC_C, k, PULSE, radius=12.0, strength=0.85, spill=spill))
        put(f'ricevitore_alone0_f{k}', bulb_halo(W, H, sc, *REC_C, k, PULSE, radius=8.0, strength=0.35, spill=spill * 0.5))
    for k in range(FRAMES):
        put(f'ricevitore_selezione_f{k}', receiver_selected(k, sc))
    for k in range(6):
        put(f'ricevitore_cambio_f{k}', change_burst(W, H, sc, *REC_C, k, 6, 4.0, 14.0))
    for k in range(4):
        put(f'ricevitore_lampo_f{k}', receiver_burst(k, sc, True))
        put(f'ricevitore_lampo2_f{k}', receiver_burst(k, sc, False))

    return [
        f'oggetto cabina {BOOTH_W} {BOOTH_H} {BOOTH_DX} {BOOTH_DY}',
        f'oggetto ricevitore {REC_W} {REC_H} {REC_DX} {REC_DY}',
        '# strato TIPO NOME normale|additivo|moltiplica COLORE FOTOGRAMMI FPS dietro|davanti STATI',
        '#   COLORE 1 = moltiplicato per il colore della luce dell\'oggetto (tabella colore_luce)',
        '#   CONDIZIONE (facoltativa): sempre | presenza (giocatore nella cabina) | cambio (una volta dopo un cambio)',
        '#   stati cabina: 0 = pronta, 1/2 = le due fasi del lampo durante il trasporto',
        '#   stati ricevitore: 0 = non scelto, 3 = destinazione scelta nella cabina, 1/2 = arrivo',
        'strato cabina ombra normale 0 1 0 dietro *',
        'strato cabina corpo normale 0 1 0 dietro *',
        f'strato cabina energia additivo 1 {FRAMES} 10 dietro *',
        'strato cabina lampada normale 1 1 0 dietro *',
        f'strato cabina alone additivo 1 {PULSE} 5 dietro *',
        'strato cabina gabbia normale 0 1 0 dietro *',
        f'strato cabina attivo additivo 1 {FRAMES} 12 dietro 0 presenza',
        'strato cabina cambio additivo 1 6 20 dietro 0 cambio',
        'strato cabina cornice normale 0 1 0 davanti 0 presenza',
        'strato cabina cornice normale 0 1 0 davanti 1,2',
        'strato cabina vetro normale 0 1 0 davanti *',
        'strato cabina lampo additivo 1 4 24 davanti 1',
        'strato cabina lampo2 additivo 1 4 24 davanti 2',
        'strato cabina nucleo additivo 0 4 24 davanti 1',
        'strato ricevitore ombra normale 0 1 0 dietro *',
        'strato ricevitore corpo normale 0 1 0 dietro *',
        'strato ricevitore lampada normale 1 1 0 dietro *',
        f'strato ricevitore alone0 additivo 1 {PULSE} 4 dietro 0',
        f'strato ricevitore alone additivo 1 {PULSE} 6 dietro 1,2,3',
        f'strato ricevitore selezione additivo 1 {FRAMES} 10 dietro 3',
        'strato ricevitore cambio additivo 1 6 20 dietro 3 cambio',
        'strato ricevitore gabbia normale 0 1 0 dietro *',
        'strato ricevitore lampo additivo 1 4 24 davanti 1',
        'strato ricevitore lampo2 additivo 1 4 24 davanti 2',
    ]
