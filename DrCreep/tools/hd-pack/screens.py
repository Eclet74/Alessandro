"""Modern screens for The Castles of Dr. Creep: controls (keyboard / joypad) and title background.

    python3 screens.py run/            -> run/keyboard.png, run/joystick.png  (controls, 1400x1050)

title_intro() is called by build_hd_pack.py (data/hd/titolo_intro.png).
Fonts (SIL Open Font License) in font/: Creepster, UnifrakturMaguntia, Pirata One, IM Fell English,
Cinzel (licences in font/OFL-*.txt).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'font')
SRC = os.path.join(HERE, 'sorgenti_ai')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))

GREEN = (150, 230, 120)
GOLD = (222, 184, 98)
PALE = (226, 220, 206)
DIM = (170, 160, 150)

# (0.77.0) Italian texts of the control screens (run/keyboard_it.png, run/joystick_it.png,
# shown when the game's language is Italian)
IT = {
    'Keyboard controls': 'Comandi da tastiera', 'Gamepad controls': 'Comandi del gamepad',
    'Player 1': 'Giocatore 1', 'Player 2': 'Giocatore 2', 'How to play': 'Come si gioca',
    'move': 'muovi', 'Space': 'Spazio', 'Left Ctrl': 'Ctrl sx', 'action / fire': 'azione / fuoco',
    'go through a door': 'attraversa una porta', 'restart the room': 'ricomincia la stanza',
    'move (or keypad 8 4 2 6)': 'muovi (o tastierino 8 4 2 6)', 'Right Ctrl': 'Ctrl dx',
    'action (or keypad 0)': 'azione (o tastierino 0)', 'Right Shift': 'Maiusc dx',
    'door (or keypad 9)': 'porta (o tastierino 9)', 'on the title: player 2 joins': 'sul titolo: entra il giocatore 2',
    'Doors': 'Porte', 'Doorbells': 'Campanelli', 'Keys': 'Chiavi', 'Teleport': 'Teletrasporto',
    'Poles': 'Pertiche', 'Alone': 'Da solo', 'Title': 'Titolo', 'In game': 'In gioco',
    'in front of an open door: Up+Right (or the door key) to go through':
        'davanti a una porta aperta: Su+Destra (o il tasto porta) per attraversarla',
    'stand in front of a doorbell and press action: its door opens':
        'davanti a un campanello premi azione: la sua porta si apre',
    'pick them up with action; they open the lock of the same colour':
        'si raccolgono con azione; aprono la serratura dello stesso colore',
    'in the booth hold Up to choose the colour, then press action':
        'nella cabina tieni premuto Su per scegliere il colore, poi premi azione',
    'Down to slide down a pole; Up and Down on ladders':
        'Giù per scendere da una pertica; Su e Giù sulle scale',
    'playing alone, the arrows, Right Ctrl and Right Shift control player 1 too':
        'giocando da soli, anche frecce, Ctrl dx e Maiusc dx comandano il giocatore 1',
    'F1 choose the castle  F2 options and controls  F3 best times  F4 tutorial  F5 credits':
        'F1 scegli il castello  F2 opzioni e comandi  F3 tempi migliori  F4 tutorial  F5 crediti',
    'F1 pause  F6 sound  F10 full screen  (save and load: F1 / F2 on the castle map)':
        'F1 pausa  F6 suono  F10 schermo intero  (salva e carica: F1 / F2 sulla mappa)',
    'press any key to continue': 'premi un tasto per continuare',
    'Triangle: Enter': 'Triangolo: Invio', 'Square: options (F2)': 'Quadrato: opzioni (F2)',
    'Circle: door / back': 'Cerchio: porta / indietro', 'Cross: action / fire': 'Croce: azione / fuoco',
    'stick / d-pad: move': 'levetta / croce direzionale: muovi',
    'Start / Options: castles, pause (F1)': 'Start / Options: castelli, pausa (F1)',
    'castle map: Start saves, Square loads': 'mappa del castello: Start salva, Quadrato carica',
    'Back / Share: Esc (restart the room)': 'Back / Share: Esc (ricomincia la stanza)',
    'shoulder buttons: window - / +': 'tasti dorsali: finestra - / +',
}
LANG = {'it': IT}
_tr = {}


def fit(text, fnt, maxw):
    """(0.77.0) the same font, smaller until text fits in maxw pixels"""
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    size = fnt.size
    while d.textlength(text, font=fnt) > maxw and size > 12:
        size -= 1
        fnt = fnt.font_variant(size=size)
    return fnt


def tr(s):
    """A text of the control screens in the language being drawn (see keyboard_screen)."""
    return _tr.get(s, s)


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


def horror_wall(W, H, mean=36.5, colour=0.6):
    """The title wall (titlewall.compose(): one painted wall, 16:9, with single props at room
    scale), fitted to W x H with a slight horizontal squeeze (so the props at the edges are not
    cut) and toned down to the soft, hazy violet look of the old backdrop (less colour and
    contrast, a light blur, average brightness about 36; the intro title asks for a brighter,
    more colourful version so the painting's details read)."""
    import titlewall
    im = titlewall.compose()
    w, h = im.size
    m = int(w * 0.015)
    im = im.crop((m, 0, w - m, h)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(colour)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 1600)), np.float32)
    a = a.mean() + (a - a.mean()) * 0.6
    a *= np.array([1.0, 0.92, 1.15], np.float32)
    a = a * 0.85 + np.array([40, 32, 52], np.float32) * 0.15
    a *= mean / a.mean()
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def wall_background(W, H, dim=0.38):
    bg = horror_wall(W, H)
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


