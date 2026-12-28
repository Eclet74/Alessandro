# Verifica del rapporto di betatest (esterno) — 28/12/2026

Un betatest svolto da un'altra AI (`rapporto-betatest-2.md`) ha elencato una serie di bug.
Qui il riscontro **nel codice** di `game/index.html`, bug per bug. Legenda:
✅ confermato (verificato nel codice) · ⚠️ plausibile (non verificato a fondo) · ❌ non confermato.

Esito generale: rapporto **accurato**; quasi tutte le affermazioni di codice risultano vere.

## Gravi

1. **✅ Fine partita "zombie".** `over` (null|'win'|'lose') è impostato in vari punti (2311, 2338,
   2486-2487) ma **non è nel salvataggio** e `loadGame()` non lo ripristina → ricaricando la partita
   `over` torna null e si "resuscita". Inoltre il dispatch dei click (3615+) **non controlla `over`**:
   le azioni restano cliccabili a partita finita. `showEnd()`+`clearSave()` sono chiamati **solo** in
   `finish()` dell'avanzamento tempo (4249): se il tempo non avanza dopo il colpo fatale → softlock
   senza schermata di fine. **Grave, rompe la campagna.**
2. **✅ Trappola energetica Sonda.** PRODITEMS probe `pw:200` (1813), SolaGen Mk I `out:100` (1785):
   la prima sonda manda in deficit (-137 kW circa) e non c'è avviso prima di accodare. Fedeltà:
   nell'originale la sonda chiedeva ~50 kW.
3. **✅ Costi mostrati ≠ spesi (Difficile/Facile).** `costTokens()` (2244) stampa la stringa base;
   `effCost()` (2241) moltiplica per `DIF().cost` (1.25 Difficile, 0.8 Facile) e `spend()` (2252)
   spende quel valore. In Normale coincidono; nelle altre difficoltà il giocatore pianifica su numeri
   sbagliati.

## Medi

4. **✅ Ricerca duplicabile in coda.** `researchState()` (riga ~2250) guarda solo `researchDone` e il
   prerequisito, **non `researchQueue`**: clic ripetuti accodano ricerche identiche.
5. **✅ Tecnologie senza effetto.** `shield` (req laser), `fusion` (req reactor), `habitat` sono voci
   di RESEARCH (1831-1836) ma i loro id **non compaiono in alcun calcolo** (difesa, energia, capienza
   — che è alzata dal Nodulo). Ricercarle non produce effetti.
6. **✅ Testo difesa incoerente.** Il gate reale dei Fighter è la ricerca `fighter` ("Caccia",
   PRODITEMS 1817 `gate:"fighter"`), **non** Laser. Ma i testi a 2431, 2999, 3999 dicono "I Fighter
   (ricerca Laser)" / "Research Laser and build Fighters": fuorviante, fa perdere tempo sulla tecnologia
   sbagliata.
7. **✅ Annullamenti senza rimborso + generatori irrevocabili.** `spend()` è chiamato
   **all'accodamento** (buildItem/buildGen 3621-3622); `clearQueue`→`prodQueue=[]` (3624) e
   `clearGen`→`genQueue=[]` (3623) **non rimborsano**. Inoltre `clearGen` non è richiamato da **nessun
   pulsante** in UI: una coda generatori è irrevocabile.
8. **✅ Riserve vitali decorative.** Ossigeno `98%`, acqua `96%`, cibo `82%` sono **hardcoded**
   (2959-2961): mai calcolati, mai cambiano.
9. **✅ `draw:1.25` non applicato.** Dichiarato in `DIFFICULTY.hard` (2099) ma `DIF().draw` **non è
   mai usato**: i consumi non cambiano con la difficoltà.
10. **⚠️ Mappa non accessibile da tastiera.** I corpi sono nodi SVG `data-act` cliccabili col mouse;
    coerente col rapporto, non verificato a fondo (accessibilità/screen reader).

## Minori

11. **✅ Tutorial "Modulo Abitativo".** Passo tutorial (3899) descrive "MODULO ABITATIVO · Al 200 · Si
    150 · ~60 ore" ma punta al **Nodulo** (`data-id="nodule"`), che ha costi/tempi diversi: testo di
    una versione precedente.
