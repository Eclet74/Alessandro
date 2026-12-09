"""
Ray gun carriage: brass gear wheels that mesh with the toothed rack (original images 95/96,
the rail) and turn as the gun moves up or down.

The original draws the gun with four frames (images 97..100, mirrored 101..104) chosen by
gun_y & 3, so the gun image changes at every pixel of movement. Its box (16x11) starts
exactly at the edge of the rail (x positions are in steps of 2 pixels: the gun is 4 steps =
8 pixels right of the 8 pixel rail), so the main gear, which must reach over the rack teeth,
is a scene object ("ingranaggio_cannone", state = gun_y & 3) that the game moves with the
gun; the carriage plate and the second gear are in the gun frames.

Geometry in "rail coordinates" (engine pixels, x from the left of the rail tile, y from the
top of the gun box; gun on the right of the rack, the left variant is mirrored):
- rack teeth every 2 px (4 per 8x8 tile), from x 5.3 to 6.8, gaps centred on even y;
- main gear: 8 teeth, pitch radius 2.55 (8 * 2 / 2pi), centre (8.6, 6.0), pitch circle on the
  rack pitch line (x 6.05); it turns 22.5 deg per pixel, clockwise on screen when the gun goes
  down (rolling down a fixed rack);
- second gear: 6 teeth meshing with the main one, turning the other way, under the gun.
Gun frame = rail x 8..24, gear object = rail x 0..16 (box 16x11, 8 px left of the gun).
"""
import math
import numpy as np
from PIL import Image

from props import Canvas, BRASS, BRASS_LIGHT, BRASS_DARK

PITCH = 2.0                                   # rack tooth spacing (px)
G1 = dict(n=8, cy=6.0)
G1['r'] = G1['n'] * PITCH / (2 * math.pi)
G1['cx'] = 6.05 + G1['r']
G2 = dict(n=6, ang=22.5)
G2['r'] = G2['n'] * PITCH / (2 * math.pi)
_d = G1['r'] + G2['r']
G2['cx'] = G1['cx'] + _d * math.cos(math.radians(G2['ang']))
G2['cy'] = G1['cy'] + _d * math.sin(math.radians(G2['ang']))
GUN_X = 8                                     # gun box in rail coordinates
OBJ_X = 0                                     # gear object box in rail coordinates

STEEL = (88, 90, 98, 255)
STEEL_LIGHT = (170, 172, 180, 255)
STEEL_DARK = (26, 26, 32, 255)
COPPER = (156, 84, 44, 255)
COPPER_LIGHT = (226, 146, 90, 255)
COPPER_DARK = (66, 30, 14, 255)


def _gear_poly(cx, cy, n, rp, ang):
    """Outline of a spur gear: n trapezoid teeth around the pitch radius rp, ang in degrees
    (direction of tooth 0, screen coordinates: y down, so positive = clockwise)."""
    ro, rr = rp + 0.55, rp - 0.6
    pts = []
    step = 2 * math.pi / n
    a0 = math.radians(ang)
    for j in range(n):
        a = a0 + j * step
        for da, r in ((-0.5, rr), (-0.24, ro), (0.24, ro), (0.5, rr)):
            t = a + da * step * 0.92
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


def _gear(c, cx, cy, n, rp, ang, body, light, dark, spokes):
    pts = _gear_poly(cx, cy, n, rp, ang)
    # drop shadow on the carriage plate (light from the upper left)
    c.poly([(x + 0.35, y + 0.45) for x, y in pts], (0, 0, 0, 110))
    c.poly(pts, body, outline=dark, width=0.22)
    # bevelled web: a darker recessed disc inside the rim
    web = rp - 0.95
    c.circle(cx, cy, web, tuple(int(v * 0.78) for v in body[:3]) + (255,))
    # lit rim (upper left half) and shaded rim
    rim = rp - 0.75
    c.d.arc(c.P([(cx - rim, cy - rim), (cx + rim, cy + rim)]), 160, 290, fill=light, width=max(1, int(0.3 * c.U)))
    c.d.arc(c.P([(cx - rim, cy - rim), (cx + rim, cy + rim)]), 340, 110, fill=dark, width=max(1, int(0.22 * c.U)))
    # web with holes between the spokes: they make the rotation readable
    hole = rp * 0.48
    for j in range(spokes):
        a = math.radians(ang + 180 / spokes + j * 360 / spokes)
        hx, hy = cx + hole * math.cos(a), cy + hole * math.sin(a)
        c.circle(hx, hy, rp * 0.2, dark)
    # hub and axle bolt
    c.circle(cx, cy, rp * 0.3, light, outline=dark, width=0.18)
    c.circle(cx, cy, rp * 0.13, dark)
    a = math.radians(ang)                     # slot of the axle bolt
    q = rp * 0.12
    c.line([(cx - q * math.cos(a), cy - q * math.sin(a)), (cx + q * math.cos(a), cy + q * math.sin(a))], light, 0.1)


def _over(a, b):
    """b over a, float RGBA arrays (straight alpha)."""
    A = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    B = Image.fromarray(b.clip(0, 255).astype(np.uint8), 'RGBA')
    return np.asarray(Image.alpha_composite(A, B), np.float32)


