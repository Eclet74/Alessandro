import sys, numpy as np
from PIL import Image
# fit_scene.py src dst W H scale cx cy gamma gain
src, dst = sys.argv[1], sys.argv[2]
W, H = int(sys.argv[3]), int(sys.argv[4])
scale, cx, cy, gamma, gain = map(float, sys.argv[5:10])
g = Image.open(src).convert('RGB')
s = scale * H / g.height
g = g.resize((round(g.width*s), round(g.height*s)), Image.LANCZOS)
# (cx, cy): point of the source (fractions of its size) that goes to the centre of the target
x0 = round(cx*g.width - W/2); y0 = round(cy*g.height - H/2)
canvas = Image.new('RGB', (W, H)); canvas.paste(g, (-x0, -y0))
a = np.asarray(canvas).astype(float)/255
a = a**gamma * gain
Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(dst)
