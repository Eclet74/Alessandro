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


def handle(c, px, py, tx, ty, w0=0.55, w1=0.95, knob=1.0):
    """Black bakelite handle from (px,py) to (tx,ty), widening towards a round knob."""
    dx, dy = tx - px, ty - py
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    c.poly([(px + nx * w0, py + ny * w0), (tx + nx * w1, ty + ny * w1), (tx - nx * w1, ty - ny * w1), (px - nx * w0, py - ny * w0)], BAKELITE)
    c.line([(px + nx * w0 * 0.4, py + ny * w0 * 0.4), (tx + nx * w1 * 0.4, ty + ny * w1 * 0.4)], BAKELITE_HI[:3] + (170,), 0.18)
    c.circle(tx, ty, knob, BAKELITE)
    c.circle(tx - knob * 0.35, ty - knob * 0.35, knob * 0.3, BAKELITE_HI)


def _lamp_glow(out, sc, pos, rgb, on, radius=2.4, strength=0.6):
    return _glow(out, sc, pos, rgb, radius=radius, strength=strength) if on else out


RED = (255, 60, 36)
GREEN = (90, 255, 100)
AMBER = (255, 170, 40)


# --- the controls ---------------------------------------------------------------------------

def trapdoor_control(state, sc):
    """Trapdoor wall control (box 12x26, original 8x23 at 2,2): small slate plate with a
    bakelite lever in a copper slot; two caged lamps on top, red (trapdoor open) and green
    (closed). 0 = closed: green lit, lever down; 1 = open: red lit, lever up."""
    c = Canvas(12, 26, sc)
    plate(c, 2.4, 10.0, 9.6, 22.0)
    # copper slot and guide
    _rrect(c, 5.2, 12.2, 6.8, 19.8, 0.6, COPPER_DK)
    _rrect(c, 5.6, 12.6, 6.4, 19.4, 0.4, (14, 10, 8, 255))
    for y in (12.2, 19.8):
        c.line([(4.6, y), (7.4, y)], COPPER, 0.35)
    # small painted marks: "O" (open, up) and "|" (closed, down)
    c.circle(8.2, 12.8, 0.45, None, outline=CREAM, width=0.14)
    c.line([(8.2, 18.7), (8.2, 19.7)], CREAM, 0.16)
    # lever: pivot in the middle, knob up or down
    ky = 11.4 if state == 1 else 20.6
    handle(c, 6.0, 16.0, 6.0, ky, 0.35, 0.55, 0.85)
    c.circle(6.0, 16.0, 0.85, BRASS, outline=BRASS_DK, width=0.15)
    c.circle(5.8, 15.8, 0.3, BRASS_HI)
    out = wear(c.result(), sc, 11 + state)
    b = Canvas(12, 26, sc)
    caged_bulb(b, 4.1, 7.0, 1.4, RED, state == 1)
    caged_bulb(b, 7.9, 7.0, 1.4, GREEN, state == 0)
    out = _over(out, wear(b.result(), sc, 21, 0.6, 0.4))
    return _lamp_glow(out, sc, (4.1, 7.0) if state == 1 else (7.9, 7.0), RED if state == 1 else GREEN, True, 2.6, 0.6)