12-17. **⚠️ Per lo più plausibili** (plurali bollettini, log non salvato, salvataggio corrotto
    ignorato in silenzio, vaccino preventivo che "spegne" l'epidemia, Marte/colonizzazione istantanei).
    Osservazioni di gameplay, non puntualmente ri-verificate nel codice.

## Fedeltà all'originale (osservazioni confermate)

- **✅ Generatori cumulativi.** `energyCapacity()` (2227) somma **tutti** i SolaGen installati: a fine
  partita l'energia smette di essere un vincolo. Nell'originale era installato un solo SolaGen alla
  volta → la scelta "quale generatore" sparisce. Deviazione di design.
- Tempi di viaggio compressi e Fleet Carrier/Terraformer con costi ridotti: coerenti coi nostri dati
  (già noti/accettati come semplificazioni moderne).

## Stato correzioni (28/12/2026) — tutte applicate

- **Bug 1 ✅ corretto**: le azioni sono bloccate quando `over` è attivo; se un'azione conclude la
  partita (conversione Juggernaut fatale) si chiude subito (clearSave + showEnd) invece di salvare
  uno stato "morto". Niente più resurrezione al reload né softlock.
- **Bug 2 ✅ corretto**: potenza di cantiere della Sonda 200→**50 kW** (fedele all'originale): la prima
  sonda non manda più in deficit.
- **Bug 3 ✅ corretto**: `costTokens` mostra il costo **effettivo** (×difficoltà), non più il base.
- **Bug 4 ✅ corretto**: `researchState` restituisce `queued` se già in coda → niente duplicati.
- **Bug 5 ✅ corretto (rimozione)**: tolte dall'albero `shield`, `fusion`, `habitat` (inerti, non
  canoniche). *Alternativa possibile: dar loro un effetto reale — da valutare con l'utente.*
- **Bug 6 ✅ corretto**: 5 testi "Fighter = ricerca Laser" → "ricerca Caccia".
- **Bug 7 ✅ corretto**: annullare coda produzione/generatori **rimborsa** i materiali; aggiunto il
  pulsante **Annulla** sul generatore in cantiere.
- **Bug 8 ✅ corretto**: riserve vitali (O₂/acqua/cibo/riciclo) ora **dinamiche** (legate a salute ed
  energia), non più valori fissi.
- **Bug 9 ✅ corretto**: `draw` applicato → i consumi variano con la difficoltà (Difficile ×1.25,
  Facile ×0.8). *Impatto bilanciamento: Difficile ha consumi più alti — da monitorare.*
- **Bug 11 ✅ corretto**: testo tutorial "Modulo Abitativo" → descrizione corretta del Nodulo.
- **Bug 10 ✅ corretto**: lista corpi del Sistema Solare ora focalizzabile (`tabindex`/`role`) e
  attivabile da tastiera (Invio/Spazio) → mappa navigabile senza mouse.
- **Bug 12 ✅ corretto**: plurali dei bollettini ("1 incursore ha…" / "3 incursori hanno…") via helper `plu`.
- **Bug 13 ✅ corretto**: il registro di comando (`gameLog`, ultime 400 voci) è salvato e ripristinato
  → bollettino e log non ripartono vuoti al reload.
- **Bug 14 ✅ corretto**: ogni team ora ha una descrizione dell'effetto sempre visibile (anche a
  organico 0), oltre alla riga "Bonus velocità".
- **Bug 15 ✅ corretto**: un vaccino preventivo non azzera più l'epidemia in silenzio — compare un
  bollettino "FOCOLAIO EVITATO". *Piccolo cambiamento narrativo, segnalato.*
- **Bug 16 — scelta di design (non fatto)**: Marte/colonizzazione mostrano già bollettini (con suono),
  ma manca una sequenza animata di viaggio/battaglia. Da decidere con l'utente (feature, non fix).
- **Bug 17 ✅ corretto**: un salvataggio corrotto o di versione precedente non viene più ignorato in
  silenzio — il menu mostra un avviso cliccabile per rimuoverlo.

