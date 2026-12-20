"""Hangar (scrHanger 498x328): foto dell'hangar attorno al riquadro 3D della nave.
Nero puro = trasparente (vista 3D a sinistra). Pulsanti originali in basso a sinistra,
ricolorati in palette plancia."""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
ORIG, GEN, OUT, DECK = sys.argv[1:5]
W, H = 498, 328
src = Image.open(f'{GEN}/hangar.jpg').convert('RGB')
s = W/src.width*1.18
im = src.resize((round(src.width*s), round(src.height*s)), Image.LANCZOS)
cx, cy = 0.53, 0.50
x0 = int(np.clip(im.width*cx - W/2, 0, im.width-W)); y0 = int(np.clip(im.height*cy - H/2, 0, im.height-H))
a = np.asarray(im.crop((x0, y0, x0+W, y0+H))).astype(float)/255
a = np.clip(a, 0, 1)**1.1*0.92
yy, xx = np.mgrid[0:H, 0:W]
# pannello dati a destra: vetro scuro per i testi
panel = (xx >= 282) & (yy < 286)
f = np.ones((H, W))
f[panel] = 0.22
f = np.asarray(Image.fromarray((f*255).astype('uint8')).filter(ImageFilter.GaussianBlur(3))).astype(float)/255
a *= f[..., None]
# riquadro 3D a sinistra: trasparente, con cornice metallica
VX1, VY1 = 232, 287
a[(xx < VX1) & (yy < VY1)] = 0
out = Image.fromarray((a*255).astype('uint8'))
d = ImageDraw.Draw(out)
d.line([(VX1, 0), (VX1, VY1), (0, VY1)], fill=(120, 122, 124), width=2)
d.line([(VX1+2, 0), (VX1+2, VY1+2), (0, VY1+2)], fill=(40, 42, 45), width=1)
# striscia comandi: pulsanti originali ricolorati
deck = Image.open(f'{DECK}').convert('RGB')
strip = np.asarray(deck.crop((0, 289, 244, 326))).copy()
reg = np.asarray(out).copy()
blk = strip.sum(2) == 0
sub = reg[289:326, 0:244]
sub[~blk] = strip[~blk]
sub[blk] = (sub[blk]*0.5).astype('uint8')
reg[289:326, 0:244] = sub
b = reg.astype(int)
b[(b.sum(2) < 4) & ~((xx < VX1) & (yy < VY1))] = [3, 3, 4]   # niente buchi indesiderati
Image.fromarray(b.astype('uint8')).save(f'{OUT}/scrHanger.png')
print('ok')
