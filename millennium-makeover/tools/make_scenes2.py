import sys, numpy as np
from PIL import Image
ORIG, GEN, OUT = sys.argv[1:4]
def fit(src, W, H, scale=1.0, cx=.5, cy=.5):
    g = Image.open(src).convert('RGB'); s = scale*H/g.height
    g = g.resize((round(g.width*s), round(g.height*s)), Image.LANCZOS)
    c = Image.new('RGB', (W, H)); c.paste(g, (-round(cx*g.width-W/2), -round(cy*g.height-H/2)))
    return np.asarray(c).astype(float)/255
def ramp(n, a, b):  # 0 before a, 1 after b
    return np.clip((np.arange(n)-a)/(b-a), 0, 1)
def save(a, name): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'{OUT}/{name}.png')

# Habitat: portrait drawn top-left, stats text bottom-left -> keep those zones dark
a = fit(f'{GEN}/habitat.jpg', 498, 328, 1.06, .52, .5)
a = a**1.25*0.8
H, W = a.shape[:2]
dark = np.maximum(1-ramp(W, 120, 260)[None, :]*1, 0)            # left side
dark = np.maximum(dark*ramp(H, 0, 1)[:, None], 0)
k = 1 - 0.75*dark
a *= k[..., None]
save(a, 'scrHabitatArea')

# Resources: material table on the right half -> fade right side to black; keep original buttons
a = fit(f'{GEN}/resources.jpg', 498, 328, 1.12, .42, .52)
a = a**1.2*0.85
k = 1 - 0.85*ramp(W, 200, 280)[None, :]*(1-ramp(H, 280, 300))[:, None]
a *= k[..., None]
o = np.asarray(Image.open(f'{ORIG}/scrResources.png').convert('RGB')).astype(float)/255
a[70:125, 10:45] = o[70:125, 10:45]                               # the two pump buttons
save(a, 'scrResources')

# Races: 2x3 portraits on pure black (drawn masked with black)
g = Image.open(f'{GEN}/races.jpg').convert('RGB').resize((280, 450), Image.LANCZOS)
r = np.asarray(g).astype(float)/255
yy, xx = np.mgrid[0:150, 0:140]
cell = np.clip(1.25 - np.sqrt(((xx-70)/72)**2 + ((yy-72)/78)**2), 0, 1)  # soft oval vignette per cell
v = np.tile(cell, (3, 2))
r = r*v[..., None]
L = r.max(2)
r[L < 0.06] = 0                                                    # exact black = transparent
save(r, 'races')
print('ok')
