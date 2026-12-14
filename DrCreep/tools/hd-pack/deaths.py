"""
Death animations of the player, one per cause (see "morte" in hd.txt and cHDRenderer::death*).

The renderer plays morte_CAUSE_fN.png once, in a 65x40 box placed so that the player's feet are
at (32.5, 37) of the box (the box follows the dead player; for the fall it also moves down until
the floor). Frames are drawn for a player facing right; the renderer mirrors them.

  fulmine   electrocuted: arms and legs spread, flashing between the body and the x-ray
            skeleton, sparks; then smoking and slumping
  laser     burnt: the body chars and catches fire, then crumbles from the head down into a
            pile of ash with embers
  caduta    (trapdoor) caduta_volo = falling pose; caduta = splat on the floor below, flattened,
            with a dust burst
  mummia    wrapped in bandages from the feet up, then topples over stiff as a board
  mummia_avvolge  (0.63.0) the same with the mummy itself winding the bandage round the player
            (sorgenti_ai/mummia_avvolge_p1/p2.png); used in place of 'mummia' when present
  frankie   (0.50.0) Frankenstein grabs the player in a bear hug, lifts him off the ground and
            squeezes until he hangs limp (sorgenti_ai/frankie_abbraccio_p1/p2_hd.png); the
            renderer hides Frankenstein's sprite meanwhile and mirrors the frames when he is on
            the right of the player. Older packs: knocked backwards, stars over the head
  generico  (Restore key) collapses backwards

(0.64.0) Monster deaths, played where a mummy or Frankenstein is killed by a lightning machine
or a ray gun (the game just removes their sprite): mostro_mummia_fulmine / _laser and
mostro_frankie_fulmine / _laser, the same animations as the player's on the monster's figures
(sorgenti_ai/morte_mummia_mostro.png, morte_frankie_mostro.png: electrocuted, x-ray skeleton,
charred; Magnific, made from the monsters' own sheets only: with the player's figures as
references the generator copied the explorer's hat and clothes). Never tinted.

Poses: sorgenti_ai/death_a.jpg (electrocuted, skeleton, falling), death_b.jpg (lying, charred,
mummy), death_c.jpg (knocked out), same character and style as player.jpg (Magnific).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BOX_W, BOX_H = 65, 40
CX, FEET = 32.5, 37.0
STAND_H = 20.0              # height of the standing player (engine pixels), as the walk sprites


def _img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def _arr(im):
    return np.asarray(im, np.float32).copy()


class Frame:
    """Box at SC pixels per engine pixel, composited with PIL (non-premultiplied RGBA)."""
    def __init__(self, sc):
        self.sc = sc
        self.im = Image.new('RGBA', (BOX_W * sc, BOX_H * sc), (0, 0, 0, 0))

    def put(self, fig, scale, cx=CX, bottom=FEET, alpha=1.0, angle=0.0, pivot=None, anchor='bottom'):
        """Draw a figure (float RGBA from the sheet) scaled by `scale` (engine px per sheet px),
        centred on cx with its bottom (or centre) at `bottom`; optional rotation (degrees,
        counter-clockwise) around pivot (engine coordinates)."""
        sc = self.sc
        h, w = fig.shape[:2]
        W, H = max(1, int(round(w * scale * sc))), max(1, int(round(h * scale * sc)))
        im = _img(fig).resize((W, H), Image.LANCZOS)
        if alpha < 1:
            a = _arr(im); a[..., 3] *= alpha; im = _img(a)
        x0 = int(round(cx * sc - W / 2))
        y0 = int(round(bottom * sc - H)) if anchor == 'bottom' else int(round(bottom * sc - H / 2))
        layer = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        layer.alpha_composite(im, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))
        if angle:
            px, py = pivot if pivot else (cx, bottom)
            layer = layer.rotate(angle, resample=Image.BICUBIC, center=(px * sc, py * sc))
        self.im.alpha_composite(layer)

    def layer(self, arr):
        self.im.alpha_composite(_img(arr))

    def field(self):
        h, w = BOX_H * self.sc, BOX_W * self.sc
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        return (xx + 0.5) / self.sc, (yy + 0.5) / self.sc

    def glow(self, cx, cy, rx, ry, rgb, strength):
        x, y = self.field()
        a = np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) * 2.0) * strength
        out = np.zeros(x.shape + (4,), np.float32)
        out[..., :3] = rgb; out[..., 3] = np.clip(a, 0, 1) * 255
        self.layer(out)

    def result(self):
        return _arr(self.im)


def _height(fig):
    ys = np.nonzero(fig[..., 3].max(axis=1) > 40)[0]
    return ys.max() - ys.min() + 1


def _recolour(fig, k, add=(0, 0, 0)):
    out = fig.copy()
    out[..., :3] = np.clip(out[..., :3] * k + np.array(add, np.float32), 0, 255)
    return out


def _xray(fig):
    """Cold x-ray blue: saturated enough that the renderer's player tint leaves it alone."""
    out = fig.copy()
    lum = (0.3 * fig[..., 0] + 0.59 * fig[..., 1] + 0.11 * fig[..., 2]) / 255.0
    lum = np.clip(lum * 1.25 + 0.1, 0, 1)
    out[..., 0] = 120 * lum
    out[..., 1] = 215 * lum
    out[..., 2] = 255 * lum
    return out


