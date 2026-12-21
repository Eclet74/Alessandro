"""Help/hlpMoonBase.png (151x140): crop of the restyled base screen with module numbers.
usage: make_help_base.py <screenshot 640x480 of base screen> <out png>"""
import sys
from PIL import Image, ImageDraw, ImageFont
shot = Image.open(sys.argv[1]).convert('RGB')
k = .406; cx, cy = 318, 185; hx, hy = 75, 63
box = (round(cx - hx / k), round(cy - hy / k), round(cx + (151 - hx) / k), round(cy + (140 - hy) / k))
c = shot.crop(box)
d0 = ImageDraw.Draw(c); d0.rectangle((0, 0, c.width, 40 - box[1]), fill=(0, 0, 0))   # mask toolbar
d0.rectangle((0, 368 - box[1], c.width, c.height), fill=(0, 0, 0))   # mask frame below viewport
im = c.resize((151, 140), Image.LANCZOS)
d = ImageDraw.Draw(im)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
for n, (x, y) in enumerate([(75, 63), (100, 22), (123, 61), (98, 104), (51, 104), (25, 61), (46, 22)], 1):
    d.text((x, y), str(n), font=f, fill=(255, 225, 120), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
im.save(sys.argv[2])