def knife_switch(state, sc):
    """Lightning machine switch (box 24x28, original base 24x20 at 0,8): double-pole copper
    knife switch on a slate plate, black bakelite handle, a small caged lamp.
    1 = on: blades up in the jaws, lamp lit, a blue spark; 0 = off: blades swung out."""
    c = Canvas(24, 28, sc)
    x0, x1, y0, y1 = 6.5, 17.5, 13.0, 26.0
    plate(c, x0, y0, x1, y1)
    cx = 12.0
    hy, jy = 23.4, 16.2                     # hinge (bottom) and jaws (top)
    # cables from the hinge clips out of the plate
    for dx in (-2.3, 2.3):
        c.line([(cx + dx, hy + 0.6), (cx + dx, y1 + 0.3)], (16, 14, 14, 255), 0.55)
    # jaws and hinge posts (copper blocks with brass screws)
    for dx in (-2.3, 2.3):
        for y, hgt in ((jy, 2.2), (hy, 1.6)):
            c.poly([(cx + dx - 0.9, y - hgt / 2), (cx + dx + 0.9, y - hgt / 2), (cx + dx + 0.9, y + hgt / 2), (cx + dx - 0.9, y + hgt / 2)],
                   COPPER, outline=COPPER_DK, width=0.18)
            c.line([(cx + dx - 0.7, y - hgt / 2 + 0.2), (cx + dx + 0.7, y - hgt / 2 + 0.2)], COPPER_HI, 0.18)
        bolt(c, cx + dx, jy + 1.6, 0.35)
    # blades
    L = 8.6
    ang = math.radians(-90 if state == 1 else -35)          # -90 = straight up
    tipx, tipy = math.cos(ang) * L, math.sin(ang) * L
    for dx in (-2.3, 2.3):
        c.line([(cx + dx, hy), (cx + dx + tipx, hy + tipy)], COPPER_DK, 0.75)
        c.line([(cx + dx - 0.12, hy), (cx + dx + tipx - 0.12, hy + tipy)], COPPER_HI, 0.3)
        c.circle(cx + dx, hy, 0.55, BRASS, outline=BRASS_DK, width=0.12)
    # cross bar and handle
    bx, by = cx + tipx * 0.92, hy + tipy * 0.92
    c.line([(bx - 3.0, by), (bx + 3.0, by)], BAKELITE, 0.8)
    hx, hy2 = bx + math.cos(ang) * 3.4, by + math.sin(ang) * 3.4
    handle(c, bx, by, hx, hy2, 0.45, 0.7, 0.95)
    out = wear(c.result(), sc, 31 + state)
    b = Canvas(24, 28, sc)
    b.line([(x0 + 0.2, 16.8), (4.6, 16.8), (4.6, 15.6)], CAGE, 0.35)
    caged_bulb(b, 4.6, 13.4, 1.35, (150, 200, 255), state == 1)
    out = _over(out, wear(b.result(), sc, 41, 0.6, 0.4))
    if state == 1:
        out = _glow(out, sc, (cx, jy - 0.2), (130, 180, 255), radius=2.4, strength=0.85)
        out = _glow(out, sc, (4.6, 13.4), (160, 205, 255), radius=2.4, strength=0.6)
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
    """Conveyor control (box 24x12, original 24x8 + 131 below): slate plate with a bakelite
    lever on a brass hub and two caged green lamps, left and right, with painted arrows.
    0 = belt stopped (lever upright), 1 = moving left, 2 = moving right."""
    c = Canvas(24, 12, sc)
    plate(c, 5.0, 4.4, 19.0, 11.4)
    for x, d in ((7.6, -1), (16.4, 1)):
        s = 0.8
        c.poly([(x + d * s, 9.4), (x - d * s * 0.6, 9.4 - s), (x - d * s * 0.6, 9.4 + s)], CREAM)
    hx, hy = 12.0, 9.6
    ang = math.radians({0: -90, 1: -135, 2: -45}[state])
    handle(c, hx, hy, hx + 4.4 * math.cos(ang), hy + 4.4 * math.sin(ang), 0.3, 0.45, 0.8)
    c.circle(hx, hy, 1.0, BRASS, outline=BRASS_DK, width=0.15)
    c.circle(hx - 0.3, hy - 0.3, 0.3, BRASS_HI)
    out = wear(c.result(), sc, 91 + state)
    b = Canvas(24, 12, sc)
    caged_bulb(b, 7.6, 2.4, 1.25, GREEN, state == 1)
    caged_bulb(b, 16.4, 2.4, 1.25, GREEN, state == 2)
    out = _over(out, wear(b.result(), sc, 95, 0.6, 0.4))
    if state:
        out = _glow(out, sc, (7.6 if state == 1 else 16.4, 2.4), GREEN, radius=2.4, strength=0.6)
    return out
