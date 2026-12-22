"""Genera il seed SQL delle risorse per corpo celeste dal CSV.
uso: gen_seed_resources.py <risorse_pianeti.csv> <out.sql>
Gli id dei corpi (1..N) seguono l'ordine del CSV; i minerali (1..15) l'ordine delle colonne.
"""
import sys, csv
rows = list(csv.reader(open(sys.argv[1], encoding='utf-8')))
header = rows[0]
minerals = header[1:]
out = ['-- Seed: dotazione mineraria per corpo celeste (dati originale Millennium 2.2).',
       '-- Generato da gen_seed_resources.py; non modificare a mano.', '']
# mappa nome corpo -> id, nell'ordine del CSV
bodies = [r[0] for r in rows[1:]]
out.append('-- Corpi (ordine = id):')
out.append('-- ' + ', '.join(f'{i+1}={b}' for i, b in enumerate(bodies)))
out.append('')
n = 0
for bi, r in enumerate(rows[1:], start=1):
    vals = r[1:]
    cells = []
    for mi, v in enumerate(vals, start=1):
        if int(v) > 0:
            cells.append(f'({bi},{mi},{int(v)})')
            n += 1
    if cells:
        out.append(f'-- {r[0]}')
        out.append('INSERT INTO body_resource (body_id, mineral_id, amount) VALUES')
        out.append('  ' + ',\n  '.join(cells) + ';')
        out.append('')
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out))
print('righe risorse non-zero:', n)
print('minerali (id 1..%d): %s' % (len(minerals), ', '.join(minerals)))