def _sparks(fr, rng, cx, cy, n, length, rgb=(220, 235, 255)):
    """Jagged electric sparks radiating around (cx, cy)."""
    sc = fr.sc
    d = ImageDraw.Draw(fr.im)
    for _ in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(3, 7)
        pts = []
        for s in range(5):
            r = r0 + length * s / 4
            a = ang + rng.normal(0, 0.25)
            pts.append(((cx + math.cos(a) * r) * sc, (cy + math.sin(a) * r * 0.9) * sc))
        d.line(pts, fill=rgb + (235,), width=max(1, int(0.35 * sc)), joint='curve')


def _smoke(fr, rng, cx, top, t, n=6, rgb=(105, 115, 160)):
    """Smoke wisps rising (bluish grey: not tinted by the renderer)."""
    x, y = fr.field()
    a = np.zeros(x.shape, np.float32)
    for i in range(n):
        ph = (t + i / n) % 1.0
        px = cx + rng.uniform(-3, 3) + math.sin(ph * 6 + i) * 1.5
        py = top - ph * 14
        r = 1.2 + ph * 2.5
        a += np.exp(-(((x - px) / r) ** 2 + ((y - py) / r) ** 2)) * (1 - ph) * 0.45
    out = np.zeros(x.shape + (4,), np.float32)
    out[..., :3] = rgb; out[..., 3] = np.clip(a, 0, 1) * 255
    fr.layer(out)


# ---------------------------------------------------------------------------------------------
def electrocuted(sc, electro, skeleton, sa, se=None):
    se = se or sa
    frames = []
    rng = np.random.default_rng(5)
    skeleton = _xray(skeleton)
    for k in range(12):
        fr = Frame(sc)
        if k % 2 == 0:
            fr.glow(CX, FEET - 11, 13, 14, (170, 210, 255), 0.45)
            fr.put(electro, se)
            _sparks(fr, rng, CX, FEET - 12, 7, 6)
        else:
            fr.glow(CX, FEET - 11, 12, 13, (20, 30, 60), 0.75)       # x-ray: dark halo
            fr.glow(CX, FEET - 11, 10, 12, (200, 230, 255), 0.35)
            fr.put(skeleton, sa)
        frames.append(fr.result())
    # smoking, then slumping down
    for k, (sy, alpha) in enumerate(((1.0, 1.0), (0.92, 1.0), (0.75, 1.0), (0.55, 0.85), (0.4, 0.6), (0.3, 0.3))):
        fr = Frame(sc)
        burnt = _recolour(electro, 0.35, (18, 10, 4))
        h, w = burnt.shape[:2]
        squashed = _arr(_img(burnt).resize((w, max(1, int(h * sy))), Image.LANCZOS))
        fr.put(squashed, se, alpha=alpha)
        _smoke(fr, np.random.default_rng(9), CX, FEET - 20 * sy, k / 6)
        frames.append(fr.result())
    return frames


