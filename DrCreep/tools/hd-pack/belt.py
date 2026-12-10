"""
Conveyor belt ("tapis roulant") drawn as a tank track: the "nastro" scene object.

The game animates the belt with four frames (original images 126..129, 64x6): the frame
number goes up while the belt moves left and down while it moves right, one step every two
game ticks. The object gets state = direction * 4 + frame (direction 0 = stopped, 1 = left,
2 = right), so each image knows which way the arrows point and how far the track has moved.

Box 64x20 on the belt position, in the oblique projection of the walkways (depth up and to
the right, 1:1): rows 0..6 the top of the track (track plates with oblique joints and yellow
chevrons pointing where it moves), rows 6..8 a steel skirt in the plane of the walkway front
faces, below it the track seen from the side,
a loop around two toothed drive sprockets at the ends and road wheels under the chassis beam,
hanging under the walkway like the hatch of a trapdoor.
Every frame the track moves 2 px; the link pattern repeats every 8 px and the loop is 136 px
long (a multiple of 8), so the four frames loop without a jump.
"""
import math

from props import Canvas, BRASS, BRASS_LIGHT, BRASS_DARK

W, H = 64, 20
TOP = 6.0                      # front edge of the top face (as the walkways: top 0..6, face 6..8)
FACE = 8.0                     # bottom of the walkway front face: the steel skirt covers 6..8
R_MID = 5.5                    # radius of the track centre line around the sprockets
THICK = 1.2
CY = TOP + R_MID + THICK / 2   # sprocket centres
LOOP = 136.0
C1 = 6.1
C2 = C1 + (LOOP - 2 * math.pi * R_MID) / 2
STEP = 2.0                     # track travel per frame (px)
EXT = 6                        # the top reaches this far past the box on each side (TOP px)

RUBBER = (40, 38, 40, 255)
LINK = (74, 74, 80, 255)
LINK_LIGHT = (150, 152, 160, 255)
LINK_DARK = (16, 16, 18, 255)
STEEL = (86, 90, 98, 255)
STEEL_LIGHT = (170, 176, 186, 255)
STEEL_DARK = (26, 28, 32, 255)
YELLOW = (240, 186, 34, 255)


def _loop_point(s):
    """Point at distance s along the track centre line, going clockwise from the top of the
    left sprocket (top run left to right, right sprocket down, bottom run right to left)."""
    s %= LOOP
    straight = C2 - C1
    half = math.pi * R_MID
    if s < straight:
        return C1 + s, CY - R_MID, 0.0
    s -= straight
    if s < half:
        a = -math.pi / 2 + s / R_MID
        return C2 + R_MID * math.cos(a), CY + R_MID * math.sin(a), a + math.pi / 2
    s -= half
    if s < straight:
        return C2 - s, CY + R_MID, math.pi
    s -= straight
    a = math.pi / 2 + s / R_MID
    return C1 + R_MID * math.cos(a), CY + R_MID * math.sin(a), a + math.pi / 2


def _wheel(c, cx, cy, r, ang, teeth=0, hub=BRASS, spokes=4):
    if teeth:
        pts = []
        for j in range(teeth):
            a = math.radians(ang) + j * 2 * math.pi / teeth
            for da, rr in ((-0.5, r - 0.35), (-0.22, r + 0.45), (0.22, r + 0.45), (0.5, r - 0.35)):
                t = a + da * 2 * math.pi / teeth * 0.9
                pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
        c.poly(pts, STEEL, outline=STEEL_DARK, width=0.2)
        c.circle(cx, cy, r - 0.6, (64, 66, 74, 255))
    else:
        c.circle(cx, cy, r, STEEL, outline=STEEL_DARK, width=0.22)
        c.circle(cx, cy, r - 0.45, (64, 66, 74, 255))
    c.d.arc(c.P([(cx - r + 0.3, cy - r + 0.3), (cx + r - 0.3, cy + r - 0.3)]), 170, 280,
            fill=STEEL_LIGHT, width=max(1, int(0.25 * c.U)))
    # spokes and lightening holes: they show the rotation
    for j in range(spokes):
        a = math.radians(ang) + j * 2 * math.pi / spokes
        c.line([(cx, cy), (cx + (r - 0.7) * math.cos(a), cy + (r - 0.7) * math.sin(a))], (120, 124, 132, 255), 0.45)
        h = a + math.pi / spokes
        c.circle(cx + (r * 0.55) * math.cos(h), cy + (r * 0.55) * math.sin(h), r * 0.17, STEEL_DARK)
    hr = max(0.5, r * 0.28)
    c.circle(cx, cy, hr, hub, outline=BRASS_DARK, width=0.15)
    c.circle(cx - hr * 0.3, cy - hr * 0.3, hr * 0.35, BRASS_LIGHT)


