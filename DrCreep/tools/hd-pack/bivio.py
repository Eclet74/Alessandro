"""(0.75.0) Castle selection screen: a grotesque signpost at a crossroads at night.

Background: sorgenti_ai/bivio_sfondo.webp (Magnific, retouched by the user, 1280x960): the
crossroads with the bare twisted post (two skulls and a lantern), a dense black forest where
the road vanishes, castles in the moonlight.
Boards: cut from two Magnific sheets of blank dark planks on black (sorgenti_ai/
bivio_cartelli_1.jpg, _2.jpg). Each castle gets one board, nailed to the post at its own angle
and size, with the name carved through it (dark letters); the selected board is drawn from a
second picture whose letters glow, as if a light shone through them from behind (the
Tutorial: blood red wood and a red light).

Output (window pictures, 366x272 engine pixels at K px each):
    bivio_sfondo.png                  the background
    bivio_<name>.png / _luce.png      every board, carved / lit, same size and place
    bivio.txt                         'cartello NAME X Y W H' (engine px, in post order, top
                                      first) and 'strada X0 Y0 H0 X1 Y1 H1' (where the walker
                                      starts and where it vanishes, feet and height)
"""
import os

import numpy as np
import scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sorgenti_ai')
FONT = os.path.join(HERE, 'font', 'Creepster-Regular.ttf')

CASTLES = ['Tutorial', 'Alternation', 'Baskerville', 'Callanwolde', 'Carpathia', 'Doublecross', 'Freedonia',
           'Lovecraft', 'Parthenia', 'Rittenhouse', 'Romania', 'Sylvania', 'Tannenbaum', 'Teasdale']


def boards():
    """Every blank board of the two sheets, as RGBA pictures (the black sheet made transparent)."""
    out = []
    for n in ('bivio_cartelli_2.jpg', 'bivio_cartelli_1.jpg'):
        im = Image.open(os.path.join(SRC, n)).convert('RGB')
        a = np.asarray(im.convert('L')).astype(int)
        m = nd.binary_fill_holes(nd.binary_closing(a > 28, iterations=3))
        lab, _ = nd.label(m)
        for i, s in enumerate(nd.find_objects(lab)):
            w, h = s[1].stop - s[1].start, s[0].stop - s[0].start
            if w < 250 or h > 200:
                continue                    # round boards, coffin lids, tall pieces
            al = Image.fromarray(((lab[s] == i + 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1))
            b = im.crop((s[1].start, s[0].start, s[1].stop, s[0].stop)).convert('RGBA')
            b.putalpha(al)
            out.append(b)
    return out


# One board per castle, in post order (top first): board (index in boards()), side of the post,
# angle (degrees, counter-clockwise), width (window px at K=4), vertical nudge. Arrow boards are
# turned so they point away from the post. Boards 7, 13, 14 and 18 (split arrow, round insert,
# hole) are not used: the name would cross the crack or the hole.
LAYOUT = [
    ('Tutorial',    12, 'R', 5, 330, 0),
    ('Alternation',  1, 'L', -7, 330, 4),
    ('Baskerville',  4, 'R', -6, 340, 0),
    ('Callanwolde',  2, 'L', 9, 345, 0),
    ('Carpathia',   10, 'R', 8, 315, 0),
    ('Doublecross',  5, 'L', -4, 350, -2),
    ('Freedonia',    3, 'R', -9, 320, 0),
    ('Lovecraft',    0, 'L', 6, 330, 0),
    ('Parthenia',    6, 'R', 4, 325, 0),
    ('Rittenhouse',  8, 'L', -8, 355, 0),
    ('Romania',     16, 'R', -3, 290, 0),
    ('Sylvania',     9, 'L', 5, 315, 0),
    ('Tannenbaum',  17, 'R', 7, 345, 0),
    ('Teasdale',    11, 'L', -5, 300, 0),
]
ARROW_LEFT = {0, 4, 10}
ARROW_RIGHT = {12}
POST_X, TOP, BOTTOM = 455, 335, 905          # window px at K=4 (1464 x 1088)
MARGIN = 40                                  # room for the glow around a lit board


def carve(board, name, lit, tutorial):
    """The board with the name cut through: dark hollow letters, or lit ones (light behind)."""
    b = board.copy()
    if tutorial:                                # blood red wood
        a = np.asarray(b).astype(float)
        g = a[..., :3].mean(axis=2, keepdims=True)
        a[..., :3] = np.clip(g * np.array([1.75, 0.30, 0.28]) + np.array([22, 0, 0]), 0, 255)
        b = Image.fromarray(a.astype('uint8'), 'RGBA')
    d = ImageDraw.Draw(b)
    fs = int(b.height * 0.52)
    while fs > 14:
        f = ImageFont.truetype(FONT, fs)
        if d.textlength(name.upper(), font=f) < b.width * 0.76:
            break
        fs -= 2
    mask = Image.new('L', b.size)
    ImageDraw.Draw(mask).text((b.width / 2, b.height / 2 + 2), name.upper(), font=f, anchor='mm', fill=255)
    m = np.minimum(np.asarray(mask), np.asarray(b.getchannel('A')))
    mask = Image.fromarray(m)
    big = Image.new('RGBA', (b.width + 2 * MARGIN, b.height + 2 * MARGIN), (0, 0, 0, 0))
    bm = Image.new('L', big.size)
    bm.paste(mask, (MARGIN, MARGIN))
    if lit:
        light = (255, 70, 50) if tutorial else (255, 196, 96)
        core = (255, 170, 150) if tutorial else (255, 240, 190)
        halo = Image.new('RGBA', big.size, light + (0,))
        halo.putalpha(bm.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, v * 2)))
        big = Image.alpha_composite(big, halo)
        big.alpha_composite(b, (MARGIN, MARGIN))
        glow = Image.new('RGBA', big.size, light + (0,))
        glow.putalpha(bm.filter(ImageFilter.GaussianBlur(5)))
        big = Image.alpha_composite(big, glow)
        fill = Image.new('RGBA', big.size, core + (255,))
        big.paste(fill, (0, 0), bm)
    else:
        big.alpha_composite(b, (MARGIN, MARGIN))
        hollow = Image.new('RGBA', big.size, (6, 4, 12, 255))
        big.paste(hollow, (0, 0), bm)
        # a thin light edge on the lower lip of every cut, as on carved wood
        lip = np.clip(np.asarray(bm).astype(int) - np.roll(np.asarray(bm), -3, axis=0).astype(int), 0, 255)
        edge = Image.new('RGBA', big.size, (150, 120, 120, 120) if tutorial else (160, 150, 180, 110))
        big.paste(edge, (0, 0), Image.fromarray(lip.astype('uint8')))
    return big


