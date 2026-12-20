import sys, numpy as np
from PIL import Image, ImageEnhance
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
s = 0.47
im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
x0, y0 = 7, 45
im = im.crop((x0, y0, x0+494, y0+328))
a = np.asarray(im).astype(float)/255
a = a**1.35 * 0.62                       # darker, moodier so the wireframe overlay stays readable
a[..., 2] *= 1.08; a[..., 0] *= 0.95     # cool tint
# vignette
yy, xx = np.mgrid[0:328, 0:494]
v = 1 - 0.45*(((xx-247)/300)**2 + ((yy-164)/220)**2)
a *= np.clip(v, 0, 1)[..., None]
out = Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
out.save(dst)
print('mean', np.asarray(out.convert('L')).mean())