**Note di bilanciamento da monitorare** (segnalate, non "bug"): endgame Difficile lungo, varianza
ondate sui generatori, morale binario. Non toccati: sono scelte di tuning da decidere con l'utente.

## Priorità di correzione suggerita

1. **Bug 1** (fine partita zombie) — l'unico che rompe la campagna in modo irreversibile.
2. **Bug 3** (costi reali per difficoltà) e **Bug 6** (testo Fighter/Laser) — ingannano il giocatore.
3. **Bug 4** (duplicati ricerca) e **Bug 2** (avviso/energia sonda).
4. **Bug 5/8/9** — decidere: dare un effetto reale o togliere dalla UI (tecnologie, riserve, `draw`).
5. **Bug 7** (rimborso + pulsante annulla generatori), **Bug 11** (tutorial), minori.

---

## Betatest v3 (28/12/2026) — rilievi residui/nuovi: tutti affrontati

Secondo rapporto esterno (`rapporto-betatest-3.md`): conferma 13/17 fix pieni, 3 parziali, 1 di
design. Verificati nel codice e corretti:

- **#1 Morale Juggernaut in Difficile (grave) ✅**: scelta utente "avviso + pavimento". Ora
  `marsReturnAssault` applica un **pavimento a 10** di salute/morale se la base è preparata (Bunker +
  popolazione ≥200): l'assalto resta devastante ma non letale per chi si prepara; impreparati
  (niente Bunker o pop bassa) si muore ancora. Aggiunto nel **pannello Terra** un avviso concreto
  morale-vs-colpo ("morale 55 · colpo −65 → resterebbe 0, SAREBBE FATALE; servono Bunker ✓/✗ ·
  pop ≥200 ✓/✗"). *Cambiamento di bilanciamento concordato.*
- **#2 Nessun avviso anti-deficit (medio) ✅**: accodando un oggetto che chiede più potenza della
  capacità (es. Nodulo 410 kW con Mk I 100 kW) compare un avviso "questo cantiere richiede ~X kW ma
  la capacità è Y kW: la produzione resterà IN PAUSA…". Chiude la trappola generale, non solo la sonda.
- **#3 Tempi ricerca e costi scheda nave = base (minore) ✅**: la tile ricerca ora mostra il tempo
  ×difficoltà (Caccia "15d" in Difficile); la scheda nave (`shipInfo`) mostra il costo effettivo
  ×difficoltà (Carrack in Difficile: Ti 887.5, Al 400).
- **#4 Priorità trasporto Carrack (minore/medio) ✅** *(fatto su richiesta dell'utente)*: il
  trasporto ora fa un **primo passaggio ai minerali rari** (Cr/Pt/Ag/U) da tutte le colonie, poi
  smaltisce i minerali comuni in ordine di fondazione con la capacità residua. Così il **Cromo** (per
  il Terraformer) e gli altri rari non restano più fermi dietro ai minerali comuni delle colonie più
  vecchie; la capacità resta comunque limitata dal numero di Carrack. Avviso colonia aggiornato di
  conseguenza. *Cambiamento di bilanciamento concordato.*
- **#5 Marinai addestrabili senza effetto (minore) ✅**: addestramento Marinai disabilitato finché
  non avranno un impiego (non sprecano più reclute).
- **#5b Corpi inesplorati non selezionabili da tastiera ✅**: i nodi della mappa (SVG) sono ora
  focalizzabili (`tabindex`/`role`/`aria-label`) e attivabili con Invio/Spazio → si può lanciare la
  prima sonda su una luna senza mouse.
- **#6 Descrizioni orfane Scudi/Fusione/Alloggi (cosmetico) ✅**: rimosse da `RESEARCH_DESC` e dalle
  etichette i18n `items` (tenute solo le voci in uso, es. reactor).
- Inoltre: corretto un ultimo "/i" di plurale sfuggito in `marsReturnAssault` (generatori).

**Restano scelte di design/bilanciamento (non "bug"), da decidere con l'utente**: #16 sequenza
animata Marte/colonizzazione; tuning fine dell'endgame Difficile. *(La priorità di trasporto Carrack
per i minerali rari è stata implementata su richiesta dell'utente — vedi #4.)*