def build(out, W, H):
    """Background, carved and lit boards, bivio.txt. W x H: window picture size (366x272 * K)."""
    K = W / 366.0
    bg = Image.open(os.path.join(SRC, 'bivio_sfondo.webp')).convert('RGB').resize((W, H), Image.LANCZOS)
    bg.save(os.path.join(out, 'bivio_sfondo.png'))
    s = W / 1464.0
    B = boards()
    lines = ['# castle selection: cartello NAME X Y W H (engine px, post order), strada X0 Y0 H0 X1 Y1 H1']
    n = len(LAYOUT)
    for i, (name, bi, side, ang, width, dy) in enumerate(LAYOUT):
        b = B[bi]
        if (side == 'R' and bi in ARROW_LEFT) or (side == 'L' and bi in ARROW_RIGHT):
            b = b.transpose(Image.FLIP_LEFT_RIGHT)
        w = int(width * s)
        b = b.resize((w, int(min(b.height * w / b.width, w / 3.5))), Image.LANCZOS)   # planks a little stretched
        y = (TOP + (BOTTOM - TOP) * i / (n - 1) + dy) * s
        tut = name == 'Tutorial'
        pics = [carve(b, name, lit, tut).rotate(ang, expand=True, resample=Image.BICUBIC) for lit in (False, True)]
        pw, ph = pics[0].size
        x = POST_X * s - 14 * s - MARGIN if side == 'R' else POST_X * s + 14 * s + MARGIN - pw
        y0 = y - ph / 2
        key = name.lower()
        pics[0].save(os.path.join(out, f'bivio_{key}.png'))
        pics[1].save(os.path.join(out, f'bivio_{key}_luce.png'))
        lines.append(f'cartello {key} {x / K:.2f} {y0 / K:.2f} {pw / K:.2f} {ph / K:.2f}')
    # the road: from the bottom, a little left of the middle, up and to the right into the
    # black opening of the forest (source picture: feet at 600,885 then 930,640; the window
    # shows the picture down to about 258 engine px)
    fx = W / 1280.0 / K
    lines.append(f'strada {600 * fx:.1f} {885 * fx:.1f} 44 {930 * fx:.1f} {640 * fx:.1f} 14')
    open(os.path.join(out, 'bivio.txt'), 'w').write('\n'.join(lines) + '\n')


def preview(out, path, sel):
    """The screen as the game draws it, for checking the layout by eye."""
    bg = Image.open(os.path.join(out, 'bivio_sfondo.png')).convert('RGBA')
    K = bg.width / 366.0
    rows = [ln.split() for ln in open(os.path.join(out, 'bivio.txt'))]
    rows = [p for p in rows if p and p[0] == 'cartello']
    rows.sort(key=lambda p: p[1] == sel)            # the selected board is drawn last, on top
    for p in rows:
        im = Image.open(os.path.join(out, f'bivio_{p[1]}{"_luce" if p[1] == sel else ""}.png')).convert('RGBA')
        bg.alpha_composite(im, (int(round(float(p[2]) * K)), int(round(float(p[3]) * K))))
    bg.convert('RGB').save(path)


if __name__ == '__main__':
    import sys
    if sys.argv[1] == 'sheet':
        B = boards()
        sheet = Image.new('RGB', (4 * 420, ((len(B) + 3) // 4) * 230), 'gray')
        d = ImageDraw.Draw(sheet)
        for i, b in enumerate(B):
            x, y = (i % 4) * 420, (i // 4) * 230
            sheet.paste(b, (x + 10, y + 20), b)
            d.text((x + 5, y + 2), str(i), fill='yellow')
        sheet.save(sys.argv[2])
    else:                                   # bivio.py OUT_DIR PREVIEW.png [selected]
        os.makedirs(sys.argv[1], exist_ok=True)
        build(sys.argv[1], 1464, 1088)
        preview(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'carpathia')
