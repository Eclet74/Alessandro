"""Millennium Beyond – motore di simulazione headless (riferimento delle regole).

Carica il catalogo dallo schema SQL (docs/schema) in SQLite e fa scorrere il tempo
risolvendo a numeri energia, miniere, ricerca, produzione, voli e attacchi.
La versione Godot/C# ricalchera' questa stessa logica.

uso: python3 engine.py [--days N] [--seed S] [--difficulty normal|easy|expert]
"""
import os
import csv
import re
import sqlite3
import random
import argparse
from dataclasses import dataclass, field

import balance as B

HERE = os.path.dirname(__file__)
SCHEMA_DIR = os.path.join(HERE, '..', 'docs', 'schema')
ORIG_DIR = os.path.join(HERE, '..', 'docs', 'originale')

# minerali nell'ordine della lista di produzione originale (no Methane)
PROD_MINERALS = ['Hydrogen', 'Oxygen', 'Water', 'Nitrogen', 'Sulphur', 'Titanium',
                 'Aluminium', 'Copper', 'Silica', 'Iron', 'Silver', 'Chromium',
                 'Platinum', 'Uranium']
# nome minerale -> id nello schema
MIN_ID = {'Hydrogen': 1, 'Oxygen': 2, 'Water': 3, 'Nitrogen': 4, 'Methane': 5,
          'Sulphur': 6, 'Titanium': 7, 'Aluminium': 8, 'Copper': 9, 'Silica': 10,
          'Iron': 11, 'Silver': 12, 'Chromium': 13, 'Platinum': 14, 'Uranium': 15}
# corpo/pianeta -> sistema della tabella di potenza SolaGen
SYSTEM_OF_PLANET = {'Earth': 'Moon', 'Moon': 'Moon', 'Mars': 'Mars', 'Jupiter': 'Jupiter',
                    'Saturn': 'Saturn', 'Uranus': 'Uranus', 'Neptune': 'Neptune', 'Pluto': 'Pluto'}


def _hours(t):
    """'4d15h'/'~60d'/'30d' -> ore."""
    t = t.replace('~', '')
    d = re.search(r'(\d+)d', t)
    h = re.search(r'(\d+)h', t)
    return (int(d.group(1)) if d else 0) * 24 + (int(h.group(1)) if h else 0)


# --------------------------------------------------------------------- dati
def load_catalog():
    """Costruisce il DB in memoria dai file SQL e legge le tabelle di catalogo."""
    con = sqlite3.connect(':memory:')
    for f in ('01_schema.sql', '02_seed_catalog.sql', '03_seed_body_resources.sql'):
        with open(os.path.join(SCHEMA_DIR, f), encoding='utf-8') as fh:
            con.executescript(fh.read())
    con.row_factory = sqlite3.Row
    cat = {
        'bodies': {r['body_id']: dict(r) for r in con.execute('SELECT * FROM celestial_body')},
        'minerals': {r['mineral_id']: r['name'] for r in con.execute('SELECT * FROM mineral')},
        'resources': {},
        'tech': {r['tech_id']: dict(r) for r in con.execute('SELECT * FROM technology')},
        'generators': {r['generator_id']: dict(r) for r in con.execute('SELECT * FROM generator')},
        'difficulty': {r['name'].lower(): dict(r) for r in con.execute('SELECT * FROM difficulty')},
    }
    for r in con.execute('SELECT * FROM body_resource'):
        cat['resources'].setdefault(r['body_id'], {})[r['mineral_id']] = r['amount']
    con.close()
    # potenza SolaGen per sistema (dati originale Atari ST)
    cat['solagen'] = {}
    cat['trip_days'] = {}
    with open(os.path.join(ORIG_DIR, 'solagen_potenza.csv'), encoding='utf-8') as f:
        for row in csv.DictReader(f):
            cat['solagen'][row['System']] = [int(row[f'Mk{i}']) for i in range(1, 11)]
            cat['trip_days'][row['System']] = float(row['TripDays']) if row['TripDays'].strip() else 0.0
    # costi e tempi di produzione reali
    cat['production'] = {}
    with open(os.path.join(ORIG_DIR, 'produzione.csv'), encoding='utf-8') as f:
        for row in csv.DictReader(f):
            cost = {MIN_ID[m]: int(row[m]) for m in PROD_MINERALS if row[m].strip()}
            cat['production'][row['Item']] = {
                'hours': _hours(row['Time']) or 24,
                'power': int(row['Power']) if row['Power'].strip() else 0,
                'cost': cost}
    return cat