def angles(k):
    """Gear angles for gun_y & 3 == k: main gear clockwise 22.5 deg per pixel down."""
    # k = 0: a tooth of the main gear points left (180 deg) into a gap of the rack, and a gap
    # faces the second gear (at G2['ang']), whose tooth points back at it
    a1 = 180.0 + 22.5 * k
    a2 = G2['ang'] + 180.0 - 22.5 * k * G1['n'] / G2['n']
    return a1, a2


def _crop(img, x0, sc, w=16):
    return img[:, int(round(x0 * sc)):int(round((x0 + w) * sc))].copy()


def carriage_back(k, sc):
    """Carriage plate and second gear (behind the gun), in the gun box."""
    c = Canvas(24, 11, sc)
    c.d.rounded_rectangle(c.P([(8.3, 1.5), (16.2, 10.5)]), radius=1.2 * c.U, fill=STEEL,
                          outline=STEEL_DARK, width=max(1, int(0.3 * c.U)))
    c.line([(9.3, 1.85), (15.2, 1.85)], STEEL_LIGHT, 0.25)
    for x, y in ((15.2, 2.6), (15.2, 9.5)):
        c.circle(x, y, 0.42, STEEL_LIGHT, outline=STEEL_DARK, width=0.12)
    a1, a2 = angles(k)
    _gear(c, G2['cx'], G2['cy'], G2['n'], G2['r'], a2, COPPER, COPPER_LIGHT, COPPER_DARK, 3)
    return _crop(c.result(), GUN_X, sc)


def gear_object(k, sc):
    """Main brass gear meshing with the rack and the clamps that hold the carriage on the rack
    bar: the "ingranaggio_cannone" object, box 16x11 at the left edge of the rail."""
    c = Canvas(24, 11, sc)
    for y0 in (0.4, 9.4):
        c.d.rounded_rectangle(c.P([(2.6, y0), (11.0, y0 + 1.3)]), radius=0.5 * c.U, fill=STEEL,
                              outline=STEEL_DARK, width=max(1, int(0.22 * c.U)))
        c.line([(3.0, y0 + 0.3), (10.6, y0 + 0.3)], STEEL_LIGHT, 0.18)
        c.circle(3.5, y0 + 0.65, 0.55, STEEL_DARK)          # roller on the rack bar
        c.circle(3.5, y0 + 0.65, 0.3, (150, 152, 160, 255))
        c.circle(10.0, y0 + 0.65, 0.3, STEEL_LIGHT, outline=STEEL_DARK, width=0.1)
    a1, a2 = angles(k)
    _gear(c, G1['cx'], G1['cy'], G1['n'], G1['r'], a1, BRASS, BRASS_LIGHT, BRASS_DARK, 4)
    return _crop(c.result(), OBJ_X, sc)


def gun_frame(k, gun_layer, sc):
    """Gun frame for gun_y & 3 == k (gun on the right of the rack): carriage plate, second
    gear, gun. gun_layer: the gun image already placed in the 16x11 box."""
    return _over(carriage_back(k, sc), gun_layer)


def rack_tile(gun_right, sc):
    """Rail tile (original images 95 and 96, 8x8 stacked vertically): bronze toothed rack on a
    dark riveted back plate, four teeth per tile (2 px pitch, gaps centred on even y) on the
    side of the gun; seamless from tile to tile."""
    c = Canvas(8, 8, sc)

    def X(x):
        return x if gun_right else 8 - x
    BR, BR_L, BR_D = (128, 92, 52, 255), (204, 160, 100, 255), (48, 30, 14, 255)
    # back plate with bolts
    c.poly([(X(0.4), 0), (X(3.4), 0), (X(3.4), 8), (X(0.4), 8)], (40, 40, 48, 255))
    c.line([(X(0.7), 0), (X(0.7), 8)], (86, 86, 96, 255), 0.3)
    c.circle(X(1.8), 4.0, 0.5, (150, 150, 160, 255), outline=(20, 20, 24, 255), width=0.12)
    # rack bar
    c.poly([(X(3.0), 0), (X(5.4), 0), (X(5.4), 8), (X(3.0), 8)], BR)
    c.line([(X(3.35), 0), (X(3.35), 8)], BR_L, 0.35)
    c.line([(X(5.3), 0), (X(5.3), 8)], BR_D, 0.2)
    # teeth centred on odd y, pointing to the gun
    for n in range(4):
        y = 2 * n + 1
        c.poly([(X(5.3), y - 0.62), (X(6.8), y - 0.3), (X(6.8), y + 0.3), (X(5.3), y + 0.62)], BR,
               outline=BR_D, width=0.14)
        c.line([(X(5.5), y - 0.4), (X(6.7), y - 0.18)], BR_L, 0.14)
    return c.result()


GUN_RECT = (3.6, 0.2, 16.0, 9.2)


def place_gun(gun, resize, sc, rect=GUN_RECT):
    """The gun image fitted (contain, centred) into rect of the 16x11 box."""
    out = np.zeros((11 * sc, 16 * sc, 4), np.float32)
    rx0, ry0, rx1, ry1 = [int(round(v * sc)) for v in rect]
    s = min((rx1 - rx0) / gun.shape[1], (ry1 - ry0) / gun.shape[0])
    g = resize(gun, gun.shape[1] * s, gun.shape[0] * s)
    h, w = g.shape[:2]
    x, y = rx0 + (rx1 - rx0 - w) // 2, ry0 + (ry1 - ry0 - h) // 2
    out[y:y + h, x:x + w] = g
    return out
