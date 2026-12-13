"""Modern screens for The Castles of Dr. Creep: controls (keyboard / joypad) and title background.

    python3 screens.py run/            -> run/keyboard.bmp, run/joystick.bmp  (controls, 1400x1050)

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


def horror_wall(W, H):
    """The title wall (sorgenti_ai/backdrop_horror.png, 16:9): one painting with room-scale bricks
    and single details (gothic window, portrait, chain, shelf with flasks, torch, skull niche),
    fitted to W x H with a slight horizontal squeeze (so the details at the edges are not cut)
    and toned down to the soft, hazy violet look of the old backdrop (less colour and contrast,
    a light blur, average brightness about 36)."""
    im = Image.open(os.path.join(SRC, 'backdrop_horror.png')).convert('RGB')
    w, h = im.size
    m = int(w * 0.015)
    im = im.crop((m, 0, w - m, h)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(0.6)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 1600)), np.float32)
    a = a.mean() + (a - a.mean()) * 0.6
    a *= np.array([1.0, 0.92, 1.15], np.float32)
    a = a * 0.85 + np.array([40, 32, 52], np.float32) * 0.15
    a *= 36.5 / a.mean()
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
    glow_text(img, (W // 2, 168), sub, font('Cinzel-Bold.ttf', 40), PALE, anchor='ma')


def footer(img, text):
    W, H = img.size
    ImageDraw.Draw(img).text((W // 2, H - 34), text, font=font('JosefinSans-SemiBold.ttf', 26), fill=DIM + (255,), anchor='mm')


def keyboard_screen(path):
    W, H = 1400, 1050
    img = wall_background(W, H)
    header(img, 'Keyboard controls')
    pf = font('Cinzel-Bold.ttf', 36)
    kf = font('Cinzel.ttf', 22, 'Bold')
    tf = font('JosefinSans-SemiBold.ttf', 29)
    panel(img, (40, 235, 690, 575), 'Player 1', pf)
    rows(img, 70, 312, [(['←', '↑', '↓', '→'], 'move'),
                        (['Right Ctrl'], 'action / fire'),
                        (['Right Shift'], 'go through a door'),
                        (['Esc'], 'restart the room')], kf, tf, gap=66)
    panel(img, (710, 235, 1360, 575), 'Player 2', pf)
    rows(img, 740, 312, [(['8', '4', '2', '6'], 'move (numeric keypad)'),
                         (['0'], 'action / fire'),
                         (['9'], 'go through a door')], kf, tf, gap=66)
    panel(img, (40, 595, 1360, 1000), 'How to play', pf)
    hf = font('JosefinSans-SemiBold.ttf', 27); gf = font('Cinzel-Bold.ttf', 27)
    tips = [('Doors', 'in front of an open door: Up+Right (or the door key) to go through'),
            ('Doorbells', 'stand in front of a doorbell and press action: its door opens'),
            ('Keys', 'pick them up with action; they open the lock of the same colour'),
            ('Teleport', 'in the booth hold Up to choose the colour, then press action'),
            ('Poles', 'Down to slide down a pole; Up and Down on ladders'),
            ('General', 'F1 menu/pause  F2 controls  F3 best times  F4 tutorial  F5 credits  F6 sound  F10 full screen')]
    y = 655
    d = ImageDraw.Draw(img)
    for k, v in tips:
        d.text((80, y), k, font=gf, fill=GOLD + (255,))
        d.text((300, y + 2), v, font=hf, fill=PALE + (255,))
        y += 50
    footer(img, 'press action to continue')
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
    header(img, 'Gamepad controls')
    tf = font('JosefinSans-SemiBold.ttf', 30)
    pos = gamepad(img, 440, 440, 1.0)
    d = ImageDraw.Draw(img)
    labels = [('Y', 'back'), ('X', 'menu / save'), ('B', 'cancel'), ('A', 'action / fire')]
    y = 300
    for k, t in labels:
        x, yb, c = pos[k]
        d.line((x + 24, yb, 830, y + 16), fill=c + (255,), width=3)
        d.ellipse((822, y + 8, 838, y + 24), fill=c + (255,))
        d.text((850, y + 16), t, font=tf, fill=c + (255,), anchor='lm')
        y += 58
    d.text((850, y + 30), 'stick / d-pad: move', font=tf, fill=PALE + (255,), anchor='lm')
    d.text((850, y + 76), 'Up+Right: go through a door', font=tf, fill=PALE + (255,), anchor='lm')
    d.text((850, y + 122), 'shoulder buttons: window - / +', font=tf, fill=PALE + (255,), anchor='lm')
    # audio credits (CC-BY 4.0 requires them)
    pf = font('Cinzel-Bold.ttf', 36)
    panel(img, (40, 680, 1360, 990), 'Credits', pf)
    cf = font('JosefinSans-SemiBold.ttf', 25); gf = font('Cinzel-Bold.ttf', 26)
    lines = [('Music', '"Graveyard Shift", "Halls of the Undead", "Phantom from Space",'),
             ('', '"Supernatural Radio A" - Kevin MacLeod (incompetech.com)'),
             ('', 'Licensed under Creative Commons: By Attribution 4.0 License'),
             ('Sounds', 'CC0: Zane Little Music, Kenney, artisticdude, psychhead_ (OpenGameArt.org)'),
             ('Fonts', 'Creepster, UnifrakturMaguntia, Cinzel, Josefin Sans (Google Fonts) - SIL OFL')]
    y = 740
    for k, v in lines:
        d.text((80, y), k, font=gf, fill=GOLD + (255,))
        d.text((250, y + 2), v, font=cf, fill=PALE + (255,))
        y += 46
    footer(img, 'press action to continue')
    img.convert('RGB').save(path)


def title_intro(path, W, H):
    """Background of the intro title screen (engine 320x200, drawn at W x H): the room backdrop
    of the game (stone wall, pipes) a little darker, with the logo in the band of
    'THE CASTLES OF / DOCTOR CREEP' (rows 12-63) and the byline under the scene (row 120).
    The scene (walkway between two doors, rows 64-112: see cHDRenderer::introSceneDraw), the
    castle name (row 160) and 'PRESS ACTION OR MENU' (row 192) are drawn by the game on top."""
    bg = horror_wall(W, H)
    a = np.asarray(bg, np.float32) * 0.62
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    xx = np.mgrid[0:H, 0:W][1].astype(np.float32) / W
    a *= (1 - 0.45 * np.clip((0.33 - yy) / 0.33, 0, 1))[..., None]      # darker behind the logo
    a *= (1 - 0.35 * np.clip((yy - 0.62) / 0.38, 0, 1))[..., None]      # and towards the bottom
    a *= (1 - 0.35 * (np.abs(xx - 0.5) * 2) ** 2)[..., None]            # vignette at the sides
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    k = H / 200.0
    glow_text(img, (W // 2, 12 * k), 'The Castles of', font('UnifrakturMaguntia-Book.ttf', int(17 * k)), GOLD,
              anchor='ma', radius=6 * k / 4)
    glow_text(img, (W // 2, 28 * k), 'Doctor Creep', font('Creepster-Regular.ttf', int(30 * k)), GREEN,
              glow=(40, 170, 40), anchor='ma', radius=5 * k)
    glow_text(img, (W // 2, 120 * k), 'by Ed Hobbs', font('JosefinSans-SemiBold.ttf', int(11 * k)), PALE,
              anchor='ma', radius=2 * k)
    img.convert('RGB').save(path)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'run')
    keyboard_screen(os.path.join(out, 'keyboard.bmp'))
    joystick_screen(os.path.join(out, 'joystick.bmp'))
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


def escape_backdrop(bg_path, crowns_path, W, H, src=None):
    """Castle escape screen (whole window, 366x272 engine pixels from (8,15)): the night
    landscape painted for it (sorgenti_ai/escape_backdrop.png, 1512x1040), cropped so that
    the top of the stone walkway is where the game makes the player walk (frame row ~205,
    the C64 road band), and its three gold crowns cut out as a separate layer
    (fuga_corone.png): the renderer puts them where the castle draws its crowns."""
    import numpy as np
    from PIL import ImageFilter
    src = src or os.path.join(SRC, 'escape_backdrop.png')
    im = Image.open(src).convert('RGB')
    a = np.asarray(im).astype(np.int32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    # crowns: gold core (the sky is violet: blue > red) plus their dark brown outline
    core = ((R - B) > 70) & (R > 120)
    core[300:] = False; core[:, :500] = False; core[:, 1000:] = False
    near = np.asarray(Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))) > 0
    m = near & (R >= B - 4)
    ys, xs = np.where(m)
    x0, x1, y0, y1 = xs.min() - 4, xs.max() + 5, ys.min() - 4, ys.max() + 5
    alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert('RGBA'); rgba.putalpha(alpha)
    rgba.crop((x0, y0, x1, y1)).save(crowns_path)
    # crop: the walkway paving (image row ~828) on frame row 205, the window from row 15
    feet_img, feet_frame, top_frame = 828, 205, 15
    r0 = 285                                    # just under the crowns, the moon whole
    s = (feet_frame - top_frame) / float(feet_img - r0)    # engine pixels per image pixel
    ch, cw = 272 / s, 366 / s
    ext = int(np.ceil(r0 + ch - im.height)) + 1  # rock wall rows missing at the bottom
    if ext > 0:
        full = Image.new('RGB', (im.width, im.height + ext))
        full.paste(im, (0, 0))
        full.paste(im.crop((0, im.height - ext, im.width, im.height)).transpose(Image.FLIP_TOP_BOTTOM), (0, im.height))
        im = full
    cx0 = (im.width - cw) / 2
    im.crop((int(round(cx0)), r0, int(round(cx0 + cw)), int(round(r0 + ch)))).resize((W, H), Image.LANCZOS).save(bg_path)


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
