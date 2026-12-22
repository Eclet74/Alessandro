# Piano di giocabilità — Millennium Beyond

Da **mockup interattivo** a **gioco vero**. Questo documento è il piano da approvare
prima di scrivere codice. Obiettivo: chiudere il ciclo di gioco sulla base lunare,
con una modalità **Apprendimento** (tutorial guidato) e tre **difficoltà**
(Facile / Normale / Difficile).

---

## 0. Dove siamo oggi

Il gioco è una bella interfaccia **statica**: i numeri sono stringhe fisse nel
dizionario `I18N`, "estrai" accende solo uno stato visivo (lo stock resta `0 t`),
costruire/ricercare fa avanzare una barra col tempo **ma non costa e non produce
nulla**. Funzionano già: navigazione, tooltip, controlli del tempo, intro, crediti.

Buona notizia: **i dati ci sono già** e sono strutturati —
`MINERALS` (ricchezza del suolo lunare), `mrate` (ritmo/giorno),
`PRODITEMS` (costi in minerali, ore, potenza, prerequisiti),
`RESEARCH` (tempi e catene di sblocco). Manca il **motore** che li rende vivi.

Analogia SQL: abbiamo le *viste* (le schermate) ma non la *tabella di stato* né le
*transazioni* (estrazione, spesa, completamento) che la aggiornano.

---

## 1. Modello di stato (fonte unica della verità)

Un solo oggetto `GAME` da cui **tutte** le schermate leggono. Bozza dei campi:

```
GAME = {
  mode:    "normal",          // easy | normal | hard
  tutorial:{ active:true, step:0, done:false },
  time:    { hour:0 },        // 1 giorno = 24 ore

  // Risorse vive
  minerals:{ H:0, O:0, "H2O":0, N:0, CH4:0, S:0, Ti:0, Al:0, Cu:0,
             Si:0, Fe:0, Ag:0, Cr:0, Pt:0, U:0 },   // tonnellate stoccate
  energy:  { capacity:100, baseDraw:7 },            // kW: generata / consumo base
  pop:     { total:100, cap:100, health:100, morale:100 },

  // Impianti e progressi
  mining:  false,                    // miniere attive
  gens:    ["mk1"],                  // generatori installati
  built:   {},                       // { nodule:2, bunker:1, ... }
  research:{ done:[], queue:[] },    // tecnologie completate / in corso
  prodQueue:[],                      // { id, hLeft, total }

  // Obiettivo
  goal:    { terraform:0 },          // 0..100 % (obiettivo lungo)
  over:    null                      // null | "win" | "lose:energy" | "lose:pop" ...
}
```

Le costanti attuali (`GEN`, `MINERALS`, `PRODITEMS`, `RESEARCH`) restano la
**definizione del gioco** (i "listini"); `GAME` è lo **stato della partita**.

Prerequisito tecnico: trasformare i costi oggi testuali (`"Al 200 · Si 150"`) in
dati veri (`{Al:200, Si:150}`), così si possono **verificare e scalare**. Si può
fare con un parser una-tantum o riscrivendo le costanti.

---

## 2. Il ciclo di gioco (il cuore)

**Estrai → accumuli → spendi per costruire/ricercare → sblocchi → espandi → obiettivo.**

Il motore del tempo esiste già (`+1H / +6H / +1D`). Aggiungiamo **un solo punto**
che ad ogni avanzamento applica l'economia — `economyTick(ore)`:

1. **Estrazione**: se `mining` è attivo e c'è energia/manodopera a sufficienza,
   per ogni minerale presente sulla Luna: `stock += mrate(richezza)/24 × ore`.
2. **Consumi**: energia e popolazione impegnate da miniere, produzione, supporto vitale.
3. **Code**: avanzano `prodQueue` e `research.queue` (già fatto da `advanceOne`);
   **al completamento** si applica l'**effetto** (punto 4).
4. **Supporto vitale**: salute/morale salgono o scendono secondo il bilancio
   (energia sufficiente, popolazione entro `cap`, ecc.).
5. **Obiettivo / fine**: si aggiorna `goal.terraform` e si controllano le
   condizioni di vittoria/sconfitta.

Tutte le schermate dopo il tick fanno `renderScreen()` e mostrano i numeri **veri**.

---

## 3. Economia: costi, consumi, effetti

- **Costi reali**: avviare una costruzione/ricerca **richiede** le risorse e le
  **scala** subito (o a rate); se mancano, il pulsante è disabilitato con il motivo.
