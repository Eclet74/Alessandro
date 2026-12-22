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

# --- produzione (costi in minerali e tempo in ore) -------------------------
# item_kind -> (ore, {mineral_id: kg}). Minerali: 7=Titanio,8=Alluminio,11=Ferro,
# 10=Silice,13=Cromo,15=Uranio.
BUILD = {
    ('generator', 1): (24,  {11: 100, 8: 80}),      # ricostruzione dopo un attacco
    ('generator', 2): (48,  {11: 200, 8: 150}),
    ('generator', 3): (96,  {11: 400, 8: 300, 7: 150}),
    ('generator', 4): (160, {11: 600, 7: 300, 13: 100}),
    ('generator', 5): (240, {11: 900, 7: 500, 15: 200}),
    ('ship', 1): (36,  {8: 120, 10: 80}),        # Probe
    ('ship', 2): (72,  {11: 250, 8: 150}),       # Grazer
    ('building', 7): (60, {8: 200, 10: 150}),    # Habitat
    ('building', 8): (48, {11: 180, 7: 100}),    # Bunker
}
PROD_SPEED_BASE = 1.0           # moltiplicatore, aumentato dalle tech di produzione

# --- viaggi ----------------------------------------------------------------
# Ore di volo = distanza relativa fra i corpi * questo fattore (semplificato).
TRAVEL_HOURS_PER_AU = 240       # 10 giorni per UA
PROBE_SCAN_HOURS = 1            # la scansione all'atterraggio dura <1h (REGOLE)

# --- eventi (per giorno, dopo l'inizio delle ostilita') --------------------
HOSTILITIES_START_DAY = 60      # i Marziani iniziano ad attaccare dopo ~2 mesi
ATTACK_DAILY_PROB = 0.03        # prob. giornaliera di un attacco
ATTACK_KILLS_GENERATOR = 0.5    # prob. che un attacco distrugga il generatore attivo
ATTACK_COLONISTS_LOST = 8       # colonisti persi per attacco (ridotti da ShockAbsorb)
DISEASE_DAILY_PROB = 0.004      # prob. giornaliera di epidemia
DISEASE_COLONISTS_FRACTION = 0.4  # frazione di popolazione persa senza vaccino

# --- popolazione -----------------------------------------------------------
HABITAT_CAPACITY = 100          # colonisti per habitat (REGOLE)
POP_GROWTH_ABS = 0.75           # crescita assoluta/giorno (16->50 in ~46 giorni, come la guida)

# --- colonie e campagna ----------------------------------------------------
COLONY_START_POP = 16           # popolazione iniziale di una nuova colonia
CARRACK_CAP = 2500              # portata giornaliera aggregata dei Carrack (kg)
ENDGAME_ARMADA = 240            # caccia nell'attacco finale alla Luna
TERRAFORM_DAYS = 30             # durata della terraformazione dopo lo sbarco del Juggernaut
MARS_TRIP_DAYS = 30             # viaggio del Fleet Carrier verso Marte
