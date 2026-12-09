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

    # --- steel skirt in the plane of the walkway front faces (rows 6..8) ---------------
    c.poly([(0.0, TOP), (64.0, TOP), (64.0, FACE), (0.0, FACE)], STEEL, outline=STEEL_DARK, width=0.22)
    c.line([(0.0, TOP + 0.25), (64.0, TOP + 0.25)], STEEL_LIGHT, 0.25)
    c.line([(0.0, FACE - 0.15), (64.0, FACE - 0.15)], (14, 14, 16, 255), 0.3)
    for n in range(8):
        x = 4.0 + n * 8.0
        c.circle(x, (TOP + FACE) / 2, 0.34, STEEL_LIGHT, outline=STEEL_DARK, width=0.1)

    # --- the top of the track, in the oblique projection of the walkways ----------------
    # depth goes up and to the right, 1 px right for each px up (the seams of the slabs)
    def P(x, y):
        return (x + (TOP - y), y)
    c.poly([(0.0, 0.0), (64.0, 0.0), (64.0, TOP), (0.0, TOP)], (34, 34, 38, 255))
    s = c.layer()
    for n in range(-6, 36):
        x = n * 2.0 + (off % 8.0)
        col = (66, 66, 72, 255) if n % 2 else (52, 52, 58, 255)
        s.poly([P(x, TOP - 0.3), P(x + 1.85, TOP - 0.3), P(x + 1.85, 0.3), P(x, 0.3)], col)
        s.line([P(x + 0.1, TOP - 0.4), P(x + 0.1, 0.4)], (98, 98, 106, 255), 0.18)
    for n in range(-3, 10):
        x = n * 8.0 + (off % 8.0) + 1.0
        if direction:
            # flat painted arrow on the plates (shaft and head), sheared like the floor
            d = -1 if direction == 1 else 1
            m = TOP / 2
            shape = [(-2.2, m - 0.45), (0.3, m - 0.45), (0.3, m - 1.35), (2.4, m), (0.3, m + 1.35),
                     (0.3, m + 0.45), (-2.2, m + 0.45)]
            pts = [P(x + d * u, v) for u, v in shape]
            s.poly([(px + 0.2, py + 0.2) for px, py in pts], (0, 0, 0, 140))
            s.poly(pts, YELLOW, outline=(120, 80, 10, 255), width=0.12)
        else:                                    # stopped: plain bars across the plates
            s.line([P(x, TOP - 1.0), P(x, 1.0)], (150, 120, 40, 255), 0.5)
    c.paste(s, lambda: c.mask([[(0.0, 0.25), (64.0, 0.25), (64.0, TOP - 0.25), (0.0, TOP - 0.25)]]))
    # steel rails along the back and front edges, oblique end caps where the walkways meet it
    c.line([(0.0, 0.2), (64.0, 0.2)], STEEL_LIGHT, 0.4)
    c.line([(0.0, TOP - 0.15), (64.0, TOP - 0.15)], STEEL_DARK, 0.3)
    c.poly([(0.0, 0.0), (TOP + 1.3, 0.0), (1.3, TOP), (0.0, TOP)], STEEL, outline=STEEL_DARK, width=0.18)
    c.line([(TOP + 1.1, 0.15), (1.1, TOP - 0.1)], STEEL_LIGHT, 0.2)
    c.poly([(62.7, TOP), (64.0, TOP), (64.0, TOP - 1.3)], STEEL, outline=STEEL_DARK, width=0.18)
    return c.result()
