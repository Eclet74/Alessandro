"""
Automatic room layouts (0.40.0): the themes drawn for a few rooms by hand (stanze/*.txt) are
applied to every room of the same colour in all the castles.

    room colour 5  green      alchimia     alchemy laboratory (niches with flasks, homunculus...)
    room colour 6  blue       laboratorio  mad scientist's electrical laboratory
    room colour 8  orange     biblioteca   Victorian library (bookcases on the walkways)
    room colour 10 light red  caldaia      boiler room (pipes along the wall)
    room colour 14 light blue mausoleo     mausoleum (0.41.0: weeping angels, sarcophagi, urns)
    room colour 4  purple     gotica       gothic hall (0.41.0: stormy windows, armour, throne)
    room colour 12 grey       prigione     dungeon (0.42.0: torches, chains, skeleton, iron maiden)
    room colour 7  yellow     ingranaggi   clockwork room (0.42.0: turning gears, automatons)
    room colour 3  cyan       clinica      asylum operating laboratory (0.43.0: tanks, jars, lamp)
    room colour 13 light green cripta      flooded crypt (0.43.0: monk statue, tombs, roots, bones)
    room colour 15 light grey industriale  machine hall (0.44.0: turning fans, hooks, vents, drums)
    room colour 0  black      forgia       volcanic forge (0.44.0: lava grates, braziers, anvils)

The colours are those of the hand-made rooms (Carpathia 7 and Tutorial 2, Carpathia 2,
Carpathia 5, Carpathia 8); the walkway material follows the same colours (materials.py).

The game elements of the room are read from the castle file (all the object types, with the
size of their HD drawing, which is larger than the C64 one), the free wall is what is left, and
the theme's pieces are placed there: furniture standing on the walkways, things hung on the
wall, niches, pipes. The result is a list of layout rows in the stanze/*.txt format, built by
roomkit.build like a hand-made layout. A hand-made layout always wins over the automatic one.
"""
import numpy as np
from scipy import ndimage

THEME_BY_COLOUR = {5: 'alchimia', 6: 'laboratorio', 8: 'biblioteca', 10: 'caldaia', 14: 'mausoleo', 4: 'gotica',
                   12: 'prigione', 7: 'ingranaggi', 3: 'clinica', 13: 'cripta',
                   15: 'industriale', 0: 'forgia'}

W, H = 320, 200


# --- game elements of a room ------------------------------------------------------------------
def room_list(d64, castle):
    """[(room, colour)] of a castle file."""
    import build_hd_pack as B
    raw = B.d64_read(d64, 'Z' + castle.upper())
    mem = bytearray(0x10000); mem[0x7800:0x7800 + len(raw) - 2] = raw[2:]
    out = []
    for r in range(64):
        a = 0x7900 + r * 8
        if mem[a] & 0x40: break
        out.append((r, mem[a] & 15))
    return out


def castles(d64):
    """Castle names (lower case, as the engine keys the room kits) in the D64."""
    d = open(d64, 'rb').read()
    spt = lambda t: 21 if t <= 17 else 19 if t <= 24 else 18 if t <= 30 else 17
    off = lambda t, s: sum(spt(i) for i in range(1, t)) * 256 + s * 256
    t, s, names = 18, 1, []
    while t:
        sec = d[off(t, s):off(t, s) + 256]
        for e in range(8):
            ent = sec[e * 32:e * 32 + 32]
            n = ent[5:21].rstrip(b'\xa0').decode('latin-1')
            if ent[2] & 7 and n.startswith('Z'):
                names.append(n[1:].lower())
        t, s = sec[0], sec[1]
    return names


