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
Every frame the track moves 2 px; the link pattern repeats every 8 px and the loop is 128 px
long (a multiple of 8), so the four frames loop without a jump.
"""
import math

from props import Canvas, BRASS, BRASS_LIGHT, BRASS_DARK

W, H = 64, 20
TOP = 6.0                      # front edge of the top face (as the walkways: top 0..6, face 6..8)
FACE = 8.0                     # bottom of the walkway front face: the steel skirt covers 6..8
R_MID = 2.0                    # radius of the track centre line around the sprockets
                               # (0.47.0: was 4.2, the track hung 7.4 px under the walkway,
                               # now about 3 px)
THICK = 0.9
CY = TOP + R_MID + THICK / 2   # sprocket centres
LOOP = 128.0
C1 = (64.0 - (LOOP - 2 * math.pi * R_MID) / 2) / 2      # centred in the box
C2 = C1 + (LOOP - 2 * math.pi * R_MID) / 2
STEP = 2.0                     # track travel per frame (px)
EXT = 6                        # the top reaches this far past the box on each side (TOP px)

RUBBER = (58, 38, 24, 255)     # old leather belt
LINK = (82, 76, 68, 255)       # dull wrought iron links
LINK_LIGHT = (138, 126, 108, 255)
LINK_DARK = (20, 16, 12, 255)
BRONZE = (112, 84, 54, 255)    # aged, darkened bronze sprockets
BRONZE_LIGHT = (178, 142, 92, 255)
BRONZE_DARK = (40, 28, 16, 255)
BRONZE_IN = (64, 48, 32, 255)
IRON = (60, 56, 52, 255)       # cast iron road wheels
IRON_LIGHT = (128, 120, 110, 255)
IRON_DARK = (20, 18, 16, 255)
IRON_IN = (40, 37, 34, 255)
PATINA = (86, 128, 104, 255)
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


def _wheel(c, cx, cy, r, ang, teeth=0, spokes=6, bronze=True):
    """Vintage wheel: aged bronze sprocket (teeth) or cast iron road wheel, curved spokes,
    a brass hub with a dark centre bolt; spokes and a patina spot show the rotation."""
    fill, light, dark, inner = (BRONZE, BRONZE_LIGHT, BRONZE_DARK, BRONZE_IN) if bronze else (IRON, IRON_LIGHT, IRON_DARK, IRON_IN)
    if teeth:
        pts = []
        for j in range(teeth):
            a = math.radians(ang) + j * 2 * math.pi / teeth
            for da, rr in ((-0.5, r - 0.3), (-0.2, r + 0.38), (0.2, r + 0.38), (0.5, r - 0.3)):
                t = a + da * 2 * math.pi / teeth * 0.9
                pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
        c.poly(pts, fill, outline=dark, width=0.18)
    else:
        c.circle(cx, cy, r, fill, outline=dark, width=0.2)
    c.circle(cx, cy, r - 0.42, inner)
    # rim highlight from the upper left, shade on the lower right
    c.d.arc(c.P([(cx - r + 0.25, cy - r + 0.25), (cx + r - 0.25, cy + r - 0.25)]), 175, 275,
            fill=light, width=max(1, int(0.22 * c.U)))
    c.d.arc(c.P([(cx - r + 0.25, cy - r + 0.25), (cx + r - 0.25, cy + r - 0.25)]), 0, 90,
            fill=dark, width=max(1, int(0.18 * c.U)))
    # straight spokes with lightening holes between them, like cast machine wheels
    for j in range(spokes):
        a = math.radians(ang) + j * 2 * math.pi / spokes
        c.line([(cx, cy), (cx + (r - 0.5) * math.cos(a), cy + (r - 0.5) * math.sin(a))], fill, 0.42)
        h = a + math.pi / spokes
        if r > 2.2:
            c.circle(cx + (r * 0.55) * math.cos(h), cy + (r * 0.55) * math.sin(h), r * 0.16, dark)
    # a verdigris spot on the bronze (moves with the wheel)
    if bronze:
        a = math.radians(ang) + 0.6
        c.circle(cx + (r - 0.7) * math.cos(a), cy + (r - 0.7) * math.sin(a), 0.28, PATINA)
    hr = max(0.45, r * 0.3)
    c.circle(cx, cy, hr, BRASS, outline=BRASS_DARK, width=0.12)
    c.circle(cx - hr * 0.3, cy - hr * 0.3, hr * 0.35, BRASS_LIGHT)
    c.circle(cx, cy, hr * 0.28, IRON_DARK)


def belt(direction, k, sc):
    """Image of the belt: direction 0 stopped, 1 left, 2 right; k = frame 0..3."""
    c = Canvas(W, H, sc)
    off = STEP * k                        # the top run moves right as k grows (the game counts
                                          # the frames up when the belt carries to the right)
    spin = math.degrees(off / R_MID)      # sprockets turn with it (negative = anticlockwise)

    # --- the track from the side -------------------------------------------------------
    # chassis inside the loop: dark plate and a riveted beam (hides what is behind)
    c.d.rounded_rectangle(c.P([(C1, TOP + THICK), (C2, CY + R_MID - THICK * 0.5)]), radius=int(1.2 * c.U),
                          fill=(30, 30, 34, 255))
    c.poly([(C1, FACE), (C2, FACE), (C2, FACE + 0.9), (C1, FACE + 0.9)],
           (78, 70, 62, 255), outline=IRON_DARK, width=0.18)
    for n in range(11):
        x = C1 + 3 + n * (C2 - C1 - 6) / 10
        c.circle(x, FACE + 0.45, 0.22, BRASS_LIGHT, outline=BRASS_DARK, width=0.08)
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
        quad = [(x - tx * l + nx * 0.55, y - ty * l + ny * 0.55), (x + tx * l + nx * 0.55, y + ty * l + ny * 0.55),
                (x + tx * l - nx * 0.42, y + ty * l - ny * 0.42), (x - tx * l - nx * 0.42, y - ty * l - ny * 0.42)]
        c.poly(quad, LINK_LIGHT if grouser else LINK, outline=LINK_DARK, width=0.12)
        c.circle(x, y, 0.16, LINK_DARK)
    # wheels: toothed drive sprockets at the ends, road wheels, return rollers
    _wheel(c, C1, CY, R_MID - THICK / 2 - 0.1, spin, teeth=8, spokes=4)
    _wheel(c, C2, CY, R_MID - THICK / 2 - 0.1, spin, teeth=8, spokes=4)
    rr = 0.95
    for n in range(10):
        x = C1 + (C2 - C1) * (n + 1) / 11
        _wheel(c, x, CY + R_MID - THICK / 2 - rr - 0.05, rr, spin * R_MID / rr, spokes=3, bronze=False)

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
