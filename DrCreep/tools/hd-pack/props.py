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


STEEL_P = (96, 100, 108)
STEEL_P_LIGHT = (176, 182, 192)
STEEL_P_DARK = (30, 32, 38)
HAZARD = (232, 176, 30, 255)


def trapdoor(state, sc, states=7):
    """Trapdoor in a walkway: riveted steel hatch, no warning signs; the only colour is a band of
    yellow and black hazard paint on the front face of the walkway under the opening.
    0 = closed (two riveted plates flush with the stone, in a riveted steel frame),
    1..states-1 the hatch swinging down on its back hinge, states = open (hatch hanging under
    the walkway, dark pit). Box: 32x32 engine pixels, placed 4 left and 4 above the original
    position; the opening is the parallelogram back (12..28, 4) - front (6..22, 10), the
    walkway front face is y 10..12. 0.45.0: the edges follow the slab joints of the walkways
    (x + y = 0 mod 8 on the walking surface, x = 6 mod 8 on the front face, in box
    coordinates), so on tiled walkways the hatch covers exactly two slabs."""
    c = Canvas(32, 32, sc)
    B0, B1 = (12.0, 4.0), (28.0, 4.0)            # hinge (back edge)
    F0, F1 = (6.0, 10.0), (22.0, 10.0)           # front edge when closed
    hole = [B0, B1, F1, F0]
    theta = (math.pi / 2) * min(state, states) / states
    v = (F0[0] - B0[0], F0[1] - B0[1])
    L = 15.0                                     # length of the hatch hanging down
    def front(b):
        return (b[0] + v[0] * math.cos(theta), b[1] + v[1] * math.cos(theta) + L * math.sin(theta))
    if state > 0:
        # the pit: dark, the inner back wall of the slab a little lighter
        c.poly(hole, PIT)
        c.poly([B0, B1, _lerp(B1, F1, 0.3), _lerp(B0, F0, 0.3)], (26, 24, 30, 255))
        c.line([_lerp(B0, F0, 0.3), _lerp(B1, F1, 0.3)], (48, 46, 54, 255), 0.2)
    q0, q1 = front(B0), front(B1)
    def on_panel(s, t):                          # s along the hinge, t towards the free edge
        return _lerp(_lerp(B0, B1, s), _lerp(q0, q1, s), t)
    shade = 1.0 - 0.3 * math.sin(theta)          # turning away from the light
    sh = lambda col, k=1.0: tuple(int(min(255, v * shade * k)) for v in col) + (255,)
    p = c.layer()
    # two plates side by side with a seam, bevelled edges
    for s0, s1 in ((0.0, 0.5), (0.5, 1.0)):
        quad = [on_panel(s0 + 0.015, 0.02), on_panel(s1 - 0.015, 0.02), on_panel(s1 - 0.015, 0.98), on_panel(s0 + 0.015, 0.98)]
        p.poly(quad, sh(STEEL_P), outline=sh(STEEL_P_DARK), width=0.25)
        # lit edge towards the light (back/left), brushed streaks
        p.line([on_panel(s0 + 0.04, 0.08), on_panel(s1 - 0.04, 0.08)], sh(STEEL_P_LIGHT, 0.95), 0.22)
        p.line([on_panel(s0 + 0.04, 0.08), on_panel(s0 + 0.04, 0.92)], sh(STEEL_P_LIGHT, 0.8), 0.18)
        for t in (0.35, 0.6):
            p.line([on_panel(s0 + 0.1, t), on_panel(s1 - 0.12, t + 0.05)], sh(STEEL_P, 1.18), 0.12)
        # rivets along the edges
        for k in range(4):
            ss = s0 + 0.07 + k * (s1 - s0 - 0.14) / 3
            for t in (0.16, 0.84):
                x, y = on_panel(ss, t)
                p.circle(x + 0.08, y + 0.1, 0.36, sh(STEEL_P_DARK))
                p.circle(x, y, 0.3, sh(STEEL_P_LIGHT))
        for t in (0.5,):
            for ss in (s0 + 0.07, s1 - 0.07):
                x, y = on_panel(ss, t)
                p.circle(x + 0.08, y + 0.1, 0.36, sh(STEEL_P_DARK))
                p.circle(x, y, 0.3, sh(STEEL_P_LIGHT))
    # thickness of the free edge while it swings down
    if 0 < state:
        e0, e1 = on_panel(0.0, 1.0), on_panel(1.0, 1.0)
        p.poly([e0, e1, (e1[0], e1[1] + 0.6), (e0[0], e0[1] + 0.6)], sh(STEEL_P_DARK, 1.6))
    if state == 0:
        c.paste(p)
    else:
        # the hatch is visible inside the opening and under the walkway (behind its front face)
        c.paste(p, lambda: c.mask([hole], below=12.0))
    # riveted steel frame around the opening
    c.line(hole + [hole[0]], STEEL_P_DARK + (255,), 0.75)
    c.line(hole + [hole[0]], (124, 128, 136, 255), 0.4)
    c.line([B0, B1], (190, 196, 206, 255), 0.25)                    # lit back edge
    for t in (0.0, 1.0):
        for s in (0.1, 0.5, 0.9):
            x, y = _lerp(_lerp(B0, F0, t), _lerp(B1, F1, t), s)
            c.circle(x, y, 0.28, (200, 204, 212, 255))
    for b in (_lerp(B0, B1, 0.22), _lerp(B0, B1, 0.78)):          # hinge knuckles
        c.d.rounded_rectangle(c.P([(b[0] - 1.1, b[1] - 0.55), (b[0] + 1.1, b[1] + 0.55)]), radius=0.4 * c.U,
                              fill=(70, 72, 80, 255), outline=STEEL_P_DARK + (255,), width=max(1, int(0.12 * c.U)))
        c.line([(b[0] - 0.9, b[1] - 0.2), (b[0] + 0.9, b[1] - 0.2)], (170, 174, 184, 255), 0.15)
    # hazard paint on the front face of the walkway, under the opening (the only colour)
    band = [(F0[0], 10.25), (F1[0], 10.25), (F1[0], 11.85), (F0[0], 11.85)]
    c.poly(band, (18, 18, 20, 255))
    st = c.layer()
    for n in range(-2, 9):
        x = F0[0] + n * 2.0
        st.poly([(x, 11.85), (x + 1.0, 11.85), (x + 2.6, 10.25), (x + 1.6, 10.25)], HAZARD)
    c.paste(st, lambda: c.mask([[(F0[0] + 0.15, 10.4), (F1[0] - 0.15, 10.4), (F1[0] - 0.15, 11.7), (F0[0] + 0.15, 11.7)]]))
    c.line(band + [band[0]], STEEL_P_DARK + (255,), 0.2)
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
    """Ray gun control (original image 109, 16x23, arrows lit by image 110): brass panel with
    a joystick lever in a vertical slot between an UP and a DOWN arrow lamp, so it reads as
    "push up / pull down to move the gun". The lever follows the gun:
    0 = idle (lever centred), 1 = moving up (lever up, upper arrow lit),
    2 = moving down (lever down, lower arrow lit). Box 16x24 on the original position."""
    c = Canvas(16, 24, sc)
    # brass frame with a dark steel face (like the trapdoor control panels)
    _rrect(c, 1.0, 0.6, 15.0, 23.4, 1.6, BRASS, outline=BRASS_DARK, width=0.45)
    c.line([(2.4, 1.1), (13.6, 1.1)], BRASS_LIGHT, 0.3)
    _rrect(c, 2.3, 1.9, 13.7, 22.1, 1.0, (44, 46, 52, 255), outline=(18, 18, 22, 255), width=0.3)
    for x, y in [(1.9, 1.5), (14.1, 1.5), (1.9, 22.5), (14.1, 22.5)]:
        c.circle(x, y, 0.4, BRASS_LIGHT, outline=BRASS_DARK, width=0.1)
    lit, off = (110, 255, 120), (48, 66, 52)
    # arrow lamps
    for d, y, on in (('u', 4.6, state == 1), ('d', 19.4, state == 2)):
        c.circle(8, y, 2.5, (20, 22, 24, 255), outline=BRASS_DARK, width=0.25)
        _arrow(c, 8, y + (0.3 if d == 'u' else -0.3), d, 1.8, (lit if on else off) + (255,), (12, 14, 14, 255))
    # lever slot with chevrons pointing away from the centre
    _rrect(c, 6.9, 7.6, 9.1, 16.4, 1.0, (10, 10, 12, 255), outline=(90, 92, 100, 255), width=0.2)
    for y, up in ((8.9, True), (15.1, False)):
        for x0, x1 in ((4.2, 5.8), (10.2, 11.8)):
            cy0, cy1 = (y + 0.5, y - 0.3) if up else (y - 0.5, y + 0.3)
            c.line([(x0, cy0), ((x0 + x1) / 2, cy1), (x1, cy0)], (120, 124, 132, 255), 0.25)
    # lever: shaft from the pivot to the knob, red ball knob
    ky = {0: 12.0, 1: 8.6, 2: 15.4}[state]
    c.circle(8, 12.0, 1.1, (70, 72, 80, 255))
    if state:
        c.line([(8, 12.0), (8, ky)], (170, 172, 180, 255), 0.75)
        c.line([(7.75, 12.0), (7.75, ky)], (230, 232, 238, 255), 0.2)
    c.circle(8.25, ky + 0.35, 1.55, (0, 0, 0, 120))
    c.circle(8, ky, 1.55, (200, 36, 28, 255), outline=(70, 10, 8, 255), width=0.2)
    c.circle(7.5, ky - 0.5, 0.5, (255, 200, 190, 230))
    out = c.result()
    if state:
        out = _glow(out, sc, (8, 4.6 if state == 1 else 19.4), lit, radius=3.0, strength=0.55)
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


