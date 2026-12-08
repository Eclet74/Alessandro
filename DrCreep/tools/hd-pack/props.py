"""
Scene objects with a visible state, drawn procedurally (see "oggetto" in hd.txt and
cHDRenderer::objectSet): the game logic tells the renderer the state of each object and the
renderer draws TYPE_STATE.png in a box placed relative to the object's original position.

All coordinates below are in engine pixels inside the object's box; images are produced at
SC pixels per engine pixel (supersampled K times, then reduced).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 4


class Canvas:
    def __init__(self, w, h, sc):
        self.w, self.h, self.sc = w, h, sc
        self.U = sc * K
        self.img = Image.new('RGBA', (w * self.U, h * self.U), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def P(self, pts):
        return [(x * self.U, y * self.U) for x, y in pts]

    def poly(self, pts, fill, outline=None, width=0.25):
        self.d.polygon(self.P(pts), fill=fill)
        if outline:
            q = self.P(pts)
            self.d.line(q + [q[0]], fill=outline, width=max(1, int(width * self.U)), joint='curve')

    def line(self, pts, fill, width=0.25):
        self.d.line(self.P(pts), fill=fill, width=max(1, int(width * self.U)), joint='curve')

    def circle(self, x, y, r, fill, outline=None, width=0.15):
        self.d.ellipse(self.P([(x - r, y - r), (x + r, y + r)]), fill=fill,
                       outline=outline, width=max(1, int(width * self.U)) if outline else 0)

    def layer(self):
        c = Canvas(self.w, self.h, self.sc)
        return c

    def paste(self, other, mask_fn=None):
        """Composite another canvas on this one; mask_fn(Image L) can clip it."""
        src = other.img
        if mask_fn is not None:
            m = mask_fn()
            a = np.asarray(src, np.float32)
            a[..., 3] *= np.asarray(m, np.float32) / 255
            src = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
        self.img = Image.alpha_composite(self.img, src)
        self.d = ImageDraw.Draw(self.img)

    def mask(self, polys=(), below=None):
        """L mask: union of polygons and of the rows below y=below."""
        m = Image.new('L', self.img.size, 0)
        dm = ImageDraw.Draw(m)
        for p in polys:
            dm.polygon(self.P(p), fill=255)
        if below is not None:
            dm.rectangle([0, below * self.U, self.img.size[0], self.img.size[1]], fill=255)
        return m

    def result(self, glow=None):
        out = self.img.resize((self.w * self.sc, self.h * self.sc), Image.LANCZOS)
        return np.asarray(out, np.float32)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


IRON = (104, 100, 96, 255)
IRON_LIGHT = (176, 170, 160, 255)
IRON_DARK = (34, 34, 40, 255)
RIM = (150, 120, 70, 255)
PIT = (8, 7, 10, 255)


def trapdoor(state, sc, states=7):
    """Trapdoor in a walkway: 0 = closed (an iron hatch set in the stone), 1..states-1 the panel
    swinging down on its back hinge, states = open (panel hanging under the walkway, dark pit).
    Box: 32x32 engine pixels, placed 4 left and 4 above the original position, where the
    opening is the parallelogram back (12..24, 4) - front (8..20, 10) (erase mask 123)."""
    c = Canvas(32, 32, sc)
    B0, B1 = (12.0, 4.0), (24.0, 4.0)            # hinge (back edge)
    F0, F1 = (8.0, 10.0), (20.0, 10.0)           # front edge when closed
    hole = [B0, B1, F1, F0]
    theta = (math.pi / 2) * min(state, states) / states
    v = (F0[0] - B0[0], F0[1] - B0[1])
    L = 16.0
    def front(b):
        return (b[0] + v[0] * math.cos(theta), b[1] + v[1] * math.cos(theta) + L * math.sin(theta))
    if state > 0:
        # the pit: dark, a little lighter at the back wall
        c.poly(hole, PIT)
        c.poly([B0, B1, _lerp(B1, F1, 0.35), _lerp(B0, F0, 0.35)], (22, 20, 26, 255))
    # the panel
    q0, q1 = front(B0), front(B1)
    panel = [B0, B1, q1, q0]
    p = c.layer()
    shade = 1.0 - 0.45 * math.sin(theta)        # turning away from the light
    base = tuple(int(v * shade) for v in IRON[:3]) + (255,)
    p.poly(panel, base, outline=IRON_DARK, width=0.35)
    # cross braces and rivets on the panel
    def on_panel(s, t):                          # s along the hinge, t towards the free edge
        a = _lerp(B0, B1, s); b = _lerp(q0, q1, s)
        return _lerp(a, b, t)
    lite = tuple(int(v * shade) for v in IRON_LIGHT[:3]) + (255,)
    p.line([on_panel(0.12, 0.2), on_panel(0.88, 0.8)], lite, 0.45)
    p.line([on_panel(0.12, 0.8), on_panel(0.88, 0.2)], lite, 0.45)
    for s, t in [(0.08, 0.18), (0.92, 0.18), (0.08, 0.82), (0.92, 0.82)]:
        x, y = on_panel(s, t)
        p.circle(x, y, 0.45, lite)
    # ring handle near the free edge
    x, y = on_panel(0.5, 0.82)
    p.circle(x, y, 0.9, None, outline=(170, 150, 100, 255), width=0.3)
    if state == 0:
        c.paste(p)
    else:
        # the panel is visible inside the opening and under the walkway (behind its front face)
        c.paste(p, lambda: c.mask([hole], below=12.0))
    # iron rim around the opening: the trapdoor is recognisable even when closed
    c.line(hole + [hole[0]], RIM, 0.5)
    c.line([B0, B1], (200, 170, 110, 255), 0.35)
    for b in (_lerp(B0, B1, 0.2), _lerp(B0, B1, 0.8)):           # hinges
        c.circle(b[0], b[1], 0.6, (110, 90, 60, 255))
    return c.result()


def trapdoor_control(state, sc):
    """Wall control of a trapdoor (original image 122, 8x23 with a lamp above and below):
    brass plate, lever and two lamps. 0 = trapdoor closed: green lamp lit, lever down;
    1 = trapdoor open: red lamp lit, lever up. Box 12x26, placed 2 left and 2 above."""
    c = Canvas(12, 26, sc)
    c.poly([(1.2, 1.5), (10.8, 1.5), (10.8, 24.5), (1.2, 24.5)], (126, 92, 44, 255), outline=(60, 40, 18, 255), width=0.45)
    c.poly([(2.0, 2.3), (10.0, 2.3), (10.0, 3.0), (2.0, 3.0)], (196, 152, 80, 255))
    for x, y in [(2.3, 3.0), (9.7, 3.0), (2.3, 23.0), (9.7, 23.0)]:
        c.circle(x, y, 0.45, (70, 50, 24, 255))
    # lever slot
    c.poly([(5.3, 8.5), (6.7, 8.5), (6.7, 17.5), (5.3, 17.5)], (24, 18, 12, 255))
    # lamps: red on top (open), green below (closed)
    def lamp(y, rgb, on):
        c.circle(6, y, 2.6, (60, 44, 22, 255))
        col = rgb if on else tuple(int(v * 0.28) for v in rgb)
        c.circle(6, y, 2.0, col + (255,))
        c.circle(5.3, y - 0.7, 0.6, (255, 255, 255, 200 if on else 60))
    lamp(5.0, (255, 60, 40), state == 1)
    lamp(21.0, (80, 255, 90), state == 0)
    # lever: knob at the top or at the bottom of the slot
    ky = 9.2 if state == 1 else 16.8
    c.line([(6, 13), (6, ky)], (40, 40, 44, 255), 0.7)
    c.circle(6, ky, 1.25, (20, 20, 22, 255))
    c.circle(5.6, ky - 0.4, 0.4, (150, 150, 160, 255))
    out = c.result()
    # glow around the lit lamp
    return _glow(out, sc, (6, 5.0) if state == 1 else (6, 21.0), (255, 70, 50) if state == 1 else (90, 255, 100))


def knife_switch(state, sc):
    """Lightning machine switch (original base 54, 24x20, lever 55/56): a laboratory knife
    switch on a slate base. 1 = on: blade closed into the contacts, a blue spark;
    0 = off: blade raised. Box 24x28, placed 8 above the original position."""
    c = Canvas(24, 28, sc)
    oy = 8.0
    # slate base with bolts
    c.poly([(2, oy + 2), (22, oy + 2), (22, oy + 19), (2, oy + 19)], (54, 58, 64, 255), outline=(22, 24, 28, 255), width=0.5)
    c.poly([(2.6, oy + 2.6), (21.4, oy + 2.6), (21.4, oy + 3.4), (2.6, oy + 3.4)], (92, 98, 106, 255))
    for x, y in [(3.6, oy + 3.6), (20.4, oy + 3.6), (3.6, oy + 17.4), (20.4, oy + 17.4)]:
        c.circle(x, y, 0.6, (150, 150, 156, 255))
    # hinge posts (top) and contact clips (bottom), copper
    cu, cu_dark = (200, 120, 60, 255), (120, 64, 30, 255)
    hx, hy = 12.0, oy + 7.0
    for dx in (-2.6, 2.6):
        c.poly([(hx + dx - 0.8, hy - 1.2), (hx + dx + 0.8, hy - 1.2), (hx + dx + 0.8, hy + 1.6), (hx + dx - 0.8, hy + 1.6)], cu, outline=cu_dark, width=0.2)
        c.poly([(hx + dx - 1.0, oy + 14), (hx + dx + 1.0, oy + 14), (hx + dx + 1.0, oy + 17.5), (hx + dx - 1.0, oy + 17.5)], cu, outline=cu_dark, width=0.2)
    # cables to the machine
    c.line([(hx - 2.6, oy + 17.5), (hx - 2.6, oy + 19), (2.5, oy + 19)], (20, 20, 20, 255), 0.6)
    c.line([(hx + 2.6, oy + 17.5), (hx + 2.6, oy + 19), (21.5, oy + 19)], (20, 20, 20, 255), 0.6)
    # blade: from the hinge down into the clips (on) or raised up (off)
    ang = math.radians(90 if state == 1 else -70)     # 90 = pointing down
    length = 9.0
    tip = (hx + math.cos(ang) * 0.0 + (0 if state == 1 else 3.0), hy + math.sin(ang) * length)
    for dx in (-2.6, 2.6):
        c.line([(hx + dx, hy), (tip[0] + dx, tip[1])], (226, 150, 80, 255), 0.75)
    # handle bar with an insulated grip
    c.line([(tip[0] - 3.4, tip[1]), (tip[0] + 3.4, tip[1])], (40, 30, 26, 255), 0.9)
    c.poly([(tip[0] - 1.2, tip[1] - 0.3), (tip[0] + 1.2, tip[1] - 0.3), (tip[0] + 1.0, tip[1] + (2.6 if state == 1 else -2.6)), (tip[0] - 1.0, tip[1] + (2.6 if state == 1 else -2.6))], (24, 22, 22, 255))
    for dx in (-2.6, 2.6):
        c.circle(hx + dx, hy, 0.7, (240, 200, 140, 255))
    out = c.result()
    if state == 1:
        out = _glow(out, sc, (hx, oy + 14.5), (120, 170, 255), radius=2.2, strength=0.9)
    return out


def _glow(img, sc, centre, rgb, radius=3.0, strength=0.8):
    """Soft light around centre (engine pixels), composited over the image."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / sc
    d = np.hypot(xx - centre[0], yy - centre[1]) / radius
    g = np.clip(np.exp(-d * d * 2.2) * strength, 0, 1)
    layer = np.zeros_like(img)
    layer[..., :3] = rgb
    layer[..., 3] = g * 200
    a = Image.fromarray(img.clip(0, 255).astype(np.uint8), 'RGBA')
    b = Image.fromarray(layer.clip(0, 255).astype(np.uint8), 'RGBA')
    return np.asarray(Image.alpha_composite(a, b), np.float32)


