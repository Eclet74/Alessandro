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
# (0.55.0, user) shorter booth: the figure inside is drawn FIGURE_DROP lower (renderer), feet on
# the floor plate, so the roof, the deck and the beacon come down; the round lamp and its copper
# dome became an Edison bulb on a short socket
FRONT_Y0 = 24.8           # top of the front face
BOOTH_K = 0.85            # (0.55.1, user) the booth's bulb a little smaller, so the booth is lower
BEACON = (15.5, 18.3)     # centre of the bulb's glass (its collar sits on the socket)
# glass chamber (where the player stands); 0.32.0: wider and taller, the player fits inside it
CH_X0, CH_X1, CH_Y0, CH_Y1 = 7.0, 24.0, 25.8, 46.6
PLINTH = 46.7
FIGURE_DROP = 3           # engine px the renderer lowers a figure standing in the chamber
SIDE_DEPTH = 6.0
DOOR_U0, DOOR_U1 = 0.22, 0.86   # side-face doorway (0.55.0, user): across this part of the depth
# Receiver: box 32x40 placed 8 left and 8 above the original image 114 (orb centre at 7,8)
# (0.55.0, user) an Edison bulb on a small receiving contraption, narrower than the old wall
# lamp so neighbouring receivers no longer overlap
REC_W, REC_H, REC_DX, REC_DY = 32, 40, -8, -8
REC_C = (15.0, 14.0)
REC_K = 1.35              # receivers: the bulb a third bigger than on the booth, easy to read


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
# The bulb (shared): an Edison bulb (0.55.0, user's reference photo): flared "reflector" glass
# narrowing to the neck, brass screw base, looped filament on a central stem
# ---------------------------------------------------------------------------------------------
GLASS_TOP, GLASS_NECK = -4.2, 2.6     # glass from the top of the dome to the neck (from the centre)
GLASS_W, NECK_W = 3.6, 1.35           # half widths: widest part, neck
BASE_H = 0.7                          # (0.55.1, user) a plain brass collar, no screw thread


def _glass_halfwidth(t, k=1.0):
    """Half width of the glass at height t (engine px from the bulb centre, down positive);
    k scales the whole bulb."""
    t = np.asarray(t, np.float32) / k
    return k * _glass_hw1(t)


def _glass_hw1(t):
    shoulder = GLASS_TOP + 2.2
    dome = GLASS_W * np.clip(1 - (np.clip(shoulder - t, 0, None) / (shoulder - GLASS_TOP)) ** 2.4, 0, 1) ** 0.5
    k = np.clip((t - shoulder) / (GLASS_NECK - shoulder), 0, 1)
    k = k * k * (3 - 2 * k)                    # S curve: rounded shoulder, flaring neck
    taper = NECK_W + (GLASS_W - NECK_W) * (1 - k)
    w = np.where(t < shoulder, dome, taper)
    return np.where((t >= GLASS_TOP) & (t <= GLASS_NECK), w, 0.0)


def bulb_glass(w, h, sc, cx, cy, k=1.0):
    """Coloured layer: the glass, white in the middle (= exact lamp colour), a little darker
    towards the rim and the neck for volume."""
    x, y = _field(w, h, sc)
    t = y - cy
    hw = _glass_halfwidth(t, k)
    dx = np.abs(x - cx)
    a = np.clip((hw - dx) * sc * 0.5, 0, 1) * (hw > 0)
    u = dx / np.maximum(hw, 0.3)
    v = np.clip(1.0 - 0.40 * np.clip(u - 0.35, 0, 1) ** 1.4 - 0.20 * np.clip(t / (GLASS_NECK * k), 0, 1), 0, 1)
    out = np.zeros((h * sc, w * sc, 4), np.float32)
    out[..., :3] = (v * 255)[..., None]
    out[..., 3] = a * 255
    return out


