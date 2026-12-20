"""Ridisegna le 13 icone della barra (IconBar48x48.png, 672x144: riga 0 normale, riga 1 evidenziata,
riga 2 solo simboli su magenta) in stile plancia: simboli a tratto in metallo chiaro su grafite.
Disegno vettoriale a 4x e riduzione Lanczos. Le caselle restano nelle posizioni originali."""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
ORIG, OUT = sys.argv[1], sys.argv[2]
S = 4
SEGS = [(0,50),(57,91),(108,134),(154,187),(201,232),(251,278),(300,326),(346,377),(391,429),(443,473),(492,521),(539,567),(583,619)]
CY = 19                      # centro verticale dei simboli (righe 0..38)
R = 15*S                     # raggio utile del simbolo

def sym(i, d, cx, cy, w):
    def P(x, y): return (cx+x*R, cy+y*R)
    def circle(x, y, r, fill=None): d.ellipse([cx+(x-r)*R, cy+(y-r)*R, cx+(x+r)*R, cy+(y+r)*R], outline=255, width=w, fill=fill)
    def line(*pts): d.line([P(*p) for p in pts], fill=255, width=w, joint='curve')
    def rect(x0, y0, x1, y1, fill=None): d.rounded_rectangle([*P(x0, y0), *P(x1, y1)], radius=int(0.12*R), outline=255, width=w, fill=fill)
    if i == 0:   # sistema solare: sole e due orbite con pianeti
        circle(0, 0, .2, 255)
        d.ellipse([*P(-.5, -.5), *P(.5, .5)], outline=255, width=max(1, w*2//3))
        d.ellipse([*P(-.88, -.88), *P(.88, .88)], outline=255, width=max(1, w*2//3))
        circle(.35, -.35, .12, 255); circle(-.62, .62, .14, 255)
    elif i == 1:  # base lunare: mozzo + 6 moduli
        circle(0, 0, .22)
        for k in range(6):
            a = math.radians(90+60*k); x, y = .72*math.cos(a), .72*math.sin(a)
            line((.22*math.cos(a), .22*math.sin(a)), (x*.72, y*.72)); circle(x, y, .2)
    elif i == 2:  # colonie: mozzo + 4 bracci
        circle(0, 0, .2)
        for k in range(4):
            a = math.radians(45+90*k); x, y = .7*math.cos(a), .7*math.sin(a)
            line((.2*math.cos(a), .2*math.sin(a)), (x*.7, y*.7)); circle(x, y, .2)
    elif i == 3:  # ricerca: beuta
        line((-.18, -.85), (-.18, -.25), (-.7, .7), (.7, .7), (.18, -.25), (.18, -.85))
        line((-.32, -.85), (.32, -.85)); line((-.45, .3), (.45, .3))
        circle(-.12, .5, .07, 255); circle(.2, .42, .05, 255)
    elif i == 4:  # produzione: ingranaggio a 8 denti trapezoidali
        n = 8; pts = []
        for k in range(n):
            a = 2*math.pi*k/n
            for da, r in ((-.30, .6), (-.17, .84), (.17, .84), (.30, .6)):
                pts.append(P(r*math.cos(a+da*1.0), r*math.sin(a+da*1.0)))
        d.polygon(pts, outline=255, width=w); circle(0, 0, .24)
    elif i == 5:  # flotta: navetta
        line((0, -.9), (.28, -.4), (.3, .45), (.7, .8), (-.7, .8), (-.3, .45), (-.28, -.4), (0, -.9))
        line((-.3, .45), (.3, .45)); circle(0, -.2, .1)
    elif i == 6:  # database: cilindri
        for y in (-.6, -.1, .4):
            d.ellipse([*P(-.6, y-.18), *P(.6, y+.18)], outline=255, width=w)
        line((-.6, -.6), (-.6, .62)); line((.6, -.6), (.6, .62))
        d.arc([*P(-.6, .42), *P(.6, .78)], 0, 180, fill=255, width=w)
    elif i == 7:  # bacheca: foglio appuntato
        rect(-.6, -.7, .6, .85)
        for y in (-.15, .15, .45): line((-.35, y), (.35, y))
        circle(0, -.7, .14, 255)
    elif i == 8:  # archivio: floppy
        d.polygon([P(-.75, -.75), P(.5, -.75), P(.75, -.5), P(.75, .75), P(-.75, .75)], outline=255, width=w)
        rect(-.42, -.75, .38, -.25); rect(-.5, .15, .5, .75)
    elif i == 9:  # diario: libro aperto
        line((0, -.55), (0, .7))
        line((0, -.55), (-.4, -.72), (-.85, -.6), (-.85, .6), (-.4, .5), (0, .7))
        line((0, -.55), (.4, -.72), (.85, -.6), (.85, .6), (.4, .5), (0, .7))
    elif i == 10:  # +1 ora: orologio
        circle(0, 0, .82); line((0, 0), (0, -.55)); line((0, 0), (.38, .18)); circle(0, 0, .06, 255)
    elif i == 11:  # +1 giorno: calendario
        rect(-.75, -.62, .75, .8); line((-.75, -.25), (.75, -.25))
        line((-.38, -.85), (-.38, -.45)); line((.38, -.85), (.38, -.45))
        for x in (-.4, 0, .4):
            for y in (.1, .48): circle(x, y, .07, 255)
    elif i == 12:  # prossimo evento: avanti veloce
        d.polygon([P(-.85, -.6), P(-.15, 0), P(-.85, .6)], outline=255, width=w)
        d.polygon([P(-.15, -.6), P(.55, 0), P(-.15, .6)], outline=255, width=w)
        line((.75, -.6), (.75, .6))

def symbols_mask():
    m = Image.new('L', (672*S, 48*S), 0); d = ImageDraw.Draw(m)
    for i, (a, b) in enumerate(SEGS):
        sym(i, d, (a+b+1)/2*S, CY*S, int(2.4*S))
    return m.resize((672, 48), Image.LANCZOS)

orig = np.asarray(Image.open(f'{ORIG}/IconBar48x48.png').convert('RGB')).astype(float)
deck = np.asarray(Image.open(f'{OUT}/IconBar48x48.png').convert('RGB')).astype(float)  # già in stile plancia
M = np.asarray(symbols_mask()).astype(float)/255
glow = np.asarray(Image.fromarray((M*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.2))).astype(float)/255
shadow = np.roll(np.roll(glow, 1, 0), 1, 1)
yy = np.arange(48)[:, None]
metal = np.stack([np.interp(yy, [0, 38], [242, 168])]*3, -1)[..., 0] * np.array([1.0, .98, .93])
amber = np.stack([np.interp(yy, [0, 38], [255, 214]), np.interp(yy, [0, 38], [196, 128]), np.interp(yy, [0, 38], [92, 40])], -1)[:, 0, :]

def tile_bg(light):
    # fondo grafite spazzolato per le righe 0..37, separatori nelle stesse colonne dell'originale
    rng = np.random.default_rng(7)
    base = np.interp(np.arange(38), [0, 18, 37], [58, 40, 26] if not light else [82, 62, 40])
    bg = np.repeat(base[:, None], 672, 1)[..., None] * np.array([1.0, 1.02, 1.06])
    bg += rng.normal(0, 1.6, (1, 672, 1))           # spazzolatura orizzontale
    for i in range(len(SEGS)-1):
        x = (SEGS[i][1]+SEGS[i+1][0])//2
        bg[:, x] = (16, 17, 19); bg[:, x+1] = (90, 92, 96)
    bg[0] = (120, 122, 126); bg[37] = (12, 12, 14)
    return bg

out = deck.copy()
for row, light in ((0, False), (1, True)):
    y0 = row*48
    out[y0:y0+38] = tile_bg(light)
    col = amber if light else metal
    blk = out[y0:y0+48]
    blk[:] = blk*(1-0.75*shadow[..., None])                        # ombra incisa
    if light: blk[:] = blk + np.array([255, 170, 70])*glow[..., None]*0.35
    blk[:] = blk*(1-M[..., None]) + col[:, None, :]*M[..., None]
# riga 2: solo simboli su magenta (bordo netto: il magenta è trasparente)
r2 = np.zeros((48, 672, 3)); r2[:] = (255, 0, 255)
on = M > 0.5
r2[on] = (metal[:, None, :]*np.ones((1, 672, 1)))[on]
out[96:144] = r2
Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(f'{OUT}/IconBar48x48.png')
print('ok')
