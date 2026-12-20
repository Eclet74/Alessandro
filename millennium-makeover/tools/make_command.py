import sys, numpy as np
from PIL import Image, ImageFilter
src, orig_dir, out_dir = sys.argv[1:4]
g = Image.open(src).convert('RGB').resize((640, 480), Image.LANCZOS)
G = np.asarray(g).astype(np.float32)

def pw(knots_out, knots_in, n):
    return np.interp(np.arange(n), knots_out, knots_in)
# piecewise-linear separable warp: screen opening of the render -> mask rectangle of the game
xs = pw([0, 77, 561, 639], [20, 133, 515, 630], 640)
ys = pw([0, 44, 370, 479], [30, 88, 335, 479], 480)
xi = np.clip(xs, 0, 639); yi = np.clip(ys, 0, 479)
x0 = np.floor(xi).astype(int); y0 = np.floor(yi).astype(int)
x1 = np.minimum(x0+1, 639); y1 = np.minimum(y0+1, 479)
fx = (xi-x0)[None, :, None]; fy = (yi-y0)[:, None, None]
W = (G[y0][:, x0]*(1-fx)*(1-fy) + G[y0][:, x1]*fx*(1-fy) + G[y1][:, x0]*(1-fx)*fy + G[y1][:, x1]*fx*fy)

# slightly darker, cooler grade: the deck is lit low so the main screen dominates
W = 255*((W/255)**1.15)*0.9
# darken bands behind the text the game draws on the console
yy, xx = np.mgrid[0:480, 0:640]
def band(x0, x1, y0, y1, k):
    m = np.clip(np.minimum.reduce([(xx-x0)/12, (x1-xx)/12, (yy-y0)/6, (y1-yy)/6]), 0, 1)
    return 1 - k*m
shade = band(200, 440, 375, 405, 0.6) * band(125, 505, 418, 464, 0.62)
W *= shade[..., None]

o = np.asarray(Image.open(orig_dir+'/Command.png').convert('RGB'))
mask = (o[..., 0] == 255) & (o[..., 1] == 0) & (o[..., 2] == 255)
# frosted light panels in the side columns (used for alert / comms flash)
L = W.mean(2); sat = W.max(2)-W.min(2)
panel = (L > 150) & (sat < 40) & (yy > 60) & (yy < 385) & ((xx < 17) | (xx > 606))
panel = np.asarray(Image.fromarray((panel*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255

def save(arr, name):
    a = np.clip(arr, 0, 255).astype('uint8').copy()
    a[mask] = (255, 0, 255)
    Image.fromarray(a).save(out_dir+'/'+name)

save(W, 'Command.png')
for name, tint in [('CommandAlert.png', (1.0, 0.18, 0.12)), ('CommandFlash.png', (0.35, 0.85, 1.0))]:
    A = W.copy()
    lit = (L[..., None]/255)*np.array(tint)*300
    A = A*(1-panel[..., None]) + lit*panel[..., None]
    # light spill on surrounding panels
    glow = np.asarray(Image.fromarray((panel*255).astype('uint8')).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)/255
    A = A + glow[..., None]*np.array(tint)*90
    save(A, name)
print('ok')
