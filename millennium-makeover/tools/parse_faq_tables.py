"""Estrae le tre tabelle dati della guida Atari ST (TSV) in CSV puliti.
uso: parse_faq_tables.py <faq_tables.tsv> <out_dir>"""
import sys, csv, os
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1], encoding='utf-8')]
out = sys.argv[2]

def write(name, header, data):
    with open(os.path.join(out, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(header)
        for r in data: w.writerow(r)
    print(name, len(data), 'righe')

# 1) potenza SolaGen + tempo di viaggio (header: System, Avg trip time, MkI..MkX)
h = ['System','TripDays','Mk1','Mk2','Mk3','Mk4','Mk5','Mk6','Mk7','Mk8','Mk9','Mk10']
LIFE0 = {'Human','Martian','Hydrogoid','Nitroid','Sulphuroid','Methanoid'}
sys_rows = []
for r in rows:
    if (r and r[0] in ('Moon','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto')
            and len(r) >= 12 and r[1] not in LIFE0):
        sys_rows.append((r + ['']*12)[:12])
write('solagen_potenza.csv', h, sys_rows)

# 2) corpi abitabili: lifeform + 15 minerali
MIN15 = ['Hydrogen','Oxygen','Water','Nitrogen','Methane','Sulphur','Titanium','Aluminium','Copper','Silica','Iron','Silver','Chromium','Platinum','Uranium']
LIFE = {'Human','Martian','Hydrogoid','Nitroid','Sulphuroid','Methanoid'}
body_rows = []
for r in rows:
    if len(r) >= 3 and len(r) <= 17 and r[1] in LIFE:
        body_rows.append([(r + ['']*17)[i] for i in range(17)])
write('corpi_lifeform.csv', ['Body','Lifeform'] + MIN15, body_rows)

# 3) lista di produzione: Mass, Power, Time + 14 minerali (no Methane)
MIN14 = ['Hydrogen','Oxygen','Water','Nitrogen','Sulphur','Titanium','Aluminium','Copper','Silica','Iron','Silver','Chromium','Platinum','Uranium']
ITEMS = ('Probe','Grazer','Waverider','Carrack','S.I.O.S.','Fleet_Carrier','Fighter',
         'Orbital_Laser','SolaGen_MkI','SolaGen_MkII','SolaGen_MkIII','SolaGen_MkIV',
         'SolaGen_MkV','SolaGen_MkVI','SolaGen_MkVII','SolaGen_MkVIII','SolaGen_MkIX',
         'SolaGen_MkX','Nodule','Bunker','Vaccine','Terraformer')
prod_rows = []
for r in rows:
    if r and r[0] in ITEMS and len(r) >= 4:
        prod_rows.append([(r + ['']*18)[i] for i in range(18)])
write('produzione.csv', ['Item','Mass','Power','Time'] + MIN14, prod_rows)
