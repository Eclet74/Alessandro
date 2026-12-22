"""Millennium Beyond – campagna completa simulata, dalla Base Lunare alla vittoria.

Un 'comandante automatico' gioca l'intero arco: economia, esplorazione, colonie
(S.I.O.S.), logistica dei minerali, conquista di Marte, Terraformer -> Terra, e il
finale con l'armata. Battaglie e viaggi sono risolti a numeri.

uso: python3 run.py [--days 6000] [--seed 1] [--difficulty normal]
"""
import argparse
from engine import Game, load_catalog, MIN_ID

# Ricerca: prima gli sblocchi chiave, poi i bonus.
RESEARCH_PRIORITY = [204, 205, 207, 209, 210, 203, 212,   # Probe,Grazer,Carrack,Laser,SIOS,Fighter,Vaccine
                     123, 102, 171, 101, 111, 206, 208,   # bonus + Waverider,Carrier
                     211, 122, 103, 163, 141, 151]        # Terraformer + bonus
COLONY_ORDER = [14, 13, 29, 35]     # Leda(Uranio), Callisto(Cu/Pt), Miranda(Argento), Triton(Cromo)
AG, FE, TI, CR = MIN_ID['Silver'], MIN_ID['Iron'], MIN_ID['Titanium'], MIN_ID['Chromium']
CU, PT = MIN_ID['Copper'], MIN_ID['Platinum']


def stock(g, mid):
    return g.colonies[0].stock.get(mid, 0)


def campaign(g):
    moon = g.colonies[0]
    for c in g.colonies:
        c.mining_on = True

    # --- ricerca ---
    if g.research_cur is None:
        for tid in RESEARCH_PRIORITY:
            if g.tech.get(tid) == 'unknown':
                # Carrier (Fleet Carrier) sbloccato solo dopo la prospezione su Miranda
                if tid == 208 and not getattr(g, 'miranda_prospect', False):
                    continue
                if tid == 211 and not g.terraformer_plans:   # Terraformer dopo Marte
                    continue
                g.start_research(tid)
                break

    # --- generatori: sali fino al MkX / ricostruisci il migliore che ci si puo' permettere ---
    if not g.queue:
        if moon.generator == 0:
            for m in range(g.known_generator, 0, -1):
                if g.enqueue('generator', m):
                    break
        elif g.known_generator < 10:
            g.enqueue('generator', g.known_generator + 1)

    # --- Bunker: mette i generatori al riparo dagli attacchi ---
    if g.known_generator >= 4 and not g.has_bunker and not g.queue:
        g.enqueue('building', 8)

    # --- una sonda sempre in esplorazione verso le mete delle colonie ---
    have_probe = any(s.kind == 1 for s in g.ships)
    if g.known_generator >= 2 and g.tech.get(204) == 'done' and not have_probe and not g.queue:
        g.enqueue('ship', 1)
    for s in g.ships:
        if s.kind == 1 and s.location == 'docked':
            for t in COLONY_ORDER:
                if g.body_state.get(t) == 'unprobed':
                    g.launch_probe_to(t); break
    for s in g.ships:
        if s.kind == 1 and s.location == 'orbit':
            b = s.at_body
            if g.body_state.get(b) != 'colony':
                g.body_state[b] = 'researched'
            s.location, s.at_body = 'docked', 4

    # --- Grazer: miniera di asteroidi (Rame e Platino) verso la Luna ---
    if g.tech.get(205) == 'done':
        moon.stock[CU] = moon.stock.get(CU, 0) + 18
        moon.stock[PT] = moon.stock.get(PT, 0) + 12

    # --- fonda colonie (serve SIOS, MkIX, meta sondata, risorse) ---
    if g.tech.get(210) == 'done' and g.known_generator >= 9 and not g.queue:
        founded = {c.body_id for c in g.colonies}
        for t in COLONY_ORDER:
            if t not in founded and g.body_state.get(t) == 'researched':
                hours, cost = g.build_spec('ship', 8)        # costo S.I.O.S.
                if g.can_afford(cost):
                    g.pay(cost)
                    g.found_colony(t)
                    if t == 29:                              # Miranda -> prospezione
                        g.miranda_prospect = True
                        g.note("BOLLETTINO: su Miranda scoperta una nave carica di caccia "
                               "(sblocca il Fleet Carrier).")
                break

    # --- Fleet Carrier -> conquista di Marte ---
    if (not getattr(g, 'fc_built', False) and g.tech.get(208) == 'done'
            and g.known_generator >= 9 and not g.queue):
        hours, cost = g.build_spec('ship', 5)
        if g.can_afford(cost):
            g.pay(cost); g.fc_built = True
            g.mars_eta = g.day() + __import__('balance').MARS_TRIP_DAYS
            g.note("Fleet Carrier costruito: in rotta verso Marte.")
    if getattr(g, 'mars_eta', None) is not None and g.day() >= g.mars_eta and not g.mars_conquered:
        g.mars_conquered = True; g.terraformer_plans = True; g.mars_eta = None
        g.note("MARTE CONQUISTATO: i Marziani si arrendono; scoperti i piani del Terraformer.")

    # --- Terraformer -> Juggernaut -> Terra ---
    if (g.mars_conquered and g.tech.get(211) == 'done' and not getattr(g, 'tf_built', False)
            and stock(g, CR) >= 220 and not g.queue):
        hours, cost = g.build_spec('building', 7)   # placeholder tempo; costo reale sotto
        g.colonies[0].stock[CR] -= 220
        g.tf_built = True
        g.note("Terraformer costruito (220 di Cromo da Tritone).")
    if getattr(g, 'tf_built', False) and not getattr(g, 'jug_launched', False):
        g.jug_launched = True
        g.earth_state = 'terraforming'
        g.jug_land_day = g.day() + 3
        g.note("Juggernaut col Terraformer in rotta verso la Terra.")

    # --- finale: armata, indipendenza, terraformazione, vittoria ---
    if getattr(g, 'jug_launched', False) and g.day() >= getattr(g, 'jug_land_day', 1e9) \
            and not getattr(g, 'armada', False):
        g.armada = True
        moon.generator = 0; moon.population = max(1, moon.population - g.dm['armada'] * 4)
        g.note(f"ARMATA FINALE: {g.dm['armada']} caccia colpiscono la Luna — "
               "MkX distrutto, popolazione decimata.")
        g.indep_day = g.day() + 1
        g.terraform_done_day = g.day() + __import__('balance').TERRAFORM_DAYS
    if getattr(g, 'armada', False) and len(g.colonies) > 1 and g.day() >= getattr(g, 'indep_day', 1e9):
        gone = g.colonies.pop()
        g.note(f"La colonia {gone.name} dichiara l'indipendenza.")
        g.indep_day = g.day() + 1
    if getattr(g, 'armada', False) and g.day() >= getattr(g, 'terraform_done_day', 1e9) \
            and g.earth_state == 'terraforming':
        g.earth_state = 'ready'
        g.note("La terraformazione e' completata: la Terra e' pronta per una colonia.")
    if g.earth_state == 'ready' and g.won_day is None:
        g.found_colony(3)                 # S.I.O.S. sulla Terra
        g.earth_state = 'reclaimed'; g.won_day = g.day()
        g.note("*** TERRA RICOLONIZZATA — VITTORIA! ***")