def _glass_outline(cx, cy, n=24, k=1.0):
    ts = np.linspace(GLASS_TOP, GLASS_NECK, n) * k
    ws = _glass_halfwidth(ts, k)
    return [(cx - float(wv), cy + float(tv)) for tv, wv in zip(ts, ws)], \
           [(cx + float(wv), cy + float(tv)) for tv, wv in zip(ts, ws)]


def bulb_cage(c, cx, cy, k=1.0):
    """Normal layer over the glass: thin rim, stem and glowing filament loops, brass screw base,
    glints (the name is kept from the old caged lamp). k scales the whole bulb."""
    def P(dx, dy):
        return (cx + dx * k, cy + dy * k)
    left, right = _glass_outline(cx, cy, k=k)
    c.line(left, (40, 26, 14, 200), 0.22)
    c.line(right, (40, 26, 14, 200), 0.22)
    c.line([left[0], right[0]], (40, 26, 14, 200), 0.22)
    # glass stem and the two lead wires
    nb = GLASS_NECK
    c.line([P(0, nb - 0.2), P(0, -1.6)], (150, 110, 70, 220), 0.32)
    c.line([P(-0.5, nb - 0.2), P(-1.5, -0.6)], (90, 70, 50, 220), 0.12)
    c.line([P(0.5, nb - 0.2), P(1.5, -0.6)], (90, 70, 50, 220), 0.12)
    c.line([P(-1.9, -1.7), P(1.9, -1.7)], (150, 110, 70, 220), 0.2)
    # filament: four loops, hot white-yellow
    pts = []
    for j in range(4):
        x0 = -1.9 + j * 0.95
        for tt in np.linspace(0, 1, 9):
            pts.append(P(x0 + 0.95 * tt, -1.7 - 1.3 * math.sin(math.pi * tt) + 1.15 * math.sin(math.pi * tt) ** 2))
    c.line(pts, (255, 246, 214, 255), 0.18)
    # (0.55.1) a plain brass collar under the neck (the screw thread was taken away: user)
    x0, y0 = P(-NECK_W - 0.2, nb - 0.15)
    x1, y1 = P(NECK_W + 0.2, nb + BASE_H)
    _rrect(c, x0, y0, x1, y1, 0.25, BRASS, outline=BRASS_DARK, width=0.16)
    c.line([P(-NECK_W, nb + 0.12), P(NECK_W, nb + 0.12)], BRASS_LIGHT, 0.12)
    # glints on the glass (white, not coloured)
    c.d.ellipse(c.P([P(-GLASS_W * 0.72, -3.6), P(-GLASS_W * 0.28, -2.4)]), fill=(255, 255, 255, 220))
    c.d.ellipse(c.P([P(GLASS_W * 0.35, -3.3), P(GLASS_W * 0.62, -2.7)]), fill=(255, 255, 255, 140))


def bulb_halo(w, h, sc, cx, cy, k, frames, radius=10.0, strength=0.75, spill=None):
    """Coloured additive layer: soft light around the bulb, pulsing (frame k of frames)."""
    x, y = _field(w, h, sc)
    p = 0.82 + 0.18 * math.sin(2 * math.pi * k / frames)
    gy = cy - 1.0                                                          # middle of the glass
    d = np.hypot(x - cx, (y - gy) * 0.85)                                  # a little taller than wide
    a = np.exp(-(d / (radius * p)) ** 2 * 2.0) * strength * p
    a += np.exp(-(d / (BULB_R * 1.15)) ** 2 * 3.0) * 0.25                  # hot core over the glass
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
    c.poly([(9, 23), (35, 19), (39, 23), (39, 46), (31, 48), (9, 48)], (0, 0, 0, 150))
    out = _blur(_np(c), sc, 2.2)
    x, y = _field(W, H, sc)
    out[..., 3] *= np.clip((x - 6) / 6, 0, 1)
    return out


