"""Texture planetarie ad alta risoluzione (2048x1024, equirettangolari) dalle mappe di
Solar System Scope (CC BY 4.0, basate su dati NASA). Mantiene le convenzioni del gioco:
nuvole terrestri con trasparenza ricavata dalla luminosità, anelli su fondo nero.
uso: make_planets.py <cartella mappe 2k> <Textures originali> <Textures out>"""
import sys, numpy as np
from PIL import Image, ImageFilter
SRC, ORIG, OUT = sys.argv[1:4]
MAP = {'Earth.jpg': 'earth_daymap', 'Moon.jpg': 'moon', 'Mars.jpg': 'mars', 'Mercury.jpg': 'mercury',
       'Venus.jpg': 'venus_atmosphere', 'Jupiter.jpg': 'jupiter', 'Saturn.jpg': 'saturn',
       'Uranus.jpg': 'uranus', 'Neptune.jpg': 'neptune', 'Sol.jpg': 'sun', 'Galaxy.jpg': 'stars_milky_way'}
for dst, n in MAP.items():
    im = Image.open(f'{SRC}/2k_{n}.jpg').convert('RGB')
    if im.size != (2048, 1024): im = im.resize((2048, 1024), Image.LANCZOS)
    if n == 'stars_milky_way':          # cielo: un filo più scuro, come l'originale
        im = Image.fromarray((np.asarray(im).astype(float)*0.8).astype('uint8'))
    im.save(f'{OUT}/{dst}', quality=92); print(dst)
# nuvole: luminosità = opacità. Fondo come l'originale ma più tenue, nuvole bianche nitide
c = np.asarray(Image.open(f'{SRC}/2k_earth_clouds.jpg').convert('L').resize((2048, 1024), Image.LANCZOS)).astype(float)/255
c = np.clip((c-0.08)/0.8, 0, 1)**0.9
bg = np.array([92, 150, 186], float)/255
rgb = bg*(1-c[..., None]) + np.array([1, 1, 1])*c[..., None]
Image.fromarray((rgb*255).astype('uint8')).save(f'{OUT}/EarthClouds.jpg', quality=92); print('EarthClouds.jpg')
# anelli di Saturno: profilo radiale reale, stessi raggi dell'originale (foro = metà del raggio)
strip = np.asarray(Image.open(f'{SRC}/2k_saturn_ring_alpha.png').convert('RGBA')).astype(float)/255
prof = strip.mean(0)                                 # 2048 campioni dal bordo interno all'esterno
N = 1024; yy, xx = np.mgrid[0:N, 0:N]; r = np.hypot(xx-N/2+.5, yy-N/2+.5)/(N/2)
t = np.clip((r-0.5)/0.5, 0, 1); idx = (t*(len(prof)-1)).astype(int)
col = prof[idx, :3]*prof[idx, 3:4]
col[(r < 0.5) | (r > 1.0)] = 0
Image.fromarray((np.clip(col*1.15, 0, 1)*255).astype('uint8')).save(f'{OUT}/Rings.jpg', quality=92); print('Rings.jpg')