def burnt(sc, stand, ss, charred, sb):
    frames = []
    for k in range(4):                                              # charring
        fr = Frame(sc)
        t = (k + 1) / 4
        fr.put(stand, ss, alpha=1 - t * 0.7)
        fr.put(charred, sb, alpha=t)
        fr.glow(CX, FEET - 10, 9, 12, (255, 140, 40), 0.35 * t)
        frames.append(fr.result())
    for k in range(4):                                              # burning
        fr = Frame(sc)
        fr.glow(CX, FEET - 10, 10, 13, (255, 120, 30), 0.45 + 0.1 * (k % 2))
        fr.put(_recolour(charred, 1.0 + 0.15 * (k % 2)), sb)
        _smoke(fr, np.random.default_rng(3), CX, FEET - 22, k / 4, n=4)
        frames.append(fr.result())
    # crumbling from the head down into ash
    base = Frame(sc); base.put(charred, sb); body = base.result()
    x, y = base.field()
    ys = np.nonzero(body[..., 3].max(axis=1) > 40)[0]
    top, bot = ys.min() / sc, ys.max() / sc
    rng = np.random.default_rng(11)
    emb_src = np.argwhere(body[..., 3] > 128)
    n_steps = 10
    for k in range(n_steps):
        t = (k + 1) / n_steps
        cut = top + (bot - top) * t
        fr = Frame(sc)
        rest = body.copy()
        soft = np.clip((y - cut) / 0.8 + 0.5, 0, 1)
        rest[..., 3] *= soft
        fr.layer(rest)
        # ash pile growing at the feet (brownish grey: not tinted)
        ph = 0.6 + 3.0 * t
        prof = np.exp(-(((x - CX) / 6.0) ** 2) * 2)
        pile = prof * ph - (FEET - y)
        a = np.clip(pile * 3, 0, 1) * (y <= FEET + 0.3) * (prof > 0.08)
        out = np.zeros(x.shape + (4,), np.float32)
        out[..., 0], out[..., 1], out[..., 2] = 82, 64, 52
        out[..., 3] = a * 255
        fr.layer(out)
        # embers and flakes flying up from the crumbling line
        d = ImageDraw.Draw(fr.im)
        for _ in range(26):
            py, px = emb_src[rng.integers(len(emb_src))]
            ex, ey = px / sc, py / sc
            if ey > cut + 1: continue
            age = rng.uniform(0, 1)
            ex += rng.normal(0, 1.2) + age * 2.5
            ey -= age * 7
            col = (255, int(rng.uniform(110, 200)), 40, int(255 * (1 - age)))
            r = 0.35 * sc
            d.ellipse([ex * sc - r, ey * sc - r, ex * sc + r, ey * sc + r], fill=col)
        for _ in range(int(6 * t)):                                 # embers glowing in the pile
            ex, ey = CX + rng.normal(0, 2.5), FEET - rng.uniform(0, ph * 0.8)
            r = 0.3 * sc
            d.ellipse([ex * sc - r, ey * sc - r, ex * sc + r, ey * sc + r], fill=(255, 150, 40, 230))
        _smoke(fr, np.random.default_rng(4), CX, cut, t, n=4)
        frames.append(fr.result())
    return frames


def falling(sc, fall, sa):
    out = []
    for ang in (0, 10):
        fr = Frame(sc)
        fr.put(fall, sa, bottom=FEET - 10, anchor='centre', angle=ang, pivot=(CX, FEET - 10))
        out.append(fr.result())
    return out


def splat(sc, lying, sb):
    """Squashed flat on the floor, with a dust burst."""
    frames = []
    h, w = lying.shape[:2]
    for k, (sy, sx) in enumerate(((0.25, 1.35), (0.42, 1.18), (0.36, 1.22), (0.38, 1.2), (0.38, 1.2), (0.38, 1.2), (0.38, 1.2), (0.38, 1.2))):
        fr = Frame(sc)
        flat = _arr(_img(lying).resize((max(1, int(w * sx)), max(1, int(h * sy))), Image.LANCZOS))
        fr.put(flat, sb, bottom=FEET + 0.4)
        # dust burst: puffs flying sideways and fading
        x, y = fr.field()
        t = k / 7
        a = np.zeros(x.shape, np.float32)
        for side in (-1, 1):
            for j in range(4):
                px = CX + side * (6 + j * 2.5 + t * 9)
                py = FEET - 1.5 - j * 0.6 - t * 2
                r = 1.4 + t * 2.0
                a += np.exp(-(((x - px) / r) ** 2 + ((y - py) / (r * 0.8)) ** 2)) * (1 - t) * 0.55
        dust = np.zeros(x.shape + (4,), np.float32)
        dust[..., 0], dust[..., 1], dust[..., 2] = 150, 128, 104
        dust[..., 3] = np.clip(a, 0, 1) * 255
        fr.layer(dust)
        if k < 3:                                                    # impact lines
            d = ImageDraw.Draw(fr.im)
            for ang in (-150, -120, -60, -30):
                r0, r1 = 9 + k * 2, 13 + k * 2
                ca, sa_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                d.line([((CX + ca * r0) * sc, (FEET - 1 + sa_ * r0 * 0.5) * sc), ((CX + ca * r1) * sc, (FEET - 1 + sa_ * r1 * 0.5) * sc)],
                       fill=(255, 240, 200, 220), width=max(1, int(0.3 * sc)))
        frames.append(fr.result())
    return frames