BRASS = (150, 112, 52, 255)
BRASS_LIGHT = (214, 172, 92, 255)
BRASS_DARK = (70, 48, 20, 255)


def _rrect(c, x0, y0, x1, y1, r, fill, outline=None, width=0.3):
    c.d.rounded_rectangle(c.P([(x0, y0), (x1, y1)]), radius=r * c.U, fill=fill,
                          outline=outline, width=max(1, int(width * c.U)) if outline else 0)


def doorbell(state, sc):
    """Doorbell (original image 9, 24x19): yellow warning plate with black hazard stripes and
    a big push button. The button is drawn in neutral greys: the renderer tints it with the
    colour of the door it opens. 0 = waiting, 1 = pressed (door open): button sunk and lit.
    Box 24x22, placed 2 above the original position."""
    c = Canvas(24, 22, sc)
    YEL, YEL_D = (236, 190, 40, 255), (120, 84, 10, 255)
    _rrect(c, 1.5, 1.5, 22.5, 20.5, 2.2, YEL, outline=(40, 30, 8, 255), width=0.5)
    # hazard stripes along the top and the bottom edge
    s = c.layer()
    for k in range(-2, 14):
        x = 1.5 + k * 2.4
        for y0, y1 in ((1.5, 4.2), (17.8, 20.5)):
            s.poly([(x, y1), (x + 1.2, y1), (x + 1.2 + (y1 - y0), y0), (x + (y1 - y0), y0)], (24, 20, 14, 255))
    c.paste(s, lambda: c.mask([[(2.0, 2.0), (22.0, 2.0), (22.0, 20.0), (2.0, 20.0)]]))
    c.line([(2.2, 4.4), (21.8, 4.4)], YEL_D, 0.3)
    c.line([(2.2, 17.6), (21.8, 17.6)], YEL_D, 0.3)
    for x, y in [(3.2, 11.0), (20.8, 11.0)]:
        c.circle(x, y, 0.55, (90, 70, 20, 255))
    # brass bezel and the button (neutral: tinted with the door colour)
    cx, cy = 12.0, 11.0
    c.circle(cx, cy, 5.6, BRASS_DARK)
    c.circle(cx, cy, 5.0, BRASS, outline=BRASS_LIGHT, width=0.35)
    c.circle(cx, cy, 3.9, (30, 30, 32, 255))
    if state == 0:
        c.circle(cx, cy + 0.5, 3.5, (70, 70, 70, 255))
        c.circle(cx, cy - 0.2, 3.3, (150, 150, 150, 255))
        c.circle(cx - 0.3, cy - 0.6, 2.4, (190, 190, 190, 255))
        c.circle(cx - 1.3, cy - 1.6, 0.8, (255, 255, 255, 230))
        return c.result()
    c.circle(cx, cy + 0.3, 3.0, (150, 150, 150, 255))
    c.circle(cx, cy + 0.3, 2.4, (210, 210, 210, 255))
    c.circle(cx - 0.8, cy - 0.5, 0.7, (255, 255, 255, 230))
    return _glow(c.result(), sc, (cx, cy), (200, 200, 200), radius=4.5, strength=0.55)