# Force field emitter: a red bar crossing the walkway in depth, as the field sheet below it
# (box coordinates; the box is the "emettitore" object, 20x16 placed 4 left and 3 above the
# original image, i.e. 4 right and 5 below the field sprite's top left corner)
EMIT_FRONT = (4.0, 10.0, 7.1, 11.1)     # front face x0, x1, y0, y1 (0.59.1: 2.5 px higher,
                                        # the figures pass under it instead of over it)
EMIT_DEPTH = 6.0                        # the walkway depth (the field sheet is as deep)


def emitter(state, sc):
    """Forcefield emitter (original image 62): a red enamelled bar that crosses the walkway in
    depth, seen in the oblique projection of the rooms (front face, top face receding up and
    to the right, right side face), hung from a steel plate on the wall by two rods, with
    copper coils wrapped around it and orange vents on the front. The field sheet comes out
    of its underside (the slit is hidden; with state 1 its light spills from the bottom
    edges). 1 = field on, 0 = off."""
    c = Canvas(20, 16, sc)
    RED, RED_D, RED_L, RED_S, RED_T = (176, 34, 30, 255), (60, 10, 10, 255), (236, 96, 74, 255), (118, 22, 20, 255), (204, 58, 48, 255)
    x0, x1, y0, y1 = EMIT_FRONT
    D = EMIT_DEPTH
    # wall plate and the two hanging rods (behind the bar)
    c.poly([(x1 - 0.6, 0.6), (x1 + D + 0.6, 0.6), (x1 + D + 0.6, 2.4), (x1 - 0.6, 2.4)], (64, 64, 70, 255), outline=(24, 24, 28, 255), width=0.25)
    for z in (1.6, 4.4):
        rx = x0 + 3 + z
        c.line([(rx, 2.0), (rx, y0 - z + 0.2)], (40, 40, 46, 255), 0.7)
        c.line([(rx - 0.15, 2.0), (rx - 0.15, y0 - z + 0.2)], (130, 132, 140, 255), 0.2)
    for z in (1.6, 4.4):
        c.circle(x0 + 3 + z, 1.5, 0.35, (150, 150, 158, 255), outline=(24, 24, 28, 255), width=0.1)
    # top face, side face, front face
    top = [(x0, y0), (x1, y0), (x1 + D, y0 - D), (x0 + D, y0 - D)]
    side = [(x1, y0), (x1 + D, y0 - D), (x1 + D, y1 - D), (x1, y1)]
    front = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    c.poly(top, RED_T, outline=RED_D, width=0.3)
    c.poly(side, RED_S, outline=RED_D, width=0.3)
    c.poly(front, RED, outline=RED_D, width=0.35)
    c.line([(x0 + 0.3, y0 + 0.35), (x1 - 0.3, y0 + 0.35)], RED_L, 0.3)         # lit top edge
    c.line([(x0 + 0.35, y0 + 0.5), (x0 + 0.35, y1 - 0.4)], RED_L, 0.25)        # lit left edge
    # copper coils wrapped around the bar (rings at three depths: over the top and the side)
    for z in (1.8, 3.0, 4.2):
        cu, cl = (196, 116, 52, 255), (250, 186, 116, 255)
        c.line([(x0 + z, y0 - z), (x1 + z, y0 - z)], cu, 0.55)
        c.line([(x0 + z, y0 - z - 0.18), (x1 + z - 0.4, y0 - z - 0.18)], cl, 0.16)
        c.line([(x1 + z, y0 - z), (x1 + z, y1 - z)], (150, 84, 36, 255), 0.55)
    # orange vents on the front face
    for k in range(3):
        y = y0 + 1.0 + k * 1.0
        c.line([(x0 + 0.9, y), (x0 + 2.4, y)], (236, 150, 50, 255), 0.42)
        c.line([(x1 - 2.4, y), (x1 - 0.9, y)], (236, 150, 50, 255), 0.42)
    # the slit under the bar: a thin dark (off) or glowing (on) line along the visible bottom edges
    lit = (150, 255, 220, 255) if state else (30, 44, 40, 255)
    c.line([(x0 + 1.0, y1 - 0.15), (x1, y1 - 0.15)], lit, 0.3)
    c.line([(x1, y1 - 0.15), (x1 + D - 0.6, y1 - D + 0.45)], lit, 0.3)
    out = c.result()
    if state:
        cx = x0 + (x1 - x0) / 2
        out = _glow(out, sc, (cx, y1 + 0.3), (60, 240, 200), radius=2.6, strength=0.55)
        out = _glow(out, sc, (cx + D / 2, y1 - D / 2 + 0.3), (60, 240, 200), radius=2.4, strength=0.4)
    return out