# -------------------------------------------------------------------- stato
@dataclass
class Colony:
    body_id: int
    name: str
    population: int
    habitats: int = 1
    generator: int = 1          # Mark attivo (0 = nessuno)
    mining_on: bool = False
    stock: dict = field(default_factory=dict)
    # dotazione residua dei giacimenti (copia modificabile)
    ground: dict = field(default_factory=dict)

    @property
    def capacity(self):
        return self.habitats * B.HABITAT_CAPACITY


@dataclass
class Ship:
    kind: int                   # ship_type_id
    name: str
    location: str = 'docked'    # docked|transit|orbit|landed
    at_body: int = 4
    dest_body: int = None
    eta: int = 0


class Game:
    def __init__(self, cat, difficulty='normal', seed=0):
        self.cat = cat
        self.rng = random.Random(seed)
        self.time_h = 0
        self.diff = cat['difficulty'][difficulty]
        self.dm = B.DIFF[self.diff['name'].lower()]   # moltiplicatori di difficolta'
        self.lost_day = None                          # giorno di sconfitta (pop Luna a 0)
        self.earth_state = 'destroyed'
        self.log = []
        self.score = 0
        # tecnologie: stato per id
        self.tech = {tid: 'unknown' for tid in cat['tech']}
        self.research_cur = None
        self.research_pts = 0.0
        self.known_generator = self.diff['start_generator'] or 1
        # corpi: stato di esplorazione
        self.body_state = {bid: 'unprobed' for bid in cat['bodies']}
        self.body_state[4] = 'researched'   # la Luna e' nota
        # colonia iniziale: Base Lunare 1
        moon = Colony(4, 'Luna Base 1', self.diff['start_colonists'], habitats=1,
                      generator=self.known_generator, stock={}, ground=dict(cat['resources'].get(4, {})))
        self.colonies = [moon]
        self.ships = []
        self.queue = []          # [(kind, ref, remaining)]
        self.prod_speed = B.PROD_SPEED_BASE
        self.bonus = {'extraction': 0.0, 'colony_damage': 0.0, 'power_output': 0.0}
        self.has_vaccine = False
        self.has_bunker = False
        self.hostile = False
        self.mk3_explode_day = None
        self.mk3_exploded = False
        # campagna / vittoria
        self.transit = []              # [(arrival_day, mineral_id, qty)] verso la Luna
        self.mars_conquered = False
        self.terraformer_plans = False
        self.won_day = None

    # -- utilita' -----------------------------------------------------------
    def day(self):
        return self.time_h // 24

    def note(self, msg):
        d = self.day()
        self.log.append((d, msg))

    def system_of(self, body_id):
        b = self.cat['bodies'][body_id]
        if b['kind'] == 'moon' and b['parent_id']:
            name = self.cat['bodies'][b['parent_id']]['name']
        else:
            name = b['name']
        return SYSTEM_OF_PLANET.get(name, 'Moon')

    def gen_output(self, col):
        if col.generator <= 0:
            return B.BATTERY_KW
        table = self.cat['solagen'].get(self.system_of(col.body_id), self.cat['solagen']['Moon'])
        base = table[col.generator - 1]
        return base * (1 + self.bonus['power_output'])

    def build_spec(self, kind, ref):
        """(ore, {mineral_id: kg}) dai dati reali di produzione."""
        if kind == 'generator':
            name = 'SolaGen_Mk' + self.cat['generators'][ref]['mark']
        elif kind == 'ship':
            name = {1: 'Probe', 2: 'Grazer', 3: 'Waverider', 4: 'Carrack',
                    5: 'Fleet_Carrier', 6: 'Fighter', 7: 'Orbital_Laser', 8: 'S.I.O.S.'}[ref]
        else:
            name = {7: 'Nodule', 8: 'Bunker'}[ref]
        p = self.cat['production'][name]
        return p['hours'], p['cost']

    # -- un'ora di simulazione ---------------------------------------------
    def tick_hour(self):
        self.time_h += 1
        for col in self.colonies:
            out = self.gen_output(col)
            demand = B.LIFE_SUPPORT_KW
            building = bool(self.queue)
            if building:
                demand += B.PRODUCTION_KW
            mining = col.mining_on and col.population >= B.MINING_MIN_STAFF
            if mining and out >= demand + B.MINING_KW:
                demand += B.MINING_KW
            else:
                mining = False
            # miniere
            if mining:
                # il giacimento e' la *ricchezza* del corpo: alimenta una produzione
                # continua finche' la colonia e' alimentata e popolata (non si esaurisce).
                for mid, richness in col.ground.items():
                    if richness <= 0:
                        continue
                    col.stock[mid] = col.stock.get(mid, 0) + \
                        richness * B.MINING_RATE * self.dm['mining_mult'] / 24 * (1 + self.bonus['extraction'])
        # ricerca
        self._tick_research()
        # produzione
        self._tick_production()
        # voli
        self._tick_flights()

    def _tick_research(self):
        if self.research_cur is None:
            return
        self.research_pts += B.RESEARCH_POINTS_PER_HOUR
        if self.research_pts >= B.RESEARCH_COST:
            t = self.cat['tech'][self.research_cur]
            self.tech[self.research_cur] = 'done'
            self._apply_tech(t)
            self.note(f"Ricerca completata: {t['name']}")
            self.research_cur, self.research_pts = None, 0.0

    def _apply_tech(self, t):
        f, pct = t['effect_field'], t['effect_pct']
        if f == 'extraction' and pct:
            self.bonus['extraction'] += pct / 100
        elif f == 'power_output' and pct:
            self.bonus['power_output'] += pct / 100
        elif f == 'colony_damage' and pct:
            self.bonus['colony_damage'] += abs(pct) / 100
        elif f == 'prod_speed' and pct:
            self.prod_speed += pct / 100
        if t['code'] == 'Vaccine':
            self.has_vaccine = True

    def _tick_production(self):
        if not self.queue:
            return
        kind, ref, rem = self.queue[0]
        rem -= self.prod_speed
        if rem <= 0:
            self._finish_build(kind, ref)
            self.queue.pop(0)
        else:
            self.queue[0] = (kind, ref, rem)

    def _finish_build(self, kind, ref):
        if kind == 'generator':
            self.colonies[0].generator = ref
            self.known_generator = max(self.known_generator, ref)
            self.note(f"Costruito generatore Mark {self.cat['generators'][ref]['mark']}")
            if ref == 3 and self.mk3_explode_day is None and not self.mk3_exploded:
                self.mk3_explode_day = self.day() + 5   # bollettino: difetto del MkIII
        elif kind == 'ship':
            name = {1: 'Sonda', 2: 'Grazer'}.get(ref, 'Nave')
            self.ships.append(Ship(ref, f"{name}-{len(self.ships)+1}"))
            self.note(f"Costruita nave: {self.cat_ship_name(ref)}")
        elif kind == 'building':
            if ref == 7:
                self.colonies[0].habitats += 1
                self.note("Costruito Habitat (+100 capienza)")
            elif ref == 8:
                self.has_bunker = True
                self.note("Costruito Bunker (generatori al riparo dagli attacchi)")

    def cat_ship_name(self, ref):
        return {1: 'Probe', 2: 'Grazer'}.get(ref, str(ref))

    def _tick_flights(self):
        for s in self.ships:
            if s.location == 'transit':
                s.eta -= 1
                if s.eta <= 0:
                    s.location = 'orbit'
                    s.at_body, s.dest_body = s.dest_body, None
                    self.note(f"{s.name} in orbita attorno a {self.cat['bodies'][s.at_body]['name']}")

    # -- azioni (policy del comandante) ------------------------------------
    def can_afford(self, cost):
        stock = self.colonies[0].stock
        return all(stock.get(m, 0) >= q for m, q in cost.items())

    def pay(self, cost):
        for m, q in cost.items():
            self.colonies[0].stock[m] -= q

    def enqueue(self, kind, ref):
        hours, cost = self.build_spec(kind, ref)
        if self.can_afford(cost):
            self.pay(cost)
            self.queue.append((kind, ref, hours))
            return True
        return False

    def start_research(self, tid):
        if self.tech[tid] == 'unknown':
            self.tech[tid] = 'researching'
            self.research_cur, self.research_pts = tid, 0.0
            self.note(f"Avviata ricerca: {self.cat['tech'][tid]['name']}")

    def launch_probe_to(self, body_id):
        for s in self.ships:
            if s.kind == 1 and s.location == 'docked':
                days = self.cat['trip_days'].get(self.system_of(body_id), 30)
                s.location = 'transit'
                s.dest_body = body_id
                s.eta = int(days * 24)              # tempi di viaggio reali (Waverider: meta')
                self.body_state[body_id] = 'enroute'
                self.note(f"{s.name} lanciata verso {self.cat['bodies'][body_id]['name']} "
                          f"(arrivo ~{s.eta//24} giorni)")
                return True
        return False

    # -- eventi giornalieri -------------------------------------------------
    def daily_events(self):
        d = self.day()
        # bollettino speciale: il MkIII esplode e distrugge tutti i SolaGen
        if self.mk3_explode_day is not None and d >= self.mk3_explode_day:
            self.colonies[0].generator = 0
            self.mk3_explode_day, self.mk3_exploded = None, True
            self.note("BOLLETTINO: difetto del MkIII — esplosione, tutti i SolaGen distrutti!")
        if d >= self.dm['hostilities_day'] and not self.hostile:
            self.hostile = True
            self.note("I Marziani hanno iniziato le ostilita'.")
        col = self.colonies[0]
        if self.hostile and not self.mars_conquered and self.rng.random() < self.dm['attack_prob']:
            lost = int(self.dm['attack_lost'] * (1 - self.bonus['colony_damage']))
            col.population = max(0, col.population - lost)
            self.attacks = getattr(self, 'attacks', 0) + 1
            # razzia delle scorte lunari (il Bunker protegge i generatori, non i magazzini)
            for mid in list(col.stock.keys()):
                col.stock[mid] *= (1 - B.ATTACK_STOCK_LOSS)
            if col.generator and not self.has_bunker and self.rng.random() < B.ATTACK_KILLS_GENERATOR:
                col.generator = 0
                self.note("Attacco marziano: generatore della Luna distrutto!")
        if self.rng.random() < B.DISEASE_DAILY_PROB:
            if self.has_vaccine:
                self.epidemics = getattr(self, 'epidemics', 0) + 1
            else:
                lost = int(col.population * B.DISEASE_COLONISTS_FRACTION)
                col.population = max(0, col.population - lost)
                self.note(f"EPIDEMIA senza vaccino: {lost} colonisti persi!")
        # sconfitta: la Base Lunare si spopola prima della vittoria
        if self.colonies[0].population < 1 and self.won_day is None and self.lost_day is None:
            self.lost_day = d
            self.note("SCONFITTA: la Base Lunare si e' spopolata.")
            return
        # crescita popolazione (tutte le colonie)
        for c in self.colonies:
            cap = 2000 if self.cat['bodies'][c.body_id].get('habitable') == 'Y' and c is not self.colonies[0] else c.capacity
            if c.population < cap:
                c.population = min(cap, c.population + B.POP_GROWTH_ABS)

    # -- colonie e logistica ------------------------------------------------
    def best_generator_for(self, system):
        """Il SolaGen piu' piccolo che fornisce >=37 kW nel sistema dato."""
        table = self.cat['solagen'].get(system, self.cat['solagen']['Moon'])
        for mark in range(1, 11):
            if table[mark - 1] >= 37:
                return mark
        return 10

    def found_colony(self, body_id):
        sysname = self.system_of(body_id)
        gen = self.best_generator_for(sysname)
        c = Colony(body_id, self.cat['bodies'][body_id]['name'], B.COLONY_START_POP,
                   habitats=1, generator=gen, stock={},
                   ground=dict(self.cat['resources'].get(body_id, {})))
        self.colonies.append(c)
        self.body_state[body_id] = 'colony'
        self.note(f"Colonia fondata su {c.name} (SolaGen Mark {self.cat['generators'][gen]['mark']}, "
                  f"{B.COLONY_START_POP} coloni).")
        return c

    def daily_logistics(self):
        """I Carrack portano i minerali dalle colonie alla Luna (con ritardo di viaggio)."""
        d = self.day()
        # arrivi
        arrived = [t for t in self.transit if t[0] <= d]
        self.transit = [t for t in self.transit if t[0] > d]
        moon = self.colonies[0].stock
        for _, mid, qty in arrived:
            moon[mid] = moon.get(mid, 0) + qty
        # partenze dalle colonie (Metano escluso: non si usa)
        for col in self.colonies[1:]:
            days = max(1, self.cat['trip_days'].get(self.system_of(col.body_id), 30))
            cap_day = B.CARRACK_CAP * self.dm['logi_mult'] / days   # portata giornaliera
            for mid in list(col.stock.keys()):
                if mid == 5:
                    continue
                move = min(col.stock[mid], cap_day)
                if move > 0:
                    col.stock[mid] -= move
                    self.transit.append((d + int(days), mid, move))

    def compute_score(self):
        self.score = sum(10 + c.population // 10 + c.habitats * 5 for c in self.colonies)
        return self.score
