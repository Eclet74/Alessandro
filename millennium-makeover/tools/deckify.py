"""Ritocca i pannelli dell'interfaccia nello stile della plancia: metallo grafite/grigio caldo,
testi chiari, spie colorate preservate. Lascia intatti i colori-maschera e il nero puro."""
import sys, colorsys, numpy as np
from PIL import Image
ORIG, OUT = sys.argv[1], sys.argv[2]
NAMES = sys.argv[3:]
# palette della plancia: dal nero grafite al bianco caldo
stops = np.array([[0.00, 10, 11, 13], [0.25, 38, 41, 45], [0.50, 92, 96, 100],
                  [0.75, 170, 172, 170], [1.00, 236, 232, 222]], float)
def gradmap(L):
    return np.stack([np.interp(L, stops[:, 0], stops[:, c]) for c in (1, 2, 3)], -1)/255
for n in NAMES:
    im = Image.open(f'{ORIG}/{n}')
    a = np.asarray(im.convert('RGB')).astype(float)/255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(2), a.min(2); sat = (mx-mn)/np.maximum(mx, 1e-6)
    keep = ((r == 1) & (g == 0) & (b == 1)) | ((r == 0) & (g == 1) & (b == 0)) | (mx == 0)
    L = 0.299*r + 0.587*g + 0.114*b
    # contrasto: le facce dei pulsanti scendono verso la grafite, testi e spigoli salgono
    Lc = np.clip((L-0.08)/0.84, 0, 1)
    Lc = np.where(Lc < 0.6, Lc**1.35, 1-(1-Lc)**0.8)
    out = gradmap(Lc)
    # spie e indicatori fortemente saturi (rosso, verde, giallo, ambra) restano colorati
    hue = np.zeros_like(L)
    accent = (sat > 0.55) & (mx > 0.35)
    # tinta: azzurri, verde acqua e blu vengono riportati al metallo neutro
    d = np.maximum(mx-mn, 1e-6)
    h = np.where(mx == r, ((g-b)/d) % 6, np.where(mx == g, (b-r)/d+2, (r-g)/d+4))*60
    accent &= ~((h > 150) & (h < 265))
    out = np.where(accent[..., None], a*0.9, out)
    out[keep] = a[keep]
    res = Image.fromarray((np.clip(out, 0, 1)*255).astype('uint8'))
    if im.mode == 'RGBA':
        res.putalpha(im.split()[-1])
    res.save(f'{OUT}/{n}')
    print('ok', n)