# Where the beam of a force field lands: a receiver set into the top of the walkway below.
# Object "base_campo" at the emitter position (as the "emettitore" object), box 24x16 placed
# 6 left and 20 below: the walkway under the field has its top face on rows 4..10 of the box
# and its front face on rows 10..12; the beam (x 12) lands in the middle of the top face.
FIELD_BASE_W, FIELD_BASE_H, FIELD_BASE_DX, FIELD_BASE_DY = 24, 16, -6, 20
FIELD_LAND = (12.0, 7.0)          # centre of the receiver on the walkway top (box coordinates)
FIELD_LENS_H = 1.1                # height of the receiver above the walkway top


def _floor_ellipse(cx, cy, a, b, n=48, lift=0.0):
    """Circle-like ellipse lying on the walkway top in the oblique projection: a (along x) and
    b (depth) radii; depth moves 1 px right and 1 px up for each px (as the walkway seams)."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        u, z = a * math.cos(t), b * math.sin(t)
        pts.append((cx + u + z, cy - z - lift))
    return pts


def field_base(part, state, sc, frame=0, scorch=True):
    """Receiver under a force field. part 'dietro': the steel ring set into the walkway, drawn
    behind the sprites (the beam lands on its lens); part 'luce': additive light where the
    beam hits (state 1 only, four flickering frames), drawn in front."""
    W, H = FIELD_BASE_W, FIELD_BASE_H
    cx, cy = FIELD_LAND
    c = Canvas(W, H, sc)
    if part == 'davanti':
        # (0.54.0) the ring's front half (side band and the near half of its rim), drawn over a
        # figure standing on the receiver, whose feet are in the middle of the ring
        full = field_base('dietro', state, sc, scorch=False)
        yy = (np.arange(full.shape[0], dtype=np.float32) + 0.5) / sc
        k = np.clip((yy - (cy - FIELD_LENS_H)) * sc / 1.0 + 0.5, 0, 1)
        # not the lens in the middle: the feet stand on it
        out = full.copy()
        out[..., 3] *= k[:, None]
        q = Canvas(W, H, sc)
        q.poly(_floor_ellipse(cx, cy, 2.6, 1.6, lift=FIELD_LENS_H), (255, 255, 255, 255))
        lens = q.result()[..., 3] / 255.0
        out[..., 3] *= 1 - lens
        out[..., :3] *= (out[..., 3:] > 0)
        return out
    if part == 'dietro':
        # soot / scorch on the slab around the receiver
        A, B, L = 3.4, 2.2, FIELD_LENS_H
        if scorch:
            q = c.layer()
            q.poly(_floor_ellipse(cx, cy, 5.6, 2.9), (20, 22, 18, 90))
            c.paste(q)
        # side band of the short cylinder (front half), then the top ring
        top = _floor_ellipse(cx, cy, A, B, lift=L)
        bot = _floor_ellipse(cx, cy, A, B)
        n = len(top)
        front = [k for k in range(n) if math.sin(2 * math.pi * k / n) <= 0.05]
        band = [bot[k] for k in front] + [top[k] for k in reversed(front)]
        c.poly(band, (70, 74, 82, 255), outline=(20, 20, 24, 255), width=0.18)
        c.poly(top, (128, 134, 144, 255), outline=(30, 32, 36, 255), width=0.2)
        c.poly(_floor_ellipse(cx, cy, A - 0.5, B - 0.35, lift=L), (96, 100, 110, 255))
        # rivets on the ring
        for k in range(6):
            t = 2 * math.pi * (k + 0.5) / 6
            u, z = (A - 0.25) * math.cos(t), (B - 0.2) * math.sin(t)
            c.circle(cx + u + z, cy - z - L, 0.22, (190, 196, 206, 255), outline=(30, 30, 34, 255), width=0.06)
        # lens in the middle: glowing green when the field is on, dark glass when off
        lens = (110, 255, 140, 255) if state else (30, 58, 40, 255)
        c.poly(_floor_ellipse(cx, cy, 1.8, 1.15, lift=L + 0.05), (16, 20, 18, 255))
        c.poly(_floor_ellipse(cx, cy, 1.45, 0.9, lift=L + 0.1), lens)
        c.circle(cx - 0.5, cy - L - 0.35, 0.3, (255, 255, 255, 200 if state else 90))
        # light catching the front lip
        c.line([bot[k] for k in front[len(front) // 4: 3 * len(front) // 4]], (160, 166, 176, 255), 0.15)
        return c.result()
    # additive light: a pool on the walkway top (flattened like the receiver) and a flare
    out = np.zeros((H * sc, W * sc, 4), np.float32)
    if not state:
        return out
    yy, xx = np.mgrid[0:H * sc, 0:W * sc].astype(np.float32) / sc + 0.5 / sc
    flick = (1.0, 0.82, 0.93, 0.74)[frame % 4]
    # pool: distance in floor coordinates (undo the oblique shear)
    z = (cy - FIELD_LENS_H - yy)
    u = xx - cx - z
    d_pool = np.hypot(u / 5.0, z / 2.6)
    pool = np.exp(-d_pool * d_pool * 1.6) * 0.75
    pool *= (yy <= cy + 2.6)                       # stays on the slab (front edge of the walkway)
    flare = np.exp(-(((xx - cx) / 1.3) ** 2 + ((yy - (cy - FIELD_LENS_H)) / 1.0) ** 2)) * 1.0
    g = np.clip((pool + flare) * flick, 0, 1)
    out[..., 0] = 90 * g + 120 * flare * flick
    out[..., 1] = 255 * g
    out[..., 2] = 140 * g + 100 * flare * flick
    out[..., 3] = 255
    return np.clip(out, 0, 255)


def tomb(state, sc):
    """Mummy tomb (original: 5x3 bricks, image 66, with the middle of the second row opened,
    image 67): sandstone niche with carved hieroglyphs and a painted gold sarcophagus lid.
    1 = open: the lid is gone, a dark niche. Box 44x28, placed 2 left and 4 above."""
    c = Canvas(44, 28, sc)
    SAND, SAND_D, SAND_L = (176, 140, 88, 255), (96, 70, 40, 255), (218, 186, 126, 255)
    # cornice and pillars
    c.poly([(0.6, 0.6), (43.4, 0.6), (42.0, 4.0), (2.0, 4.0)], SAND_L, outline=SAND_D, width=0.35)
    c.poly([(2.0, 4.0), (42.0, 4.0), (42.0, 27.6), (2.0, 27.6)], SAND, outline=SAND_D, width=0.35)
    # stone joints
    for y in (11.0, 19.5):
        c.line([(2.2, y), (41.8, y)], SAND_D, 0.3)
    for x, y0, y1 in [(9, 4, 11), (22, 4, 11), (35, 4, 11), (15, 11, 19.5), (29, 11, 19.5), (9, 19.5, 27.6), (22, 19.5, 27.6), (35, 19.5, 27.6)]:
        c.line([(x, y0), (x, y1)], SAND_D, 0.3)
    # carved glyphs (eyes, birds, ankhs) on the side stones
    def glyph(x, y, kind):
        col = (110, 80, 44, 255)
        if kind == 0:                                                    # eye
            c.d.ellipse(c.P([(x - 1.4, y - 0.7), (x + 1.4, y + 0.7)]), outline=col, width=max(1, int(0.3 * c.U)))
            c.circle(x, y, 0.35, col)
            c.line([(x, y + 0.7), (x - 0.6, y + 1.8)], col, 0.3)
        elif kind == 1:                                                  # ankh
            c.d.ellipse(c.P([(x - 0.6, y - 1.8), (x + 0.6, y - 0.6)]), outline=col, width=max(1, int(0.3 * c.U)))
            c.line([(x, y - 0.6), (x, y + 1.8)], col, 0.3)
            c.line([(x - 1.0, y - 0.2), (x + 1.0, y - 0.2)], col, 0.3)
        else:                                                            # bird
            c.line([(x - 1.2, y + 1.0), (x, y - 0.4), (x + 1.2, y - 0.6)], col, 0.3)
            c.circle(x + 1.2, y - 0.9, 0.35, col)
    for (x, y), k in zip([(5.5, 7.5), (15.5, 7.5), (28.5, 7.5), (38.5, 7.5), (5.5, 15.2), (38.5, 15.2),
                          (5.5, 23.5), (15.5, 23.5), (28.5, 23.5), (38.5, 23.5)], [0, 1, 2, 1, 2, 0, 1, 0, 2, 1]):
        glyph(x, y, k)
    # the niche (where the mummy comes out): x 10..34, y 11..20
    c.poly([(10.0, 11.4), (34.0, 11.4), (34.0, 19.5), (10.0, 19.5)], SAND_D)
    if state == 0:
        # gold sarcophagus lid lying in the niche
        GOLD, GOLD_D, BLUE = (222, 170, 60, 255), (120, 80, 20, 255), (40, 70, 150, 255)
        c.d.rounded_rectangle(c.P([(10.8, 12.0), (33.2, 19.0)]), radius=3.2 * c.U, fill=GOLD,
                              outline=GOLD_D, width=max(1, int(0.3 * c.U)))
        for x in range(15, 27, 2):                                       # bands of the wrapping
            c.line([(x, 12.4), (x, 18.6)], BLUE, 0.5)
        c.circle(29.5, 15.5, 2.6, (200, 150, 80, 255), outline=GOLD_D, width=0.25)   # face
        c.poly([(27.6, 13.2), (31.4, 13.2), (32.6, 17.8), (26.4, 17.8)], None, outline=BLUE, width=0.6)  # headdress
        c.circle(28.8, 15.0, 0.35, (20, 20, 30, 255)); c.circle(30.2, 15.0, 0.35, (20, 20, 30, 255))
        c.line([(29.5, 17.6), (29.5, 18.8)], BLUE, 0.6)
        c.line([(11.5, 12.6), (32.5, 12.6)], (255, 230, 150, 200), 0.3)
    else:
        # open: dark niche, the lid's shadow, cobwebs
        c.poly([(10.6, 12.0), (33.4, 12.0), (33.4, 19.0), (10.6, 19.0)], (12, 10, 10, 255))
        c.poly([(10.6, 12.0), (33.4, 12.0), (32.0, 13.6), (12.0, 13.6)], (34, 28, 22, 255))
        web = (200, 200, 210, 110)
        c.line([(10.8, 15.0), (13.6, 12.2)], web, 0.2)
        c.line([(10.8, 13.4), (12.2, 12.2)], web, 0.2)
        c.line([(33.2, 15.4), (30.4, 12.2)], web, 0.2)
    # steps / base
    c.poly([(1.0, 26.0), (43.0, 26.0), (43.0, 28.0), (1.0, 28.0)], SAND_D)
    return c.result()


def lock_boss(sc, w=24, h=23):
    """(0.25.2) Lock: a domed enamel boss fixed to the wall with a brass escutcheon and the
    keyhole. The enamel is neutral grey, so the renderer tints it with the key colour ("tinta
    gfx 88 2"); the brass is saturated and keeps its colour. Light from the upper left."""
    U = sc * K
    H, W = h * U, w * U
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (xx + 0.5) / U, (yy + 0.5) / U
    out = np.zeros((H, W, 4), np.float32)
    cx, cy, R = w / 2.0, h / 2.0 - 0.3, 8.6

    def over(rgb, a):
        a = np.clip(a, 0, 1)[..., None]
        out[..., :3] = out[..., :3] * (1 - a) + np.asarray(rgb, np.float32) * a
        out[..., 3:] = out[..., 3:] * (1 - a) + 255 * a

    # cast shadow on the wall (lower right)
    d = np.hypot(x - cx - 1.1, y - cy - 1.3)
    sh = np.clip((R + 1.2 - d) / 2.0, 0, 1) * 0.55
    out[..., 3] = sh * 255
    # iron rim ring (dark, neutral: tinted darker)
    d = np.hypot(x - cx, y - cy)
    ring = np.clip((R + 0.5 - d) * U / 2, 0, 1)
    nx, ny = (x - cx) / R, (y - cy) / R
    lam = np.clip(-(nx * -0.6 + ny * -0.8), -1, 1)       # >0 lit (upper left)
    over(np.stack([60 + 40 * -lam] * 3, -1), ring)
    # dome of enamel: sphere shading
    r2 = R - 1.1
    inside = np.clip((r2 - d) * U / 2, 0, 1)
    nz = np.sqrt(np.clip(1 - (d / r2) ** 2, 0, 1))
    Lx, Ly, Lz = -0.5, -0.6, 0.62
    diff = np.clip(((x - cx) / r2) * Lx + ((y - cy) / r2) * Ly + nz * Lz, 0, 1)
    spec = np.clip(np.hypot(x - (cx - r2 * 0.38), y - (cy - r2 * 0.45)) / (r2 * 0.28), 0, 1)
    spec = (1 - spec) ** 2
    rng = np.random.default_rng(88)
    grime = ndimage_blur(rng.random((H, W)).astype(np.float32), U * 0.35)
    grime = (grime - grime.mean()) / (grime.std() + 1e-6)
    v = 0.30 + 0.55 * diff - 0.025 * grime
    v = v + 0.5 * spec * (1 - v)
    over(np.stack([v * 255] * 3, -1), inside)
    # four small rivets on the rim
    for ang in (45, 135, 225, 315):
        px, py = cx + (R - 0.3) * math.cos(math.radians(ang)), cy + (R - 0.3) * math.sin(math.radians(ang))
        dd = np.hypot(x - px, y - py)
        over((70, 70, 72), np.clip((0.75 - dd) * U / 2, 0, 1))
        over((190, 190, 194), np.clip((0.32 - np.hypot(x - px + 0.25, y - py + 0.25)) * U / 2, 0, 1))
    # brass escutcheon: a round plate around the keyhole
    ew, eh = 3.6, 3.9
    e = np.clip(1.0 - (np.abs(x - cx) / ew) ** 2 - (np.abs(y - cy) / eh) ** 2, -1, 1)
    plate = np.clip(e * U * 0.8, 0, 1)
    pd = np.clip(-(x - cx) / ew * 0.5 - (y - cy) / eh * 0.6 + 0.4, 0, 1)
    brass = np.stack([150 + 80 * pd, 104 + 66 * pd, 40 + 30 * pd], -1)
    # its shadow on the dome
    over((30, 30, 32), np.clip(np.roll(np.roll(plate, int(U * 0.5), 0), int(U * 0.4), 1) - plate, 0, 1) * 0.6)
    over(brass, plate)
    edge = np.clip(plate - np.clip((e - 0.18) * U * 0.8, 0, 1), 0, 1)
    over((96, 62, 22), edge * 0.8)
    # keyhole: round head and a tapering slot
    k = np.clip((0.95 - np.hypot(x - cx, y - (cy - 1.0))) * U / 1.5, 0, 1)
    t = np.clip((y - (cy - 0.8)) / 3.0, 0, 1)
    slot = (np.abs(x - cx) < 0.35 + 0.4 * t) & (y > cy - 1.0) & (y < cy + 2.2)
    k = np.maximum(k, slot.astype(np.float32))
    over((10, 8, 6), k)
    # lit lower lip of the keyhole
    lip = np.clip(np.roll(k, -int(U * 0.3), 0) - k, 0, 1) * 0 + np.clip(k - np.roll(k, int(U * 0.35), 0), 0, 1)
    over((230, 190, 110), lip * 0.5)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA').resize((w * sc, h * sc), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def ndimage_blur(a, s):
    from scipy import ndimage
    return ndimage.gaussian_filter(a, s)


def ankh_plaque(ankh, sc, w=16, h=23):
    """The ankh set into the wall: a sandstone panel with an Egyptian cornice and a recessed,
    shadowed niche; the gold ankh (ankh: RGBA, box w x h) stands in the niche on its ledge, so it
    reads as part of the wall instead of floating in front of it. Light from the upper left."""
    c = Canvas(w, h, sc)
    SAND, SAND_L, SAND_D, SAND_S = (146, 114, 76, 255), (190, 158, 112, 255), (70, 50, 32, 255), (106, 80, 52, 255)
    x0, x1, y0, y1 = 0.3, 12.0, 0.4, 22.8
    # cast shadow of the panel on the wall (down and to the right)
    q = c.layer()
    q.poly([(x0 + 0.8, y0 + 0.8), (x1 + 0.9, y0 + 0.8), (x1 + 0.9, y1 + 0.3), (x0 + 0.8, y1 + 0.3)], (0, 0, 0, 110))
    c.paste(q)
    # panel and cornice (cavetto with a rounded moulding)
    c.poly([(x0, y0 + 1.6), (x1, y0 + 1.6), (x1, y1), (x0, y1)], SAND, outline=SAND_D, width=0.25)
    c.poly([(x0 - 0.2, y0), (x1 + 0.2, y0), (x1, y0 + 1.6), (x0, y0 + 1.6)], SAND_L, outline=SAND_D, width=0.22)
    c.line([(x0, y0 + 1.75), (x1, y0 + 1.75)], SAND_S, 0.35)
    c.line([(x0 + 0.3, y0 + 2.1), (x0 + 0.3, y1 - 0.3)], SAND_L, 0.25)          # lit left edge
    c.line([(x1 - 0.25, y0 + 2.0), (x1 - 0.25, y1 - 0.2)], SAND_S, 0.3)        # shaded right edge
    # recessed niche: dark, deeper at the top and on the left (the light comes from there)
    nx0, nx1, ny0, ny1 = x0 + 1.3, x1 - 1.3, y0 + 3.0, y1 - 1.0
    c.poly([(nx0, ny0), (nx1, ny0), (nx1, ny1), (nx0, ny1)], (70, 50, 32, 255))
    c.poly([(nx0, ny0), (nx1, ny0), (nx1 - 0.7, ny0 + 0.7), (nx0 + 0.7, ny0 + 0.7)], (40, 28, 18, 255))
    c.poly([(nx0, ny0), (nx0 + 0.7, ny0 + 0.7), (nx0 + 0.7, ny1), (nx0, ny1)], (48, 34, 22, 255))
    c.line([(nx0, ny1 + 0.1), (nx1, ny1 + 0.1)], SAND_L, 0.25)                 # lit sill
    # a few chips and carved lines on the frame
    for (a, b) in ((1.0, 19.0), (10.8, 6.0), (11.2, 14.5)):
        c.circle(a, b, 0.25, SAND_D)
    out = c.result()
    # sandstone grain
    rng = np.random.default_rng(68)
    g = ndimage_blur(rng.random(out.shape[:2]).astype(np.float32), sc * 0.25)
    g = (g - g.mean()) / (g.std() + 1e-6)
    out[..., :3] *= (1 + 0.07 * g)[..., None]
    # clean the cut-out of the AI ankh: no pink fringe from the keyed background
    ankh = ankh.copy()
    r, gg, b = ankh[..., 0], ankh[..., 1], ankh[..., 2]
    pink = (r - gg > 30) & (b - gg > 20)
    ankh[..., 3] = np.where(pink, 0, ankh[..., 3])
    ankh[..., 3] = np.clip((ankh[..., 3] - 110) * 1.9, 0, 255)
    # the ankh: a little smaller, centred in the niche, standing on the sill, with its shadow
    from PIL import Image
    H, W = out.shape[:2]
    ys, xs = np.nonzero(ankh[..., 3] > 30)
    crop = ankh[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    nh = int((ny1 - ny0 - 0.6) * sc); nw = int(crop.shape[1] * nh / crop.shape[0])
    if nw > (nx1 - nx0 - 0.8) * sc:
        nw = int((nx1 - nx0 - 0.8) * sc); nh = int(crop.shape[0] * nw / crop.shape[1])
    im = Image.fromarray(np.clip(crop, 0, 255).astype(np.uint8), 'RGBA').resize((nw, nh), Image.LANCZOS)
    ak = np.asarray(im, np.float32)
    ox = int(((nx0 + nx1) / 2) * sc - nw / 2); oy = int(ny1 * sc) - nh
    sh = ak[..., 3:4] / 255.0 * 0.55                                           # shadow on the back
    dx, dy = int(0.6 * sc), int(0.4 * sc)
    reg = out[oy + dy:oy + dy + nh, ox + dx:ox + dx + nw]
    reg[..., :3] *= (1 - sh[:reg.shape[0], :reg.shape[1]])
    reg = out[oy:oy + nh, ox:ox + nw]
    a = ak[..., 3:4] / 255.0
    reg[..., :3] = reg[..., :3] * (1 - a) + ak[..., :3] * a
    reg[..., 3] = np.maximum(reg[..., 3], ak[..., 3])
    # 0.45.0: old and ruined. The gold is tarnished and rubbed, the stone cracked and chipped
    # along its edges, the cornice broken at one end, sand gathered on the sill
    from scipy import ndimage
    H, W = out.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / sc
    wr = np.random.default_rng(681)
    def nz(sig):
        n = ndimage.gaussian_filter(wr.random((H, W)).astype(np.float32), sig)
        return (n - n.mean()) / (n.std() + 1e-6)
    ank = np.zeros((H, W), bool)
    ank[oy:oy + nh, ox:ox + nw] = ak[..., 3] > 60
    lum = out[..., :3].mean(axis=2, keepdims=True)
    tarn = np.clip(0.45 + 0.4 * nz(sc * 0.6), 0, 1)[..., None] * ank[..., None]
    out[..., :3] = out[..., :3] * (1 - tarn) + (lum * np.array([0.78, 0.72, 0.6])) * tarn
    green = ank & (nz(sc * 0.35) > 1.3)                                         # verdigris in the hollows
    out[green, :3] = out[green, :3] * 0.5 + np.array((70, 96, 74)) * 0.5
    # cracks in the panel
    cr = np.zeros((H, W), np.float32)
    for pts in (((1.2, 9.0), (2.6, 11.5), (1.9, 14.0), (3.0, 16.5)), ((10.6, 2.4), (9.8, 4.2), (10.9, 6.2))):
        for (pa, pb) in zip(pts[:-1], pts[1:]):
            vx, vy = pb[0] - pa[0], pb[1] - pa[1]
            t = np.clip(((xx - pa[0]) * vx + (yy - pa[1]) * vy) / (vx * vx + vy * vy), 0, 1)
            d = np.hypot(xx - pa[0] - t * vx, yy - pa[1] - t * vy)
            cr = np.maximum(cr, np.clip(1 - d / 0.14, 0, 1))
    cr *= ~ank
    out[..., :3] *= (1 - 0.6 * cr)[..., None]
    # sand on the sill and dust in the bottom of the niche
    sill = (yy > ny1 - 0.9 + 0.35 * nz(sc * 0.5)) & (yy < ny1 + 0.4) & (xx > nx0) & (xx < nx1)
    out[sill, :3] = out[sill, :3] * 0.3 + np.array((176, 148, 104)) * 0.7
    # chipped edges and a broken cornice end
    solid = out[..., 3] > 200
    edge = solid & ~ndimage.binary_erosion(solid, iterations=max(1, int(sc * 0.5)))
    gone = (edge & (nz(sc * 0.4) > 1.0)) | (np.hypot(xx - (x1 + 0.2), yy - y0) < 1.5)
    dark = ndimage.binary_dilation(gone, iterations=max(1, int(sc * 0.2))) & ~gone & solid
    out[dark, :3] *= 0.6
    out[gone] = 0
    out[..., :3] *= 0.88                                                        # duller overall
    return out


def map_arrow(direction, sc, body_rgb=(255, 244, 218), glow_rgb=(255, 196, 90)):
    """Castle map arrow (sprites 18-21, 0.46.0): the flashing arrow that marks the player's door,
    drawn instead of the blocky C64 pixels. A solid bevelled ivory arrow with a dark outline and
    a soft golden glow, like the door marks of the HD map (the sprite colour is not used: it is
    dark, the C64 arrow shows its white multicolour pixels). direction: 'up', 'right', 'down', 'left'; the shape keeps
    the extent of the original image (engine px, top left of the 24x21 sprite)."""
    from scipy import ndimage
    U = sc * 4
    W, H = 24, 21
    L, hb, h, s = 9.0, 4.4, 3.9, 1.4            # length, head base, head and shaft half widths
    canon = [(0, -s), (hb, -s), (hb, -h), (L, 0), (hb, h), (hb, s), (0, s)]
    place = {'right': lambda u, v: (0.7 + u, 4.5 + v),
             'left': lambda u, v: (9.7 - u, 4.5 + v),
             'up': lambda u, v: (4.6 + v, 9.8 - u),
             'down': lambda u, v: (4.6 + v, u + 0.6)}[direction]
    pts = [place(u, v) for u, v in canon]
    m = Image.new('L', (W * U, H * U), 0)
    ImageDraw.Draw(m).polygon([(x * U, y * U) for x, y in pts], fill=255)
    m = np.asarray(m, np.float32) / 255
    yy, xx = np.mgrid[0:H * U, 0:W * U].astype(np.float32) / U
    out = np.zeros((H * U, W * U, 4), np.float32)
    # soft glow, then the dark outline, then the body
    big = ndimage.binary_dilation(m > 0.5, iterations=int(U * 0.5)).astype(np.float32)
    glow = ndimage.gaussian_filter(big, U * 0.9)
    out[..., :3] = np.array(glow_rgb, np.float32)
    out[..., 3] = glow * 150
    ol = ndimage.gaussian_filter(big, U * 0.12)
    out[..., :3] = out[..., :3] * (1 - ol[..., None]) + 16 * ol[..., None]
    out[..., 3] = np.maximum(out[..., 3], ol * 255)
    # body: lit from the upper left, a light bevel along the inside of the lit edges
    cx, cy = np.mean([p[0] for p in pts]), np.mean([p[1] for p in pts])
    shade = 0.78 - 0.07 * ((xx - cx) + (yy - cy))
    inner = ndimage.binary_erosion(m > 0.5, iterations=int(U * 0.45))
    sh = np.zeros_like(inner); k = int(U * 0.35)
    sh[k:, k:] = inner[:-k, :-k]
    shade = np.where((m > 0.5) & ~sh, shade + 0.18, shade)          # lit rim (top/left)
    shade = np.where(inner & ~np.roll(np.roll(inner, -k, 0), -k, 1), shade - 0.2, shade)
    body = np.clip(shade, 0.25, 1.0)[..., None] * np.array(body_rgb, np.float32)
    mb = ndimage.gaussian_filter(m, U * 0.08)[..., None]
    out[..., :3] = out[..., :3] * (1 - mb) + body * mb
    img = Image.fromarray(np.dstack([out[..., :3] * out[..., 3:] / 255, out[..., 3:]]).clip(0, 255).astype(np.uint8), 'RGBA')
    img = img.resize((W * sc, H * sc), Image.LANCZOS)
    r = np.asarray(img, np.float32).copy()
    a = np.maximum(r[..., 3:] / 255, 1e-3)
    r[..., :3] = np.clip(r[..., :3] / a, 0, 255)
    return r


def _edge_fade(shape, sc):
    """1 inside, 0 at the border of the texture (the glow must not show the box edge)."""
    h, w = shape
    y = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None] / float(sc)
    x = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :] / float(sc)
    return np.clip(np.minimum(x, y) / 1.2, 0, 1).astype(np.float32)


