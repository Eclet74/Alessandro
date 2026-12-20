import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[1]
W, H = 304, 123
S = 4  # supersampling
img = Image.new('L', (W*S, H*S), 0); d = ImageDraw.Draw(img)
def spaced(text, font, y, tracking, fill):
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + tracking*(len(text)-1)
    x = (W*S - total)/2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=font, fill=fill); x += w + tracking
big = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Light.otf', 40*S)
small = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 11*S)
spaced('MILLENNIUM', big, 22*S, 5*S, 255)
d.line([(70*S, 82*S), (234*S, 82*S)], fill=110, width=S)
spaced('REMAKE', small, 90*S, 9*S, 200)
m = np.asarray(img.resize((W, H), Image.LANCZOS)).astype(float)/255
# metallo freddo: bianco caldo in alto, acciaio in basso
grad = np.linspace(0, 1, H)[:, None]
col = np.stack([236-60*grad, 234-52*grad, 228-40*grad], -1) * np.ones((1, W, 1))
glow = np.asarray(img.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))).astype(float)/255
rgb = col*m[..., None] + np.array([90, 120, 150])*glow[..., None]*0.35
rgb = np.clip(rgb, 0, 255).astype('uint8')
rgb[(m < 0.02) & (glow < 0.05)] = 0          # sfondo nero = trasparente nel gioco
Image.fromarray(rgb).save(out)