def rows(img, x, y, items, kf, tf, gap=66, desc_x=None, right=None):
    """items: [([key labels], description)]"""
    for keys, desc in items:
        cx = x
        for k in keys:
            if k == '+':
                ImageDraw.Draw(img).text((cx + 4, y + 24), '+', font=tf, fill=DIM + (255,), anchor='lm'); cx += 26; continue
            if k == '/':
                ImageDraw.Draw(img).text((cx + 4, y + 24), 'o', font=tf, fill=DIM + (255,), anchor='lm'); cx += 30; continue
            cx += keycap(img, cx, y, k, kf) + 8
        dx = desc_x or cx + 14
        f = fit(desc, tf, right - dx) if right else tf      # (0.77.0) longer texts in Italian
        ImageDraw.Draw(img).text((dx, y + 26), desc, font=f, fill=PALE + (255,), anchor='lm')
        y += gap
    return y


def header(img, sub):
    W = img.size[0]
    glow_text(img, (W // 2, 14), 'The Castles of', font('UnifrakturMaguntia-Book.ttf', 58), GOLD, anchor='ma')
    glow_text(img, (W // 2, 70), 'Doctor Creep', font('Creepster-Regular.ttf', 92), GREEN,
              glow=(40, 160, 40), anchor='ma', radius=14)
    glow_text(img, (W // 2, 168), sub, font('Cinzel-Bold.ttf', 40), PALE, anchor='ma')


def footer(img, text):
    W, H = img.size
    ImageDraw.Draw(img).text((W // 2, H - 34), text, font=font('JosefinSans-SemiBold.ttf', 26), fill=DIM + (255,), anchor='mm')


def keyboard_screen(path, lang=None):
    global _tr
    _tr = LANG.get(lang, {})
    W, H = 1400, 1050
    img = wall_background(W, H)
    header(img, tr('Keyboard controls'))
    pf = font('Cinzel-Bold.ttf', 36)
    kf = font('Cinzel.ttf', 22, 'Bold')
    tf = font('JosefinSans-SemiBold.ttf', 29)
    # (0.73.0, user) player 1 on W A S D, so two players share the keyboard comfortably; the
    # arrows are player 2's in a two-player game and player 1's when playing alone
    panel(img, (40, 235, 690, 575), tr('Player 1'), pf)
    rows(img, 70, 312, [(['W', 'A', 'S', 'D'], tr('move')),
                        ([tr('Space'), tr('Left Ctrl')], tr('action / fire')),
                        (['E'], tr('go through a door')),
                        ([tr('Esc')], tr('restart the room'))], kf, tf, gap=66, right=670)
    panel(img, (710, 235, 1360, 575), tr('Player 2'), pf)
    rows(img, 740, 312, [(['←', '↑', '↓', '→'], tr('move (or keypad 8 4 2 6)')),
                         ([tr('Right Ctrl')], tr('action (or keypad 0)')),
                         ([tr('Right Shift')], tr('door (or keypad 9)')),
                         (['2'], tr('on the title: player 2 joins'))], kf, tf, gap=66, right=1340)
    panel(img, (40, 595, 1360, 1000), tr('How to play'), pf)
    hf = font('JosefinSans-SemiBold.ttf', 27); gf = font('Cinzel-Bold.ttf', 27)
    tips = [(tr('Doors'), tr('in front of an open door: Up+Right (or the door key) to go through')),
            (tr('Doorbells'), tr('stand in front of a doorbell and press action: its door opens')),
            (tr('Keys'), tr('pick them up with action; they open the lock of the same colour')),
            (tr('Teleport'), tr('in the booth hold Up to choose the colour, then press action')),
            (tr('Poles'), tr('Down to slide down a pole; Up and Down on ladders')),
            (tr('Alone'), tr('playing alone, the arrows, Right Ctrl and Right Shift control player 1 too')),
            (tr('Title'), tr('F1 choose the castle  F2 options and controls  F3 best times  F4 tutorial  F5 credits')),
            (tr('In game'), tr('F1 pause  F6 sound  F10 full screen  (save and load: F1 / F2 on the castle map)'))]
    y = 652
    d = ImageDraw.Draw(img)
    for k, v in tips:
        d.text((80, y), k, font=fit(k, gf, 205), fill=GOLD + (255,))
        # (0.67.6) a line too long for the panel (the F keys) gets a smaller font
        f, sz = hf, 27
        while d.textlength(v, font=f) > 1360 - 40 - 300 and sz > 16:
            sz -= 1; f = font('JosefinSans-SemiBold.ttf', sz)
        d.text((300, y + 2 + (27 - sz) // 2), v, font=f, fill=PALE + (255,))
        y += 42
    footer(img, tr('press any key to continue'))
    img.convert('RGB').save(path)


def gamepad(img, cx, cy, s=1.0):
    d = ImageDraw.Draw(img)
    col, w = (200, 190, 170, 255), 4
    body = [(-260, -60), (-180, -110), (180, -110), (260, -60), (300, 120), (230, 200), (150, 150),
            (-150, 150), (-230, 200), (-300, 120)]
    pts = [(cx + x * s, cy + y * s) for x, y in body]
    d.polygon(pts, fill=(30, 26, 36, 230))
    d.line(pts + [pts[0]], fill=col, width=w, joint=tr('curve'))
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


def joystick_screen(path, lang=None):
    global _tr
    _tr = LANG.get(lang, {})
    W, H = 1400, 1050
    img = wall_background(W, H)
    header(img, tr('Gamepad controls'))
    tf = font('JosefinSans-SemiBold.ttf', 30)
    pos = gamepad(img, 440, 560, 1.15)   # (0.75.0) no credits panel: they are on the credits screen (F5)
    d = ImageDraw.Draw(img)
    # (0.73.0) PlayStation names beside the letters: A = Cross, B = Circle, X = Square, Y = Triangle
    labels = [('Y', tr('Triangle: Enter')), ('X', tr('Square: options (F2)')), ('B', tr('Circle: door / back')),
              ('A', tr('Cross: action / fire'))]
    y = 380
    for k, t in labels:
        x, yb, c = pos[k]
        d.line((x + 24, yb, 830, y + 16), fill=c + (255,), width=3)
        d.ellipse((822, y + 8, 838, y + 24), fill=c + (255,))
        d.text((850, y + 16), t, font=fit(t, tf, W - 30 - 850), fill=c + (255,), anchor='lm')
        y += 52
    sf = font('JosefinSans-SemiBold.ttf', 27)
    for i, t in enumerate((tr('stick / d-pad: move'),
                           tr('Start / Options: castles, pause (F1)'),
                           tr('castle map: Start saves, Square loads'),
                           tr('Back / Share: Esc (restart the room)'),
                           tr('shoulder buttons: window - / +'))):
        d.text((850, y + 22 + i * 40), t, font=fit(t, sf, W - 30 - 850), fill=PALE + (255,), anchor='lm')
    footer(img, tr('press any key to continue'))
    img.convert('RGB').save(path)


def logo(img, cx, top, k):
    """The game's logo, as on the intro title: 'The Castles of' in UnifrakturMaguntia, gold,
    over 'Doctor Creep' in Creepster, green with a green glow (k = image px per C64 px)."""
    glow_text(img, (cx, top), 'The Castles of', font('UnifrakturMaguntia-Book.ttf', int(17 * k)), GOLD,
              anchor='ma', radius=6 * k / 4)
    glow_text(img, (cx, top + 16 * k), 'Doctor Creep', font('Creepster-Regular.ttf', int(30 * k)), GREEN,
              glow=(40, 170, 40), anchor='ma', radius=5 * k)


def title_logo(path, k):
    """(0.71.1, user) The logo alone on a transparent 240 x 76 (C64 px) image, for the start
    of the credits (cHDRenderer::creditsDraw); the text starts 8 px from the top."""
    img = Image.new('RGBA', (int(240 * k), int(76 * k)), (0, 0, 0, 0))
    logo(img, img.size[0] // 2, 8 * k, k)
    img.save(path)


def title_intro(path, W, H):
    """Background of the intro title screen (engine 320x200, drawn at W x H): the room backdrop
    of the game (stone wall, pipes) a little darker, with the logo in the band of
    'THE CASTLES OF / DOCTOR CREEP' (rows 6-52) with the byline under it (row 56, 0.75.1).
    The scene (walkway between two doors, rows 64-112: see cHDRenderer::introSceneDraw) and the
    castle name under it (cHDRenderer::introPlaqueDraw) are drawn by the game on top."""
    bg = horror_wall(W, H, mean=62, colour=0.85)
    a = np.asarray(bg, np.float32) * 0.8
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    xx = np.mgrid[0:H, 0:W][1].astype(np.float32) / W
    a *= (1 - 0.45 * np.clip((0.33 - yy) / 0.33, 0, 1))[..., None]      # darker behind the logo
    a *= (1 - 0.35 * np.clip((yy - 0.62) / 0.38, 0, 1))[..., None]      # and towards the bottom
    a *= (1 - 0.35 * (np.abs(xx - 0.5) * 2) ** 2)[..., None]            # vignette at the sides
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    k = H / 200.0
    # (0.75.1, user) the byline right under the logo, smaller, so that under the scene only the
    # castle name stands out (drawn by the game)
    logo(img, W // 2, 6 * k, k)
    glow_text(img, (W // 2, 56 * k), 'by Ed Hobbs', font('JosefinSans-SemiBold.ttf', int(7 * k)), PALE,
              anchor='ma', radius=2 * k)
    img.convert('RGB').save(path)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'run')
    keyboard_screen(os.path.join(out, 'keyboard.png'))
    joystick_screen(os.path.join(out, 'joystick.png'))
    keyboard_screen(os.path.join(out, 'keyboard_it.png'), 'it')
    joystick_screen(os.path.join(out, 'joystick_it.png'), 'it')
    print('Control screens written to', out)


def title_full(path, W, H, src=None):
    """Full-window title screen (the whole visible window, borders included: 366x272 engine
    pixels, ratio 1.346). The picture is simply stretched to that size; a picture made in that
    ratio (e.g. 1464x1088) is used as it is."""
    src = src or os.path.join(SRC, 'title_full.webp')
    Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS).save(path)


def map_background(path, W, H):
    """Map screen background (whole window, 366x272 engine pixels): the castle plan drawn on
    dark blue-violet blueprint paper, with a fine grid every 8 engine pixels (the map rooms
    are made of 8x8 squares), a vignette and the warm light of a lantern from the top left."""
    import numpy as np
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    base = np.array([28, 30, 58], np.float32)
    img = np.ones((H, W, 3), np.float32) * base
    # paper fibres
    n = rng.normal(0, 1, (H // 4 + 1, W // 4 + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) - 128
    img += n[..., None] * 0.18
    # grid: 8 engine px (the map rooms use 8x8 squares), stronger every 32
    ex, ey = xx / W * 366 - 8 + 0.5, yy / H * 272 - 15 + 0.5        # C64 bitmap coordinates
    px = W / 366.0
    def lines(period, width):
        dx = np.abs(((ex + 24) % period) - period / 2) * px
        dy = np.abs(((ey + 50) % period) - period / 2) * px
        return np.clip(1 - (np.minimum(period / 2 * px - dx, period / 2 * px - dy) / width), 0, 1)
    img += lines(8, 0.9)[..., None] * np.array([40, 52, 90], np.float32) * 0.35
    img += lines(32, 1.4)[..., None] * np.array([60, 80, 130], np.float32) * 0.45
    # lantern light from the top left, vignette
    glow = np.exp(-(((u - 0.12) / 0.55) ** 2 + ((v - 0.05) / 0.45) ** 2))
    img += glow[..., None] * np.array([70, 48, 22], np.float32)
    vig = 1 - 0.55 * np.clip(np.hypot(u - 0.5, v - 0.5) / 0.72, 0, 1) ** 2
    img *= vig[..., None]
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(path)


def escape_backdrop(bg_path, W, H, src=None):
    """Castle escape screen (whole window, 366x272 engine pixels from (8,15)): a night landscape
    outside the castle (0.53.0: sorgenti_ai/fuga_notte.png, SpriteCook, 2048x1152) drawn at the
    scale of the player: the road is a thin band whose top edge (image row ~803) is where the
    game makes the player walk (frame row 205), trees, fence and gravestones sized to a 21-pixel
    figure. No crowns (user, 13/12/2026). The 16:9 painting is cropped to keep the castle on the
    left and the moon on the right and squeezed a little to the window's 1.35 ratio."""
    import numpy as np
    src = src or os.path.join(SRC, 'fuga_notte.png')
    im = Image.open(src).convert('RGB')
    feet_img, feet_frame, top_frame = 806, 205, 15
    s = (feet_frame - top_frame) / float(feet_img)      # engine pixels per image pixel (row 0 at the top)
    ch = 272 / s
    if ch > im.height:                                  # a row or two missing at the bottom: repeat the last
        full = Image.new('RGB', (im.width, int(np.ceil(ch))))
        full.paste(im, (0, 0))
        full.paste(im.crop((0, im.height - 1, im.width, im.height)).resize((im.width, full.height - im.height)), (0, im.height))
        im = full
    x0, x1 = 220, 1860                                  # castle on the left, moon on the right
    im.crop((x0, 0, x1, int(round(ch)))).resize((W, H), Image.LANCZOS).save(bg_path)


def menu_backgrounds(menu_path, credits_path, W, H, src=None):
    """Backgrounds of the HD options menu and of the credits (whole window, 366x272 engine
    pixels): the title picture, blurred and darkened under a violet veil (menu), and almost
    black with only the moon and the castle showing through (credits)."""
    import numpy as np
    from PIL import ImageFilter
    src = src or os.path.join(SRC, 'title_full.webp')
    im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.6 * np.clip(np.hypot(xx / W - 0.5, yy / H - 0.5) / 0.7, 0, 1) ** 2
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 160)), np.float32)
    veil = np.array([26, 18, 44], np.float32)
    m = (a * 0.38 + veil * 0.62) * vig[..., None]
    Image.fromarray(m.clip(0, 255).astype(np.uint8)).save(menu_path)
    b = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 400)), np.float32)
    lum = b.mean(axis=2, keepdims=True)
    c = (b * 0.05 + lum * 0.03) * vig[..., None] + np.array([4, 3, 8], np.float32)
    Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(credits_path)


def memorial_photo(src_path, out_path, W, H):
    """(0.60.0) Photo of Ed Hobbs for the dedication in the credits (sorgenti_ai/ed_hobbs.png,
    given by the user, already cut out on a transparent background): fitted into W x H, a
    slightly warm black and white, the shirt fading out at the bottom and a faint glow behind
    the head so the dark cap does not vanish into the dark background."""
    from scipy import ndimage
    im = Image.open(src_path).convert('RGBA')
    k = min(W / im.width, H / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    canvas = np.zeros((H, W, 4), np.float32)
    x0 = (W - a.shape[1]) // 2
    canvas[H - a.shape[0]:, x0:x0 + a.shape[1]] = a
    lum = canvas[..., :3].mean(-1)
    tone = np.stack([lum * 1.04, lum * 0.98, lum * 0.88], -1)        # warm black and white
    alpha = canvas[..., 3] / 255.0
    yy = (np.arange(H, dtype=np.float32) + 0.5) / H
    alpha *= np.clip((1.0 - yy) / 0.22, 0, 1)[:, None]               # fade out at the bottom
    # soft oval vignette: the shoulders cut by the photo edges fade out instead of ending
    # on a straight line
    xx = (np.arange(W, dtype=np.float32) + 0.5) / W
    r = np.hypot((xx[None, :] - 0.5) / 0.56, (yy[:, None] - 0.45) / 0.62)
    oval = np.clip((1.0 - r) / 0.22, 0, 1)
    alpha *= oval
    # soft halo behind the figure (drawn under it), a pale warm light
    halo = ndimage.gaussian_filter(alpha, W * 0.06) * 0.35 * oval
    out = np.zeros((H, W, 4), np.float32)
    hc = np.array((235, 215, 170), np.float32)
    A = alpha + halo * (1 - alpha)
    out[..., :3] = (tone * alpha[..., None] + hc * (halo * (1 - alpha))[..., None]) / np.maximum(A, 1e-4)[..., None]
    out[..., 3] = A * 255
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA').save(out_path)
