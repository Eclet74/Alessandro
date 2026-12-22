"""Converte la tabella risorse di Millennium 2.2 (HTML) in CSV pulito.
uso: parse_resources.py <input.htm> <output.csv>"""
import sys, re, csv
html = open(sys.argv[1], encoding='utf-8', errors='replace').read()
rows = re.findall(r'<tr>(.*?)</tr>', html, re.S)
table = []
for r in rows:
    cells = re.findall(r'<td>.*?>([^<]*)</font>.*?</td>', r, re.S)
    cells = [c.strip() for c in cells]
    if cells:
        table.append(cells)
header = ['Corpo'] + table[0][1:]
with open(sys.argv[2], 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(header)
    for row in table[1:]:
        w.writerow(row)
print('righe:', len(table) - 1, 'colonne minerali:', len(header) - 1)
print('minerali:', ', '.join(header[1:]))
# riepilogo: corpi con risorse vs vuoti
mined = [r[0] for r in table[1:] if any(int(x) > 0 for x in r[1:])]
empty = [r[0] for r in table[1:] if all(int(x) == 0 for x in r[1:])]
print('con risorse (%d): %s' % (len(mined), ', '.join(mined)))
print('vuoti (%d): %s' % (len(empty), ', '.join(empty)))