def mummified(sc, stand, ss, mummy, sb):
    frames = []
    base = Frame(sc); base.put(stand, ss); b = base.result()
    wrap = Frame(sc); wrap.put(mummy, sb); m = wrap.result()
    x, y = base.field()
    for k in range(6):                                              # bandages wind up from the feet
        t = (k + 1) / 6
        line = FEET - 22 * t
        sel = np.clip((y - line) / 0.6 + 0.5, 0, 1)[..., None]
        comp = b * (1 - sel) + m * sel
        comp[..., 3] = np.maximum(b[..., 3] * (1 - sel[..., 0]), m[..., 3] * sel[..., 0])
        fr = Frame(sc); fr.layer(comp)
        d = ImageDraw.Draw(fr.im)                                   # the loose end being wound
        d.line([((CX - 4) * fr.sc, (line + 0.4) * fr.sc), ((CX + 5) * fr.sc, (line - 0.6) * fr.sc)],
               fill=(214, 200, 160, 255), width=max(1, int(0.9 * fr.sc)))
        frames.append(fr.result())
    for ang in (0, 3, -3, 0):                                       # stiff, wobbling
        fr = Frame(sc); fr.put(mummy, sb, angle=ang); frames.append(fr.result())
    for ang in (12, 30, 52, 74, 90, 86, 90):                        # topples backwards
        fr = Frame(sc); fr.put(mummy, sb, angle=ang, pivot=(CX - 2, FEET)); frames.append(fr.result())
    return frames


def knocked(sc, stand, ss, ko, sc_ko, stars=True):
    frames = []
    for ang in (14, 38, 64):                                        # falls backwards
        fr = Frame(sc); fr.put(stand, ss, angle=ang, pivot=(CX - 2, FEET)); frames.append(fr.result())
    ko_l = ko                                                       # head on the left (fell backwards)
    for k in range(9):
        fr = Frame(sc)
        fr.put(ko_l, sc_ko, cx=CX - 4, bottom=FEET + 0.5 - (1.0 if k == 0 else 0))
        if stars:
            d = ImageDraw.Draw(fr.im)
            hx, hy = CX - 12, FEET - 10
            for j in range(3):
                a = k * 0.7 + j * 2 * math.pi / 3
                sx, sy = hx + math.cos(a) * 4, hy + math.sin(a) * 1.4
                r = 1.0 * sc
                pts = []
                for p in range(10):
                    rr = r if p % 2 == 0 else r * 0.45
                    aa = -math.pi / 2 + p * math.pi / 5
                    pts.append((sx * sc + math.cos(aa) * rr, sy * sc + math.sin(aa) * rr))
                d.polygon(pts, fill=(255, 225, 70, 255), outline=(120, 80, 10, 255))
        frames.append(fr.result())
    return frames


def _main_part(fig):
    """Only the biggest connected figure (a grid cell can catch a boot of its neighbour)."""
    from scipy import ndimage
    a = fig[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=4))
    if n <= 1:
        return fig
    sizes = ndimage.sum(a, lab, range(1, n + 1))
    keep = lab == (int(np.argmax(sizes)) + 1)
    out = fig.copy(); out[..., 3] *= keep
    ys, xs = np.nonzero(out[..., 3] > 0)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


HUG_FH = 20.0               # Frankenstein hunched in the first pose: his walking height
HUG_PLAYER = 0.69           # the player's centre in the first pose, fraction of its width


def hugged(sc, poses):
    """Frankenstein (on the left, facing right) grabs the player, lifts him and squeezes him.
    poses: grab, lift, limp (each the two figures together). The back heel of Frankenstein
    stays put; the player of the first pose stands where the player was."""
    poses = [_main_part(p) for p in poses]
    s = HUG_FH / poses[0].shape[0]
    heel = CX - HUG_PLAYER * poses[0].shape[1] * s
    def fr(k, dx=0.0, dy=0.0):
        f = Frame(sc)
        f.put(poses[k], s, cx=heel + poses[k].shape[1] * s / 2 + dx, bottom=FEET + dy)
        return f.result()
    frames = [fr(0), fr(0, 0.3), fr(0, -0.2), fr(0, 0.2)]               # grabbed, struggling
    frames += [fr(1, 0, 0.6), fr(1), fr(1, 0, -0.3), fr(1), fr(1, 0, -0.3)]   # lifted, kicking
    frames += [fr(2, 0.3), fr(2, -0.3), fr(2, 0.3), fr(2, -0.2), fr(2)]  # squeezed
    frames += [fr(2)] * 4                                                # hangs limp
    return frames


