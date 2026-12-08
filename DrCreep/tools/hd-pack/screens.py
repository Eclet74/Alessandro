"""Modern screens for The Castles of Dr. Creep: controls (keyboard / joypad) and title background.

    python3 screens.py run/            -> run/keyboard.bmp, run/joystick.bmp  (controls, 1400x1050)

title_intro() is called by build_hd_pack.py (data/hd/titolo_intro.png).
Fonts (SIL Open Font License) in font/: Creepster, UnifrakturMaguntia, Pirata One, IM Fell English,
Cinzel (licences in font/OFL-*.txt).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'font')
SRC = os.path.join(HERE, 'sorgenti_ai')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))

GREEN = (150, 230, 120)
GOLD = (222, 184, 98)
PALE = (226, 220, 206)
DIM = (170, 160, 150)


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONT, name), size)
    if weight:
        try: f.set_variation_by_name(weight)
        except Exception: pass
    return f


def glow_text(img, xy, text, fnt, fill, glow=None, anchor='la', radius=10, shadow=True):
    """Text with a soft glow and a drop shadow."""
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if glow:
        g = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text(xy, text, font=fnt, fill=glow + (255,), anchor=anchor)
        g = g.filter(ImageFilter.GaussianBlur(radius))
        img.alpha_composite(g)
    if shadow:
        s = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).text((xy[0] + 3, xy[1] + 4), text, font=fnt, fill=(0, 0, 0, 200), anchor=anchor)
        img.alpha_composite(s.filter(ImageFilter.GaussianBlur(2)))
    d.text(xy, text, font=fnt, fill=fill + (255,), anchor=anchor)
    img.alpha_composite(layer)


def wall_background(W, H, dim=0.38):
    bg = Image.open(os.path.join(SRC, 'backdrop.png')).convert('RGB')
    bw, bh = bg.size
    s = max(W / bw, H / bh)
    bg = bg.resize((int(bw * s) + 1, int(bh * s) + 1), Image.LANCZOS).crop((0, 0, W, H))
    a = np.asarray(bg, np.float32) * dim
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) * 0.6
    a *= np.clip(v, 0.3, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def panel(img, box, title=None, tf=None):
    x0, y0, x1, y1 = box
    p = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle(box, 18, fill=(14, 10, 20, 170), outline=GOLD + (200,), width=3)
    d.rounded_rectangle((x0 + 7, y0 + 7, x1 - 7, y1 - 7), 13, outline=GOLD + (70,), width=1)
    img.alpha_composite(p)
    if title:
        glow_text(img, ((x0 + x1) // 2, y0 + 16), title, tf, GOLD, anchor='ma', shadow=True)


def keycap(img, x, y, label, fnt, w=None, h=54, color=(60, 54, 66)):
    d = ImageDraw.Draw(img)
    tw = d.textlength(label, font=fnt) if len(label) > 1 else 0
    w = w or max(h, int(tw) + 28)
    d.rounded_rectangle((x + 2, y + 5, x + w + 2, y + h + 5), 9, fill=(0, 0, 0, 160))
    d.rounded_rectangle((x, y, x + w, y + h), 9, fill=color + (255,), outline=(150, 140, 120, 255), width=2)
    d.rounded_rectangle((x + 5, y + 4, x + w - 5, y + h - 10), 7, fill=tuple(min(255, c + 22) for c in color) + (255,))
    arrows = {'\u2190': 180, '\u2191': 270, '\u2192': 0, '\u2193': 90}
    if label in arrows:
        import math
        a = math.radians(arrows[label]); cx, cy, r = x + w / 2, y + h / 2 - 3, h * 0.26
        pts = [(cx + r * math.cos(a + t), cy + r * math.sin(a + t)) for t in (0, 2.5, -2.5)]
        d.polygon(pts, fill=PALE + (255,))
    else:
        d.text((x + w / 2, y + h / 2 - 3), label, font=fnt, fill=PALE + (255,), anchor='mm')
    return w


def rows(img, x, y, items, kf, tf, gap=66, desc_x=None):
    """items: [([key labels], description)]"""
    for keys, desc in items:
        cx = x
        for k in keys:
            if k == '+':
                ImageDraw.Draw(img).text((cx + 4, y + 24), '+', font=tf, fill=DIM + (255,), anchor='lm'); cx += 26; continue
            if k == '/':
                ImageDraw.Draw(img).text((cx + 4, y + 24), 'o', font=tf, fill=DIM + (255,), anchor='lm'); cx += 30; continue
            cx += keycap(img, cx, y, k, kf) + 8
        ImageDraw.Draw(img).text((desc_x or cx + 14, y + 26), desc, font=tf, fill=PALE + (255,), anchor='lm')
        y += gap
    return y


def header(img, sub):
    W = img.size[0]
    glow_text(img, (W // 2, 14), 'The Castles of', font('UnifrakturMaguntia-Book.ttf', 58), GOLD, anchor='ma')
    glow_text(img, (W // 2, 70), 'Doctor Creep', font('Creepster-Regular.ttf', 92), GREEN,
              glow=(40, 160, 40), anchor='ma', radius=14)
    glow_text(img, (W // 2, 168), sub, font('PirataOne-Regular.ttf', 44), PALE, anchor='ma')


def footer(img, text):
    W, H = img.size
    ImageDraw.Draw(img).text((W // 2, H - 34), text, font=font('IMFeENrm28P.ttf', 28), fill=DIM + (255,), anchor='mm')


def keyboard_screen(path):
    W, H = 1400, 1050
    img = wall_background(W, H)
    header(img, 'Comandi da tastiera')
    pf = font('PirataOne-Regular.ttf', 40)
    kf = font('Cinzel.ttf', 22, 'Bold')
    tf = font('IMFeENrm28P.ttf', 31)
    panel(img, (40, 235, 690, 575), 'Giocatore 1', pf)
    rows(img, 70, 312, [(['←', '↑', '↓', '→'], 'movimento'),
                        (['Ctrl destro'], 'azione / fuoco'),
                        (['Shift destro'], 'esci dalla porta'),
                        (['Esc'], 'ricomincia la stanza')], kf, tf, gap=66)
    panel(img, (710, 235, 1360, 575), 'Giocatore 2', pf)
    rows(img, 740, 312, [(['8', '4', '2', '6'], 'movimento (tastierino)'),
                         (['0'], 'azione / fuoco'),
                         (['9'], 'esci dalla porta')], kf, tf, gap=66)
    panel(img, (40, 595, 1360, 1000), 'Come si gioca', pf)
    hf = font('IMFeENrm28P.ttf', 29); gf = font('PirataOne-Regular.ttf', 31)
    tips = [('Porte', 'davanti a una porta aperta: Su+Destra (o il tasto porta) per passare'),
            ('Campanelli', 'davanti al campanello premi azione: la porta accanto si apre'),
            ('Chiavi', 'raccoglile con azione; aprono la serratura dello stesso colore'),
            ('Teletrasporto', 'nella cabina tieni Su per scegliere il colore, poi azione'),
            ('Pali e scale', 'Giu\' per scivolare dai pali; Su e Giu\' sulle scale'),
            ('Generali', 'F1 menu/pausa  F2 comandi  F3 record  F10 schermo intero  -/+ finestra')]
    y = 655
    d = ImageDraw.Draw(img)
    for k, v in tips:
        d.text((80, y), k, font=gf, fill=GOLD + (255,))
        d.text((300, y + 2), v, font=hf, fill=PALE + (255,))
        y += 50
    footer(img, 'premi azione per continuare')
    img.convert('RGB').save(path)


def gamepad(img, cx, cy, s=1.0):
    d = ImageDraw.Draw(img)
    col, w = (200, 190, 170, 255), 4
    body = [(-260, -60), (-180, -110), (180, -110), (260, -60), (300, 120), (230, 200), (150, 150),
            (-150, 150), (-230, 200), (-300, 120)]
    pts = [(cx + x * s, cy + y * s) for x, y in body]
    d.polygon(pts, fill=(30, 26, 36, 230))
    d.line(pts + [pts[0]], fill=col, width=w, joint='curve')
    # bumpers
    d.rounded_rectangle((cx - 230 * s, cy - 140 * s, cx - 120 * s, cy - 112 * s), 8, outline=col, width=w)
    d.rounded_rectangle((cx + 120 * s, cy - 140 * s, cx + 230 * s, cy - 112 * s), 8, outline=col, width=w)
    # d-pad
    for dx, dy, ww, hh in ((-185, -35, 30, 90), (-215, -5, 90, 30)):
        d.rectangle((cx + dx * s, cy + dy * s, cx + (dx + ww) * s, cy + (dy + hh) * s), fill=(80, 74, 86, 255), outline=col, width=2)
    # sticks
    for x, y in ((-80, 70), (80, 70)):
        d.ellipse((cx + (x - 40) * s, cy + (y - 40) * s, cx + (x + 40) * s, cy + (y + 40) * s), outline=col, width=w)
    btn = {'Y': ((175, -55), (60, 140, 230)), 'X': ((130, -10), (230, 80, 40)),
           'B': ((220, -10), (60, 210, 210)), 'A': ((175, 35), (230, 40, 150))}
    pos = {}
    for k, ((x, y), c) in btn.items():
        r = 22 * s
        d.ellipse((cx + x * s - r, cy + y * s - r, cx + x * s + r, cy + y * s + r), fill=c + (255,), outline=(255, 255, 255, 200), width=2)
        d.text((cx + x * s, cy + y * s), k, font=font('Cinzel.ttf', 22, 'Bold'), fill=(255, 255, 255, 255), anchor='mm')
        pos[k] = (cx + x * s, cy + y * s, c)
    return pos


def joystick_screen(path):
    W, H = 1400, 1050
    img = wall_background(W, H)
    header(img, 'Comandi con il joypad')
    tf = font('IMFeENrm28P.ttf', 32)
    pos = gamepad(img, 440, 440, 1.0)
    d = ImageDraw.Draw(img)
    labels = [('Y', 'ritorna'), ('X', 'menu / salva'), ('B', 'annulla'), ('A', 'azione / fuoco')]
    y = 300
    for k, t in labels:
        x, yb, c = pos[k]
        d.line((x + 24, yb, 830, y + 16), fill=c + (255,), width=3)
        d.ellipse((822, y + 8, 838, y + 24), fill=c + (255,))
        d.text((850, y + 16), t, font=tf, fill=c + (255,), anchor='lm')
        y += 58
    d.text((850, y + 30), 'levetta / croce: movimento', font=tf, fill=PALE + (255,), anchor='lm')
    d.text((850, y + 76), 'Su+Destra: esci dalla porta', font=tf, fill=PALE + (255,), anchor='lm')
    d.text((850, y + 122), 'dorsali: finestra - / +', font=tf, fill=PALE + (255,), anchor='lm')
    # audio credits (CC-BY 4.0 requires them)
    pf = font('PirataOne-Regular.ttf', 40)
    panel(img, (40, 680, 1360, 990), 'Crediti audio', pf)
    cf = font('IMFeENrm28P.ttf', 27); gf = font('PirataOne-Regular.ttf', 29)
    lines = [('Musica', '"Graveyard Shift", "Halls of the Undead", "Phantom from Space",'),
             ('', '"Supernatural Radio A" - Kevin MacLeod (incompetech.com)'),
             ('', 'Licensed under Creative Commons: By Attribution 4.0 License'),
             ('Effetti', 'CC0: Zane Little Music, Kenney, artisticdude, psychhead_ (OpenGameArt.org)'),
             ('Caratteri', 'Creepster, UnifrakturMaguntia, Pirata One, IM Fell English, Cinzel - SIL OFL')]
    y = 740
    for k, v in lines:
        d.text((80, y), k, font=gf, fill=GOLD + (255,))
        d.text((250, y + 2), v, font=cf, fill=PALE + (255,))
        y += 46
    footer(img, 'premi azione per continuare')
    img.convert('RGB').save(path)


def title_intro(path, W, H):
    """Background of the intro title screen (engine 320x200, drawn at W x H): the castle at
    night, darkened, with the logo in the band of 'THE CASTLES OF / DOCTOR CREEP' (rows 32-63)
    and the byline in the band of 'BY ED HOBBS' (rows 112-119). The doors (rows 72-104), the
    castle name (row 160) and 'PRESS ACTION OR MENU' (row 192) are drawn by the game on top."""
    src = Image.open(os.path.join(SRC, 'title.jpg')).convert('RGB')
    sw, sh = src.size
    # keep the right part (castle, moon, tower), the left part has the old painted title
    crop = src.crop((int(sw * 0.42), 0, sw, int((sw * 0.58) / 1.6)))
    bg = crop.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W / 900))
    a = np.asarray(bg, np.float32) * 0.42
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    a *= (1 - 0.5 * np.clip((yy - 0.55) / 0.45, 0, 1))[..., None]       # darker towards the bottom
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    k = H / 200.0
    # stone ledge the doors stand on (doors: rows 72..104)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 104 * k, W, 110 * k), fill=(40, 34, 46, 255))
    d.rectangle((0, 104 * k, W, 105.2 * k), fill=(92, 84, 96, 255))
    glow_text(img, (W // 2, 17 * k), 'The Castles of', font('UnifrakturMaguntia-Book.ttf', int(17 * k)), GOLD,
              anchor='ma', radius=6 * k / 4)
    glow_text(img, (W // 2, 33 * k), 'Doctor Creep', font('Creepster-Regular.ttf', int(30 * k)), GREEN,
              glow=(40, 170, 40), anchor='ma', radius=5 * k)
    glow_text(img, (W // 2, 111 * k), 'by Ed Hobbs', font('IMFeENrm28P.ttf', int(12 * k)), PALE,
              anchor='ma', radius=2 * k)
    img.convert('RGB').save(path)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'run')
    keyboard_screen(os.path.join(out, 'keyboard.bmp'))
    joystick_screen(os.path.join(out, 'joystick.bmp'))
    print('Schermate dei comandi create in', out)
