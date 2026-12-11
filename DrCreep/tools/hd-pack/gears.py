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
    c.d.rounded_rectangle(c.P([(8.0, 0.6), (17.2, 10.6)]), radius=1.2 * c.U, fill=STEEL,
                          outline=STEEL_DARK, width=max(1, int(0.3 * c.U)))
    c.line([(9.0, 0.95), (16.2, 0.95)], STEEL_LIGHT, 0.25)
    for x, y in ((16.3, 1.6), (16.3, 9.7), (9.0, 1.6)):
        c.circle(x, y, 0.42, STEEL_LIGHT, outline=STEEL_DARK, width=0.12)
    rough_plate(c, sc)
    a1, a2 = angles(k)
    _gear(c, G2['cx'], G2['cy'], G2['n'], G2['r'], a2, COPPER, COPPER_LIGHT, COPPER_DARK, 3)
    return _crop(c.result(), GUN_X, sc)


def rough_plate(c, sc):
    sc = c.U
    """(0.38.0) Rough cast-iron look for the carriage plate drawn on c: mottled surface,
    rust patches, scratches and a few chipped spots (fixed seed: the same in every frame)."""
    from scipy import ndimage
    img = np.asarray(c.img, np.float32).copy()
    a = img[..., 3] > 200
    rng = np.random.default_rng(97)
    H, W = a.shape
    n1 = ndimage.gaussian_filter(rng.standard_normal((H, W)), sc * 0.5)
    n1 /= n1.std() + 1e-6
    n2 = ndimage.gaussian_filter(rng.standard_normal((H, W)), sc * 0.12)
    n2 /= n2.std() + 1e-6
    rgb = img[..., :3]
    rgb *= (1 + 0.13 * n1 + 0.07 * n2)[..., None]
    rust = np.clip(n1 - 0.9, 0, 1)[..., None] * 0.8
    rgb[:] = rgb * (1 - rust) + np.array([110, 58, 30]) * rust
    pit = n2 > 2.3                                           # pits and chips
    rgb[pit] *= 0.5
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(5):                                       # scratches
        x0, y0 = rng.uniform(0.35, 0.7) * W, rng.uniform(0.1, 0.9) * H
        ang = rng.uniform(-0.5, 0.5); ln = rng.uniform(1.0, 2.5) * sc
        t = (xx - x0) * np.cos(ang) + (yy - y0) * np.sin(ang)
        d = np.abs(-(xx - x0) * np.sin(ang) + (yy - y0) * np.cos(ang))
        m = (d < 0.5) & (t > 0) & (t < ln)
        rgb[m] = rgb[m] * 0.6 + 70
    img[..., :3] = np.where(a[..., None], np.clip(rgb, 0, 255), img[..., :3])
    c.img = Image.fromarray(img.astype(np.uint8), 'RGBA')
    from PIL import ImageDraw
    c.d = ImageDraw.Draw(c.img)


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


def gun_frame(k, gun_layer, sc, mount=None, wires=None):
    """Gun frame for gun_y & 3 == k (gun on the right of the rack): carriage plate, second
    gear, cables, gun, clamp band. gun_layer: the gun image already placed in the 16x11 box."""
    f = carriage_back(k, sc)
    if wires is not None:
        f = _over(f, wires)
    f = _over(f, gun_layer)
    return _over(f, mount) if mount is not None else f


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


LASER_Y = 5.5          # the laser sprite is created at gun_y + 5 (one pixel row): barrel axis
MUZZLE_X = 15.8        # muzzle end in the 16x11 gun box (gun on the right of the rack)
GUN_H = 7.0            # height of the whole gun (barrel and grip), engine px


def place_gun_aligned(gun, resize, sc):
    """(0.38.0) The gun scaled and placed so that its barrel axis (the middle of the muzzle) is
    on the laser row and the muzzle at the right of the box: the beam comes out of the barrel.
    -> gun layer (16x11 box), (x, top, bottom) of the gun body at the clamp position."""
    a = gun[..., 3] > 128
    ys, xs = np.nonzero(a)
    tip = a[:, xs.max() - max(2, int(a.shape[1] * 0.06)):]
    tys = np.nonzero(tip.any(1))[0]
    muzzle = (tys.min() + tys.max()) / 2 - ys.min()
    s = GUN_H * sc / (ys.max() - ys.min() + 1)
    g = resize(gun[ys.min():ys.max() + 1, xs.min():xs.max() + 1], (xs.max() - xs.min() + 1) * s, (ys.max() - ys.min() + 1) * s)
    out = np.zeros((11 * sc, 16 * sc, 4), np.float32)
    h, w = g.shape[:2]
    x = int(round(MUZZLE_X * sc)) - w
    y = int(round(LASER_Y * sc - muzzle * s))
    y0, x0 = max(0, y), max(0, x)
    out[y0:min(out.shape[0], y + h), x0:x + w] = g[y0 - y:min(out.shape[0], y + h) - y, x0 - x:]
    # body (barrel housing) height at the clamp: the column a third of the way along the gun
    cx = x / sc + w / sc * 0.30
    col = out[:, int(cx * sc), 3] > 128
    cy = np.nonzero(col[:int((LASER_Y + 1.8) * sc)])[0]
    # trigger: just in front of the grip, under the barrel housing
    row = out[int((LASER_Y + 2.2) * sc), :, 3] > 128
    grip = np.nonzero(row)[0]
    trig = ((grip.max() + 1) / sc + 0.25, LASER_Y + 1.9) if len(grip) else (cx + 2, LASER_Y + 2)
    return out, (cx, cy.min() / sc, cy.max() / sc, x / sc, trig)