WRAP_MH = 20.0              # (0.63.0) the mummy's height in the wrapping scene: its walking height


def wrap_poses(path, n=4):
    """(0.63.0) The mummy wrapping the player (sorgenti_ai/mummia_avvolge_p1/p2.png): one row of
    `n` poses, each the two figures together (in the last one apart). Cut at the emptiest
    columns near the even split, keeping everything in the cell (bandage ends included)."""
    from scipy import ndimage
    rgba = np.asarray(Image.open(path).convert('RGBA'), np.float32).copy()
    a = rgba[..., 3] > 40
    cs = a.sum(0)
    xs = np.nonzero(cs)[0]
    x0, x1 = xs.min(), xs.max() + 1
    cuts = [x0]
    for k in range(1, n):
        c = int(x0 + (x1 - x0) * k / n); w = (x1 - x0) // (4 * n)
        cuts.append(c - w + int(np.argmin(cs[c - w:c + w])))
    cuts.append(x1)
    out = []
    for i in range(n):
        sub = rgba[:, cuts[i]:cuts[i + 1]].copy()
        lab, m = ndimage.label(ndimage.binary_dilation(sub[..., 3] > 40, iterations=3))
        if m > 1:                                  # drop specks (not the bandage strips)
            sizes = ndimage.sum(sub[..., 3] > 40, lab, range(1, m + 1))
            for j, sz in enumerate(sizes):
                if sz < 0.002 * sub.shape[0] * sub.shape[1]:
                    sub[lab == j + 1] = 0
        ys, xs_ = np.nonzero(sub[..., 3] > 8)
        out.append(sub[ys.min():ys.max() + 1, xs_.min():xs_.max() + 1])
    return out