def _side(fx1, u, y):
    """Point on the right side face at depth u (0 front .. 1 back), height y at the front."""
    return (fx1 + SIDE_DEPTH * u, y - SIDE_DEPTH * u)


def booth_body(sc):
    W, H = BOOTH_W, BOOTH_H
    c = Canvas(W, H, sc)
    fx0, fx1, fy0, fy1 = 4.0, 27.0, FRONT_Y0, 48.0       # front face
    dep = SIDE_DEPTH
    # --- side face (iron) with a doorway: (0.55.0, user) a figure walking in from the right
    # goes through it instead of vanishing behind a solid side -----------------------------
    c.poly([(fx1, fy0), (fx1 + dep, fy0 - dep), (fx1 + dep, fy1 - dep), (fx1, fy1)], IRON, outline=OUTLINE, width=0.35)
    d0, d1 = DOOR_U0, DOOR_U1
    top, bot = CH_Y0 - 0.2, PLINTH
    door = [_side(fx1, d0, top), _side(fx1, d1, top), _side(fx1, d1, bot), _side(fx1, d0, bot)]
    c.poly(door, (14, 13, 20, 255))
    # light from the chamber on the doorway's floor and its far jamb
    c.poly([_side(fx1, d0, bot - 1.2), _side(fx1, d1, bot - 1.2), _side(fx1, d1, bot), _side(fx1, d0, bot)], (40, 36, 44, 255))
    # brass door frame: jambs and lintel
    for u in (d0, d1):
        c.line([_side(fx1, u, top), _side(fx1, u, bot)], BRASS_DARK, 0.55)
        c.line([_side(fx1, u - 0.03, top + 0.3), _side(fx1, u - 0.03, bot)], BRASS_LIGHT, 0.2)
    c.line([_side(fx1, d0, top), _side(fx1, d1, top)], BRASS, 0.6)
    # copper pipe on the near jamb, a rivet row along the top
    c.line([_side(fx1, 0.1, fy0 + 1.0), _side(fx1, 0.1, fy1 - 1.0)], COPPER_DARK, 0.7)
    c.line([_side(fx1, 0.07, fy0 + 1.0), _side(fx1, 0.07, fy1 - 1.0)], COPPER, 0.3)
    for u in (0.3, 0.55, 0.8):
        c.circle(*_side(fx1, u, fy0 + 0.6), 0.3, (90, 86, 92, 255))
    # top face: brass deck
    c.poly([(fx0, fy0), (fx0 + dep, fy0 - dep), (fx1 + dep, fy0 - dep), (fx1, fy0)], BRASS, outline=OUTLINE, width=0.35)
    # --- front: iron frame with brass pilasters -----------------------------------------------
    c.poly([(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)], IRON, outline=OUTLINE, width=0.4)
    # plinth
    c.poly([(fx0, PLINTH), (fx1, PLINTH), (fx1, fy1), (fx0, fy1)], IRON_DARK)
    c.line([(fx0 + 0.3, PLINTH + 0.2), (fx1 - 0.3, PLINTH + 0.2)], BRASS_LIGHT, 0.3)
    for xx in (6.0, 10.5, 15.5, 20.5, 25.0):
        c.circle(xx, (PLINTH + fy1) / 2 + 0.1, 0.3, (90, 86, 92, 255))
    # pilasters
    for x0, x1 in ((fx0 + 0.4, CH_X0), (CH_X1, fx1 - 0.4)):
        c.poly([(x0, fy0 + 0.4), (x1, fy0 + 0.4), (x1, PLINTH), (x0, PLINTH)], BRASS, outline=BRASS_DARK, width=0.25)
        c.line([(x0 + 0.6, fy0 + 1.0), (x0 + 0.6, PLINTH - 0.6)], BRASS_LIGHT, 0.4)
        c.line([(x1 - 0.4, fy0 + 1.0), (x1 - 0.4, PLINTH - 0.6)], BRASS_DARK, 0.4)
        for yy in (CH_Y0 + 1.2, PLINTH - 1.6):
            c.circle((x0 + x1) / 2, yy, 0.38, BRASS_DARK)
        # copper coil bands
        for yy in np.arange(CH_Y0 + 4.0, PLINTH - 3.4, 1.15):
            c.line([(x0 + 0.3, yy), (x1 - 0.3, yy)], COPPER_DARK, 0.75)
            c.line([(x0 + 0.3, yy - 0.18), (x1 - 0.3, yy - 0.18)], COPPER_LIGHT, 0.3)
    # --- chamber interior: dark, with copper rings on the back wall ---------------------------
    c.poly([(CH_X0, CH_Y0), (CH_X1, CH_Y0), (CH_X1, CH_Y1), (CH_X0, CH_Y1)], (12, 12, 18, 255))
    cx = (CH_X0 + CH_X1) / 2
    span = CH_Y1 - CH_Y0
    for f in (0.22, 0.5, 0.78):
        yy = CH_Y0 + span * f
        c.d.ellipse(c.P([(cx - 5.2, yy - 0.9), (cx + 5.2, yy + 0.9)]), outline=COPPER_DARK, width=max(1, int(0.55 * c.U)))
        c.d.arc(c.P([(cx - 5.2, yy - 0.9), (cx + 5.2, yy + 0.9)]), 180, 360, fill=COPPER, width=max(1, int(0.3 * c.U)))
    # floor disc (emitter plate) and ceiling electrode
    c.d.ellipse(c.P([(cx - 5.6, CH_Y1 - 1.6), (cx + 5.6, CH_Y1 + 0.6)]), fill=(60, 64, 70, 255), outline=BRASS_DARK, width=max(1, int(0.3 * c.U)))
    c.d.ellipse(c.P([(cx - 4.0, CH_Y1 - 1.2), (cx + 4.0, CH_Y1 + 0.2)]), fill=(110, 116, 124, 255))
    c.poly([(cx - 3.0, CH_Y0), (cx + 3.0, CH_Y0), (cx + 1.6, CH_Y0 + 1.4), (cx - 1.6, CH_Y0 + 1.4)], BRASS_DARK)
    c.circle(cx, CH_Y0 + 1.7, 0.6, (170, 176, 186, 255))
    # --- entablature with a name plate (thinner than before 0.55.0) ---------------------------
    e0, e1 = fy0 - 1.4, CH_Y0
    c.poly([(fx0 - 0.6, e0), (fx1 + 0.6, e0), (fx1 + 0.6, e1), (fx0 - 0.6, e1)], BRASS, outline=BRASS_DARK, width=0.3)
    c.line([(fx0 - 0.4, e0 + 0.4), (fx1 + 0.4, e0 + 0.4)], BRASS_LIGHT, 0.35)
    _rrect(c, 11.0, e0 + 0.7, 20.0, e1 - 0.5, 0.4, (40, 32, 22, 255))
    for xx in (12.4, 14.4, 16.4, 18.4):                                 # little indicator dots
        c.circle(xx, (e0 + e1) / 2 + 0.1, 0.3, (230, 190, 90, 255))
    c.poly([(fx1 + 0.6, e0), (fx1 + dep + 0.6, e0 - dep), (fx1 + dep + 0.6, e1 - dep), (fx1 + 0.6, e1)], BRASS_DARK, outline=OUTLINE, width=0.25)
    # --- socket of the beacon: a short brass collar on the deck (it replaces the copper dome) -
    bx, by = BEACON
    sb = by + (GLASS_NECK + BASE_H) * BOOTH_K                            # bottom of the collar
    c.d.ellipse(c.P([(bx - 3.4, sb - 0.2), (bx + 3.4, sb + 1.8)]), fill=COPPER_DARK, outline=OUTLINE, width=max(1, int(0.2 * c.U)))
    c.poly([(bx - 2.4, sb - 0.6), (bx + 2.4, sb - 0.6), (bx + 2.4, sb + 0.8), (bx - 2.4, sb + 0.8)], BRASS, outline=BRASS_DARK, width=0.2)
    c.d.ellipse(c.P([(bx - 2.4, sb - 1.2), (bx + 2.4, sb)]), fill=BRASS_LIGHT, outline=BRASS_DARK, width=max(1, int(0.18 * c.U)))
    # two small insulators with spark gaps on the roof corners (Tesla flavour)
    for xx, yy in ((6.0, e0), (25.0, e0)):
        c.poly([(xx - 0.8, yy), (xx + 0.8, yy), (xx + 0.5, yy - 2.4), (xx - 0.5, yy - 2.4)], (210, 206, 196, 255), outline=(90, 86, 80, 255), width=0.2)
        for k in range(3):
            c.line([(xx - 0.7, yy - 0.7 - k * 0.65), (xx + 0.7, yy - 0.7 - k * 0.65)], (120, 116, 110, 255), 0.18)
        c.circle(xx, yy - 2.8, 0.55, (180, 186, 196, 255), outline=(70, 70, 80, 255), width=0.15)
    return _np(c)