def element_boxes(d64, castle, room):
    """Boxes (x0, y0, x1, y1, kind) of every game element of the room, engine px, the size of
    their HD drawing (with some air around)."""
    import build_hd_pack as B
    raw = B.d64_read(d64, 'Z' + castle.upper())
    mem = bytearray(0x10000); mem[0x7800:0x7800 + len(raw) - 2] = raw[2:]
    r = 0x7900 + room * 8
    p = mem[r + 6] | mem[r + 7] << 8
    X = lambda v: (v - 16) * 2
    out = []
    add = lambda x0, y0, x1, y1, k: out.append((x0, y0, x1, y1, k))
    for _ in range(64):
        f = mem[p] | mem[p + 1] << 8; p += 2
        if f == 0: break
        if f == 0x0803:                                     # doors (HD arch with lanterns)
            c = mem[p]; p += 1
            for k in range(c):
                x, y = X(mem[p]), mem[p + 1]; add(x - 8, y - 12, x + 40, y + 32, 'door'); p += 8
        elif f == 0x080F:                                   # doorbells
            c = mem[p]; p += 1
            for k in range(c):
                x, y = X(mem[p]), mem[p + 1]; add(x - 2, y - 4, x + 26, y + 22, 'doorbell'); p += 3
        elif f in (0x0806, 0x0809, 0x080C):                 # walkways, poles, ladders
            while mem[p]:
                n, x, y = mem[p], X(mem[p + 1]), mem[p + 2]
                if f == 0x0806: add(x, y, x + n * 8, y + 10, 'walkway')
                elif f == 0x0809: add(x - 4, y - 6, x + 12, y + n * 8 + 2, 'pole')
                else: add(x - 2, y - 2, x + 18, y + n * 8 + 2, 'ladder')
                p += 3
            p += 1
        elif f == 0x0812:                                   # lightning machines and their switches
            while True:
                fl, x, y, h = mem[p], X(mem[p + 1]), mem[p + 2], mem[p + 3]
                if fl & 0x80: add(x - 4, y - 4, x + 20, y + 28, 'lightning switch')
                else:
                    # glass tube with the elbow into the wall above, the ball and the bolts below
                    add(x - 3, y - 8, x + 13, y + h * 8, 'lightning')
                    add(x - 12, y + h * 8 - 4, x + 20, y + h * 8 + 34, 'lightning')
                p += 8
                if mem[p] & 0x20: break
            p += 1
        elif f == 0x0815:                                   # force fields: timer and beam
            while True:
                tx, ty, ex, ey = X(mem[p]), mem[p + 1], X(mem[p + 2]), mem[p + 3]
                add(tx - 4, ty - 4, tx + 20, ty + 22, 'forcefield timer')
                add(ex - 6, ey - 6, ex + 14, ey + 36, 'forcefield')
                p += 4
                if not mem[p]: break
            p += 1
        elif f == 0x0818:                                   # mummies: ankh button and tomb
            while True:
                bx, by, tx, ty = X(mem[p + 1]), mem[p + 2], X(mem[p + 3]), mem[p + 4]
                add(bx - 4, by - 4, bx + 20, by + 24, 'ankh')
                add(tx - 8, ty - 10, tx + 48, ty + 30, 'tomb')
                p += 7
                if not mem[p]: break
            p += 1
        elif f == 0x081B:                                   # keys
            while True:
                if mem[p + 1]:
                    x, y = X(mem[p + 2]), mem[p + 3]; add(x - 4, y - 4, x + 20, y + 20, 'key')
                p += 4
                if not mem[p]: break
            p += 1
        elif f == 0x081E:                                   # locks
            while mem[p]:
                x, y = X(mem[p + 3]), mem[p + 4]; add(x - 4, y - 4, x + 20, y + 28, 'lock')
                p += 5
            p += 1
        elif f == 0x0821:                                   # repeated images
            while mem[p]:
                n, x, y, dx, dy = mem[p], X(mem[p + 2]), mem[p + 3], mem[p + 4] * 2, mem[p + 5]
                for i in range(n + 1):
                    add(x + i * dx - 2, y + i * dy - 2, x + i * dx + 18, y + i * dy + 18, 'image')
                p += 6
            p += 1
        elif f == 0x0824:                                   # ray guns: rail with the gun, control
            while True:
                fl, x, y, n = mem[p], X(mem[p + 1]), mem[p + 2], mem[p + 3]
                left = bool(fl & 0x20)
                add(x - (40 if left else 8), y - 6, x + (16 if left else 48), y + n * 8 + 12, 'raygun')
                cx, cy = X(mem[p + 5]), mem[p + 6]
                add(cx - 4, cy - 4, cx + 20, cy + 28, 'raygun control')
                p += 7
                if mem[p] & 0x80: break
            p += 1
        elif f == 0x0827:                                   # teleport booth and receivers
            x, y = X(mem[p]), mem[p + 1]
            add(x - 6, y - 12, x + 38, y + 34, 'teleport')
            q = p
            while mem[q + 3]:
                add(X(mem[q + 3]) - 4, mem[q + 4] - 4, X(mem[q + 3]) + 20, mem[q + 4] + 10, 'receiver'); q += 2
            p = q + 4
        elif f == 0x082A:                                   # trapdoors and their switches
            while True:
                x, y, sx, sy = X(mem[p + 1]), mem[p + 2], X(mem[p + 3]), mem[p + 4]
                add(x - 2, y - 2, x + 18, y + 12, 'trapdoor')
                add(sx - 4, sy - 4, sx + 20, sy + 24, 'trapdoor switch')
                p += 5
                if mem[p] & 0x80: break
            p += 1
        elif f == 0x082D:                                   # conveyors and their switches
            while True:
                x, y, sx, sy = X(mem[p + 1]), mem[p + 2], X(mem[p + 3]), mem[p + 4]
                add(x - 4, y - 6, x + 68, y + 14, 'conveyor')
                add(sx - 4, sy - 4, sx + 20, sy + 28, 'conveyor switch')
                p += 5
                if mem[p] & 0x80: break
            p += 1
        elif f == 0x0830:                                   # Frankenstein's coffin
            while True:
                x, y = X(mem[p + 1]), mem[p + 2]
                add(x - 12, y - 10, x + 44, y + 40, 'coffin')
                p += 7
                if mem[p] & 0x80: break
            p += 1
        elif f == 0x0833:                                   # text
            while mem[p]:
                x, y, col, font = mem[p:p + 4]; p += 4; t = 0
                while not mem[p] & 0x80: p += 1; t += 1
                p += 1; t += 1
                size = (font & 3) or 1
                add(X(x) - 2, y - 2, X(x) + t * (5 if size == 1 else 8 * size) + 2, y + 8 * size + 2, 'text')
            p += 1
        elif f == 0x0836:                                   # bitmap image drawn at a list of places
            w, h = mem[p], mem[p + 1]
            p += (w * ((h - 1) // 8 + 1)) * 2 + w * h + 3
            while mem[p]:
                add(X(mem[p]) - 2, mem[p + 1] - 2, X(mem[p]) + w * 8 + 2, mem[p + 1] + h + 2, 'image'); p += 2
            p += 1
        else:
            return None                                     # unknown: no automatic layout
    return out


# --- free wall ------------------------------------------------------------------------------
class Wall:
    def __init__(self, boxes):
        self.occ = np.zeros((H, W), bool)
        self.walk = [(int(b[0]), int(b[1]), int(b[2])) for b in boxes if b[4] == 'walkway']
        for x0, y0, x1, y1, k in boxes:
            self.mark(x0, y0, x1, y1)
        self.occ[:, :3] = self.occ[:, W - 3:] = True
        self.occ[:2] = True

    def mark(self, x0, y0, x1, y1, pad=0):
        x0, y0 = max(0, int(np.floor(x0 - pad))), max(0, int(np.floor(y0 - pad)))
        x1, y1 = min(W, int(np.ceil(x1 + pad))), min(H, int(np.ceil(y1 + pad)))
        if x1 > x0 and y1 > y0: self.occ[y0:y1, x0:x1] = True

    def free(self, x0, y0, x1, y1):
        x0, y0, x1, y1 = int(np.floor(x0)), int(np.floor(y0)), int(np.ceil(x1)), int(np.ceil(y1))
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H: return False
        return not self.occ[y0:y1, x0:x1].any()

    def headroom(self, x0, x1, y):
        """Free height above the walkway top y over the columns x0..x1."""
        h = 0
        while y - h - 1 >= 0 and not self.occ[y - h - 1, int(x0):int(np.ceil(x1))].any():
            h += 1
        return h

    def spots(self, w, h, rng, step=2):
        """Free places (x, y top-left) for a w x h rectangle, shuffled."""
        if w >= W or h >= H: return []
        ii = np.pad(self.occ.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        w, h = int(np.ceil(w)), int(np.ceil(h))
        s = ii[h:, w:] - ii[:-h, w:] - ii[h:, :-w] + ii[:-h, :-w]
        ys, xs = np.nonzero(s[::step, ::step] == 0)
        pts = list(zip(xs * step, ys * step))
        rng.shuffle(pts)
        return pts


# --- themes ---------------------------------------------------------------------------------
# furniture standing on the walkways: (name, height min, height max)
STAND = {
    'biblioteca': [('libreria', 30, 42), ('libreria2', 28, 40), ('libreria_stretta', 28, 40),
                   ('libreria_stretta2', 28, 40), ('pendola', 30, 38), ('credenza', 16, 21),
                   ('credenza2', 15, 19), ('mappamondo', 15, 20), ('scrittoio', 24, 30)],
    'laboratorio': [('jacob', 26, 38), ('tesla', 26, 36), ('valvole', 12, 15)],
    'alchimia': [('scaffale', 16, 22)],
    'mausoleo': [('angelo', 24, 32), ('sarcofago', 12, 15), ('urna', 13, 17), ('candelabro', 20, 26),
                 ('colonna', 18, 24), ('ossario', 16, 20)],
    'gotica': [('armatura', 22, 26), ('trono', 20, 25), ('candelabro', 18, 23)],
    'prigione': [('vergine', 24, 29), ('botte', 12, 15), ('botti', 14, 17), ('cavalletto', 17, 21)],
    'clinica': [('vasca', 29, 35), ('vasi_scaffale', 18, 22), ('operatoria', 14, 17), ('lampada_op', 27, 33),
                ('armadio', 21, 25), ('cervello', 14, 17), ('sedia', 16, 19)],
    'cripta': [('monaco', 28, 34), ('lapide', 15, 19), ('tomba', 13, 16), ('ossa', 12, 15), ('croce', 21, 26)],
    'industriale': [('fusti', 15, 19), ('casse', 13, 17), ('manometri', 14, 17)],
    'forgia': [('incudine', 11, 14), ('braciere', 11, 14), ('crogiolo', 13, 16), ('mantice', 15, 19),
               ('casse', 13, 17)],
    'ingranaggi': [('pendola_ingranaggi', 28, 34), ('automa', 21, 25), ('automa2', 21, 25), ('banco', 14, 17)],
}
# pieces hung on the wall: (name, height min, height max)
HANG = {
    'biblioteca': [('ritratto', 13, 16), ('applique', 9, 10)],
    'laboratorio': [('quadro', 20, 27), ('quadro2', 20, 26), ('coltello', 16, 22), ('coltello2', 16, 22),
                    ('voltmetro', 13, 18), ('provette', 14, 18), ('schema', 22, 30), ('isolatori', 8, 12),
                    ('isolatori2', 7, 9)],
    'mausoleo': [('corona', 11, 14), ('ossario', 15, 19)],
    'gotica': [('finestra', 32, 42), ('specchio', 34, 42), ('specchio_ovale', 20, 24), ('stendardo', 22, 28),
               ('candelabro_muro', 8, 10), ('candeliere', 10, 12)],
    'prigione': [('torcia', 13, 16), ('catene', 15, 20), ('scheletro', 22, 27), ('grata', 16, 20),
                 ('gabbia', 21, 26)],
    'clinica': [('tavola_anatomica', 19, 24), ('vasi_scaffale', 17, 22)],
    'cripta': [('radici', 26, 33), ('nicchia_teschio', 21, 26), ('lanterna', 14, 17)],
    'industriale': [('ventola', 18, 24), ('gancio', 20, 26), ('lampada_gabbia', 11, 14), ('sfiato', 11, 14),
                    ('scatola_fusibili', 15, 19), ('carrucola', 15, 19), ('manometri', 13, 16)],
    'forgia': [('ganci_carne', 15, 19), ('attrezzi', 15, 19), ('grata_lava', 19, 24)],
    'ingranaggi': [('ingranaggio', 22, 30), ('ingranaggio2', 15, 21), ('ingranaggio3', 17, 24), ('quadrante', 19, 25),
                   ('tubo_manometro', 20, 26), ('peso', 16, 20)],
}
HANG_N = {'gotica': (7, 11), 'mausoleo': (5, 9), 'prigione': (6, 10), 'ingranaggi': (6, 10), 'clinica': (5, 9),
          'cripta': (6, 10), 'industriale': (6, 10), 'forgia': (5, 8)}   # how many wall pieces (min, max+1)
# alchemy niches: (w, h, shape, flags, items name:height:xfrac[:options])
NICHES = [
    (38, 24, 'arco', 'sporca crepe', ['alambicco:13:0.28', 'bunsen:15:0.74']),
    (16, 22, 'arco', 'ragnatela_dx profonda=4', ['homunculus:15:0.5']),
    (30, 26, 'arco', 'rotta crepe ragnatela', ['grimorio:17:0.5:r-7']),
    (36, 27, 'arco', 'sporca', ['alambicco_rame:20:0.36', 'vaso:8:0.84:r90:rotto:cocci']),
    (14, 18, 'piatta', 'sporca', ['vaso:15:0.5']),
    (16, 22, 'arco', 'ragnatela profonda=4', ['homunculus2:15:0.5']),
    (28, 22, 'piatta', 'sporca crepe', ['bunsen:15:0.3', 'vaso:12:0.75']),
]


def _aspect(spr, name):
    s = spr[name]
    return s.shape[1] / s.shape[0]


def layout(theme, boxes, spr, seed):
    """Layout rows (as read_layout gives them) for a room of the theme."""
    rng = np.random.default_rng(seed)
    wall = Wall(boxes)
    rows = [['tema', theme]]
    if theme in STAND:
        _stand(rows, wall, theme, spr, rng)
    if theme in HANG:
        n = int(rng.integers(*HANG_N.get(theme, (4, 8))))
        if theme in HANG_N:     # a big empty wall gets more pieces
            n = int(round(n * np.clip((1 - wall.occ.mean()) / 0.5, 1.0, 2.2)))
        _hang(rows, wall, theme, spr, rng, n=n)
    if theme == 'laboratorio':
        _cables(rows, wall, rng, n=int(rng.integers(2, 5)))
    if theme == 'alchimia':
        _niches(rows, wall, rng, n=int(rng.integers(4, 7)))
    if theme == 'caldaia':
        _pipes(rows, wall, rng)
        _hang(rows, wall, theme, spr, rng, n=0)
    if theme == 'cripta':
        _drips(rows, wall, rng, n=int(rng.integers(3, 6)))
    return rows


def _drips(rows, wall, rng, n):
    """(0.70.0, user) Flooded crypt: water drops forming on a damp patch of the wall and falling
    onto the walkway below (goccia X TOP LENGTH; X, TOP engine px, the drop lands at TOP+LENGTH)."""
    placed = 0
    walks = list(wall.walk)
    for _ in range(400):
        if placed >= n or not walks: break
        x0, y, x1 = walks[int(rng.integers(len(walks)))]
        if x1 - x0 < 12: continue
        x = round(x0 + 5 + rng.random() * (x1 - x0 - 10))
        room = wall.headroom(x - 2, x + 3, y)
        L = int(min(room - 6, 18 + rng.random() * 26))
        if L < 14: continue
        top = y - L
        if not wall.free(x - 3, top - 5, x + 4, y): continue
        wall.mark(x - 3, top - 5, x + 4, y, pad=4)
        rows.append(['goccia', str(x), str(top), str(L)])
        placed += 1


MAX_SAME = {'valvole': 2, 'pendola': 1, 'scrittoio': 1, 'mappamondo': 2, 'scaffale': 2,
            'angelo': 2, 'sarcofago': 1, 'trono': 1, 'finestra': 1, 'ossario': 2,
            'vergine': 1, 'cavalletto': 1, 'scheletro': 1, 'grata': 1, 'gabbia': 1,
            'pendola_ingranaggi': 1, 'quadrante': 1, 'automa': 1, 'automa2': 1, 'banco': 1,
            'specchio': 1, 'specchio_ovale': 1, 'vasca': 2, 'operatoria': 1, 'lampada_op': 1, 'armadio': 1,
            'sedia': 1, 'tavola_anatomica': 1, 'monaco': 2, 'tomba': 1, 'croce': 2,
            'ventola': 2, 'scatola_fusibili': 1, 'carrucola': 1, 'manometri': 1, 'mantice': 1, 'grata_lava': 2, 'tesla': 1, 'radici': 1, 'provette': 1}


def _family(name):
    """(0.48.0) Variants of the same object (quadro/quadro2...) are one family: rooms have few
    pieces, so two near-identical ones never go in the same room (user, 12/12/2026).
    The turning gears are the exception: they are told apart by their mechanisms."""
    if name in ('ingranaggio2', 'ingranaggio3'): return name
    return name[:-1] if name[-1:].isdigit() else name


def _big_clock(rows, wall, spr, rng):
    """(0.71.0, user) Every library has its grandfather clock with its pendulum swinging
    (roomkit), taller than the bookcases (44-54 px) where a walkway has open space above it;
    most library floors are 32 px apart, and there it is as tall as the floor above allows
    (down to 24)."""
    a = _aspect(spr, 'pendola')
    best = None
    for x0, y, x1 in sorted(wall.walk, key=lambda w: rng.random()):
        for x in rng.permutation(np.arange(x0 + 2, x1 - 12, 2)):
            hh = min(44 + rng.random() * 10, wall.headroom(x, x + 15, y) - 3)
            w = hh * a
            if hh < 24 or x + w > x1 - 1 or not wall.free(x, y - hh, x + w, y): continue
            if best is None or hh > best[2]: best = (x, y, hh)
            if hh >= 44: break
        if best and best[2] >= 44: break
    if not best: return False
    x, y, hh = best
    rows.append(['muro_pezzo', 'pendola', f'{x:.0f}', f'{y}', f'{hh:.0f}'])
    wall.mark(x, y - hh, x + hh * a, y, pad=2)
    return True


def _stand(rows, wall, theme, spr, rng):
    items = STAND[theme]
    order = list(rng.permutation(len(items)))
    k = 0
    used = {}
    last = None
    if theme == 'biblioteca' and _big_clock(rows, wall, spr, rng):
        used['pendola'] = 1
    for x0, y, x1 in sorted(wall.walk, key=lambda w: rng.random()):
        x = x0 + 2 + rng.random() * 6
        while x < x1 - 8:
            placed = False
            for t in range(len(items)):
                name, hmin, hmax = items[order[(k + t) % len(order)]]
                if name == last or used.get(name, 0) >= MAX_SAME.get(name, 3): continue
                if any(used.get(o, 0) for o in used if o != name and _family(o) == _family(name)): continue
                a = _aspect(spr, name)
                hh = hmin + rng.random() * (hmax - hmin)
                room = wall.headroom(x, x + hh * a, y) - 3
                hh = min(hh, room)
                if hh < hmin * 0.9: continue
                w = hh * a
                if x + w > x1 - 1 or not wall.free(x, y - hh, x + w, y): continue
                rows.append(['muro_pezzo', name, f'{x:.0f}', f'{y}', f'{hh:.0f}'])
                wall.mark(x, y - hh, x + w, y, pad=2)
                used[name] = used.get(name, 0) + 1; last = name
                k += t + 1
                x += w + 4 + rng.random() * 14
                placed = True
                break
            if not placed:
                x += 4
            # leave some walkways half empty, so the room does not look like a shop
            if rng.random() < 0.18:
                x += 20 + rng.random() * 30


def _hang(rows, wall, theme, spr, rng, n):
    items = HANG.get(theme, [])
    order = list(rng.permutation(len(items)))
    used = {}
    i = placed = 0
    while placed < n and i < n + 3 * len(items):
        name, hmin, hmax = items[order[i % len(order)]]
        i += 1
        if used.get(name, 0) >= MAX_SAME.get(name, 3): continue      # one window per room...
        if any(used.get(o, 0) for o in used if o != name and _family(o) == _family(name)): continue
        used[name] = used.get(name, 0) + 1; placed += 1
        hh = hmin + rng.random() * (hmax - hmin)
        w = hh * _aspect(spr, name)
        for (x, y) in wall.spots(w + 6, hh + 6, rng)[:1]:
            if name in GEARS:
                rows += _gear_mechanism(wall, name, x + 3, y + 3, hh, rng)
            rows.append(['muro_pezzo', name, f'{x + 3}', f'{y + 3 + hh:.0f}', f'{hh:.0f}'])
            wall.mark(x, y, x + w + 6, y + hh + 6, pad=6)


GEARS = ('ingranaggio', 'ingranaggio2', 'ingranaggio3')     # the turning gears (roomkit.ROTATE)


def _gear_mechanism(wall, name, x, y, hh, rng):
    """(0.48.0) What the turning gear is part of: a smaller meshing gear, a drive shaft into
    the wall, a bracket holding its axle, or a flange bolted to the wall. Rows drawn before
    the gear (they are behind it); the space they take is marked on the wall."""
    R = hh / 2
    cx, cy = x + R, y + R
    if name == 'ingranaggio':
        # (0.67.5, user) the big brass gear drives a train of two smaller wheels, as in the
        # title backdrop: iron one meshing with it, brass one meshing with the iron one
        train = _gear_train(wall, cx, cy, R, hh, rng)
        if train: return train
    kinds = ['treno', 'albero', 'staffa', 'flangia']
    rng.shuffle(kinds)
    for kind in kinds + ['nulla']:
        if kind == 'treno':
            other = 'ingranaggio3' if name == 'ingranaggio2' else 'ingranaggio2'
            h2 = round(hh * (0.58 + 0.12 * rng.random()))
            R2 = h2 / 2
            d = (R + R2) * 0.86
            for a in rng.permutation([35, 145, 215, 325, 0, 180]):
                a = np.radians(a)
                x2, y2 = cx + np.cos(a) * d - R2, cy + np.sin(a) * d - R2
                if wall.free(x2 - 2, y2 - 2, x2 + h2 + 2, y2 + h2 + 2):
                    wall.mark(x2, y2, x2 + h2, y2 + h2, pad=5)
                    return [['muro_pezzo', other, f'{x2:.1f}', f'{y2 + h2:.1f}', f'{h2:.0f}',
                             f'fps={6 * hh / h2:.2f}']]
        elif kind == 'albero':
            ln = R + 8 + rng.random() * 12
            for side in rng.permutation([-1, 1]):
                xe = cx + side * ln
                fl = max(0.9, R * 0.11) * 3.4
                x0, x1 = min(cx + side * R, xe - fl), max(cx + side * R, xe + fl)
                if wall.free(x0 - 1, cy - fl - 2, x1 + 2, cy + fl + 3):
                    wall.mark(x0, cy - fl, x1, cy + fl, pad=4)
                    return [['meccanismo', 'albero', f'{cx:.1f}', f'{cy:.1f}', f'{R:.1f}', f'{side}', f'{ln:.1f}']]
        elif kind == 'staffa':
            if wall.free(cx - R - 4, cy + R, cx + R + 4, cy + R * 1.18 + 3):
                wall.mark(cx - R - 4, cy + R, cx + R + 4, cy + R * 1.18 + 3, pad=4)
                return [['meccanismo', 'staffa', f'{cx:.1f}', f'{cy:.1f}', f'{R:.1f}']]
        elif kind == 'flangia':
            f = R * 1.16 + 2
            if wall.free(cx - f, cy - f, cx + f, cy + f):
                wall.mark(cx - f, cy - f, cx + f, cy + f, pad=4)
                return [['meccanismo', 'flangia', f'{cx:.1f}', f'{cy:.1f}', f'{R:.1f}']]
    return []


def _gear_train(wall, cx, cy, R, hh, rng):
    """(0.67.5) Two wheels in a row meshing with the big gear (each turns the other way to the
    one it meshes with; same tooth speed, so the smaller ones turn faster)."""
    h2 = round(hh * (0.56 + 0.1 * rng.random())); R2 = h2 / 2
    h3 = round(hh * (0.46 + 0.1 * rng.random())); R3 = h3 / 2
    d2, d3 = (R + R2) * 0.86, (R2 + R3) * 0.86
    for a2 in rng.permutation([20, 160, 200, 340, 0, 180, 40, 140]):
        a2r = np.radians(a2)
        x2, y2 = cx + np.cos(a2r) * d2, cy + np.sin(a2r) * d2
        if not wall.free(x2 - R2 - 2, y2 - R2 - 2, x2 + R2 + 2, y2 + R2 + 2): continue
        for da in rng.permutation([-50, -30, 0, 30, 50]):
            a3r = a2r + np.radians(da)
            x3, y3 = x2 + np.cos(a3r) * d3, y2 + np.sin(a3r) * d3
            if np.hypot(x3 - cx, y3 - cy) < R + R3 + 1: continue     # it must not touch the big one
            if not wall.free(x3 - R3 - 2, y3 - R3 - 2, x3 + R3 + 2, y3 + R3 + 2): continue
            wall.mark(x2 - R2, y2 - R2, x2 + R2, y2 + R2, pad=5)
            wall.mark(x3 - R3, y3 - R3, x3 + R3, y3 + R3, pad=5)
            return [['muro_pezzo', 'ingranaggio3', f'{x3 - R3:.1f}', f'{y3 + R3:.1f}', f'{h3:.0f}', f'fps={6 * hh / h3:.2f}'],
                    ['muro_pezzo', 'ingranaggio2', f'{x2 - R2:.1f}', f'{y2 + R2:.1f}', f'{h2:.0f}', f'fps={6 * hh / h2:.2f}']]
    return []


def _cables(rows, wall, rng, n):
    """(0.48.0) Loose cables hanging between ceramic insulators on the wall, on free wall
    only (they never cross a game element)."""
    import cables
    placed = 0
    for _ in range(900):
        if placed >= n: break
        span = 22 + rng.random() * 50
        xa = 8 + rng.random() * (W - 16 - span)
        ya = 6 + rng.random() * (H - 60)
        xb, yb = xa + span, ya + (rng.random() - 0.5) * 16
        sag = 4 + rng.random() * 10
        coil = rng.random() < 0.3
        pts = cables.catenary(xa, ya, xb, yb, sag, n=24)
        ok = wall.free(xa - 3, ya - 3, xa + 3, ya + 5) and wall.free(xb - 3, yb - 3, xb + 3, yb + 5)
        ok = ok and all(wall.free(x - 1.5, y - 1.5, x + 1.5, y + 2.5) for x, y in pts)
        if coil:
            mx, my = pts[len(pts) // 2]
            ok = ok and wall.free(mx - 5, my, mx + 5, my + 12)
        if not ok: continue
        for x, y in pts: wall.mark(x - 1, y - 1, x + 1, y + 2, pad=2)
        wall.mark(xa - 3, ya - 3, xa + 3, ya + 5, pad=2); wall.mark(xb - 3, yb - 3, xb + 3, yb + 5, pad=2)
        rows.append(['cavo', f'{xa:.1f}', f'{ya:.1f}', f'{xb:.1f}', f'{yb:.1f}', f'{sag:.1f}'] + (['spire'] if coil else []))
        placed += 1


def _niches(rows, wall, rng, n):
    order = list(rng.permutation(len(NICHES)))
    for i in range(n):
        w, h, shape, flags, items = NICHES[order[i % len(order)]]
        # a niche needs room for its stone rim and cracks around it
        pts = wall.spots(w + 8, h + 8, rng)
        if not pts: continue
        x, y = pts[0]
        rows.append(['nicchia', str(x + 4), str(y + 4), str(w), str(h), shape] + flags.split() + items)
        wall.mark(x, y, x + w + 8, y + h + 8, pad=6)


def _pipes(rows, wall, rng):
    """Pipes along the wall: long horizontal runs in the free bands, turning into the wall at
    both ends; one with a steam vent, one with grilles showing the fire, brass and copper and
    iron."""
    mats = ['rame', 'ferro', 'ottone']
    made = 0
    for attempt in range(40):
        if made >= 5: break
        r = (1.1, 1.6, 1.9, 2.4)[int(rng.integers(4))]
        need = r * 2 + 4
        best = None
        for (x, y) in wall.spots(44, need, rng, step=2)[:60]:
            # extend the run to the right as far as the wall is free
            x1 = x + 44
            while x1 < W - 4 and wall.free(x1, y, x1 + 2, y + need): x1 += 2
            if best is None or x1 - x > best[2] - best[0]:
                best = (x, y, x1)
        if best is None: break
        x0, y0, x1 = best
        cy = y0 + need / 2
        if x1 - x0 < 40: break
        x1 = min(x1, x0 + 90 + rng.random() * 120)
        mat = mats[made % 3]
        row = ['tubo', mat, f'{r}', f'{x0 + 2:.0f},{cy:.0f}', f'{x1 - 2:.0f},{cy:.0f}']
        L = x1 - x0 - 4
        straps = ','.join(f'{v:.0f}' for v in np.arange(14, L - 8, 36 + rng.random() * 20))
        if straps: row.append(f'fascette={straps}')
        if made == 0 and r >= 1.6 and wall.free(x0 + L * 0.5 - 4, cy - r - 10, x0 + L * 0.5 + 6, cy - r):
            row.append(f'sfiato={x0 + 2 + L * 0.5:.0f}')
            wall.mark(x0 + L * 0.5 - 8, cy - r - 20, x0 + L * 0.5 + 10, cy - r)
        elif made == 1 and r >= 1.9 and L > 40:
            g = L * 0.4
            row.append(f'griglie={g:.0f}-{g + 6:.0f},{g + 10:.0f}-{g + 16:.0f}')
        rows.append(row)
        wall.mark(x0, y0, x1, y0 + need, pad=8)
        made += 1
    # a valve on a pipe now and then
    if made and rng.random() < 0.7:
        for (x, y) in wall.spots(14, 14, rng)[:1]:
            rows.append(['muro_pezzo', 'valvola', str(x + 1), str(y + 13), '11'])
            wall.mark(x, y, x + 14, y + 14, pad=4)
