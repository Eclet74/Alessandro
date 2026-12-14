"""Title wall (0.52.0): the wall behind the title, the attract-loop room previews and the menus.

One wall painted once (sorgenti_ai/titolo_muro.png: SpriteCook painting with room-scale bricks,
its painted props removed by cloning bricks from the same courses), with single props hung on it
at the size they have in the rooms (autoroom.HANG heights, engine px): AI props
(sorgenti_ai/titolo_oggetti.png: gothic window, chain, shelf with flasks, torch, skull niche;
sorgenti_ai/ritratto_creep.png: portrait of Doctor Creep from riferimenti/mood-1.webp) and a few
pieces of the room kit (roomkit.sprites()), each used once: a compendium of the castle rooms.
Nothing on it moves.

0.65.0: the user's richer painting (sorgenti_ai/titolo_muro_ricco.webp: pipes, gears, broken
bricks with machinery, alchemy niches) replaces the composed wall when present.
"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorgenti_ai')

# cells of titolo_oggetti.png
SHEET = {'window': (30, 99, 507, 1053), 'chain': (516, 188, 724, 1017), 'shelf': (706, 440, 1334, 931),
         'torch': (1341, 267, 1517, 932), 'niche': (1538, 388, 2029, 993)}
# (prop, height, centre x, top y) in engine px of the 320x200 screen; 'kit:NAME' = room kit piece
PLACE = [('window', 40, 34, 8), ('kit:stendardo', 24, 84, 4), ('portrait', 18, 262, 16), ('chain', 18, 232, 0),
         ('kit:gabbia', 22, 302, 20), ('torch', 15, 296, 78), ('kit:ingranaggio', 22, 160, 72),
         ('kit:voltmetro', 14, 110, 84), ('shelf', 13, 44, 128), ('kit:vasi_scaffale', 18, 100, 150),
         ('kit:tavola_anatomica', 20, 196, 140), ('niche', 22, 264, 158)]


def _glow(wall, cx, cy, r, col, k):
    yy, xx = np.mgrid[0:wall.height, 0:wall.width]
    g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)) * k
    a = np.asarray(wall, np.float32).copy()
    a[..., :3] += g[..., None] * np.array(col, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


_CACHE = []


def compose():
    """The wall with its props, at the painting's size (2048x1152, 16:9)."""
    if _CACHE:
        return _CACHE[0].copy()
    rich = os.path.join(SRC, 'titolo_muro_ricco.webp')
    if os.path.exists(rich):
        _CACHE.append(Image.open(rich).convert('RGB').resize((2048, 1152), Image.LANCZOS))
        return _CACHE[0].copy()
    wall = Image.open(os.path.join(SRC, 'titolo_muro.png')).convert('RGBA')
    sheet = Image.open(os.path.join(SRC, 'titolo_oggetti.png')).convert('RGBA')
    kit = None
    k = wall.height / 200.0
    for name, h, ex, ey in PLACE:
        if name.startswith('kit:'):
            if kit is None:
                import roomkit
                kit = roomkit.sprites()
            p = Image.fromarray(np.clip(np.asarray(kit[name[4:]]), 0, 255).astype(np.uint8))
            col, bri = 0.8, 0.75           # the kit pieces are flatter and brighter than the painting
        elif name == 'portrait':
            p = Image.open(os.path.join(SRC, 'ritratto_creep.png')).convert('RGBA')
            col, bri = 0.85, 0.85
        else:
            p = sheet.crop(SHEET[name])
            col, bri = 0.85, 0.85
        p = p.crop(p.split()[3].getbbox())
        H = round(h * k)
        p = p.resize((max(1, round(p.width * H / p.height)), H), Image.LANCZOS)
        rgb = ImageEnhance.Brightness(ImageEnhance.Color(p.convert('RGB')).enhance(col)).enhance(bri)
        p = Image.merge('RGBA', (*rgb.split(), p.split()[3]))
        x0, y0 = round(ex * wall.width / 320 - p.width / 2), round(ey * k)
        sh = Image.new('RGBA', wall.size, (0, 0, 0, 0))
        sh.paste(Image.new('RGBA', p.size, (4, 2, 8, 255)), (x0 + 5, y0 + 7), p.split()[3].point(lambda v: int(v * 0.6)))
        wall.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
        wall.alpha_composite(p, (x0, y0))
        if name == 'shelf':
            wall = _glow(wall, x0 + p.width * 0.32, y0 + p.height * 0.35, 45, (20, 70, 25), 0.9).convert('RGBA')
        if name == 'torch':
            wall = _glow(wall, x0 + p.width / 2, y0 + p.height * 0.08, 40, (90, 50, 15), 0.8).convert('RGBA')
    _CACHE.append(wall.convert('RGB'))
    return _CACHE[0].copy()


if __name__ == '__main__':
    import sys
    compose().save(sys.argv[1] if len(sys.argv) > 1 else 'titlewall.png')
