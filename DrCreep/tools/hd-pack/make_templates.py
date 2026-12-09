"""
Templates for drawing the teleport booth and receiver by hand (or with an image generator):
guides at the exact scale of the HD objects, the current procedural drawing, the player at the
same scale.  Usage:  python3 make_templates.py HD_PACK_DIR OUT_DIR
(HD_PACK_DIR = output of build_hd_pack.py, used for the player sprite and the font).
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import teleport as T

U = 16                      # template pixels per engine pixel
WALL = (38, 34, 44)
EXAMPLE = (255, 60, 44)     # lamp colour used in the previews (C64 red = colore_luce 2)
# player sprite position inside the boxes, measured in the game (DRCREEP_LOG)
PLAYER_BOOTH = (6, 23)
PLAYER_RECEIVER = (8, 15)


def composite(layers, w, h, rgb, bg=WALL, base=None):
    """layers: (img float RGBA, mode, coloured). Opaque preview on a wall colour."""
    if base is None:
        out = np.zeros((h * U, w * U, 3), np.float32)
        out[...] = bg
    else:
        out = np.asarray(base.convert('RGB'), np.float32)
    col = np.array(rgb, np.float32) / 255
    for img, mode, coloured in layers:
        a = img[..., 3:] / 255
        c = img[..., :3] * (col if coloured else 1)
        if mode == 'add':
            out = out + c * a
        else:
            out = out * (1 - a) + c * a
    return np.clip(out, 0, 255).astype(np.uint8)


def sprite(pack):
    im = Image.open(os.path.join(pack, 'spr_0.png')).convert('RGBA')
    return im.resize((24 * U, 21 * U), Image.LANCZOS)


def font(pack, size):
    for f in ('font/JosefinSans-SemiBold.ttf', 'font/Cinzel-Bold.ttf'):
        p = os.path.join(pack, f)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def guides(w, h, items, pack, player, ghost=90):
    """Transparent image with the guides; items: list of (kind, data, colour, label)."""
    im = Image.new('RGBA', (w * U, h * U), (0, 0, 0, 0))
    sp = sprite(pack)
    a = np.asarray(sp, np.float32); a[..., 3] *= ghost / 255
    im.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA'), (player[0] * U, player[1] * U))
    d = ImageDraw.Draw(im)
    f = font(pack, 20)
    legend = 0
    P = lambda pts: [(x * U, y * U) for x, y in pts]
    d.rectangle([0, 0, w * U - 1, h * U - 1], outline=(0, 220, 255, 255), width=3)
    for kind, data, colour, label in items:
        if kind == 'poly':
            q = P(data); d.line(q + [q[0]], fill=colour, width=3)
            lx, ly = q[0]
        elif kind == 'rect':
            (x0, y0), (x1, y1) = P(data); d.rectangle([x0, y0, x1, y1], outline=colour, width=3)
            lx, ly = x0, y0
        elif kind == 'line':
            q = P(data); d.line(q, fill=colour, width=3)
            lx, ly = q[0]
        elif kind == 'circle':
            (cx, cy), r = data
            d.ellipse([(cx - r) * U, (cy - r) * U, (cx + r) * U, (cy + r) * U], outline=colour, width=3)
            d.line([(cx * U - 12, cy * U), (cx * U + 12, cy * U)], fill=colour, width=2)
            d.line([(cx * U, cy * U - 12), (cx * U, cy * U + 12)], fill=colour, width=2)
            lx, ly = (cx + r) * U + 6, (cy - r) * U
        if label:
            d.text((10, 8 + legend * 26), label, font=f, fill=colour, stroke_width=3, stroke_fill=(0, 0, 0, 255))
            legend += 1
    return im


def save_set(out, name, w, h, layers, front, items, pack, player):
    g = guides(w, h, items, pack, player)
    g.save(os.path.join(out, f'{name}_guida.png'))
    Image.new('RGBA', (w * U, h * U), (0, 0, 0, 0)).save(os.path.join(out, f'{name}_vuota.png'))
    prev = Image.fromarray(composite(layers + front, w, h, EXAMPLE)).convert('RGBA')
    prev.save(os.path.join(out, f'{name}_attuale.png'))
    # with the player: back layers, player, then the layers in front of him (glass)
    back = Image.fromarray(composite(layers, w, h, EXAMPLE)).convert('RGBA')
    back.alpha_composite(sprite(pack), (player[0] * U, player[1] * U))
    withp = Image.fromarray(composite(front, w, h, EXAMPLE, base=back))
    withp.save(os.path.join(out, f'{name}_attuale_con_personaggio.png'))
    ov = prev.copy(); ov.alpha_composite(g)
    ov.save(os.path.join(out, f'{name}_guida_su_attuale.png'))


def main():
    pack, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    sc = U
    # --- booth ---------------------------------------------------------------------------
    W, H = T.BOOTH_W, T.BOOTH_H
    bx, by = T.BEACON
    x, y = T._field(W, H, sc)
    spill = np.exp(-(((x - bx) / 8.0) ** 2 + ((y - 19.0) / 3.0) ** 2)) * 0.25
    layers = [(T.booth_shadow(sc), 'n', False), (T.booth_body(sc), 'n', False),
              (T.booth_energy(0, sc), 'add', True), (T.bulb_glass(W, H, sc, bx, by), 'n', True),
              (T.bulb_halo(W, H, sc, bx, by, 0, T.PULSE, radius=11.0, strength=0.85, spill=spill), 'add', True),
              (T.booth_bulb_cage(sc), 'n', False)]
    front = [(T.booth_glass(sc), 'n', False)]
    Y, G, M, R, Wh = (255, 220, 0, 255), (80, 255, 120, 255), (255, 80, 255, 255), (255, 90, 70, 255), (255, 255, 255, 255)
    items = [
        ('line', [(0, 47.9), (40, 47.9)], Y, 'pavimento y 768'),
        ('rect', [(4, 24), (27, 48)], Wh, 'frontale 64..432 x 384..768'),
        ('poly', [(27, 24), (33, 18), (33, 42), (27, 48)], Wh, None),
        ('poly', [(4, 24), (10, 18), (33, 18), (27, 24)], Wh, None),
        ('rect', [(T.CH_X0, T.CH_Y0), (T.CH_X1, T.CH_Y1)], M, 'vano 138..358 x 424..688'),
        ('circle', ((bx, by), T.BULB_R), G, 'lampada (248,144) r 64'),
    ]
    save_set(out, 'cabina', W, H, layers, front, items, pack, PLAYER_BOOTH)
    # --- receiver ------------------------------------------------------------------------
    W, H = T.REC_W, T.REC_H
    cx, cy = T.REC_C
    x, y = T._field(W, H, sc)
    spill = np.exp(-(np.hypot(x - cx, y - cy) / 6.5) ** 2) * 0.25
    layers = [(T.receiver_shadow(sc), 'n', False), (T.receiver_body(sc), 'n', False),
              (T.bulb_glass(W, H, sc, cx, cy), 'n', True),
              (T.bulb_halo(W, H, sc, cx, cy, 0, T.PULSE, radius=12.0, strength=0.85, spill=spill), 'add', True),
              (T.receiver_bulb_cage(sc), 'n', False)]
    items = [
        ('circle', ((cx, cy), T.BULB_R), G, 'lampada (240,256) r 64'),
        ('circle', ((cx, cy), 7.4), Wh, 'rosone r 118'),
        ('circle', ((cx, cy), 9.2), M, 'anello selezione r 147'),
    ]
    save_set(out, 'ricevitore', W, H, layers, [], items, pack, PLAYER_RECEIVER)
    # player at the same scale
    sprite(pack).save(os.path.join(out, 'personaggio_scala.png'))


if __name__ == '__main__':
    main()
