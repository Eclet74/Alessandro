"""Restyle the masked overlay graphics (wireframes, selections, bunker, terraformer, nebulae).
Same file names, sizes and positions; masks preserved (black or magenta = transparent).
usage: make_overlays.py <orig Graphics dir> <out Graphics dir>
"""
import sys, os
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
MAG = np.array([255, 0, 255], np.uint8)


def load(n):
    return np.array(Image.open(os.path.join(src, n)).convert('RGB')).astype(np.int32)


def save(a, n):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(dst, n))
    print(n)


def scan(h, w, off=0):
    return (np.arange(h)[:, None] + off) % 2 == 0 + np.zeros((1, w), bool)


# --- green wireframes (black = transparent) --------------------------------
# keep only the line cores, drop the dark antialias halo, hologram mint colour
# with a slight brightness falloff from the centre of the drawing.
def wire(n, core=(110, 255, 170), edge=(40, 190, 120)):
    a = load(n)
    g = a[..., 1]
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - w / 2, yy - h * .45) / (w * .5)
    k = np.clip(1.05 - .35 * r, .6, 1)[..., None]
    out = np.zeros_like(a)
    m_core = g >= 150
    m_edge = (g >= 80) & ~m_core
    out[m_core] = (np.array(core) * k)[m_core]
    out[m_edge] = (np.array(edge) * k)[m_edge]
    # anything still non-black must not be near-black (would read as a dark smear)
    return out


for n in ('base.png', 'Colony.png'):
    save(wire(n), n)


# --- red selection pentagons (magenta = transparent) -----------------------
# solid dark fill -> scanline tint (every other row), border -> bright red-orange
def select(n):
    a = load(n)
    h, w, _ = a.shape
    mag = (a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] > 200)
    white = (a.min(-1) > 200)
    R = a[..., 0]
    out = np.empty_like(a)
    out[:] = MAG
    fill = ~mag & ~white & (R >= 30) & (R < 90)
    border = ~mag & ~white & (R >= 90)
    sl = (np.arange(h)[:, None] % 2 == 0) & np.ones((1, w), bool)
    f = fill & sl
    out[f] = (150, 20, 18)
    out[border & (R >= 160)] = (255, 70, 50)
    out[border & (R < 160)] = (200, 40, 30)
    out[white] = a[white]
    return out


for n in ('BaseSelection2.png', 'ColonySelection.png'):
    save(select(n), n)


# --- bunker octagons: green (normal) and red (selected); black transparent ---
a = load('bunker.png')
R, G = a[..., 0], a[..., 1]
h, w, _ = a.shape
sl = (np.arange(h)[:, None] % 2 == 0) & np.ones((1, w), bool)
out = np.zeros_like(a)
out[(G >= 150)] = (110, 255, 170)
out[(G >= 50) & (G < 150) & (R < 40)] = (40, 170, 110)
out[(R >= 150)] = (255, 70, 50)
out[(R >= 50) & (R < 150) & (G < 40)] = (190, 35, 28)
redfill = (R >= 15) & (R < 50) & (G < 10)
out[redfill & sl] = (130, 18, 15)
save(out, 'bunker.png')

# --- terraformer droplet: blue fill -> scanline tint, outline brighter -------
a = load('terraformer.png')
B = a[..., 2]
h, w, _ = a.shape
sl = (np.arange(h)[:, None] % 2 == 0) & np.ones((1, w), bool)
out = np.zeros_like(a)
out[B >= 150] = (90, 180, 255)
out[(B >= 90) & (B < 150)] = (40, 110, 220)
out[(B >= 40) & (B < 90) & sl] = (20, 60, 150)
save(out, 'terraformer.png')


# --- nebula particle textures: fBm clouds, same palette, soft radial falloff --
def fbm(n, seed, oct=6):
    rng = np.random.default_rng(seed)
    acc = np.zeros((n, n))
    amp, tot = 1., 0.
    for o in range(oct):
        s = 2 ** (o + 2)
        g = rng.random((s + 1, s + 1))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
        acc += amp * np.array(im) / 255.
        tot += amp
        amp *= .55
    return acc / tot


def nebula(seed, cols, n=128):
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    rr = np.hypot(xx, yy)
    fall = np.clip(1 - rr, 0, 1) ** 1.6
    out = np.zeros((n, n, 3))
    for i, (c, th) in enumerate(cols):
        d = fbm(n, seed + 7 * i)
        dens = np.clip((d - th) / (1 - th), 0, 1) ** 1.3 * fall
        out += dens[..., None] * np.array(c)
    det = fbm(n, seed + 99, 7)
    out *= (.6 + .8 * det)[..., None]
    out = 255 * (1 - np.exp(-out / 255 * 2.6))
    out[out.max(-1) < 3] = 0
    return out


save(nebula(11, [((255, 140, 40), .36), ((255, 230, 140), .55), ((150, 40, 10), .28)]), 'Nebula.png')
save(nebula(23, [((50, 60, 255), .36), ((50, 230, 60), .46), ((210, 60, 150), .52)]), 'nebulablue.png')
