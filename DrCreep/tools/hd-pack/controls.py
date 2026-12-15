"""
Wall controls of the castle (switches, buttons, timer), antique and worn (0.16.0).

Style taken from the photos the user gave as reference (9/12/2026): early 1900s switchboards -
black slate / ebonite plates held by brass bolts, copper knife switches with black bakelite
handles, brass-rimmed gauges with a cream dial, cast push-button stations, lamps in an iron
guard cage. Everything is a little smaller than before (smaller than the player), scuffed,
greasy and spotted with rust.

Same boxes and states as the old props.py functions (see the "oggetto" lines in hd.txt): the
art is drawn smaller inside the box, centred on the original image.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from props import Canvas, _glow, _rrect

SLATE = (40, 39, 44, 255)
SLATE_HI = (78, 76, 84, 255)
SLATE_DK = (14, 13, 16, 255)
BRASS = (168, 126, 56, 255)
BRASS_HI = (236, 200, 120, 255)
BRASS_DK = (82, 56, 22, 255)
COPPER = (190, 104, 52, 255)
COPPER_HI = (250, 176, 112, 255)
COPPER_DK = (96, 44, 20, 255)
BAKELITE = (22, 18, 18, 255)
BAKELITE_HI = (110, 96, 92, 255)
CAGE = (46, 42, 40, 255)
CAGE_HI = (128, 118, 108, 255)
CREAM = (226, 212, 172, 255)


# --- helpers ------------------------------------------------------------------------------

def _over(a, b):
    """b over a (float RGBA arrays)."""
    A = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    B = Image.fromarray(b.clip(0, 255).astype(np.uint8), 'RGBA')
    return np.asarray(Image.alpha_composite(A, B), np.float32)


def wear(img, sc, seed, amount=1.0, rust=1.0):
    """Age a drawn object: greasy blotches, specks, fine scratches and rust spots. Colours are
    changed by multiplication (or towards rust brown) so saturated colours stay saturated."""
    H, W = img.shape[:2]
    rng = np.random.default_rng(seed)
    a = img[..., 3] / 255
    out = img.copy()
    rgb = out[..., :3]
    # greasy, uneven surface
    n = ndimage.gaussian_filter(rng.random((H, W)).astype(np.float32), sc * 0.9)
    n = (n - n.mean()) / (n.std() + 1e-6)
    k = 1 + 0.10 * amount * np.clip(n, -2.5, 2.5)
    # specks
    sp = rng.random((H, W))
    k = k * np.where(sp < 0.025 * amount, 0.72, 1.0) * np.where(sp > 1 - 0.012 * amount, 1.22, 1.0)
    # fine scratches (lighter)
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for _ in range(int(W * H / (sc * sc) * 0.05 * amount)):
        x, y = rng.random() * W, rng.random() * H
        ang = rng.normal(0.3, 0.6)
        ln = sc * (0.6 + rng.random() * 1.6)
        d.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=int(90 + rng.random() * 120), width=1)
    k = k * (1 + 0.35 * np.asarray(m, np.float32) / 255)
    rgb *= k[..., None]
    # dirt in the corners: darker towards the bottom of the object
    rows = np.nonzero(a.max(1) > 0.1)[0]
    if len(rows):
        t = np.clip((np.arange(H) - rows[0]) / max(1, rows[-1] - rows[0]), 0, 1)
        rgb *= (1 - 0.18 * amount * t ** 2)[:, None, None]
    # rust spots
    rs = np.zeros((H, W), np.float32)
    for _ in range(int(3 * rust * amount + 1)):
        y, x = rng.random() * H, rng.random() * W
        r = sc * (0.4 + rng.random() * 0.8)
        yy, xx = np.ogrid[0:H, 0:W]
        rs = np.maximum(rs, np.exp(-((yy - y) ** 2 + (xx - x) ** 2) / (2 * r * r)))
    rs = rs * (0.6 + 0.4 * ndimage.gaussian_filter(rng.random((H, W)).astype(np.float32), sc * 0.3) * 2)
    rs = np.clip(rs * 0.75 * rust, 0, 0.75)[..., None]
    rgb[:] = rgb * (1 - rs) + np.array((112, 58, 28), np.float32) * rs * (0.6 + 0.4 * rgb.mean(-1, keepdims=True) / 128)
    out[..., :3] = np.clip(rgb, 0, 255)
    return out


def bolt(c, x, y, r=0.5, col=BRASS, hi=BRASS_HI, dk=BRASS_DK, slot=True):
    c.circle(x + 0.12, y + 0.15, r, (0, 0, 0, 140))
    c.circle(x, y, r, col, outline=dk, width=0.12)
    c.circle(x - r * 0.3, y - r * 0.3, r * 0.35, hi)
    if slot:
        c.line([(x - r * 0.7, y + r * 0.35), (x + r * 0.7, y - r * 0.35)], dk, 0.14)


def plate(c, x0, y0, x1, y1, r=0.6, col=SLATE, hi=SLATE_HI, dk=SLATE_DK, bolts=True):
    """Slate / ebonite plate with a shadow on the wall, a bevel and brass corner bolts."""
    _rrect(c, x0 + 0.35, y0 + 0.45, x1 + 0.45, y1 + 0.55, r, (0, 0, 0, 120))
    _rrect(c, x0, y0, x1, y1, r, col, outline=dk, width=0.3)
    c.line([(x0 + 0.5, y0 + 0.35), (x1 - 0.5, y0 + 0.35)], hi, 0.22)
    c.line([(x0 + 0.32, y0 + 0.6), (x0 + 0.32, y1 - 0.6)], hi[:3] + (150,), 0.16)
    if bolts:
        for x, y in ((x0 + 0.9, y0 + 0.95), (x1 - 0.9, y0 + 0.95), (x0 + 0.9, y1 - 0.95), (x1 - 0.9, y1 - 0.95)):
            bolt(c, x, y, 0.42)


def caged_bulb(c, cx, cy, r, rgb, on, base='below'):
    """Lamp in an iron guard: glass globe, cast collar on the side of its mount, three guard
    bars and a ring. rgb: glass colour (lit) - off it is dark and only shows a reflection."""
    # collar / mount
    if base == 'below':
        c.poly([(cx - r * 0.85, cy + r * 0.7), (cx + r * 0.85, cy + r * 0.7), (cx + r * 1.05, cy + r * 1.45), (cx - r * 1.05, cy + r * 1.45)],
               CAGE, outline=(18, 16, 16, 255), width=0.15)
        c.line([(cx - r * 0.8, cy + r * 0.85), (cx + r * 0.8, cy + r * 0.85)], CAGE_HI, 0.15)
    # glass
    if on:
        c.circle(cx, cy, r, tuple(int(v * 0.85) for v in rgb) + (255,))
        c.circle(cx, cy - r * 0.05, r * 0.7, tuple(min(255, int(v * 0.6 + 110)) for v in rgb) + (255,))
        c.circle(cx, cy, r * 0.38, (255, 250, 236, 255))
    else:
        c.circle(cx, cy, r, tuple(int(v * 0.22 + 8) for v in rgb) + (255,))
        c.circle(cx + r * 0.1, cy + r * 0.15, r * 0.6, tuple(int(v * 0.32 + 10) for v in rgb) + (255,))
    c.circle(cx - r * 0.38, cy - r * 0.42, r * 0.22, (255, 255, 255, 220 if on else 120))
    # guard: outline arcs, vertical bars, a ring at the middle, the knob on top
    w = max(0.16, r * 0.16)
    pts = [(cx + r * 1.08 * math.cos(t), cy + r * 1.08 * math.sin(t)) for t in np.linspace(math.pi * 0.72, math.pi * 2.28, 24)]
    c.line(pts, CAGE, w)
    for dx in (-0.5, 0.0, 0.5):
        top = cy - r * 1.08 * math.sqrt(1 - dx * dx)
        c.line([(cx + dx * r * 1.08, top), (cx + dx * r * 1.08, cy + r * 0.8)], CAGE, w)
    c.line([(cx - r * 1.05, cy + r * 0.05), (cx + r * 1.05, cy + r * 0.05)], CAGE, w)
    c.line([(cx - r * 0.95, cy - r * 0.05), (cx - r * 0.2, cy - r * 0.05)], CAGE_HI, w * 0.5)
    c.circle(cx, cy - r * 1.12, r * 0.24, CAGE, outline=(16, 14, 14, 255), width=0.1)


def handle(c, px, py, tx, ty, w0=0.55, w1=0.95, knob=1.0, col=BAKELITE, hi=BAKELITE_HI, dk=None):
    """Handle from (px,py) to (tx,ty), widening towards a round knob: black bakelite, or another
    material (col / hi, with a dark outline dk so it stands out on the plate)."""
    dx, dy = tx - px, ty - py
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    c.poly([(px + nx * w0, py + ny * w0), (tx + nx * w1, ty + ny * w1), (tx - nx * w1, ty - ny * w1), (px - nx * w0, py - ny * w0)], col,
           outline=dk, width=0.14)
    c.line([(px + nx * w0 * 0.4, py + ny * w0 * 0.4), (tx + nx * w1 * 0.4, ty + ny * w1 * 0.4)], hi[:3] + (170,), 0.18)
    c.circle(tx, ty, knob, col, outline=dk, width=0.14)
    c.circle(tx - knob * 0.35, ty - knob * 0.35, knob * 0.3, hi)


def _lamp_glow(out, sc, pos, rgb, on, radius=2.4, strength=0.6):
    return _glow(out, sc, pos, rgb, radius=radius, strength=strength) if on else out


RED = (255, 60, 36)
GREEN = (90, 255, 100)
AMBER = (255, 170, 40)


# --- the controls ---------------------------------------------------------------------------

def trapdoor_control(state, sc):
    """Trapdoor wall control (box 12x26, original 8x23 at 2,2). (0.67.2, user) It works when a
    figure walks past it, so no lever: an archaic photocell - a riveted iron plate with a
    round glass eye in a brass bezel under a small hood, the reddish selenium grid seen through
    the glass, a short grille below. Two caged lamps on top, red (trapdoor open) and green
    (closed). 0 = closed: green lit, the eye dark; 1 = open: red lit, the eye glows amber."""
    c = Canvas(12, 26, sc)
    IRON, IRON_HI, IRON_DK = (74, 72, 70, 255), (132, 128, 122, 255), (24, 22, 22, 255)
    plate(c, 2.4, 10.0, 9.6, 22.0, r=0.5, col=IRON, hi=IRON_HI, dk=IRON_DK)
    cx, cy, r = 6.0, 14.6, 2.15
    # hood over the eye (a curved sheet-metal visor) and its shadow on the plate
    c.poly([(cx - r - 0.6, cy - 0.6), (cx - r - 0.2, cy - r - 0.9), (cx + r + 0.2, cy - r - 0.9), (cx + r + 0.6, cy - 0.6),
            (cx + r + 0.1, cy - 0.6), (cx + r - 0.2, cy - r - 0.35), (cx - r + 0.2, cy - r - 0.35), (cx - r - 0.1, cy - 0.6)],
           (52, 50, 50, 255), outline=IRON_DK, width=0.14)
    c.line([(cx - r - 0.1, cy - r - 0.8), (cx + r + 0.1, cy - r - 0.8)], IRON_HI, 0.14)
    # brass bezel with four tiny screws
    c.circle(cx + 0.2, cy + 0.3, r + 0.55, (0, 0, 0, 120))
    c.circle(cx, cy, r + 0.5, BRASS, outline=BRASS_DK, width=0.16)
    c.circle(cx - 0.15, cy - 0.15, r + 0.2, None, outline=BRASS_HI[:3] + (150,), width=0.12)
    for k in range(4):
        ang = math.pi / 4 + k * math.pi / 2
        c.circle(cx + math.cos(ang) * (r + 0.22), cy + math.sin(ang) * (r + 0.22), 0.16, BRASS_DK)
    # the glass: dark, with the selenium cell behind it (fine reddish grid of a comb electrode)
    lit = state == 1
    c.circle(cx, cy, r, (60, 34, 14, 255) if lit else (16, 12, 14, 255), outline=(8, 6, 6, 255), width=0.12)
    cell = (230, 150, 60, 230) if lit else (92, 54, 44, 200)
    for k in range(-3, 4):
        yy = cy + k * 0.5
        hw = math.sqrt(max(0.0, (r - 0.45) ** 2 - (yy - cy) ** 2))
        if hw > 0.2:
            c.line([(cx - hw, yy), (cx + hw, yy)], cell, 0.1)
    c.line([(cx, cy - r + 0.45), (cx, cy + r - 0.45)], cell, 0.12)
    # reflection on the glass, upper left
    c.line([(cx - 1.2, cy - 0.9), (cx - 0.5, cy - 1.45)], (255, 255, 255, 150), 0.22)
    c.circle(cx - 1.25, cy - 0.45, 0.16, (255, 255, 255, 120))
    # short grille under the eye (vent of the cell's housing)
    for k in range(3):
        y = 18.6 + k * 0.85
        c.line([(cx - 1.6, y), (cx + 1.6, y)], IRON_DK, 0.32)
        c.line([(cx - 1.6, y + 0.22), (cx + 1.6, y + 0.22)], IRON_HI[:3] + (130,), 0.1)
    out = wear(c.result(), sc, 11 + state)
    if lit:
        out = _glow(out, sc, (cx, cy), AMBER, radius=1.8, strength=0.35)
    b = Canvas(12, 26, sc)
    caged_bulb(b, 4.1, 7.0, 1.4, RED, state == 1)
    caged_bulb(b, 7.9, 7.0, 1.4, GREEN, state == 0)
    out = _over(out, wear(b.result(), sc, 21, 0.6, 0.4))
    return _lamp_glow(out, sc, (4.1, 7.0) if state == 1 else (7.9, 7.0), RED if state == 1 else GREEN, True, 2.6, 0.6)


def knife_switch(state, sc):
    """Lightning machine switch (box 24x28, original base 24x20 at 0,8), 0.40.1 after the
    user's reference (riferimenti/interruttore-fulmini.webp): a classic knife switch on a dark
    slate plate. A wide copper U-shaped blade turns on two hinge posts with knurled knobs, one
    copper handle with a round end, brass contact clips above and below.
    1 = on: the blade up, in the upper clips (a blue spark, the lamp lit);
    0 = off: the blade down, in the lower clips.
    0.47.0: the switch is kept inside the original image (y >= 8): the handle no longer pokes
    up over the walkway above."""
    c = Canvas(24, 28, sc)
    x0, x1, y0, y1 = 6.2, 17.8, 8.6, 26.0
    plate(c, x0, y0, x1, y1, r=0.7)
    # two shallow grooves in the plate, like the reference
    for gx in (10.6, 13.4):
        c.line([(gx, y0 + 1.2), (gx, y0 + 5.0)], SLATE_DK, 0.3)
        c.line([(gx + 0.25, y0 + 1.2), (gx + 0.25, y0 + 5.0)], SLATE_HI[:3] + (120,), 0.12)
    cx, py = 12.0, 18.4                      # hinge axis
    ax = 3.3                                 # the blade arms at cx -/+ ax
    up = state == 1

    def clips(yc, h):
        for dx in (-ax, ax):
            for o in (-0.55, 0.55):
                xx = cx + dx + o
                c.poly([(xx - 0.3, yc - h / 2), (xx + 0.3, yc - h / 2), (xx + 0.3, yc + h / 2), (xx - 0.3, yc + h / 2)],
                       BRASS, outline=BRASS_DK, width=0.12)
                c.line([(xx - 0.1, yc - h / 2 + 0.2), (xx - 0.1, yc + h / 2 - 0.2)], BRASS_HI, 0.14)
            # shadow of the clip on the plate
            c.line([(cx + dx - 0.6, yc + h / 2 + 0.25), (cx + dx + 0.9, yc + h / 2 + 0.25)], (0, 0, 0, 110), 0.3)
    clips(13.2, 3.0)                         # upper clips (on)
    clips(23.8, 2.4)                         # lower clips (off)
    # hinge posts with knurled knobs on the outside
    for sgn in (-1, 1):
        kx = cx + sgn * (ax + 1.35)
        c.circle(kx + 0.15, py + 0.2, 1.25, (0, 0, 0, 120))
        c.circle(kx, py, 1.2, (62, 60, 64, 255), outline=(10, 10, 12, 255), width=0.15)
        for k in range(9):                   # knurling
            yy = py - 1.0 + k * 0.25
            c.line([(kx - 0.9, yy), (kx + 0.9, yy)], (24, 22, 26, 255) if k % 2 else (120, 116, 122, 255), 0.09)
        c.circle(cx + sgn * ax, py, 0.6, (90, 88, 92, 255), outline=(20, 20, 22, 255), width=0.12)
    # the blade: two arms from the hinges to the clips, two cross bars, the handle
    end = 12.8 if up else 24.2
    d = -1 if up else 1                      # direction from the hinge to the clips
    for sgn in (-1, 1):
        xx = cx + sgn * ax
        c.poly([(xx - 0.55, py), (xx + 0.55, py), (xx + 0.55, end), (xx - 0.55, end)], COPPER, outline=COPPER_DK, width=0.15)
        c.line([(xx - 0.2, py + d * 0.4), (xx - 0.2, end - d * 0.2)], COPPER_HI, 0.22)
        c.circle(xx, py, 0.75, COPPER, outline=COPPER_DK, width=0.15)
        c.circle(xx - 0.2, py - 0.2, 0.25, COPPER_HI)
    for t in (0.42, 0.78):
        by = py + (end - py) * t
        c.poly([(cx - ax, by - 0.42), (cx + ax, by - 0.42), (cx + ax, by + 0.42), (cx - ax, by + 0.42)], COPPER, outline=COPPER_DK, width=0.15)
        c.line([(cx - ax + 0.4, by - 0.15), (cx + ax - 0.4, by - 0.15)], COPPER_HI, 0.16)
    # small tab joining the first bar to the switch body, then the handle out past the plate
    hb = py + (end - py) * 0.78
    tip = 9.2 if up else 27.7
    c.poly([(cx - 0.55, hb), (cx + 0.55, hb), (cx + 0.45, tip - d * 1.2), (cx - 0.45, tip - d * 1.2)], COPPER, outline=COPPER_DK, width=0.15)
    c.d.ellipse(c.P([(cx - 1.05, min(tip, tip - d * 2.6)), (cx + 1.05, max(tip, tip - d * 2.6))]),
                fill=COPPER, outline=COPPER_DK, width=max(1, int(0.15 * c.U)))
    c.line([(cx - 0.35, tip - d * 0.6), (cx - 0.35, tip - d * 2.0)], COPPER_HI, 0.3)
    out = wear(c.result(), sc, 31 + state)
    b = Canvas(24, 28, sc)
    b.line([(x0 + 0.2, 13.4), (4.4, 13.4), (4.4, 12.2)], CAGE, 0.35)
    caged_bulb(b, 4.4, 10.0, 1.35, (150, 200, 255), up)
    out = _over(out, wear(b.result(), sc, 41, 0.6, 0.4))
    if up:
        for dx in (-ax, ax):
            out = _glow(out, sc, (cx + dx, 13.4), (130, 180, 255), radius=1.8, strength=0.7)
        out = _glow(out, sc, (4.4, 10.0), (160, 205, 255), radius=2.4, strength=0.6)
    return out


HAMMER = (78, 98, 128, 255)          # blue-grey hammertone paint (saturated: not tinted)
HAMMER_HI = (128, 152, 190, 255)
HAMMER_DK = (26, 34, 50, 255)


def doorbell(state, sc):
    """Doorbell (box 24x22, original 24x19 at 0,2): cast push-button station in blue-grey
    hammertone paint with a brass name plate, a big push button and a caged lamp on top.
    The button and the lamp glass are neutral grey: the renderer tints them with the colour
    of the door. 0 = waiting; 1 = pressed (door open): button sunk, lamp lit."""
    c = Canvas(24, 22, sc)
    x0, x1, y0, y1 = 7.6, 16.4, 5.6, 20.6
    _rrect(c, x0 + 0.4, y0 + 0.5, x1 + 0.5, y1 + 0.6, 1.3, (0, 0, 0, 120))
    _rrect(c, x0, y0, x1, y1, 1.3, HAMMER, outline=HAMMER_DK, width=0.35)
    _rrect(c, x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8, 0.8, None, outline=HAMMER_HI, width=0.2)
    c.line([(x0 + 1.2, y0 + 0.4), (x1 - 1.2, y0 + 0.4)], HAMMER_HI, 0.25)
    # brass name plate with engraved lines
    _rrect(c, x0 + 1.4, 15.6, x1 - 1.4, 18.4, 0.3, BRASS, outline=BRASS_DK, width=0.15)
    for y in (16.4, 17.1, 17.7):
        c.line([(x0 + 2.2, y), (x1 - 2.2, y)], BRASS_DK, 0.13)
    for x in (x0 + 1.9, x1 - 1.9):
        bolt(c, x, 17.0, 0.3)
    bolt(c, 12.0, y0 + 1.4, 0.35)
    # button in a black bezel (bezel saturated dark blue, button neutral)
    cx, cy = 12.0, 11.3
    c.circle(cx, cy, 3.0, (10, 14, 26, 255))
    c.circle(cx, cy, 2.75, HAMMER_DK)
    if state == 0:
        c.circle(cx, cy + 0.4, 2.3, (60, 60, 60, 255))
        c.circle(cx, cy - 0.1, 2.2, (150, 150, 150, 255))
        c.circle(cx - 0.2, cy - 0.4, 1.6, (186, 186, 186, 255))
        c.circle(cx - 0.9, cy - 1.0, 0.5, (250, 250, 250, 230))
    else:
        c.circle(cx, cy + 0.2, 2.0, (110, 110, 110, 255))
        c.circle(cx, cy + 0.2, 1.6, (200, 200, 200, 255))
        c.circle(cx - 0.6, cy - 0.3, 0.45, (255, 255, 255, 230))
    out = wear(c.result(), sc, 51, 0.9, 1.0)
    b = Canvas(24, 22, sc)
    caged_bulb(b, 12.0, 3.0, 1.5, (210, 210, 210), state == 1)
    out = _over(out, b.result())
    if state == 1:
        out = _glow(out, sc, (12.0, 3.0), (215, 215, 215), radius=3.0, strength=0.6)
        out = _glow(out, sc, (cx, cy), (200, 200, 200), radius=3.2, strength=0.35)
    return out


def forcefield_timer(state, sc):
    """Forcefield timer (box 24x22, original 24x22): brass-rimmed gauge with a cream dial on a
    black body with copper lugs; eight small lamps round the scale and a red needle.
    0 = idle (field on): lamps green, needle at the top; 8..1 = countdown (field off): the lit
    amber lamps are the time left and the needle sweeps round."""
    c = Canvas(24, 22, sc)
    cx, cy = 12.0, 11.0
    # lugs (top and bottom) and the black body
    for y in (cy - 7.3, cy + 7.3):
        _rrect(c, cx - 1.1, y - 0.9, cx + 1.1, y + 0.9, 0.4, COPPER, outline=COPPER_DK, width=0.15)
        bolt(c, cx, y, 0.4)
    c.circle(cx + 0.4, cy + 0.5, 7.0, (0, 0, 0, 120))
    c.circle(cx, cy, 6.9, BAKELITE)
    c.circle(cx - 0.3, cy - 0.3, 6.6, (40, 34, 34, 255))
    # brass bezel and cream dial
    c.circle(cx, cy, 6.1, BRASS_DK)
    c.circle(cx, cy, 5.8, BRASS, outline=BRASS_HI, width=0.3)
    c.circle(cx, cy, 4.9, CREAM, outline=BRASS_DK, width=0.2)
    for k in range(32):                                       # scale ticks
        a = math.radians(-90 + k * 360 / 32)
        r0 = 4.0 if k % 4 else 3.4
        c.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + 4.5 * math.cos(a), cy + 4.5 * math.sin(a))], (60, 48, 36, 255), 0.13)
    lamps = []
    for k in range(8):
        a = math.radians(-90 + 45 * k)
        x, y = cx + 2.6 * math.cos(a), cy + 2.6 * math.sin(a)
        if state == 0:
            col, on = GREEN, True
        else:
            col, on = AMBER, k >= 8 - state
        c.circle(x, y, 0.72, (30, 24, 20, 255))
        c.circle(x, y, 0.55, (col if on else tuple(int(v * 0.25) for v in col)) + (255,))
        if on:
            c.circle(x - 0.18, y - 0.18, 0.18, (255, 255, 255, 220))
            lamps.append((x, y, col))
    t = 0.0 if state == 0 else (8 - state) / 8.0
    a = math.radians(-90 + 360 * t)
    c.line([(cx - 0.9 * math.cos(a), cy - 0.9 * math.sin(a)), (cx + 4.2 * math.cos(a), cy + 4.2 * math.sin(a))], (180, 30, 20, 255), 0.32)
    c.circle(cx, cy, 0.6, BRASS, outline=BRASS_DK, width=0.12)
    out = wear(c.result(), sc, 61, 0.7, 0.6)
    # glass: a curved reflection over the dial
    g = Canvas(24, 22, sc)
    pts = [(cx + 4.3 * math.cos(t2), cy + 4.3 * math.sin(t2)) for t2 in np.linspace(math.radians(195), math.radians(265), 10)]
    g.line(pts, (255, 255, 255, 120), 0.5)
    out = _over(out, g.result())
    for x, y, col in lamps:
        out = _glow(out, sc, (x, y), col, radius=1.2, strength=0.35)
    return out


def raygun_control(state, sc):
    """Ray gun control (box 16x24, original 16x23): slate plate with a bakelite lever in a
    copper slot and two caged green lamps, above (gun going up) and below (going down), with
    painted arrows. 0 = idle (lever centred), 1 = moving up, 2 = moving down."""
    c = Canvas(16, 24, sc)
    plate(c, 4.2, 7.6, 11.8, 18.4)
    _rrect(c, 7.3, 9.2, 8.7, 16.8, 0.6, COPPER_DK)
    _rrect(c, 7.65, 9.6, 8.35, 16.4, 0.35, (14, 10, 8, 255))
    # painted arrows beside the slot
    for y, up in ((10.4, True), (15.6, False)):
        s = 0.8
        pts = [(10.2, y - s), (10.2 + s, y + s * 0.6), (10.2 - s, y + s * 0.6)] if up else [(10.2, y + s), (10.2 + s, y - s * 0.6), (10.2 - s, y - s * 0.6)]
        c.poly(pts, CREAM)
    ky = {0: 13.0, 1: 9.2, 2: 16.8}[state]
    if state:
        handle(c, 8.0, 13.0, 8.0, ky, 0.3, 0.45, 0.85)
    else:
        c.circle(8.0, 13.0, 0.95, BAKELITE)
        c.circle(7.7, 12.7, 0.3, BAKELITE_HI)
    c.circle(8.0, 13.0, 0.55, BRASS, outline=BRASS_DK, width=0.1)
    out = wear(c.result(), sc, 71 + state)
    b = Canvas(16, 24, sc)
    caged_bulb(b, 8.0, 4.9, 1.4, GREEN, state == 1)
    caged_bulb(b, 8.0, 21.2, 1.4, GREEN, state == 2, base=None)
    b.poly([(7.0, 18.4), (9.0, 18.4), (9.0, 19.6), (7.0, 19.6)], CAGE)       # mount of the lower lamp
    out = _over(out, wear(b.result(), sc, 81, 0.6, 0.4))
    if state:
        out = _glow(out, sc, (8.0, 4.9 if state == 1 else 21.2), GREEN, radius=2.6, strength=0.6)
    return out


def conveyor_control(state, sc):
    """Conveyor control (box 24x12, original 24x8 + 131 below): slate plate with a brass
    lever (0.67.3; bakelite before) on a dark brass hub and two caged green lamps, left and right, with painted arrows.
    0 = belt stopped (lever upright), 1 = moving left, 2 = moving right."""
    c = Canvas(24, 12, sc)
    plate(c, 5.0, 4.4, 19.0, 11.4)
    for x, d in ((7.6, -1), (16.4, 1)):
        s = 0.8
        c.poly([(x + d * s, 9.4), (x - d * s * 0.6, 9.4 - s), (x - d * s * 0.6, 9.4 + s)], CREAM)
    hx, hy = 12.0, 9.6
    ang = math.radians({0: -90, 1: -135, 2: -45}[state])
    # (0.67.3, user) a brass lever, to stand out on the black plate (it was black bakelite)
    handle(c, hx, hy, hx + 4.4 * math.cos(ang), hy + 4.4 * math.sin(ang), 0.3, 0.45, 0.8,
           col=BRASS, hi=BRASS_HI, dk=BRASS_DK)
    c.circle(hx, hy, 1.0, BRASS_DK, outline=(30, 20, 10, 255), width=0.15)
    c.circle(hx - 0.3, hy - 0.3, 0.3, BRASS_HI)
    out = wear(c.result(), sc, 91 + state)
    b = Canvas(24, 12, sc)
    caged_bulb(b, 7.6, 2.4, 1.25, GREEN, state == 1)
    caged_bulb(b, 16.4, 2.4, 1.25, GREEN, state == 2)
    out = _over(out, wear(b.result(), sc, 95, 0.6, 0.4))
    if state:
        out = _glow(out, sc, (7.6 if state == 1 else 16.4, 2.4), GREEN, radius=2.4, strength=0.6)
    return out