- **Vincoli**: ogni attività ha un costo in **energia** (già `pw`) e in
  **manodopera/popolazione**; non puoi superare capacità e popolazione disponibili.
- **Effetti alla fine** (è questo che *chiude il loop*). Esempi:
  - *Generatore* (SolaGen Mk successivo) → aumenta `energy.capacity`.
  - *Nodulo / habitat* → aumenta `pop.cap` (più coloni ospitabili).
  - *Bunker / laser* → aumenta la difesa (per la minaccia marziana).
  - *Ricerca* → sposta oggetti da `lock`/`research` a `build` (sblocco).
  - *Terraformatore* → fa salire `goal.terraform`.
- Lo stato `build / research / lock / milestone` degli oggetti diventa **calcolato**
  dallo stato reale (ricerche fatte, prerequisiti), non più fisso.

---

## 4. Obiettivo e condizioni di fine

Serve almeno **uno scopo** e **un modo di perdere**, altrimenti è una sandbox.

- **Vittoria (obiettivo lungo)**: portare `goal.terraform` al 100% — riportare la
  vita sulla Terra. È il filo narrativo dell'intro.
- **Sconfitta**:
  - *Energia*: se il consumo supera la capacità troppo a lungo → blackout → la
    colonia collassa (`lose:energy`).
  - *Popolazione / supporto vitale*: se salute o morale arrivano a 0 → `lose:pop`.
  - *(più avanti)* Minaccia marziana: se i Marziani prendono la base → `lose:mars`.
- **HUD obiettivo**: una barra/indicatore sempre visibile con il progresso e gli
  avvisi (energia in rosso, scorte critiche…).

---

## 5. Modalità di difficoltà (Facile / Normale / Difficile)

Un unico set di **moltiplicatori** applicati all'economia: cambiano i numeri, non le
regole. Valori indicativi (da bilanciare):

| Parametro                         | Facile | Normale | Difficile |
|-----------------------------------|:------:|:-------:|:---------:|
| Resa estrazione                   | ×1.5   | ×1.0    | ×0.7      |
| Consumo energia                   | ×0.8   | ×1.0    | ×1.25     |
| Costo costruzioni/ricerche        | ×0.8   | ×1.0    | ×1.25     |
| Tempo di costruzione/ricerca      | ×0.8   | ×1.0    | ×1.2      |
| Crescita popolazione              | ×1.3   | ×1.0    | ×0.8      |
| Scorta iniziale di minerali       | alta   | media   | nessuna   |
| Autonomia prima del fallimento    | ampia  | media   | stretta   |
| Aggressività marziana *(futuro)*  | bassa  | media   | alta      |

I moltiplicatori stanno in una tabella `DIFFICULTY[mode]` letta dall'`economyTick`,
così è facile ritoccare il bilanciamento in un posto solo.

---

## 6. Modalità Apprendimento (tutorial interattivo)

Un **livello guida** sopra il gioco normale: insegna le prime fasi facendo *agire*
il giocatore, non leggendo muri di testo. Si gioca sulla difficoltà **Facile** con il
tutorial attivo (consigliato alla prima partita), ma è attivabile con qualsiasi
difficoltà.

**Come funziona (motore):**
- Una sequenza di **passi**; ogni passo =
  `{ target: <selettore UI>, testo, completamento: <evento di gioco>, azioni_consentite }`.
- Il passo **evidenzia** l'elemento giusto (alone/freccia), mostra una bolla di
  testo, e **attende che il giocatore compia l'azione** richiesta; poi avanza.
- Può limitare temporaneamente i clic ai soli elementi pertinenti (niente di
  irreversibile mentre si impara). Sempre presente un pulsante **"Salta tutorial"**.

