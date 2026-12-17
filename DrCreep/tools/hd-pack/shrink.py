"""Shrink the built HD pack (0.66.0), run at the end of build_hd_pack.py.

1. Room pieces (stz_*.png) that came out byte-identical in different rooms are stored once:
   the copies are deleted and stanze.txt points at the first one (the game loads room pieces
   only through stanze.txt, and caches textures by name).
2. Every PNG is reduced to a 256-colour palette with alpha by libimagequant (the `imagequant`
   Python package, GPL v3 like the game; only a build tool, nothing of it ships), with full
   dithering. Painted gradients and glows stay smooth; files are about 58% smaller. Large
   opaque pictures (title, night sky, map: over 1.2 megapixels) keep full colour, and a file
   whose quantized version is not at least 10% smaller stays as it was.
   (0.74.0) Before that, large opaque pictures (backgrounds, room walls: no transparency, at
   least 250,000 pixels, not room pieces) are saved as high quality JPEG (quality 93, no chroma
   subsampling) from their full colour image and the PNG is removed; the game loads NAME.jpg
   when NAME.png is missing.
3. (0.74.0) Every PNG left is recompressed losslessly by oxipng (the `pyoxipng` package):
   same pixels, smaller files.
Without imagequant or pyoxipng installed, that step is skipped with a warning.

    python3 shrink.py PACK_DIR      (can also be run by hand on a built pack)
"""
import hashlib
import io
import os
import re
import sys
from multiprocessing import Pool

from PIL import Image

MAX_PIXELS = 1200 * 1000
JPEG_MIN_PIXELS = 250 * 1000


def dedupe_rooms(out):
    first = {}
    alias = {}
    for f in sorted(os.listdir(out)):
        if not (f.startswith('stz_') and f.endswith('.png')):
            continue
        h = hashlib.sha1(open(os.path.join(out, f), 'rb').read()).hexdigest()
        if h in first:
            alias[f[:-4]] = first[h]
        else:
            first[h] = f[:-4]
    if not alias:
        return 0, 0
    path = os.path.join(out, 'stanze.txt')
    txt = open(path).read()
    txt = re.sub(r'\bstz_[A-Za-z0-9_]+\b', lambda m: alias.get(m.group(0), m.group(0)), txt)
    open(path, 'w').write(txt)
    saved = 0
    for name in alias:
        p = os.path.join(out, name + '.png')
        saved += os.path.getsize(p)
        os.remove(p)
    return len(alias), saved


def _quant(path):
    import imagequant
    try:
        im = Image.open(path)
        if im.width * im.height > MAX_PIXELS and im.mode in ('RGB', 'P', 'L'):
            return 0
        if im.width * im.height > MAX_PIXELS and im.convert('RGBA').getextrema()[3][0] == 255:
            return 0
        q = imagequant.quantize_pil_image(im.convert('RGBA'), dithering_level=1.0, max_colors=256,
                                          min_quality=0, max_quality=100)
        b = io.BytesIO()
        q.save(b, 'PNG', optimize=True)
        old = os.path.getsize(path)
        if len(b.getvalue()) > old * 0.9:
            return 0
        open(path, 'wb').write(b.getvalue())
        return old - len(b.getvalue())
    except Exception as e:                      # keep the original on any problem
        print('shrink: skipped', os.path.basename(path), e)
        return 0


def quantize_all(out):
    try:
        import imagequant  # noqa: F401
    except ImportError:
        print('shrink: imagequant not installed (pip install imagequant), PNGs left in full colour')
        return 0
    files = [os.path.join(out, f) for f in os.listdir(out) if f.endswith('.png')]
    with Pool() as pool:
        return sum(pool.map(_quant, files, chunksize=16))


def _jpeg(path):
    try:
        im = Image.open(path)
        if im.width * im.height < JPEG_MIN_PIXELS:
            return 0
        if im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 255:
            return 0                            # has transparency: stays PNG
        b = io.BytesIO()
        im.convert('RGB').save(b, 'JPEG', quality=93, subsampling=0, optimize=True)
        old = os.path.getsize(path)
        if len(b.getvalue()) > old * 0.8:
            return 0
        open(path[:-4] + '.jpg', 'wb').write(b.getvalue())
        os.remove(path)
        return old - len(b.getvalue())
    except Exception as e:
        print('shrink: jpeg skipped', os.path.basename(path), e)
        return 0


def jpeg_backgrounds(out):
    files = [os.path.join(out, f) for f in os.listdir(out)
             if f.endswith('.png') and not f.startswith('stz_')]
    with Pool() as pool:
        return sum(pool.map(_jpeg, files, chunksize=8))


def _oxi(path):
    import oxipng
    try:
        old = os.path.getsize(path)
        oxipng.optimize(path, level=4, strip=oxipng.StripChunks.safe())
        return old - os.path.getsize(path)
    except Exception as e:
        print('shrink: oxipng skipped', os.path.basename(path), e)
        return 0


def optimize_all(out):
    try:
        import oxipng  # noqa: F401
    except ImportError:
        print('shrink: pyoxipng not installed (pip install pyoxipng), PNGs not recompressed')
        return 0
    files = [os.path.join(out, f) for f in os.listdir(out) if f.endswith('.png')]
    with Pool() as pool:
        return sum(pool.map(_oxi, files, chunksize=8))


def shrink(out):
    n, s1 = dedupe_rooms(out)
    print(f'shrink: {n} duplicate room pieces removed ({s1 / 2**20:.1f} MB)')
    s3 = jpeg_backgrounds(out)
    print(f'shrink: large opaque pictures as JPEG saved {s3 / 2**20:.1f} MB')
    s2 = quantize_all(out)
    print(f'shrink: palette PNGs saved {s2 / 2**20:.1f} MB')
    s4 = optimize_all(out)
    print(f'shrink: oxipng saved {s4 / 2**20:.1f} MB')


if __name__ == '__main__':
    shrink(sys.argv[1])