def gun_wires(body, sc):
    """Two cables (black and red) from the back of the gun into the carriage plate: a grommet
    on the plate, the cables sagging a little (drawn behind the gun)."""
    cx, top, bot, rear, trig = body
    c = Canvas(16, 11, sc)
    # both go up into the plate above the gears (the gears are drawn over the plate)
    ends = [((rear + 0.6, LASER_Y - 0.7), (5.0, 1.7), (40, 38, 40, 255), (110, 104, 104, 255)),
            ((rear + 0.6, LASER_Y + 0.2), (3.7, 2.5), (120, 26, 22, 255), (210, 90, 70, 255))]
    for (p0, p1, col, hl) in ends:
        mid = ((p0[0] + p1[0]) / 2 - 0.3, (p0[1] + p1[1]) / 2 + 0.6)
        pts = []
        for t in np.linspace(0, 1, 24):
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * mid[0] + t * t * p1[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * mid[1] + t * t * p1[1]
            pts.append((x, y))
        c.line([(x + 0.15, y + 0.25) for x, y in pts], (0, 0, 0, 110), 0.55)   # shadow on the plate
        c.line(pts, col, 0.5)
        c.line([(x - 0.08, y - 0.12) for x, y in pts], hl, 0.12)
        c.circle(p1[0], p1[1], 0.45, (30, 30, 34, 255), outline=(120, 120, 128, 255), width=0.1)  # grommet
    return c.result()


def robot_hand(c, trig):
    """A small jointed steel arm bolted to the lower right of the carriage plate; its hooked
    finger is on the trigger of the gun."""
    tx, ty = trig
    base = (7.8, 9.4)                       # bolted to the plate (gun box coordinates)
    elbow = (tx + 1.1, 10.1)
    wrist = (tx + 1.0, ty + 1.0)
    seg = [(base, elbow, 1.0), (elbow, wrist, 0.85)]
    for p, q, w in seg:                      # shadow, arm, highlight
        c.line([(p[0] + 0.15, p[1] + 0.25), (q[0] + 0.15, q[1] + 0.25)], (0, 0, 0, 110), w)
    for p, q, w in seg:
        c.line([p, q], STEEL_DARK, w)
        c.line([p, q], STEEL, w - 0.25)
        c.line([(p[0] - 0.1, p[1] - 0.12), (q[0] - 0.1, q[1] - 0.12)], STEEL_LIGHT, 0.12)
    # palm and two fingers: the upper one hooked round the trigger
    c.circle(wrist[0], wrist[1], 0.6, STEEL, outline=STEEL_DARK, width=0.14)
    c.line([wrist, (tx + 0.3, ty + 0.1), (tx - 0.2, ty + 0.05)], STEEL_DARK, 0.5)
    c.line([wrist, (tx + 0.3, ty + 0.1), (tx - 0.2, ty + 0.05)], STEEL_LIGHT, 0.18)
    c.line([wrist, (tx + 0.2, ty + 1.2)], STEEL_DARK, 0.45)
    c.line([wrist, (tx + 0.2, ty + 1.2)], STEEL, 0.2)
    # joints: base bolt plate, elbow pivot, wrist
    c.d.rounded_rectangle(c.P([(base[0] - 0.7, base[1] - 0.55), (base[0] + 0.6, base[1] + 0.55)]),
                          radius=0.2 * c.U, fill=STEEL_DARK)
    c.circle(base[0], base[1], 0.38, STEEL_LIGHT, outline=STEEL_DARK, width=0.1)
    c.circle(elbow[0], elbow[1], 0.42, (150, 84, 44, 255), outline=STEEL_DARK, width=0.1)
    c.circle(elbow[0] - 0.1, elbow[1] - 0.1, 0.13, (226, 146, 90, 255))


def gun_mount(body, sc):
    """Steel clamp band round the gun body, bolted to the carriage plate (in front of the gun),
    so the gun is held by the carriage instead of floating in front of it."""
    cx, top, bot, rear, trig = body
    c = Canvas(16, 11, sc)
    robot_hand(c, trig)
    c.d.rounded_rectangle(c.P([(cx - 0.55, top - 0.35), (cx + 0.55, bot + 0.35)]), radius=0.3 * c.U,
                          fill=STEEL, outline=STEEL_DARK, width=max(1, int(0.2 * c.U)))
    c.line([(cx - 0.3, top - 0.1), (cx - 0.3, bot + 0.1)], STEEL_LIGHT, 0.2)
    for yy in (top - 0.05, bot + 0.05):
        c.circle(cx, yy, 0.32, STEEL_LIGHT, outline=STEEL_DARK, width=0.1)
    return c.result()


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