**Prime fasi guidate (bozza):**
1. **Benvenuto** — la base lunare, 2200 d.C. (aggancio all'intro).
2. **Energia** — leggi il bilancio: hai +93 kW di margine.
3. **Risorse** — attiva le miniere.
4. **Tempo** — avanza di +6H e osserva lo **stock salire** per la prima volta.
5. **Produzione** — costruisci la prima struttura spendendo minerali veri
   (es. un nodulo): vedi le scorte calare.
6. **Ricerca** — avvia la prima tecnologia (es. Sonda).
7. **Supporto vitale** — tieni d'occhio salute/morale e popolazione.
8. **Obiettivo** — ti viene spiegato lo scopo (terraformazione) e la minaccia.
   Fine tutorial → gioco libero.

**Contenuti** bilingue (EN/IT) nel dizionario `I18N`, come il resto.

---

## 7. Nuova partita, menu e salvataggio

- **Schermata "Nuova partita"** dopo l'intro (o dal "— begin —"): scelta della
  **difficoltà** e interruttore **Tutorial/Apprendimento** (acceso di default alla
  prima apertura). Poi si entra nella base.
- **Salvataggio** in `localStorage`: si salva tutto `GAME` (stato, difficoltà,
  progresso tutorial). Menu con **Continua** / **Nuova partita**. Non strettamente
  indispensabile per il primo giocabile, ma molto comodo e poco costoso.

---

## 8. Roadmap a fasi (ordine di consegna)

- **M1 — Stato & loop risorse** ✅ *fatta*
  `GAME` + costi strutturati + `economyTick`: estrazione che accumula, costi reali,
  effetti di produzione/energia/popolazione. Le schermate leggono dallo stato.
  → **Qui il gioco si gioca davvero.**
- **M2 — Sblocchi & fine partita** ✅ *fatta*
  Tech tree calcolato dallo stato, obiettivo terraformazione, condizioni di
  vittoria/sconfitta, HUD obiettivo e avvisi.
- **M3 — Difficoltà** ✅ *fatta*
  Tabella moltiplicatori + schermata Nuova partita con scelta difficoltà.
- **M4 — Apprendimento** ✅ *fatta*
  Motore tutorial + 9 passi guidati.
- **M5 — Salvataggio & bilanciamento** ✅ *fatta*
  Persistenza localStorage, Continua/Nuova, rifinitura dei numeri.
- **Dopo**: Marziani e combattimento, espansione al Sistema Solare, eventi casuali,
  render fotorealistici di sfondo.

Ogni milestone è verificabile e giocabile da sola; si consegna e si prova prima di
passare alla successiva.

> **Nota — 3D (deciso):** la valutazione della parte 3D — sia quella *interattiva*
> (schermata di **Battaglia** in canvas/WebGL, cfr. `docs/SCHERMATE.md` schermata 18)
> sia quella *scenografica* (pianeti/sfondi renderizzati) e l'eventuale cambio di
> motore (Godot/WebGL, cfr. `docs/MIGLIORIE_E_ASSET.md`) — è **rinviata a quando il
> gioco sarà praticamente finito** come esperienza giocabile 2D. Fino ad allora si
> resta sul single-file stand-alone 2D (SVG + CSS).

---

## 9. Impatto sul codice

- `renderScreen()`: legge da `GAME` invece che da stringhe fisse (cambio diffuso ma
  meccanico, schermata per schermata).
- Nuovo blocco **logica di gioco**: `GAME`, `DIFFICULTY`, `economyTick`, applicazione
  effetti, controllo fine partita.
- Motore del tempo: chiama `economyTick(ore)` ad ogni avanzamento.
- `I18N`: nuove stringhe per tutorial, difficoltà, avvisi, schermata Nuova partita.
- Nuove UI: schermata Nuova partita, HUD obiettivo, bolle del tutorial.
- Resta tutto **single-file e stand-alone**.

---

## 10. Decisioni aperte (mi servono da te)

1. **Costi**: li teniamo in **minerali specifici** (come ora: Al, Si, Fe, Ti…) —
   fedele all'originale ma più severo — o introduciamo un **"materiali" aggregato**
   per semplificare le prime fasi? *(Proposta: minerali specifici, con il tutorial
   che accompagna.)*
2. **Obiettivo primario**: **terraformazione della Terra** come scopo lungo, con la
   minaccia marziana come pressione/sconfitta? *(Proposta: sì.)*
3. **Popolazione**: cresce da sola fino al `cap` dato dagli habitat, o va gestita
   (coloni da assegnare a miniere/produzione)? *(Proposta: crescita automatica fino
   al cap per il primo giocabile; gestione manodopera più avanti.)*
4. **Scala del tempo**: confermi **1 giorno = 24 ore** e i tasti +1H/+6H/+1D come
   unità? C'è anche un ritmo "reale" desiderato o si avanza solo a passi manuali?
5. **Tutorial**: va legato solo a Facile o disponibile su tutte le difficoltà?
   *(Proposta: disponibile su tutte, acceso di default alla prima partita.)*

---

*Prossimo passo suggerito: approvi/aggiusti questo piano, poi parto dalla **M1**
(stato di gioco + loop risorse) perché è ciò che rende il gioco davvero giocabile.*