def _feet_x(fig):
    """Centre of the rightmost cluster of feet (the player's boots) in the bottom rows."""
    from scipy import ndimage
    a = fig[..., 3] > 80
    h = a.shape[0]
    strip = a[int(h * 0.9):].any(0)
    lab, n = ndimage.label(ndimage.binary_dilation(strip, iterations=max(2, fig.shape[1] // 60)))
    xs = np.nonzero(lab == n)[0]
    return xs.mean(), xs.max()


def wrapped(sc, poses):
    """(0.63.0) The mummy (on the left, facing right) throws a bandage round the player's legs,
    winds it up to the waist, to the neck, and the player stands wrapped from head to toe; then
    the wrapped player topples over backwards, stiff as a board, and lies at the mummy's feet.
    The player's boots stay where the player was."""
    last = poses[-1]
    # the two figures of the last pose apart: at the emptiest column of its middle part
    cs = (last[..., 3] > 40).sum(0)
    w = last.shape[1]
    cut = int(w * 0.35) + int(np.argmin(cs[int(w * 0.35):int(w * 0.75)]))
    mummy, player = last.copy(), last.copy()
    mummy[:, cut:, 3] = 0
    player[:, :cut, 3] = 0
    s = WRAP_MH / _height(mummy)
    def place(fig):                                 # cx of the image so the boots are at CX
        fx, _ = _feet_x(fig)
        return CX + (fig.shape[1] / 2 - fx) * s
    def fr(k, dx=0.0, dy=0.0):
        f = Frame(sc); f.put(poses[k], s, cx=place(poses[k]) + dx, bottom=FEET + dy)
        return f.result()
    frames = [fr(0), fr(0, -0.3), fr(0, 0.2), fr(0, -0.2)]              # the bandage flies round the legs
    frames += [fr(1), fr(1, 0.2, -0.3), fr(1, -0.2), fr(1, 0.2, -0.3)]   # wound up to the waist, waving
    frames += [fr(2), fr(2, 0.15), fr(2, -0.15), fr(2)]                  # up to the neck, pulled tight
    frames += [fr(3)] * 3                                               # wrapped from head to toe
    cx3 = place(last)
    _, fmax = _feet_x(last)
    pivot = (cx3 + (fmax - last.shape[1] / 2) * s, FEET)                  # the player's back heel
    for ang in (0, -4, 4, -12, -30, -52, -74, -90, -86, -90, -90, -90):  # wobbles, topples backwards
        f = Frame(sc)
        f.put(mummy, s, cx=cx3, bottom=FEET)
        f.put(player, s, cx=cx3, bottom=FEET, angle=ang, pivot=pivot)
        frames.append(f.result())
    return frames


def build_monster(out_dir, sc, save, name, figs, stand, height=STAND_H):
    """(0.64.0) Lightning and laser deaths of a monster. figs: [electrocuted, skeleton, charred]
    (float RGBA), stand: its walking or standing figure; height: its standing height in engine
    pixels. Returns the hd.txt lines (morte mostro_NAME_fulmine / _laser)."""
    import os
    electro, skeleton, charred = figs
    k = height / STAND_H
    se = (STAND_H + 1.5) * k / _height(electro)
    sa = se * _height(electro) / max(_height(electro), _height(skeleton)) \
        if abs(_height(skeleton) - _height(electro)) < 0.15 * _height(electro) else (STAND_H + 1.5) * k / _height(skeleton)
    ss = height / _height(stand)
    sb = (height + 0.5) / _height(charred)
    lines = []
    for cause, frames, fps in (('fulmine', electrocuted(sc, electro, skeleton, sa, se), 12),
                               ('laser', burnt(sc, stand, ss, charred, sb), 10)):
        key = f'mostro_{name}_{cause}'
        for i, f in enumerate(frames):
            save(f, os.path.join(out_dir, f'morte_{key}_f{i}.png'))
        lines.append(f'morte {key} {len(frames)} {fps}')
    return lines


def build(out_dir, sc, save, src, suffix=''):
    """src: dict with the figures (float RGBA cut from the sheets) and 'stand' (walk pose).
    Optional (0.34.0 player sheets): 'electro_h' (height of the electrocuted figure, engine px),
    'ko_len' (length of the knocked-out figure) and 'lying' defaulting to the knocked-out one;
    suffix '_p2' writes player 2's frames (morte_CAUSA_fN_p2.png)."""
    import os
    def put(name, frames):
        for k, f in enumerate(frames):
            save(f, os.path.join(out_dir, f'morte_{name}_f{k}{suffix}.png'))
        return len(frames)
    # scales: engine pixels per sheet pixel, from the standing figures of each sheet
    ss = STAND_H / _height(src['stand'])
    sa = (STAND_H + 1.5) / _height(src['skeleton'])                # skeleton ~ standing height
    sb = (STAND_H + 0.5) / _height(src['mummy'])
    if 'ko_len' in src:
        se = src['electro_h'] / _height(src['electro'])
        sf = se                                                    # same sheet, same drawing scale
        s_ko = src['ko_len'] / src['ko'].shape[1]
        s_ly = s_ko
    else:
        se = sf = sa
        s_ko = (STAND_H + 0.5) / _height(src['standing_c'])
        s_ly = sb
    n = {}
    n['fulmine'] = put('fulmine', electrocuted(sc, src['electro'], src['skeleton'], sa, se))
    n['laser'] = put('laser', burnt(sc, src['stand'], ss, src['charred'], sb))
    n['caduta_volo'] = put('caduta_volo', falling(sc, src['fall'], sf))
    n['caduta'] = put('caduta', splat(sc, src['lying'], s_ly))
    n['mummia'] = put('mummia', mummified(sc, src['stand'], ss, src['mummy'], sb))
    if 'hug' in src:
        n['frankie'] = put('frankie', hugged(sc, src['hug']))
    else:
        n['frankie'] = put('frankie', knocked(sc, src['stand'], ss, src['ko'], s_ko, True))
    if 'wrap' in src:                                               # (0.63.0)
        n['mummia_avvolge'] = put('mummia_avvolge', wrapped(sc, src['wrap']))
    n['generico'] = put('generico', knocked(sc, src['stand'], ss, src['ko'], s_ko, False))
    fps = {'fulmine': 12, 'laser': 10, 'caduta_volo': 8, 'caduta': 12, 'mummia': 10, 'frankie': 8, 'generico': 9, 'mummia_avvolge': 9}
    lines = ['# morte CAUSA FOTOGRAMMI FPS : animazione della morte del giocatore (morte_CAUSA_fN.png)',
             f'morte_riquadro {BOX_W} {BOX_H} {CX} {FEET}']
    lines += [f'morte {k} {n[k]} {fps[k]}' for k in n]
    return lines