def booth_frame(sc):
    """Normal layer in FRONT of the sprites while the player is in the booth (or being
    teleported): the whole booth except the glass chamber, so the player is seen only through
    the opening, inside it, instead of over the pilasters and the entablature.
    (0.55.0) Of the side face only the near jamb stays in front: a figure coming from the
    right passes through the doorway, and the side face beyond it is behind him."""
    img = booth_body(sc)
    x, y = _field(BOOTH_W, BOOTH_H, sc)
    hole = (x > CH_X0) & (x < CH_X1) & (y > CH_Y0) & (y < CH_Y1)
    side = x > 27.0 + SIDE_DEPTH * DOOR_U0 + 0.15
    # (0.40.1) nor the beacon: the bulb and its cage are drawn behind the sprites, over the
    # dome; redrawing the dome in front of them cut the lower half of the bulb away
    bulb = bulb_glass(BOOTH_W, BOOTH_H, sc, *BEACON, k=BOOTH_K)[..., 3] > 8
    cage = booth_bulb_cage(sc)[..., 3] > 8
    lamp = bulb | cage
    img[..., 3] = np.where(hole | lamp | side, 0, img[..., 3])
    return img


def booth_bulb_cage(sc):
    c = Canvas(BOOTH_W, BOOTH_H, sc)
    bulb_cage(c, *BEACON, k=BOOTH_K)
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
REC_SOCKET = REC_C[1] + (GLASS_NECK + BASE_H) * REC_K     # bottom of the bulb's collar
# (0.55.2, user) the base is a black box with a round plate on its front and wires sticking out
BOX_W, BOX_H, BOX_D = 7.4, 6.4, 1.6               # front face size, oblique depth
REC_TIP = REC_SOCKET + 0.8 + BOX_H + 0.6          # bottom of the box (the arrival beam starts here)