def belt(direction, k, sc):
    """Image of the belt: direction 0 stopped, 1 left, 2 right; k = frame 0..3."""
    c = Canvas(W, H, sc)
    off = STEP * k                        # the top run moves right as k grows (the game counts
                                          # the frames up when the belt carries to the right)
    spin = math.degrees(off / R_MID)      # sprockets turn with it (negative = anticlockwise)

    # --- the track from the side -------------------------------------------------------
    # chassis inside the loop: dark plate and a riveted beam (hides what is behind)
    c.d.rounded_rectangle(c.P([(C1, TOP + THICK), (C2, CY + R_MID - THICK * 0.5)]), radius=2 * c.U,
                          fill=(30, 30, 34, 255))
    c.poly([(C1, TOP + THICK + 0.6), (C2, TOP + THICK + 0.6), (C2, TOP + THICK + 3.2), (C1, TOP + THICK + 3.2)],
           STEEL, outline=STEEL_DARK, width=0.25)
    c.line([(C1, TOP + THICK + 0.85), (C2, TOP + THICK + 0.85)], STEEL_LIGHT, 0.22)
    for n in range(9):
        x = C1 + 3 + n * (C2 - C1 - 6) / 8
        c.circle(x, TOP + THICK + 2.2, 0.32, STEEL_LIGHT, outline=STEEL_DARK, width=0.1)
    # track loop: rubber band and steel links every 2 px, one with a grouser every 8 px
    q = c.layer()
    pts_out, pts_in = [], []
    for i in range(int(LOOP * 2)):
        s = i * 0.5
        x, y, a = _loop_point(s)
        nx, ny = math.sin(a), -math.cos(a)         # outward normal
        pts_out.append((x + nx * THICK / 2, y + ny * THICK / 2))
        pts_in.append((x - nx * THICK / 2, y - ny * THICK / 2))
    q.poly(pts_out, RUBBER, outline=LINK_DARK, width=0.2)
    q.poly(pts_in, (0, 0, 0, 0))
    c.paste(q)
    for i in range(int(LOOP / 2)):
        s = i * 2.0 - off                         # links ride with the track (clockwise = +s)
        s = (s % LOOP)
        x, y, a = _loop_point(s)
        nx, ny = math.sin(a), -math.cos(a)
        tx, ty = math.cos(a), math.sin(a)
        grouser = (i % 4) == 0
        l = 0.7
        quad = [(x - tx * l + nx * 0.62, y - ty * l + ny * 0.62), (x + tx * l + nx * 0.62, y + ty * l + ny * 0.62),
                (x + tx * l - nx * 0.5, y + ty * l - ny * 0.5), (x - tx * l - nx * 0.5, y - ty * l - ny * 0.5)]
        c.poly(quad, LINK_LIGHT if grouser else LINK, outline=LINK_DARK, width=0.12)
        c.circle(x, y, 0.16, LINK_DARK)
    # wheels: toothed drive sprockets at the ends, road wheels, return rollers
    _wheel(c, C1, CY, R_MID - THICK / 2 - 0.2, spin, teeth=8)
    _wheel(c, C2, CY, R_MID - THICK / 2 - 0.2, spin, teeth=8)
    rr = 2.3
    for n in range(4):
        x = C1 + (C2 - C1) * (n + 1) / 5
        _wheel(c, x, CY + R_MID - THICK / 2 - rr - 0.05, rr, spin * R_MID / rr, spokes=4, hub=STEEL_LIGHT)

    # --- the top of the belt, set into the walkway line ----------------------------------
    # The top and the skirt are drawn on a wider canvas (EXT px more on each side): their ends
    # follow the oblique seams of the walkway slabs (depth up and to the right, 1 px right for
    # each px up), so the belt meets the walkways along a seam instead of a vertical cut. The
    # left end runs from x -6 at the front edge to x 0 at the back, the right end from x 64 at
    # the front to x 70 at the back: both ends cover a triangle of the neighbouring slab and
    # leave no gap in the belt's own cells. Chained belts overlap the same way, the next one on top.
    t = Canvas(W + 2 * EXT, H, sc)
    t.img.alpha_composite(c.img, dest=(int(EXT * c.U), 0))
    t.d = __import__('PIL.ImageDraw', fromlist=['ImageDraw']).Draw(t.img)
    XL, XR = EXT - TOP, EXT + 64.0            # front corners of the top (canvas coordinates)

    def P(x, y):                              # x along the front edge -> point at height y
        return (x + (TOP - y), y)
    top = [P(XL, TOP), P(XR, TOP), P(XR, 0.0), P(XL, 0.0)]

    # steel skirt in the plane of the walkway front faces (rows 6..8), under the whole top
    t.poly([(XL, TOP), (XR, TOP), (XR, FACE), (XL, FACE)], STEEL, outline=STEEL_DARK, width=0.22)
    t.line([(XL, TOP + 0.25), (XR, TOP + 0.25)], STEEL_LIGHT, 0.25)
    t.line([(XL, FACE - 0.15), (XR, FACE - 0.15)], (14, 14, 16, 255), 0.3)
    for n in range(9):
        x = XL + 3.0 + n * 8.0
        t.circle(x, (TOP + FACE) / 2, 0.34, STEEL_LIGHT, outline=STEEL_DARK, width=0.1)

    # track plates with oblique joints, moving with the track, and the painted arrows
    t.poly(top, (34, 34, 38, 255))
    sl = t.layer()
    for n in range(-6, 42):
        x = XL + n * 2.0 + (off % 8.0)
        col = (66, 66, 72, 255) if n % 2 else (52, 52, 58, 255)
        sl.poly([P(x, TOP - 0.3), P(x + 1.85, TOP - 0.3), P(x + 1.85, 0.3), P(x, 0.3)], col)
        sl.line([P(x + 0.1, TOP - 0.4), P(x + 0.1, 0.4)], (98, 98, 106, 255), 0.18)
    for n in range(-3, 11):
        x = XL + n * 8.0 + (off % 8.0) + 1.0
        if direction:
            # flat painted arrow on the plates (shaft and head), sheared like the floor
            d = -1 if direction == 1 else 1
            m = TOP / 2
            shape = [(-2.2, m - 0.45), (0.3, m - 0.45), (0.3, m - 1.35), (2.4, m), (0.3, m + 1.35),
                     (0.3, m + 0.45), (-2.2, m + 0.45)]
            pts = [P(x + d * u, v) for u, v in shape]
            sl.poly([(px + 0.2, py + 0.2) for px, py in pts], (0, 0, 0, 140))
            sl.poly(pts, YELLOW, outline=(120, 80, 10, 255), width=0.12)
        else:                                    # stopped: plain bars across the plates
            sl.line([P(x, TOP - 1.0), P(x, 1.0)], (150, 120, 40, 255), 0.5)
    inner = [P(XL + 1.3, TOP - 0.25), P(XR - 1.3, TOP - 0.25), P(XR - 1.3, 0.25), P(XL + 1.3, 0.25)]
    t.paste(sl, lambda: t.mask([inner]))
    # steel rails along the back and front edges
    t.line([P(XL, 0.2), P(XR, 0.2)], STEEL_LIGHT, 0.4)
    t.line([P(XL, TOP - 0.15), P(XR, TOP - 0.15)], STEEL_DARK, 0.3)
    # end frames along the seams: oblique steel strips with a lit edge and a rivet, like the
    # metal rims of the walkway slabs
    for x0 in (XL, XR - 1.3):
        t.poly([P(x0, TOP), P(x0 + 1.3, TOP), P(x0 + 1.3, 0.0), P(x0, 0.0)], STEEL, outline=STEEL_DARK, width=0.18)
        t.line([P(x0 + 0.25, TOP - 0.1), P(x0 + 0.25, 0.1)], STEEL_LIGHT, 0.2)
        cx, cy = P(x0 + 0.65, TOP / 2)
        t.circle(cx, cy, 0.3, STEEL_LIGHT, outline=STEEL_DARK, width=0.1)
    # contact shadow where the neighbouring slab meets the frame
    t.line([P(XL - 0.1, TOP), P(XL - 0.1, 0.0)], (0, 0, 0, 120), 0.3)
    return t.result()