def play(cat, difficulty, seed, days):
    """Gioca una partita completa e restituisce il Game (con won_day / lost_day)."""
    g = Game(cat, difficulty=difficulty, seed=seed)
    g.note(f"Partita avviata (modalita' {difficulty}, {int(g.colonies[0].population)} colonisti).")
    last_day = -1
    for _ in range(days * 24):
        g.tick_hour()
        if g.day() != last_day:
            last_day = g.day()
            campaign(g)
            g.daily_events()
            g.daily_logistics()
            if g.won_day is not None or g.lost_day is not None:
                break
    return g


def report_single(g, difficulty, seed, days):
    print(f"\n=== Cronologia campagna (modalita' {difficulty}, seed {seed}) ===")
    for d, msg in g.log:
        print(f"  giorno {d:>5} | {msg}")
    print(f"\n=== Esito ===")
    if g.won_day is not None:
        print(f"  VITTORIA al giorno {g.won_day} (~{g.won_day/365:.1f} anni)")
    elif g.lost_day is not None:
        print(f"  SCONFITTA al giorno {g.lost_day} (~{g.lost_day/365:.1f} anni)")
    else:
        print(f"  Partita non conclusa in {days} giorni (stato Terra: {g.earth_state})")
    moon = g.colonies[0]
    gen = g.cat['generators'].get(moon.generator, {}).get('mark', '-') if moon.generator else 'NESSUNO'
    print(f"  Colonie attive   : {len(g.colonies)} -> {', '.join(c.name for c in g.colonies)}")
    print(f"  Generatore Luna  : Mark {gen}")
    print(f"  Attacchi marziani: {getattr(g,'attacks',0)}   Epidemie respinte: {getattr(g,'epidemics',0)}")
    print(f"  Tecnologie       : {sum(1 for s in g.tech.values() if s=='done')}/{len(g.tech)}")
    print(f"  PUNTEGGIO (CTR)  : {g.compute_score()}")


def report_batch(cat, difficulties, runs, days):
    print(f"\n=== Monte Carlo: {runs} partite x {len(difficulties)} livelli (max {days} giorni) ===\n")
    print(f"  {'livello':8} {'vittorie':>9} {'g.medio':>8} {'g.min':>6} {'g.max':>6} "
          f"{'sconfitte':>10} {'non concl.':>11} {'attacchi~':>10}")
    for diff in difficulties:
        wins, losses, stalls, wdays, atks = [], 0, 0, [], []
        for s in range(runs):
            g = play(cat, diff, seed=1000 + s, days=days)
            atks.append(getattr(g, 'attacks', 0))
            if g.won_day is not None:
                wins.append(g.won_day); wdays.append(g.won_day)
            elif g.lost_day is not None:
                losses += 1
            else:
                stalls += 1
        wr = f"{len(wins)}/{runs}"
        avg = f"{sum(wdays)/len(wdays):.0f}" if wdays else "-"
        mn = min(wdays) if wdays else "-"
        mx = max(wdays) if wdays else "-"
        am = f"{sum(atks)/len(atks):.0f}" if atks else "-"
        print(f"  {diff:8} {wr:>9} {avg:>8} {str(mn):>6} {str(mx):>6} "
              f"{losses:>10} {stalls:>11} {am:>10}")
    print("\n  g.medio/min/max = giorno di vittoria (solo partite vinte).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=6000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--difficulty', default='normal')
    ap.add_argument('--runs', type=int, default=0,
                    help="se >0, modalita' Monte Carlo: gioca N partite per livello e stampa le statistiche")
    ap.add_argument('--all-difficulties', action='store_true',
                    help='in batch, prova easy/normal/expert')
    a = ap.parse_args()

    cat = load_catalog()
    if a.runs > 0:
        diffs = ['easy', 'normal', 'expert'] if a.all_difficulties else [a.difficulty]
        report_batch(cat, diffs, a.runs, a.days)
    else:
        g = play(cat, a.difficulty, a.seed, a.days)
        report_single(g, a.difficulty, a.seed, a.days)


if __name__ == '__main__':
    main()