def _box_front(cx, s0):
    x0, x1 = cx - BOX_W / 2, cx + BOX_W / 2
    y0, y1 = s0 + 0.8, s0 + 0.8 + BOX_H
    return x0, x1, y0, y1


def _receiver_shape(c, fill):
    """Silhouette of the contraption (for the shadow)."""
    cx, cy = REC_C
    left, right = _glass_outline(cx, cy, k=REC_K)
    c.poly(left + list(reversed(right)), fill)
    x0, x1, y0, y1 = _box_front(cx, REC_SOCKET)
    c.poly([(x0, y0), (x0 + BOX_D, y0 - BOX_D), (x1 + BOX_D, y0 - BOX_D), (x1 + BOX_D, y1 - BOX_D),
            (x1, y1), (x0, y1)], fill)


def receiver_shadow(sc):
    q = Canvas(REC_W, REC_H, sc)
    _receiver_shape(q, (0, 0, 0, 150))
    img = _np(q)
    out = np.zeros_like(img)
    dx, dy = int(1.4 * sc), int(1.6 * sc)
    out[dy:, dx:] = img[:-dy, :-dx]
    return _blur(out, sc, 1.2)


BOX = (26, 24, 28, 255)
BOX_TOP = (58, 56, 62, 255)
BOX_SIDE = (14, 13, 16, 255)


