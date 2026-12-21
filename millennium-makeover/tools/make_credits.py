"""Nomi degli autori nell'intro (Rick.png, Steve.png): stesso stile del titolo, Inter
spaziato, metallo chiaro su nero puro (il nero è trasparente)."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; S = 4
for fn, text, size in (('Rick.png', 'RICK BLACKWELL', (380, 30)), ('Steve.png', 'STEVE DEMUTH', (330, 30))):
    W, H = size[0]*S, size[1]*S
    f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 23*S)
    tr = 5*S
    widths = [ImageDraw.Draw(Image.new('L', (1, 1))).textlength(c, font=f) for c in text]
    tw = sum(widths) + tr*(len(text)-1)
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); x = (W-tw)/2
    for c, w in zip(text, widths): d.text((x, H/2), c, font=f, fill=255, anchor='lm'); x += w + tr
    m = m.resize(size, Image.LANCZOS)
    a = np.asarray(m).astype(float)/255
    yy = np.linspace(0, 1, size[1])[:, None]
    metal = np.stack([215+25*(1-yy), 220+22*(1-yy), 226+18*(1-yy)], -1)*np.ones((1, size[0], 1))
    glow = np.asarray(m.filter(ImageFilter.GaussianBlur(3))).astype(float)/255*0.25
    rgb = metal*a[..., None] + np.array([120, 160, 200])*glow[..., None]*(1-a[..., None])
    rgb = np.clip(rgb, 0, 255).astype('uint8')
    rgb[(a < 0.02) & (glow < 0.02)] = 0
    Image.fromarray(rgb).transpose(Image.FLIP_LEFT_RIGHT).save(f'{OUT}/{fn}')   # il gioco li mostra specchiati; print(fn)
