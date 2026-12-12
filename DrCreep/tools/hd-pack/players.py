"""Player figures (0.34.0) from the SpriteCook sheets in sorgenti_ai/ (transparent PNGs, painted
3D look, light from the upper left, no torch):

  player_hd.png / player2_hd.png  top row: stride, passing, other stride (facing right);
                                  bottom row: two climbing poses from behind, cheering (front)
  death_p1_hd.png / death_p2_hd.png  electrocuted (front, limbs spread), falling (tilted, head
                                  left), knocked out on the back (head left, X X eyes)

Player 1 is the explorer with the fedora, player 2 the red-haired woman (mood-1 reference).
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage


def load(path):
    return np.asarray(Image.open(path).convert('RGBA'), dtype=np.float32).copy()


def _parts(rgba, merge=6, min_area=2000):
    mask = rgba[..., 3] > 60
    lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=merge))
    out = []
    for sl in ndimage.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) * (x1 - x0) >= min_area:
            out.append((x0, y0, x1, y1))
    return out


def _cut(rgba, box):
    x0, y0, x1, y1 = box
    sub = rgba[y0:y1, x0:x1].copy()
    # only the main figure (the box may catch a speck of a neighbour)
    a = ndimage.binary_dilation(sub[..., 3] > 40, iterations=4)
    lab, n = ndimage.label(a)
    if n > 1:
        sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
        sub[lab != 1 + int(np.argmax(sizes))] = 0
    ys, xs = np.nonzero(sub[..., 3] > 8)
    return sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def stretch_x(img, x0, x1, k):
    """Stretch the columns between x0 and x1 (fractions of the width) by k, the rest as is
    (lengthens a lying figure's body and legs without touching the head)."""
    h, w = img.shape[:2]
    a, b = int(w * x0), int(w * x1)
    mid = Image.fromarray(np.clip(img[:, a:b], 0, 255).astype(np.uint8), 'RGBA')
    mid = np.asarray(mid.resize((max(1, int((b - a) * k)), h), Image.LANCZOS), np.float32)
    return np.concatenate([img[:, :a], mid, img[:, b:]], 1)


def _on_canvas(frames):
    """Same canvas for the frames of a cycle, feet on the bottom line, the torsos lined up
    (mean column of the upper third of each figure), so the body does not jump sideways."""
    def torso_x(f):
        a = f[..., 3] > 128
        ys = np.nonzero(a.any(1))[0]
        top = a[ys[0]:ys[0] + (ys[-1] - ys[0]) // 3]
        return float(np.nonzero(top)[1].mean())
    cx = [torso_x(f) for f in frames]
    left = max(cx); right = max(f.shape[1] - c for f, c in zip(frames, cx))
    H = max(f.shape[0] for f in frames); W = int(np.ceil(left + right)) + 1
    out = []
    for f, c in zip(frames, cx):
        cv = np.zeros((H, W, 4), np.float32)
        x = int(round(left - c))
        cv[H - f.shape[0]:, x:x + f.shape[1]] = f
        out.append(cv)
    return out


# per player: the knocked-out figure of player 1 has a big head and short legs (it read as a
# dwarf next to the walking figure): body and legs are lengthened; the electrocuted figures have
# hair standing up (the woman's much more), so their height targets differ
SETTINGS = {
    '': dict(sheet='player_hd.png', deaths='death_p1_hd.png', climb_mirror_second=True,
             ko_stretch=(0.46, 0.86, 1.7), electro_h=22.0, ko_len=23.0),
    '_p2': dict(sheet='player2_hd.png', deaths='death_p2_hd.png', climb_mirror_second=False,
                ko_stretch=None, electro_h=25.5, ko_len=23.5),
}


def figures(src_dir, suffix, mirror):
    """-> dict: walk (3 frames on one canvas), climb (2), cheer, electro, fall, ko, plus the
    scale targets (engine pixels) for deaths.build."""
    cfg = SETTINGS[suffix]
    rgba = load(os.path.join(src_dir, cfg['sheet']))
    H = rgba.shape[0]
    boxes = _parts(rgba)
    top = sorted([b for b in boxes if (b[1] + b[3]) / 2 < H / 2], key=lambda b: b[0])
    bot = sorted([b for b in boxes if (b[1] + b[3]) / 2 >= H / 2], key=lambda b: b[0])
    assert len(top) == 3 and len(bot) == 3, (suffix, top, bot)
    walk = _on_canvas([_cut(rgba, b) for b in top])
    ca, cb, cheer = [_cut(rgba, b) for b in bot]
    if cfg['climb_mirror_second']:          # both poses raise the same hand: alternate them
        cb = mirror(cb)
    climb = _on_canvas([ca, cb])

    d = load(os.path.join(src_dir, cfg['deaths']))
    boxes = _parts(d)
    ko_box = max(boxes, key=lambda b: (b[2] - b[0]) / (b[3] - b[1]))
    rest = sorted([b for b in boxes if b != ko_box], key=lambda b: b[0])
    electro, fall = _cut(d, rest[0]), _cut(d, rest[1])
    ko = _cut(d, ko_box)
    if cfg['ko_stretch']:
        ko = stretch_x(ko, *cfg['ko_stretch'])
    return dict(walk=walk, climb=climb, cheer=cheer, electro=electro, fall=fall, ko=ko,
                electro_h=cfg['electro_h'], ko_len=cfg['ko_len'])


def trim(img):
    ys, xs = np.nonzero(img[..., 3] > 8)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def door_figures(src_dir):
    """(0.34.1) door_walk_hd.png: two rows (player 1, player 2) of four figures: from behind
    with the left / right foot forward, from the front with the left / right foot forward.
    -> {'': [4 figures], '_p2': [4 figures]} for doors.build."""
    rgba = load(os.path.join(src_dir, 'door_walk_hd.png'))
    H = rgba.shape[0]
    boxes = _parts(rgba)
    out = {}
    for suffix, row in (('', 0), ('_p2', 1)):
        sel = sorted([b for b in boxes if ((b[1] + b[3]) / 2 >= H / 2) == bool(row)], key=lambda b: b[0])
        assert len(sel) == 4, (suffix, sel)
        out[suffix] = [_cut(rgba, b) for b in sel]
    return out


def sheet_figures(path, merge=10, min_area=4000):
    """(0.49.0) Figures of a SpriteCook sheet (transparent PNG), in reading order: rows from
    the top, left to right in each row. Each figure is cut to its own pixels."""
    rgba = load(path)
    boxes = _parts(rgba, merge=merge, min_area=min_area)
    boxes.sort(key=lambda b: (b[1] + b[3]) / 2)
    rows, cur = [], []
    for b in boxes:
        if cur and (b[1] + b[3]) / 2 - np.mean([(c[1] + c[3]) / 2 for c in cur]) > \
                0.5 * np.mean([c[3] - c[1] for c in cur]):
            rows.append(cur); cur = []
        cur.append(b)
    if cur: rows.append(cur)
    return [[_cut(rgba, b) for b in sorted(r, key=lambda b: b[0])] for r in rows]


def grid_figures(path, ncols):
    """(0.49.0) As sheet_figures, for sheets whose figures touch: each row (bands split at the
    emptiest line between them) is cut into ncols[row] figures at the emptiest column near the
    even split, then each cell keeps its main figure."""
    rgba = load(path)
    a = rgba[..., 3] > 40
    H, W = a.shape
    rs = a.sum(1)
    ys = np.nonzero(rs)[0]
    y0, y1 = ys.min(), ys.max() + 1
    bands, start = [], y0
    nrows = len(ncols)
    for k in range(1, nrows):
        c = int(y0 + (y1 - y0) * k / nrows)
        lo, hi = c - (y1 - y0) // (4 * nrows), c + (y1 - y0) // (4 * nrows)
        cut = lo + int(np.argmin(rs[lo:hi]))
        bands.append((start, cut)); start = cut
    bands.append((start, y1))
    out = []
    for (b0, b1), n in zip(bands, ncols):
        cs = a[b0:b1].sum(0)
        xs = np.nonzero(cs)[0]
        x0, x1 = xs.min(), xs.max() + 1
        cuts = [x0]
        for k in range(1, n):
            c = int(x0 + (x1 - x0) * k / n)
            w = (x1 - x0) // (4 * n)
            cuts.append(c - w + int(np.argmin(cs[c - w:c + w])))
        cuts.append(x1)
        out.append([_cut(rgba, (cuts[i], b0, cuts[i + 1], b1)) for i in range(n)])
    return out