def receiver_body(sc):
    """(0.55.2, user) Receiving apparatus: the Edison bulb stands in a brass collar on a black
    box (bakelite and iron) with a round brass plate on its front and wires sticking out of it,
    bent, with bare copper ends; one runs into the wall."""
    c = Canvas(REC_W, REC_H, sc)
    cx, cy = REC_C
    s0 = REC_SOCKET
    x0, x1, y0, y1 = _box_front(cx, s0)
    d = BOX_D
    # wires behind the box (drawn first): out of the back, into the wall
    c.line([(x0 + 1.0, y0 - 0.2), (x0 - 0.6, y0 - 1.8), (x0 - 2.6, y0 - 1.2), (x0 - 3.6, y0 + 1.4)], (20, 18, 22, 255), 0.42)
    c.circle(x0 - 3.7, y0 + 1.6, 0.42, IRON_LIGHT, outline=OUTLINE, width=0.12)
    # the box: top, right side, front
    c.poly([(x0, y0), (x0 + d, y0 - d), (x1 + d, y0 - d), (x1, y0)], BOX_TOP, outline=OUTLINE, width=0.22)
    c.poly([(x1, y0), (x1 + d, y0 - d), (x1 + d, y1 - d), (x1, y1)], BOX_SIDE, outline=OUTLINE, width=0.22)
    c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BOX, outline=OUTLINE, width=0.25)
    c.line([(x0 + 0.3, y0 + 0.3), (x1 - 0.3, y0 + 0.3)], (80, 78, 86, 255), 0.18)          # lit top edge
    for xx, yy in ((x0 + 0.6, y0 + 0.7), (x1 - 0.6, y0 + 0.7), (x0 + 0.6, y1 - 0.6), (x1 - 0.6, y1 - 0.6)):
        c.circle(xx, yy, 0.22, (96, 92, 100, 255))
    # round brass plate on the front, with a darker ring and a centre terminal
    px, py, r = cx, (y0 + y1) / 2 + 0.1, 2.25
    c.circle(px, py, r, BRASS_DARK, outline=OUTLINE, width=0.15)
    c.circle(px, py, r - 0.35, BRASS)
    c.d.arc(c.P([(px - r + 0.5, py - r + 0.5), (px + r - 0.5, py + r - 0.5)]), 200, 290, fill=BRASS_LIGHT, width=max(1, int(0.3 * c.U)))
    c.circle(px, py, r - 1.1, BRASS_DARK)
    c.circle(px, py, 0.55, (176, 182, 192, 255), outline=(60, 60, 70, 255), width=0.12)
    for t in range(4):
        a = t * math.pi / 2 + math.pi / 4
        c.circle(px + math.cos(a) * (r - 0.55), py + math.sin(a) * (r - 0.55), 0.16, BRASS_DARK)
    # wires sticking out: from the right side and the top, bent, bare copper ends
    for pts in ([(x1 + 0.6, y0 + 1.6), (x1 + 2.2, y0 + 0.9), (x1 + 3.0, y0 - 0.8)],
                [(x1 + 0.7, y1 - 1.6), (x1 + 2.4, y1 - 1.0), (x1 + 2.8, y1 + 0.9)],
                [(x0 + 1.6, y0 - 0.4), (x0 + 0.9, y0 - 2.4), (x0 + 1.5, y0 - 3.4)]):
        col = (170, 44, 32, 255) if pts[0][0] < cx else (120, 116, 128, 255)
        c.line(pts, OUTLINE, 0.5)
        c.line(pts, col, 0.34)
        ex, ey = pts[-1]; px2, py2 = pts[-2]
        c.line([(ex, ey), (ex + (ex - px2) * 0.45, ey + (ey - py2) * 0.45)], COPPER_LIGHT, 0.26)
    # brass collar of the bulb on the box top
    c.poly([(cx - 2.0, s0 - 0.4), (cx + 2.0, s0 - 0.4), (cx + 2.3, y0 - 0.2), (cx - 2.3, y0 - 0.2)], BRASS, outline=BRASS_DARK, width=0.18)
    c.line([(cx - 1.8, s0 - 0.15), (cx + 1.8, s0 - 0.15)], BRASS_LIGHT, 0.18)
    return _np(c)