def forcefield_timer(state, sc):
    """Forcefield timer (original images 63 outside, 24x22, and 64 inside): octagonal brass
    dial with a ring of 8 lamps and a hand. 0 = idle (field on): lamps green, hand at the top;
    8..1 = countdown after the button was pressed (field off): the lit amber lamps are the
    time left and the hand sweeps round. Box 24x22 on the original position."""
    c = Canvas(24, 22, sc)
    cx, cy = 12.0, 11.0
    def octagon(r):
        return [(cx + r * math.cos(math.radians(22.5 + 45 * k)), cy + r * 0.92 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    c.poly(octagon(11.0), BRASS_DARK)
    c.poly(octagon(10.3), BRASS, outline=BRASS_LIGHT, width=0.4)
    c.poly(octagon(8.2), (28, 26, 30, 255), outline=BRASS_DARK, width=0.4)
    c.poly(octagon(4.0), (44, 40, 46, 255))
    for k in range(8):                                   # bolts on the octagon corners
        a = math.radians(22.5 + 45 * k)
        c.circle(cx + 9.3 * math.cos(a), cy + 9.3 * 0.92 * math.sin(a), 0.4, BRASS_LIGHT)
    lamps = []
    for k in range(8):                                   # lamps clockwise from the top
        a = math.radians(-90 + 45 * k)
        x, y = cx + 6.3 * math.cos(a), cy + 6.3 * 0.92 * math.sin(a)
        if state == 0:
            col, on = (90, 255, 110), True
        else:
            on = k >= 8 - state
            col = (255, 170, 40)
        c.circle(x, y, 1.35, (16, 14, 14, 255))
        c.circle(x, y, 1.05, (col if on else tuple(int(v * 0.22) for v in col)) + (255,))
        if on:
            c.circle(x - 0.35, y - 0.35, 0.35, (255, 255, 255, 200))
            lamps.append((x, y, col))
    # hand
    t = 0.0 if state == 0 else (8 - state) / 8.0
    a = math.radians(-90 + 360 * t)
    c.line([(cx, cy), (cx + 4.6 * math.cos(a), cy + 4.6 * 0.92 * math.sin(a))], (230, 60, 40, 255), 0.6)
    c.circle(cx, cy, 1.0, BRASS_LIGHT, outline=BRASS_DARK, width=0.25)
    out = c.result()
    for x, y, col in lamps:
        out = _glow(out, sc, (x, y), col, radius=1.6, strength=0.35)
    return out


def _arrow(c, cx, cy, d, size, fill, outline):
    """Triangle pointing d = 'u','d','l','r'."""
    s = size
    pts = {'u': [(cx, cy - s), (cx + s, cy + s * 0.7), (cx - s, cy + s * 0.7)],
           'd': [(cx, cy + s), (cx + s, cy - s * 0.7), (cx - s, cy - s * 0.7)],
           'l': [(cx - s, cy), (cx + s * 0.7, cy - s), (cx + s * 0.7, cy + s)],
           'r': [(cx + s, cy), (cx - s * 0.7, cy - s), (cx - s * 0.7, cy + s)]}[d]
    c.poly(pts, fill, outline=outline, width=0.3)


def raygun_control(state, sc):
    """Ray gun control (original image 109, 16x23, arrows lit by image 110): steel panel
    with an up and a down push button and a red fire button between them.
    0 = idle, 1 = moving up (upper arrow lit), 2 = moving down (lower arrow lit).
    Box 16x24 on the original position."""
    c = Canvas(16, 24, sc)
    _rrect(c, 1.0, 0.8, 15.0, 23.2, 1.6, (70, 76, 84, 255), outline=(22, 24, 28, 255), width=0.45)
    _rrect(c, 2.0, 1.8, 14.0, 22.2, 1.0, (96, 104, 114, 255))
    for x, y in [(3.0, 2.8), (13.0, 2.8), (3.0, 21.2), (13.0, 21.2)]:
        c.circle(x, y, 0.45, (170, 176, 184, 255))
    lit = (110, 255, 120)
    for d, y, on in (('u', 5.6, state == 1), ('d', 18.4, state == 2)):
        c.circle(8, y, 3.4, (30, 32, 36, 255))
        col = lit if on else (52, 70, 56)
        _arrow(c, 8, y + (0.4 if d == 'u' else -0.4), d, 2.3, col + (255,), (16, 18, 18, 255))
    # fire button
    c.circle(8, 12.0, 2.2, (40, 20, 18, 255))
    c.circle(8, 11.8, 1.7, (210, 40, 30, 255))
    c.circle(7.4, 11.2, 0.5, (255, 200, 190, 220))
    out = c.result()
    if state:
        out = _glow(out, sc, (8, 5.6 if state == 1 else 18.4), lit, radius=3.0, strength=0.5)
    return out


def conveyor_control(state, sc):
    """Conveyor control (original images 130, 24x8 with the two arrows, and 131 below):
    yellow-and-black striped box (like the belt) with a left and a right lamp and a lever.
    0 = belt stopped, 1 = moving left, 2 = moving right. Box 24x12 on the original position."""
    c = Canvas(24, 12, sc)
    _rrect(c, 0.8, 0.8, 23.2, 11.2, 1.4, (60, 60, 64, 255), outline=(20, 20, 22, 255), width=0.45)
    s = c.layer()
    for k in range(-2, 14):
        x = 0.8 + k * 2.4
        s.poly([(x, 11.2), (x + 1.2, 11.2), (x + 2.4, 9.6), (x + 1.2, 9.6)], (236, 190, 40, 255))
    c.paste(s, lambda: c.mask([[(1.2, 9.6), (22.8, 9.6), (22.8, 10.9), (1.2, 10.9)]]))
    lit = (110, 255, 120)
    for d, x, on in (('l', 4.6, state == 1), ('r', 19.4, state == 2)):
        c.circle(x, 5.0, 3.0, (26, 28, 30, 255))
        col = lit if on else (52, 70, 56)
        _arrow(c, x, 5.0, d, 2.0, col + (255,), (14, 16, 16, 255))
    # lever on a brass hub: left, upright (stopped) or right
    hx, hy = 12.0, 7.6
    ang = math.radians({0: -90, 1: -135, 2: -45}[state])
    tx, ty = hx + 5.2 * math.cos(ang), hy + 5.2 * math.sin(ang)
    c.line([(hx, hy), (tx, ty)], (36, 36, 40, 255), 0.75)
    c.circle(tx, ty, 1.2, (200, 40, 30, 255), outline=(60, 12, 10, 255), width=0.25)
    c.circle(hx, hy, 1.5, BRASS, outline=BRASS_DARK, width=0.3)
    out = c.result()
    if state:
        out = _glow(out, sc, (4.6 if state == 1 else 19.4, 5.0), lit, radius=2.6, strength=0.5)
    return out
