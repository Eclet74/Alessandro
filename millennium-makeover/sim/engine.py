"""Millennium Beyond – motore di simulazione headless (riferimento delle regole).

Carica il catalogo dallo schema SQL (docs/schema) in SQLite e fa scorrere il tempo
risolvendo a numeri energia, miniere, ricerca, produzione, voli e attacchi.
La versione Godot/C# ricalchera' questa stessa logica.

uso: python3 engine.py [--days N] [--seed S] [--difficulty normal|easy|expert]
"""
import os
import sqlite3
import random
import argparse
from dataclasses import dataclass, field

import balance as B

SCHEMA_DIR = os.path.join(os.path.dirname(__file__), '..', 'docs', 'schema')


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

    # -- utilita' -----------------------------------------------------------
    def day(self):
        return self.time_h // 24

    def note(self, msg):
        d = self.day()
        self.log.append((d, msg))

    def gen_output(self, col):
        base = B.GENERATOR_KW.get(col.generator, 0)
        au = self.cat['bodies'][col.body_id]['distance_au'] or 1.0
        fall = 1.0 / (max(au, 0.3) ** B.SOLAR_FALLOFF_EXP)
        return base * fall * (1 + self.bonus['power_output'])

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
                for mid, ground in list(col.ground.items()):
                    if ground <= 0:
                        continue
                    rate = ground * B.MINING_DAILY_FRACTION / 24 * (1 + self.bonus['extraction'])
                    take = min(rate, ground)
                    col.ground[mid] -= take
                    col.stock[mid] = col.stock.get(mid, 0) + take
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
        hours, cost = B.BUILD[(kind, ref)]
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
                au = abs((self.cat['bodies'][body_id]['distance_au'] or 0) -
                         (self.cat['bodies'][4]['distance_au'] or 0)) or 0.5
                s.location = 'transit'
                s.dest_body = body_id
                s.eta = int(au * B.TRAVEL_HOURS_PER_AU)
                self.body_state[body_id] = 'enroute'
                self.note(f"{s.name} lanciata verso {self.cat['bodies'][body_id]['name']} "
                          f"(arrivo ~{s.eta//24} giorni)")
                return True
        return False

    # -- eventi giornalieri -------------------------------------------------
    def daily_events(self):
        d = self.day()
        if d >= B.HOSTILITIES_START_DAY and not self.hostile:
            self.hostile = True
            self.note("I Marziani hanno iniziato le ostilita'.")
        col = self.colonies[0]
        if self.hostile and self.rng.random() < B.ATTACK_DAILY_PROB:
            lost = int(B.ATTACK_COLONISTS_LOST * (1 - self.bonus['colony_damage']))
            col.population = max(0, col.population - lost)
            msg = f"Attacco marziano: {lost} colonisti persi"
            if col.generator and not self.has_bunker and self.rng.random() < B.ATTACK_KILLS_GENERATOR:
                col.generator = 0
                msg += "; generatore distrutto!"
            self.note(msg)
        if self.rng.random() < B.DISEASE_DAILY_PROB:
            if self.has_vaccine:
                self.note("Epidemia contenuta dal vaccino.")
            else:
                lost = int(col.population * B.DISEASE_COLONISTS_FRACTION)
                col.population = max(0, col.population - lost)
                self.note(f"EPIDEMIA senza vaccino: {lost} colonisti persi!")
        # crescita popolazione
        if col.population < col.capacity:
            col.population = min(col.capacity, col.population + max(1, int(col.population * B.POP_GROWTH_PER_DAY)))

    def compute_score(self):
        self.score = sum(10 + c.population // 10 + c.habitats * 5 for c in self.colonies)
        return self.score