def key_rim(img, light, sc):
    """(0.59.1, user) A key with a thin outline, light or dark, for the walls it would get lost
    on (the renderer picks gfx_ID_bordo_chiaro / _scuro only there; no glow)."""
    from scipy import ndimage
    img = np.asarray(img, np.float32)
    a = img[..., 3] / 255.0
    r = max(2, int(round(sc * 0.5)))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    rim = ndimage.grey_dilation(a, footprint=(xx * xx + yy * yy) <= r * r)
    rim = ndimage.gaussian_filter(rim, sc * 0.1) * _edge_fade(a.shape, sc * 0.4)
    col = np.array((236, 230, 214) if light else (14, 12, 18), np.float32)
    ra = np.clip(rim, 0, 1)
    fa = a + ra * (1 - a)
    out = np.zeros_like(img)
    out[..., :3] = (img[..., :3] * a[..., None] + col * (ra * (1 - a))[..., None]) / np.maximum(fa, 1e-4)[..., None]
    out[..., 3] = np.clip(fa * 255, 0, 255)
    return out


def ankh_inlay(ankh, sc, w=16, h=23):
    """(0.67.6, user) The ankh set straight into the wall, with no panel or plaque round it: the
    gold ankh of the AI sheet (its stone pedestal dropped) is inlaid in a hollow cut in the
    stone. Light from the upper left: the hollow is dark, its lower right lip catches the light,
    the gold is lit from the upper left, old and tarnished with verdigris in the hollows."""
    from scipy import ndimage
    from PIL import Image
    a = ankh.copy()
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    a[..., 3] = np.where((r - g > 30) & (b - g > 20), 0, a[..., 3])    # pink fringe of the keyed sheet
    op = a[..., 3] > 100
    stone = op & ~((r - b > 25) & (r > 60))          # the purple-grey pedestal, not gold
    yy0 = np.nonzero(op.any(axis=1))[0]
    cut = a.shape[0]
    for y in range(int(yy0[0] + 0.55 * (yy0[-1] - yy0[0])), yy0[-1] + 1):
        if stone[y].sum() > 0.4 * max(1, op[y].sum()) and op[y].sum() > 4:
            cut = y; break
    gold = op.copy(); gold[cut:] = False
    lab, n = ndimage.label(gold)
    if n:
        sz = ndimage.sum(gold, lab, range(1, n + 1))
        gold = lab == (1 + int(np.argmax(sz)))
    a[..., 3] = np.where(gold, a[..., 3], 0)
    ys, xs = np.nonzero(gold)
    crop = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    W, H = w * sc, h * sc
    nh = int((h - 2.2) * sc); nw = int(crop.shape[1] * nh / crop.shape[0])
    if nw > (w - 3) * sc:
        nw = int((w - 3) * sc); nh = int(crop.shape[0] * nw / crop.shape[1])
    ak = np.asarray(Image.fromarray(crop.astype(np.uint8), 'RGBA').resize((nw, nh), Image.LANCZOS), np.float32)
    out = np.zeros((H, W, 4), np.float32)
    ox, oy = (W - nw) // 2, H - nh - int(0.8 * sc)
    A = np.zeros((H, W), np.float32)
    A[oy:oy + nh, ox:ox + nw] = ak[..., 3] / 255
    m = A > 0.5
    # the hollow cut round the ankh, a little wider than it
    hole = ndimage.binary_dilation(m, iterations=max(1, int(0.55 * sc)))
    k = max(1, int(0.45 * sc))
    lip_lit = hole & ~np.roll(np.roll(hole, -k, 0), -k, 1)          # lower right wall of the cut
    lip_dark = hole & ~np.roll(np.roll(hole, k, 0), k, 1)           # upper left wall, in shadow
    soft = lambda x, s: ndimage.gaussian_filter(x.astype(np.float32), s)
    ha = np.clip(soft(hole, sc * 0.12) * 1.3, 0, 1)
    out[..., :3] = np.array([22, 16, 12], np.float32)
    out[..., 3] = ha * 225
    lit = np.clip(soft(lip_lit & ~m, sc * 0.1) * 1.4, 0, 1)
    out[..., :3] = out[..., :3] * (1 - lit[..., None]) + np.array([150, 128, 100]) * lit[..., None]
    out[..., 3] = np.maximum(out[..., 3], lit * 170)
    dk = np.clip(soft(lip_dark & ~m, sc * 0.1), 0, 1)
    out[..., :3] *= (1 - 0.5 * dk[..., None])
    # a few chips of the stone round the cut
    rng = np.random.default_rng(686)
    ring = ndimage.binary_dilation(hole, iterations=max(1, int(0.35 * sc))) & ~hole
    pts = np.argwhere(ring)
    for y, x in pts[rng.choice(len(pts), size=min(len(pts), 7), replace=False)]:
        rr = (0.25 + 0.25 * rng.random()) * sc
        yy, xx = np.ogrid[:H, :W]
        c = ((yy - y) ** 2 + (xx - x) ** 2) < rr * rr
        out[c, :3] = (30, 22, 16); out[c, 3] = np.maximum(out[c, 3], 170)
    # the gold, sitting a little back in the hollow: its own shadow on the lower right is the
    # dark hollow, a light rim on its upper left
    reg = out[oy:oy + nh, ox:ox + nw]
    al = ak[..., 3:4] / 255
    gold_rgb = ak[..., :3].copy()
    mm = ak[..., 3] > 128
    edge_ul = mm & ~np.roll(np.roll(mm, int(0.3 * sc), 0), int(0.3 * sc), 1)
    gold_rgb[edge_ul] = gold_rgb[edge_ul] * 0.6 + np.array([255, 236, 170]) * 0.4
    edge_lr = mm & ~np.roll(np.roll(mm, -int(0.3 * sc), 0), -int(0.3 * sc), 1)
    gold_rgb[edge_lr] *= 0.55
    reg[..., :3] = reg[..., :3] * (1 - al) + gold_rgb * al
    reg[..., 3] = np.maximum(reg[..., 3], ak[..., 3])
    # tarnish and verdigris
    def nz(sig):
        q = ndimage.gaussian_filter(rng.random((H, W)).astype(np.float32), sig)
        return (q - q.mean()) / (q.std() + 1e-6)
    lum = out[..., :3].mean(axis=2, keepdims=True)
    tarn = np.clip(0.35 + 0.4 * nz(sc * 0.6), 0, 1)[..., None] * m[..., None]
    out[..., :3] = out[..., :3] * (1 - tarn) + (lum * np.array([0.8, 0.72, 0.58])) * tarn
    green = m & (nz(sc * 0.35) > 1.4)
    out[green, :3] = out[green, :3] * 0.5 + np.array((70, 96, 74)) * 0.5
    return np.clip(out, 0, 255)
