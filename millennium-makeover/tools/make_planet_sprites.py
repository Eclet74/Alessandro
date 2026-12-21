"""planets.png (300x675): 9 pianeti x 4 dimensioni su celle 75x75, ri-renderizzati come sfere
illuminate dalle mappe ad alta risoluzione. Stesse posizioni e dimensioni degli sprite originali;
nero puro = trasparente. La Terra resta "bruciata" come nella trama (oceani vaporizzati).
uso: make_planet_sprites.py <mappe 2k> <Textures del gioco (per Plutone)> <planets.png originale> <out>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
SRC, TEX, ORIG, OUT = sys.argv[1:5]
SS = 4   # sovracampionamento

def load(p): return np.asarray(Image.open(p).convert('RGB').resize((2048, 1024), Image.LANCZOS)).astype(float)/255
maps = {0: load(f'{SRC}/2k_mercury.jpg'), 1: load(f'{SRC}/2k_venus_atmosphere.jpg'),
        3: load(f'{SRC}/2k_mars.jpg'), 4: load(f'{SRC}/2k_jupiter.jpg'), 5: load(f'{SRC}/2k_saturn.jpg'),
        6: load(f'{SRC}/2k_uranus.jpg'), 7: load(f'{SRC}/2k_neptune.jpg'), 8: load(f'{TEX}/Pluto.jpg')}
# Terra devastata: mappa reale rimappata su rossi bruciati (oceani scuri, terre incandescenti)
e = load(f'{SRC}/2k_earth_daymap.jpg'); L = e @ [.3, .55, .15]
ocean = (e[..., 2] > e[..., 0]*1.15)
grad = np.array([[.18, .03, .05], [.55, .10, .16], [.86, .30, .28], [.98, .62, .48]])
t = np.clip(np.where(ocean, L*.6, .35+L*.9), 0, 1)*3
i0 = np.clip(t.astype(int), 0, 2); fr = (t-i0)[..., None]
maps[2] = grad[i0]*(1-fr) + grad[i0+1]*fr

ring = np.asarray(Image.open(f'{SRC}/2k_saturn_ring_alpha.png').convert('RGBA')).astype(float).mean(0)/255

orig = np.asarray(Image.open(ORIG).convert('RGB')).astype(int)
lab, n = ndimage.label(orig.sum(2) > 30)
size = {}
for s in ndimage.find_objects(lab):
    h, w = s[0].stop-s[0].start, s[1].stop-s[1].start
    if h < 3: continue
    r, c = int((s[0].start+h/2)//75), int((s[1].start+w/2)//75)
    size[(r, c)] = max(size.get((r, c), 0), max(w, h))
SAT_R = {0: 6, 1: 11, 2: 15, 3: 21}       # raggio del disco di Saturno (gli anelli allargano il riquadro)

light = np.array([-.62, -.32, .72]); light /= np.linalg.norm(light)
out = np.zeros((675*SS, 300*SS, 3))
for (row, col), dmax in size.items():
    R = (SAT_R[col] if row == 5 else dmax/2)*SS
    cx, cy = (col*75+37.5)*SS, (row*75+37.5)*SS
    y0, y1 = int(cy-75*SS/2), int(cy+75*SS/2); x0, x1 = int(cx-75*SS/2), int(cx+75*SS/2)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    X, Y = (xx+.5-cx)/R, (yy+.5-cy)/R
    rr = X**2+Y**2; inside = rr < 1
    Z = np.sqrt(np.clip(1-rr, 0, 1))
    tilt = np.radians(18)                                   # asse un po' inclinato, come nelle foto
    Xr, Yr = X*np.cos(tilt)+Y*np.sin(tilt), -X*np.sin(tilt)+Y*np.cos(tilt)
    lon = np.arctan2(Xr, Z) + np.radians(40*row)            # ogni pianeta mostra una faccia diversa
    lat = np.arcsin(np.clip(-Yr, -1, 1))
    m = maps[row]
    u = ((lon/(2*np.pi)+.5) % 1)*(m.shape[1]-1); v = (.5-lat/np.pi)*(m.shape[0]-1)
    col_ = m[v.astype(int).clip(0, m.shape[0]-1), u.astype(int).clip(0, m.shape[1]-1)]
    lam = np.clip(X*light[0]+Y*light[1]+Z*light[2], 0, 1)
    shade = .06 + .94*lam**.85
    limb = .75+.25*Z                                         # oscuramento al bordo
    img = col_*(shade*limb)[..., None]
    if row in (1, 4, 5, 6, 7, 2):                            # atmosfere: sottile alone sul lato illuminato
        rim = np.clip(1-Z, 0, 1)**3*lam*.35
        img += rim[..., None]*np.array([.75, .85, 1.0])
    cell = np.where(inside[..., None], img, 0)
    if row == 5:                                             # anelli di Saturno
        ang = np.radians(-35); k = .2
        Ur, Vr = X*np.cos(ang)-Y*np.sin(ang), X*np.sin(ang)+Y*np.cos(ang)
        rd = np.sqrt(Ur**2+(Vr/k)**2)
        tt = (rd-1.24)/(2.27-1.24); on = (tt >= 0) & (tt <= 1)
        idx = (tt.clip(0, 1)*(len(ring)-1)).astype(int)
        rc = ring[idx, :3]*(.55+.45*np.clip(-Ur*light[0], 0, 1)+.2)[..., None]
        ra = ring[idx, 3]*on
        front = Vr > 0
        draw = on & (front | ~inside)
        cell = np.where(draw[..., None], cell*(1-ra[..., None])+rc*ra[..., None], cell)
        # ombra del pianeta sugli anelli, dal lato opposto alla luce
        sh = on & ~inside & (X*light[0]+Y*light[1] > 0) & (np.abs(X*light[1]-Y*light[0]) < 1)
        cell = np.where(sh[..., None], cell*.25, cell)
    out[y0:y1, x0:x1] = np.maximum(out[y0:y1, x0:x1], cell)
img = Image.fromarray((np.clip(out, 0, 1)*255).astype('uint8')).resize((300, 675), Image.LANCZOS)
a = np.asarray(img).copy(); a[a.sum(2) < 9] = 0                   # niente aloni quasi-neri
Image.fromarray(a).save(OUT); print(OUT)
