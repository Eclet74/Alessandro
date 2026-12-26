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
1. ✅ **FATTA** (commit f03d54c) — **Craft Roster** nel settore Spazio: navi con nome/posizione/stato/destinazione.
2. ✅ **FATTA** — **Modello a istanze** `ships = [{uid,type,name}]`, identità persistente riconciliata dallo stato autorevole (`built.*` + `probesFlight`, che restano la fonte di verità delle meccaniche). Helper `reconcileShips/mkShip/shipByUid`. Save/load + reset aggiornati. Il roster usa le istanze; numerazione nomi stabile. *(Nota: la scelta di quale sonda parte è ancora "fungibile" — l'identità per-nave nel lancio arriva alla Tappa 4.)*
3. ✅ **FATTA** — **Service Bay**: click su nave in dock → modale con tipo, nome, Equipaggio/Capacità (provvisori) + **Rinomina** (Name Ship) e **Demolisci** (Scrap Ship). Scrap decrementa il conteggio autorevole.
4. ✅ **FATTA** — **Flusso di lancio** dal Service Bay (per le sonde): **Launch** → picker **SELEZIONA DESTINAZIONE** (38 corpi, ordinati per distanza, con ETA) → **CONFERMA DESTINAZIONE** (Rotta Luna → X, ETA) → la nave parte con la sua identità (`probesFlight` porta l'`uid`; all'arrivo la sonda è consumata per uid). Logica di lancio unificata in `launchProbe(id,uid)`, condivisa col bottone "Invia sonda" del settore Spazio (che resta attivo). *(Il lancio con rotta delle altre navi = trasporto, Tappa 5.)*
5. ✅ **FATTA (ibrido, scelta utente)** — **Trasporto manuale**: dal Service Bay di una Carrack/Waverider in dock → **Trasporto** → picker **SELEZIONA COLONIA** (colonie con minerali in attesa, tonnellaggio + ETA A/R) → **CONFERMA** → missione: andata alla colonia, carico fino alla capacità (`SHIP_CAP`), ritorno, scarico nello `stock`. Stato missione sulle istanze (`s.mission={colony,phase,loaded,arrive}`), avanzato da `tickMissions()`; il roster mostra la nave EN ROUTE. **Il Carrack automatico resta attivo in parallelo** (ibrido). *Semplificazione nota:* una nave in missione è ancora conteggiata in `built.carrack`, quindi la capacità auto-trasporto la include anche mentre è via (da rifinire se dà fastidio).
6. ⏳ **Equipaggio (Assign Crew) + capacità** — se confermato che contano (sulle Probe erano 0): crew min/max per nave, capacity tons. Valori attuali (`SHIP_CAP`) sono **provvisori** finché non verificati. *(da verificare nell'originale)*
7. ⏳ **Pulizia/integrazione** — rimozione trasporto automatico se del tutto sostituito, i18n completo, tutorial aggiornato, Grazer auto-scarico (da confermare).

## Da confermare ancora (non bloccano le prime tappe)
- Il **Grazer** scarica da solo alla base dopo il mining, o serve Transfer Minerals?
- **Assign Crew / Capacity**: contano davvero? (sulle Probe erano a 0)
- Nomi auto delle navi: schema esatto (PROBE 1 vs PROBE-01; WAVERIDER-01, GRAZER-01).