def receiver_bulb_cage(sc):
    c = Canvas(REC_W, REC_H, sc)
    bulb_cage(c, *REC_C, k=REC_K)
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
    beam = np.exp(-((x - cx) / (3.2 if strong else 2.2)) ** 2) * np.clip((y - REC_TIP + 2) / 3, 0, 1) * np.clip((H - 1 - y) / 4, 0, 1)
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
    # (0.55.0) an upright ellipse around the bulb (narrower than the old circle of radius 9.2)
    gy = cy - 1.0
    rx, ry = 7.2, 8.6
    e = np.hypot((x - cx) / rx, (y - gy) / ry)
    d = (e - 1.0) * (rx + ry) / 2
    ang = np.arctan2((y - gy) / ry, (x - cx) / rx) - 2 * math.pi * k / FRAMES / 4
    dashes = np.clip(np.cos(ang * 8) * 2.0 - 0.6, 0, 1)
    a = np.exp(-(d / 0.55) ** 2) * dashes * 0.85
    a += np.exp(-(d / 1.6) ** 2) * 0.12
    beam = np.exp(-((x - cx) / 2.0) ** 2) * np.clip((y - REC_TIP) / 3, 0, 1) * np.clip((H - 1 - y) / 4, 0, 1)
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
    put('cabina_lampada', bulb_glass(W, H, sc, *BEACON, k=BOOTH_K))
    put('cabina_gabbia', booth_bulb_cage(sc))
    x, y = _field(W, H, sc)
    # the beacon also lights the copper dome and the deck below it
    spill = np.exp(-(((x - BEACON[0]) / 7.0) ** 2 + ((y - (BEACON[1] + (GLASS_NECK + BASE_H) * BOOTH_K + 1.0)) / 2.0) ** 2)) * 0.25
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
    put('ricevitore_lampada', bulb_glass(W, H, sc, *REC_C, k=REC_K))
    put('ricevitore_gabbia', receiver_bulb_cage(sc))
    x, y = _field(W, H, sc)
    # light on the brass rosette around the bulb
    # light on the socket and the coil below the bulb
    spill = np.exp(-(((x - REC_C[0]) / 4.0) ** 2 + ((y - (REC_SOCKET + 1.5)) / 2.5) ** 2)) * 0.22
    # (0.55.0) halos a little smaller than around the old round lamp (12 and 8): neighbouring
    # receivers and the objects next to them stay readable
    for k in range(PULSE):
        put(f'ricevitore_alone_f{k}', bulb_halo(W, H, sc, *REC_C, k, PULSE, radius=9.5, strength=0.85, spill=spill))
        put(f'ricevitore_alone0_f{k}', bulb_halo(W, H, sc, *REC_C, k, PULSE, radius=6.5, strength=0.35, spill=spill * 0.5))
    for k in range(FRAMES):
        put(f'ricevitore_selezione_f{k}', receiver_selected(k, sc))
    for k in range(6):
        put(f'ricevitore_cambio_f{k}', change_burst(W, H, sc, *REC_C, k, 6, 4.0, 11.0))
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
