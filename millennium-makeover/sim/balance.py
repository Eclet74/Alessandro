"""Millennium Beyond – costanti di bilanciamento (tunable).

Raccoglie in un solo posto i numeri NON certi dell'originale (vedi REGOLE.md §12).
Sono stime ragionevoli per far girare la simulazione; si tarano qui senza toccare
la logica. Unita': energia in kW, tempo in ore, minerali in kg.
"""

# --- energia (valori reali Atari ST, dalla guida) --------------------------
LIFE_SUPPORT_KW = 7            # domanda base per colonia
MINING_KW = 30                # energia extra per attivare le miniere
PRODUCTION_KW = 40            # domanda mentre si costruisce (approssimata)
MINING_MIN_STAFF = 50         # popolazione minima per attivare le miniere
BATTERY_KW = 10              # output a batteria (senza generatore)
# La potenza dei SolaGen per sistema viene dai dati reali:
# docs/originale/solagen_potenza.csv (il motore la carica in cat['solagen']).

# --- miniere ---------------------------------------------------------------
# Produzione giornaliera = ricchezza_del_corpo * MINING_RATE (il giacimento non si esaurisce:
# rappresenta la portata della miniera, non un deposito finito).
MINING_RATE = 0.004             # tarabile: kg/giorno per unita' di ricchezza

# --- ricerca ---------------------------------------------------------------
RESEARCH_POINTS_PER_HOUR = 1.0  # progresso base per ora con 1 team
RESEARCH_COST = 100             # punti per completare una tecnologia

# --- produzione ------------------------------------------------------------
# Costi e tempi reali: docs/originale/produzione.csv (caricati in cat['production']).
PROD_SPEED_BASE = 1.0           # moltiplicatore, aumentato dalle tech di produzione

# --- viaggi ----------------------------------------------------------------
# Tempi di viaggio reali per sistema: docs/originale/solagen_potenza.csv (cat['trip_days']).

# --- eventi (valori base per 'normal'; la difficolta' li scala, vedi DIFF) -
ATTACK_KILLS_GENERATOR = 0.5    # prob. che un attacco distrugga il generatore attivo (no Bunker)
ATTACK_STOCK_LOSS = 0.02        # frazione delle scorte lunari distrutta/razziata a ogni attacco
DISEASE_DAILY_PROB = 0.004      # prob. giornaliera di epidemia
DISEASE_COLONISTS_FRACTION = 0.4  # frazione di popolazione persa senza vaccino

# --- popolazione -----------------------------------------------------------
HABITAT_CAPACITY = 100          # colonisti per habitat (REGOLE)
POP_GROWTH_ABS = 0.75           # crescita assoluta/giorno (16->50 in ~46 giorni, come la guida)

# --- colonie e campagna ----------------------------------------------------
COLONY_START_POP = 16           # popolazione iniziale di una nuova colonia
CARRACK_CAP = 2500              # portata giornaliera aggregata dei Carrack (kg)
TERRAFORM_DAYS = 30             # durata della terraformazione dopo lo sbarco del Juggernaut
MARS_TRIP_DAYS = 30             # viaggio del Fleet Carrier verso Marte

# --- difficolta' -----------------------------------------------------------
# Moltiplicatori per livello (chiave = nome in minuscolo dalla tabella difficulty).
#  hostilities_day: quando iniziano gli attacchi marziani
#  attack_prob    : prob. giornaliera di un attacco
#  attack_lost    : colonisti persi per attacco
#  stock_raid     : frazione delle scorte razziata per attacco
#  armada         : caccia nell'attacco finale
#  mining_mult    : resa mineraria (Easy piu' generosa, Expert piu' avara)
#  logi_mult      : portata dei Carrack (Easy piu' navi, Expert meno)
DIFF = {
    'easy':   {'hostilities_day': 120, 'attack_prob': 0.015, 'attack_lost': 4,
               'stock_raid': 0.010, 'armada': 120, 'mining_mult': 1.30, 'logi_mult': 1.40},
    'normal': {'hostilities_day': 60,  'attack_prob': 0.030, 'attack_lost': 8,
               'stock_raid': 0.020, 'armada': 240, 'mining_mult': 1.00, 'logi_mult': 1.00},
    'expert': {'hostilities_day': 40,  'attack_prob': 0.050, 'attack_lost': 12,
               'stock_raid': 0.035, 'armada': 360, 'mining_mult': 0.80, 'logi_mult': 0.65},
}
