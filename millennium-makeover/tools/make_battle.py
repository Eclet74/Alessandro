import sys, numpy as np
from PIL import Image
gen, orig_dir, out_dir = sys.argv[1:4]
o = np.asarray(Image.open(f'{orig_dir}/scrBattleGrid.png').convert('RGB'))
mask = (o[..., 0] == 0) & (o[..., 1] == 255) & (o[..., 2] == 0)
g = np.asarray(Image.open(gen).convert('RGB').resize((640, 480), Image.LANCZOS)).astype(float)
g = 255*((g/255)**1.1)*0.88
# console originale (interattiva) ritoccata in stile plancia: viene dal deckify
d = np.asarray(Image.open(f'{out_dir}/_battle_deck.png').convert('RGB')).astype(float)
y0, y1, x0, x1 = 418, 480, 98, 542
g[y0:y1, x0:x1] = d[y0:y1, x0:x1]
out = np.clip(g, 0, 255).astype('uint8')
out[mask] = (0, 255, 0)
Image.fromarray(out).save(f'{out_dir}/scrBattleGrid.png')
