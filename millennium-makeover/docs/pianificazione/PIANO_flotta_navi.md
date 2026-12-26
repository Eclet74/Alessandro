# Piano — Sistema Navi fedele all'originale (Craft Roster + Service Bay + trasporto manuale)

Deciso dall'utente: **fedeltà piena (manuale)**. Si ricostruisce il sistema navi dell'originale, a tappe, testando e committando ciascuna senza rompere il gioco.

## Riferimento (dagli screenshot dell'originale)
- **Craft Roster**: elenco navi con **nome** (PROBE 1-5, WAVERIDER-01, GRAZER-01…) e colonne **SHIP NAME · LOCATION · STATUS · DESTINATION**. Stati: DOCKED / EN ROUTE / IN ORBIT. Posizioni: Moon / Space / Asteroids / <corpo>.
- **Service Bay** (click su nave in dock): modello nave + stats (Min/Max/Current Crew, Capacity tons) + azioni **Name Ship · Assign Crew · Transfer Cargo · Transfer Minerals · Launch · Scrap Ship**.
- **Flusso di lancio**: Launch → *"Moon Orbit Established / Set Course"* → **Select Destination** (38 corpi) → **Confirm** con **ETA** → autopilota → atterraggio.
- **Trasporto MANUALE**: carichi i minerali su una nave (Transfer Minerals) e la porti alla Luna; non è automatico.

## Stato attuale del gioco (da cui si parte)
- Navi come **conteggi**: `built = {probe:n, grazer:n, carrack:n, waverider:n, carrier:n, fighter:n, laser:n}`.
- Sonde in volo: `probesFlight = [{id:destinazione, depart, arrive}]`.
- Colonie: `colonies{}`, deposito minerali `colonyStore{id:{min:qty}}`.
- Trasporto **automatico** via Carrack (`CARRACK_RATE`, `carrackBacklog()`), tick in `advanceTime`.
- Lancio sonda dal settore **Spazio** (azione `probe`), non da un roster.

## Tappe (ognuna testata + commit)
1. **Craft Roster (vista derivata, sola lettura)** — pannello "Flotta" nel settore Spazio (toggle Mappa⇄Flotta) che mostra le navi con nome/posizione/stato/destinazione, calcolate dallo stato attuale. Nessun refactor: solo visibilità. *(fa vedere subito il risultato, rischio zero)*
2. **Modello a istanze** — `ships = [{uid,type,name,loc,status,dest,cargo,crew,arrive}]` come unica fonte di verità per le navi-flotta (probe, grazer, carrack, waverider, carrier). I conteggi `built.*` per queste derivano da `ships`. Produzione e lancio creano/usano istanze. Save/load aggiornati. Il roster passa da derivato a reale.
3. **Service Bay** — click su nave in dock → scheda nave con stats + azioni **Name Ship** e **Scrap Ship** (le più semplici) + modello/ritratto nave.
4. **Flusso di lancio** — azione **Launch** → selezione destinazione (38 corpi) → conferma con **ETA** → nave EN ROUTE → arrivo → atterraggio (sonda = sonda il corpo). Sposta qui il lancio sonde (oggi nel settore Spazio).
5. **Trasporto manuale** — **Transfer Minerals/Cargo**: carichi i minerali dal deposito di una colonia su una nave in dock lì, la lanci verso la Luna, scarichi. Capacità cargo per tipo nave. Sostituisce/affianca il Carrack automatico.
6. **Equipaggio (Assign Crew) + capacità** — se confermato che contano (sulle Probe erano 0): crew min/max per nave, capacity tons. *(da verificare ancora nell'originale)*
7. **Pulizia/integrazione** — rimozione trasporto automatico se del tutto sostituito, i18n completo, tutorial aggiornato, Grazer auto-scarico (da confermare).

## Da confermare ancora (non bloccano le prime tappe)
- Il **Grazer** scarica da solo alla base dopo il mining, o serve Transfer Minerals?
- **Assign Crew / Capacity**: contano davvero? (sulle Probe erano a 0)
- Nomi auto delle navi: schema esatto (PROBE 1 vs PROBE-01; WAVERIDER-01, GRAZER-01).
