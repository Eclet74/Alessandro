"""Millennium Beyond – esegue una partita simulata con un 'comandante automatico'
e stampa la cronologia degli esiti. Serve a validare le regole e a bilanciare.

uso: python3 run.py [--days 400] [--seed 1] [--difficulty normal]
"""
import argparse
from engine import Game, load_catalog

# Priorita' di ricerca del comandante (id tecnologie).
RESEARCH_PRIORITY = [204, 123, 102, 171, 212, 101, 111, 122, 103, 163, 141, 151]
# Mete delle sonde, in ordine.
PROBE_TARGETS = [5, 13, 24, 37]     # Marte, Callisto, Titano, Plutone


def policy(g):
    """Decisioni del comandante, chiamate una volta al giorno."""
    col = g.colonies[0]
    col.mining_on = True

    # 1) ricerca: se libero, prendi la prima priorita' non ancora fatta
    if g.research_cur is None:
        for tid in RESEARCH_PRIORITY:
            if g.tech.get(tid) == 'unknown':
                g.start_research(tid)
                break

    # 2) generatori: ricostruisci se distrutto, altrimenti sali fino al MkX
    if not g.queue:
        if col.generator == 0:                      # distrutto (attacco o esplosione MkIII)
            if not g.enqueue('generator', g.known_generator):
                g.enqueue('generator', 1)           # ripiego: rimetti almeno il MkI
        elif g.known_generator < 10:
            g.enqueue('generator', g.known_generator + 1)

    # 3) sonda: quando il Mark II c'e' e la tecnologia Probe e' pronta
    have_probe = any(s.kind == 1 for s in g.ships)
    probe_queued = any(k == 'ship' and r == 1 for k, r, _ in g.queue)
    if g.known_generator >= 2 and g.tech.get(204) == 'done' and not have_probe and not probe_queued:
        g.enqueue('ship', 1)

    # 4) lancia una sonda ferma verso la prossima meta non sondata
    for s in g.ships:
        if s.kind == 1 and s.location == 'docked':
            for t in PROBE_TARGETS:
                if g.body_state.get(t) == 'unprobed':
                    g.launch_probe_to(t)
                    break

    # 5) sonda in orbita -> atterra e scansiona (rivela le risorse)
    for s in g.ships:
        if s.kind == 1 and s.location == 'orbit':
            b = s.at_body
            g.body_state[b] = 'researched'
            s.location = 'docked'
            s.at_body = 4
            res = g.cat['resources'].get(b, {})
            if res:
                top = sorted(res.items(), key=lambda kv: -kv[1])[:3]
                names = ', '.join(f"{g.cat['minerals'][m]} {q}" for m, q in top)
                g.note(f"Sonda: {g.cat['bodies'][b]['name']} analizzato — ricco di {names}")
            else:
                g.note(f"Sonda: {g.cat['bodies'][b]['name']} analizzato — nessuna risorsa")

    # 6) se avanzano minerali, costruisci Bunker poi Habitat
    if not g.queue:
        if not getattr(g, '_bunker', False) and g.enqueue('building', 8):
            g._bunker = True
        elif col.habitats < 6:                      # la Luna ammette max 6 noduli
            g.enqueue('building', 7)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=400)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--difficulty', default='normal')
    a = ap.parse_args()

    g = Game(load_catalog(), difficulty=a.difficulty, seed=a.seed)
    g.note(f"Partita avviata (modalita' {a.difficulty}, {g.colonies[0].population} colonisti).")

    last_day = -1
    for _ in range(a.days * 24):
        g.tick_hour()
        if g.day() != last_day:
            last_day = g.day()
            policy(g)
            g.daily_events()

    # --- cronologia ---
    print(f"\n=== Cronologia (modalita' {a.difficulty}, seed {a.seed}) ===")
    for d, msg in g.log:
        print(f"  giorno {d:>4} | {msg}")

    # --- stato finale ---
    col = g.colonies[0]
    done = [g.cat['tech'][t]['name'] for t, s in g.tech.items() if s == 'done']
    print(f"\n=== Stato finale a {a.days} giorni ===")
    print(f"  Popolazione Luna : {col.population}/{col.capacity}  (habitat: {col.habitats})")
    print(f"  Generatore       : Mark {g.cat['generators'].get(col.generator,{}).get('mark','-') if col.generator else 'NESSUNO'}")
    print(f"  Corpi analizzati : {sum(1 for v in g.body_state.values() if v=='researched')}")
    print(f"  Navi             : {len(g.ships)}")
    print(f"  Tecnologie       : {len(done)} -> {', '.join(done) if done else 'nessuna'}")
    stock = ', '.join(f"{g.cat['minerals'][m]} {int(q)}" for m, q in sorted(col.stock.items()) if q >= 1)
    print(f"  Minerali in scorta: {stock or 'nessuno'}")
    print(f"  PUNTEGGIO        : {g.compute_score()}")


if __name__ == '__main__':
    main()
